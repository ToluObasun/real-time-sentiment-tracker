# backend/app/models/conversation.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Conversation(Base):
    """
    SQLAlchemy model representing a customer support conversation thread.
    """
    __tablename__ = "conversations"

    # Unique identification number for the conversation
    conv_id = Column(Integer, primary_key=True, index=True)
    
    # Link pointing to the agent handling this conversation
    # Can be null if the conversation is in queue and not yet assigned
    agent_id = Column(Integer, ForeignKey("agents.agent_id"), nullable=True)
    
    # Source channel (e.g., Web, Mobile App, Email, API)
    channel = Column(String(50), nullable=False)
    
    # Session status (e.g., active, resolved, closed)
    status = Column(String(30), default="active", nullable=False)
    
    # Aggregated sentiment score of the overall conversation
    overall_sentiment_score = Column(Float, default=0.0, nullable=False)
    
    # Primary detected emotion (e.g. Joy, Anger, Frustration, Neutral)
    dominant_emotion = Column(String(50), default="neutral", nullable=False)
    
    # Conversation start time
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Conversation closure time
    ended_at = Column(DateTime, nullable=True)

    # Relationships
    agent = relationship("Agent", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="conversation", cascade="all, delete-orphan")
