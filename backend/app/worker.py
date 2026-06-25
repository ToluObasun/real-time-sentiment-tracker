# backend/app/worker.py
# Background queue worker consuming raw messages from Redis, running the AI pipeline,
# saving to PostgreSQL, and publishing processed results back to Redis.

import asyncio
import json
import logging
import sys
import os
from datetime import datetime

# Add the parent directory to the python path so it can resolve imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from app.core.database import SessionLocal
from app.models import Agent, Conversation, Message, SentimentRecord, AspectAnalysis, SocialMention
from app.services.redis_service import redis_service
from app.services.sentiment_service import sentiment_service
from app.services.gemini_service import gemini_service
from app.services.alert_service import alert_service

# Configure worker-specific logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("sentiment_system.worker")

async def get_or_create_default_agent(db) -> int:
    """
    Helper to return an agent_id. Creates a mock default agent if the agents table is empty.
    """
    agent = db.query(Agent).first()
    if not agent:
        # Create a default support agent for demonstration
        agent = Agent(
            full_name="Chinedu Okeke",
            email="chinedu.okeke@miva-support.ng",
            team="Technical Support",
            created_at=datetime.utcnow()
        )
        db.add(agent)
        db.commit()
        db.refresh(agent)
        logger.info(f"Created default support agent: {agent.full_name}")
    return agent.agent_id

async def process_message(raw_data: dict):
    """
    Core AI Pipeline routing engine. Processes a raw message, runs sentiment 
    models, saves results to PostgreSQL, and publishes updates.
    """
    conv_id = raw_data.get("conv_id")
    content = raw_data.get("content", "").strip()
    source = raw_data.get("source", "chat")
    sender_type = raw_data.get("sender_type", "customer")
    sent_at_str = raw_data.get("sent_at")

    if not content:
        logger.warning("Empty message content received. Skipping processing.")
        return

    # Parse sent_at timestamp
    if sent_at_str:
        try:
            sent_at = datetime.fromisoformat(sent_at_str)
        except ValueError:
            sent_at = datetime.utcnow()
    else:
        sent_at = datetime.utcnow()

    # Open a clean database session
    db = SessionLocal()
    try:
        # Step 1: Resolve conversation. Create a new one if it doesn't exist.
        conversation = None
        if conv_id:
            conversation = db.query(Conversation).filter(Conversation.conv_id == conv_id).first()

        if not conversation:
            # Assign to our default agent
            agent_id = await get_or_create_default_agent(db)
            
            conversation = Conversation(
                agent_id=agent_id,
                channel=source,
                status="active",
                overall_sentiment_score=0.0,
                dominant_emotion="neutral",
                started_at=datetime.utcnow()
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            conv_id = conversation.conv_id
            logger.info(f"Created new active conversation. ID: {conv_id}")

        # Step 2: Save the message in PostgreSQL
        message = Message(
            conv_id=conv_id,
            content=content,
            source=source,
            sender_type=sender_type,
            sent_at=sent_at
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        logger.info(f"Saved message {message.message_id} inside conversation {conv_id}.")

        # Skip running AI sentiment models on messages sent by AGENTS
        # We only monitor CUSTOMER/USER sentiment to identify distress
        if sender_type.lower() == "agent":
            logger.info("Message sent by support agent. Skipping AI analysis.")
            # Publish simple message update to WebSocket without sentiment data
            update_payload = {
                "message_id": message.message_id,
                "conv_id": conv_id,
                "content": content,
                "source": source,
                "sender_type": sender_type,
                "sent_at": sent_at.isoformat(),
                "sentiment": None
            }
            await redis_service.publish("updates", update_payload)
            return

        # Step 3: Run Tier 1 AI (Local DistilBERT)
        logger.info("Executing Tier 1 local sentiment analysis...")
        t1_results = sentiment_service.analyze_text(content)
        
        # Save Tier 1 SentimentRecord
        sentiment_record = SentimentRecord(
            message_id=message.message_id,
            primary_sentiment=t1_results["primary_sentiment"],
            dominant_emotion=t1_results["dominant_emotion"],
            positive_score=t1_results["positive_score"],
            negative_score=t1_results["negative_score"],
            neutral_score=t1_results["neutral_score"],
            frustration_score=t1_results["frustration_score"],
            anger_score=t1_results["anger_score"],
            satisfaction_score=t1_results["satisfaction_score"],
            processing_latency_ms=t1_results["processing_latency_ms"],
            created_at=datetime.utcnow()
        )
        db.add(sentiment_record)
        
        # If the source is twitter or reddit, create a SocialMention record
        if source.lower() in ["twitter", "reddit"]:
            social_mention = SocialMention(
                platform=source.lower(),
                external_id=f"social_{message.message_id}",
                content=content,
                author_handle="@customer" if source.lower() == "twitter" else "u/customer",
                primary_sentiment=sentiment_record.primary_sentiment,
                dominant_emotion=sentiment_record.dominant_emotion,
                sentiment_score=round(sentiment_record.positive_score - sentiment_record.negative_score, 3),
                reach_estimate=500,
                posted_at=sent_at,
                ingested_at=datetime.utcnow()
            )
            db.add(social_mention)
            logger.info(f"Saved SocialMention for message {message.message_id} on platform {source}.")

        # Update overall conversation aggregates
        # Using a simple moving average for conversation sentiment
        old_score = conversation.overall_sentiment_score
        # Map positive/negative into a composite scale from -1.0 to +1.0
        msg_composite_sentiment = t1_results["positive_score"] - t1_results["negative_score"]
        conversation.overall_sentiment_score = round((old_score + msg_composite_sentiment) / 2.0, 3)
        conversation.dominant_emotion = t1_results["dominant_emotion"]
        db.commit()

        logger.info(f"Tier 1 completed. Sentiment: {sentiment_record.primary_sentiment.upper()} ({sentiment_record.dominant_emotion}) in {sentiment_record.processing_latency_ms}ms")

        # Step 4: Routing check for Tier 2 AI (Google Gemini Flash)
        aspects_payload = []
        alert_payload = None
        
        neg_score = t1_results["negative_score"]
        if neg_score >= settings.ALERT_THRESHOLD:
            logger.info("Negative score >= 0.75 threshold. Triggering Tier 2 aspect extraction...")
            # Query Gemini Flash
            aspects_list, raw_llm_response = gemini_service.analyze_aspects(content)
            
            # Save aspect records
            for asp in aspects_list:
                aspect_rec = AspectAnalysis(
                    message_id=message.message_id,
                    aspect_topic=asp.get("aspect_topic", "General"),
                    aspect_sentiment=asp.get("aspect_sentiment", "Negative"),
                    confidence_score=asp.get("confidence_score", 0.8),
                    raw_llm_response=raw_llm_response,
                    created_at=datetime.utcnow()
                )
                db.add(aspect_rec)
                aspects_payload.append({
                    "aspect_topic": aspect_rec.aspect_topic,
                    "aspect_sentiment": aspect_rec.aspect_sentiment,
                    "confidence_score": aspect_rec.confidence_score
                })
            
            # Step 5: Check and trigger Supervisor Alert
            triggered_alert = alert_service.check_and_trigger_alert(
                db=db,
                conv_id=conv_id,
                negative_score=neg_score,
                dominant_emotion=t1_results["dominant_emotion"]
            )
            
            if triggered_alert:
                alert_payload = {
                    "alert_id": triggered_alert.alert_id,
                    "alert_type": triggered_alert.alert_type,
                    "trigger_score": triggered_alert.trigger_score,
                    "trigger_emotion": triggered_alert.trigger_emotion,
                    "status": triggered_alert.status,
                    "triggered_at": triggered_alert.triggered_at.isoformat()
                }

        db.commit()

        # Step 6: Package full details and publish to 'updates' for WebSockets
        update_payload = {
            "message_id": message.message_id,
            "conv_id": conv_id,
            "content": content,
            "source": source,
            "sender_type": sender_type,
            "sent_at": sent_at.isoformat(),
            "sentiment": {
                "primary_sentiment": sentiment_record.primary_sentiment,
                "dominant_emotion": sentiment_record.dominant_emotion,
                "positive_score": sentiment_record.positive_score,
                "negative_score": sentiment_record.negative_score,
                "neutral_score": sentiment_record.neutral_score,
                "frustration_score": sentiment_record.frustration_score,
                "anger_score": sentiment_record.anger_score,
                "satisfaction_score": sentiment_record.satisfaction_score,
                "processing_latency_ms": sentiment_record.processing_latency_ms
            },
            "aspects": aspects_payload,
            "alert": alert_payload,
            "conversation": {
                "overall_sentiment_score": conversation.overall_sentiment_score,
                "dominant_emotion": conversation.dominant_emotion
            }
        }

        # Broadcast update
        await redis_service.publish("updates", update_payload)
        logger.info(f"Successfully processed message {message.message_id} and published updates.")

    except Exception as e:
        logger.error(f"Error processing queue message: {e}")
        db.rollback()
    finally:
        db.close()

async def start_worker():
    """
    Main loop subscribing to 'messages' and initiating analysis.
    """
    logger.info("Initializing local AI sentiment worker process...")
    # Pre-load local models
    sentiment_service.load_models()
    
    # Establish connection to Redis
    await redis_service.connect()
    
    try:
        # Subscribe to raw incoming messages
        async for raw_msg in redis_service.subscribe("messages"):
            logger.info(f"Consumed message from Redis queue.")
            # Run processing
            await process_message(raw_msg)
    except asyncio.CancelledError:
        logger.info("Worker subscription cancelled.")
    finally:
        await redis_service.disconnect()

if __name__ == "__main__":
    # Start the async worker loop
    try:
        asyncio.run(start_worker())
    except KeyboardInterrupt:
        logger.info("Worker shut down manually.")
