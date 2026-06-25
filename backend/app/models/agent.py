# backend/app/models/agent.py

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Agent(Base):
    """
    SQLAlchemy model representing a customer support agent.
    """
    __tablename__ = "agents"

    # Unique identification number for each agent
    agent_id = Column(Integer, primary_key=True, index=True)
    
    # Representative's name
    full_name = Column(String(100), nullable=False)
    
    # Contact email (must be unique)
    email = Column(String(100), unique=True, index=True, nullable=False)
    
    # Department or team (e.g. Billing, Technical Support)
    team = Column(String(50), nullable=True)
    
    # Registration date & time
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship linking back to conversations handled by this agent
    conversations = relationship("Conversation", back_populates="agent")
