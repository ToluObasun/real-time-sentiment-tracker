# backend/app/models/alert.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Alert(Base):
    """
    SQLAlchemy model representing an automated distress alert.
    Triggered when customer interactions cross the negative sentiment threshold (>= 0.75).
    """
    __tablename__ = "alerts"

    # Unique identification number for the alert
    alert_id = Column(Integer, primary_key=True, index=True)
    
    # Link pointing to the conversation that triggered the alert
    conv_id = Column(Integer, ForeignKey("conversations.conv_id"), nullable=False)
    
    # Classification category of the alert (e.g. high_frustration, high_anger, critical_negative)
    alert_type = Column(String(50), nullable=False)
    
    # The negative sentiment score that triggered the alert
    trigger_score = Column(Float, nullable=False)
    
    # The emotion that triggered the alert
    trigger_emotion = Column(String(50), nullable=False)
    
    # Status of the alert (e.g. unresolved, resolved)
    status = Column(String(30), default="unresolved", nullable=False)
    
    # Timestamp when the alert was triggered
    triggered_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Timestamp when the alert was acknowledged or resolved
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    conversation = relationship("Conversation", back_populates="alerts")
