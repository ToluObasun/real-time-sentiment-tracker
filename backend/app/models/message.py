# backend/app/models/message.py

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Message(Base):
    """
    SQLAlchemy model representing an individual message within a conversation.
    """
    __tablename__ = "messages"

    # Unique identification number for the message
    message_id = Column(Integer, primary_key=True, index=True)
    
    # Link pointing to the conversation thread this message belongs to
    conv_id = Column(Integer, ForeignKey("conversations.conv_id"), nullable=False)
    
    # Actual text content of the message
    content = Column(Text, nullable=False)
    
    # Platform source (e.g., webchat, email, whatsapp, api)
    source = Column(String(50), nullable=False)
    
    # Identifies who sent the message (e.g., customer, agent, system)
    sender_type = Column(String(30), nullable=False)
    
    # Date & time the message was sent
    sent_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    sentiment_record = relationship("SentimentRecord", back_populates="message", uselist=False, cascade="all, delete-orphan")
    aspect_analyses = relationship("AspectAnalysis", back_populates="message", cascade="all, delete-orphan")
