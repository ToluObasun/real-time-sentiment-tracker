# backend/app/api/routes/messages.py
# API routes for submitting support messages to the streaming queue.

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime
from app.services.redis_service import redis_service

router = APIRouter(prefix="/messages", tags=["Messages"])

class MessageCreateSchema(BaseModel):
    """
    Validation schema for creating a new support message.
    """
    content: str = Field(..., min_length=1, description="Message text content")
    source: str = Field("chat", description="Channel source (e.g., webchat, email, twitter, reddit)")
    sender_type: str = Field("customer", description="Type of sender (customer, agent)")
    conv_id: int | None = Field(None, description="Optional conversation thread ID. If omitted, a new thread is created.")

@router.post("/", status_code=202)
async def submit_message(payload: MessageCreateSchema):
    """
    Receives a customer support message, validates it, and pushes it to Redis 
    for asynchronous AI sentiment processing. Returns a 202 Accepted status.
    """
    # Create the payload to publish to the Redis 'messages' queue
    queue_message = {
        "content": payload.content,
        "source": payload.source,
        "sender_type": payload.sender_type,
        "conv_id": payload.conv_id,
        "sent_at": datetime.utcnow().isoformat()
    }

    # Publish to Redis
    success = await redis_service.publish("messages", queue_message)
    if not success:
        raise HTTPException(
            status_code=500, 
            detail="Failed to enqueue message to Redis queue."
        )

    return {
        "status": "queued",
        "detail": "Message successfully submitted to AI processing queue.",
        "timestamp": queue_message["sent_at"]
    }
