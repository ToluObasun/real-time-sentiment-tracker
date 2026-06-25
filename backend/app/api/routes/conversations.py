# backend/app/api/routes/conversations.py
# API routes for querying conversations and message histories from PostgreSQL.

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.conversation import Conversation
from app.models.message import Message

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.get("/")
def list_conversations(db: Session = Depends(get_db)):
    """
    Returns a list of all conversations in the system ordered by started time.
    """
    conversations = db.query(Conversation).order_by(Conversation.started_at.desc()).all()
    
    # Format database items for frontend response
    results = []
    for conv in conversations:
        results.append({
            "conv_id": conv.conv_id,
            "agent_id": conv.agent_id,
            "channel": conv.channel,
            "status": conv.status,
            "overall_sentiment_score": conv.overall_sentiment_score,
            "dominant_emotion": conv.dominant_emotion,
            "started_at": conv.started_at.isoformat(),
            "ended_at": conv.ended_at.isoformat() if conv.ended_at else None
        })
    return results

@router.get("/{conv_id}")
def get_conversation_details(conv_id: int, db: Session = Depends(get_db)):
    """
    Retrieves the complete message transcript for a specific conversation,
    including individual sentiment score records and aspect analysis.
    """
    conversation = db.query(Conversation).filter(Conversation.conv_id == conv_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Fetch messages and join their sentiment records
    messages = db.query(Message).filter(Message.conv_id == conv_id).order_by(Message.sent_at.asc()).all()

    formatted_messages = []
    for msg in messages:
        # Check if there is an associated sentiment record (Tier 1 AI)
        sentiment_data = None
        if msg.sentiment_record:
            sentiment_data = {
                "record_id": msg.sentiment_record.record_id,
                "primary_sentiment": msg.sentiment_record.primary_sentiment,
                "dominant_emotion": msg.sentiment_record.dominant_emotion,
                "positive_score": msg.sentiment_record.positive_score,
                "negative_score": msg.sentiment_record.negative_score,
                "neutral_score": msg.sentiment_record.neutral_score,
                "frustration_score": msg.sentiment_record.frustration_score,
                "anger_score": msg.sentiment_record.anger_score,
                "satisfaction_score": msg.sentiment_record.satisfaction_score,
                "processing_latency_ms": msg.sentiment_record.processing_latency_ms
            }

        # Check if there are aspect analysis records (Tier 2 AI)
        aspects_data = []
        for asp in msg.aspect_analyses:
            aspects_data.append({
                "aspect_id": asp.aspect_id,
                "aspect_topic": asp.aspect_topic,
                "aspect_sentiment": asp.aspect_sentiment,
                "confidence_score": asp.confidence_score
            })

        formatted_messages.append({
            "message_id": msg.message_id,
            "content": msg.content,
            "source": msg.source,
            "sender_type": msg.sender_type,
            "sent_at": msg.sent_at.isoformat(),
            "sentiment": sentiment_data,
            "aspects": aspects_data
        })

    return {
        "conv_id": conversation.conv_id,
        "agent_id": conversation.agent_id,
        "channel": conversation.channel,
        "status": conversation.status,
        "overall_sentiment_score": conversation.overall_sentiment_score,
        "dominant_emotion": conversation.dominant_emotion,
        "started_at": conversation.started_at.isoformat(),
        "ended_at": conversation.ended_at.isoformat() if conversation.ended_at else None,
        "messages": formatted_messages
    }
