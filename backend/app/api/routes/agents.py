# backend/app/api/routes/agents.py
# API routes for querying agent profiles and performance metrics.

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.models.agent import Agent
from app.models.conversation import Conversation

router = APIRouter(prefix="/agents", tags=["Agents"])

@router.get("/")
def list_agents(db: Session = Depends(get_db)):
    """
    Returns a list of all support agents.
    """
    agents = db.query(Agent).all()
    return [
        {
            "agent_id": agent.agent_id,
            "full_name": agent.full_name,
            "email": agent.email,
            "team": agent.team,
            "created_at": agent.created_at.isoformat()
        } for agent in agents
    ]

@router.get("/{agent_id}/metrics")
def get_agent_metrics(agent_id: int, db: Session = Depends(get_db)):
    """
    Calculates key performance metrics for a specific agent:
    - Total conversations handled
    - Resolved vs Active chat counts
    - Average customer sentiment rating
    """
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Aggregate conversation statistics
    stats = db.query(
        func.count(Conversation.conv_id).label("total_chats"),
        func.avg(Conversation.overall_sentiment_score).label("avg_sentiment")
    ).filter(Conversation.agent_id == agent_id).first()

    # Count resolved and active conversations separately
    active_count = db.query(Conversation).filter(
        Conversation.agent_id == agent_id,
        Conversation.status == "active"
    ).count()
    
    resolved_count = db.query(Conversation).filter(
        Conversation.agent_id == agent_id,
        Conversation.status == "resolved"
    ).count()

    total_chats = stats.total_chats if stats.total_chats else 0
    avg_sentiment = round(float(stats.avg_sentiment), 3) if stats.avg_sentiment is not None else 0.0

    return {
        "agent_id": agent.agent_id,
        "full_name": agent.full_name,
        "team": agent.team,
        "metrics": {
            "total_conversations": total_chats,
            "active_conversations": active_count,
            "resolved_conversations": resolved_count,
            "average_satisfaction_score": avg_sentiment
        }
    }
