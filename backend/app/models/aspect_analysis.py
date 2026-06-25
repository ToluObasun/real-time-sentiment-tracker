# backend/app/models/aspect_analysis.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class AspectAnalysis(Base):
    """
    SQLAlchemy model representing aspect-based sentiment analysis details.
    Triggered via Google Gemini (Tier 2) for highly distressed messages (negative score >= 0.75).
    """
    __tablename__ = "aspect_analyses"

    # Unique identification number for the aspect analysis
    aspect_id = Column(Integer, primary_key=True, index=True)
    
    # Link pointing to the message that was analyzed
    message_id = Column(Integer, ForeignKey("messages.message_id"), nullable=False)
    
    # The topic/aspect being evaluated (e.g., "delivery", "billing", "app performance")
    aspect_topic = Column(String(100), nullable=False)
    
    # Sentiment toward this aspect (e.g., positive, neutral, negative)
    aspect_sentiment = Column(String(30), nullable=False)
    
    # AI confidence rating (0.0 to 1.0)
    confidence_score = Column(Float, nullable=False)
    
    # The raw string response from the LLM (useful for logs/audits)
    raw_llm_response = Column(Text, nullable=True)
    
    # Creation timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    message = relationship("Message", back_populates="aspect_analyses")
