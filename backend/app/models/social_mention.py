# backend/app/models/social_mention.py

from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from datetime import datetime
from app.core.database import Base

class SocialMention(Base):
    """
    SQLAlchemy model representing a brand mention gathered from social media feeds
    (specifically Twitter/X and Reddit).
    """
    __tablename__ = "social_mentions"

    # Unique identification number for the social mention
    mention_id = Column(Integer, primary_key=True, index=True)
    
    # Platform name (e.g. twitter, reddit)
    platform = Column(String(30), nullable=False)
    
    # Original post/comment ID on the source platform
    # Used to ensure we do not ingest the same post multiple times
    external_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Text content of the social post
    content = Column(Text, nullable=False)
    
    # Handle or username of the poster (e.g. @username or u/username)
    author_handle = Column(String(100), nullable=False)
    
    # Sentiment classifications from the Tier 1 pipeline
    primary_sentiment = Column(String(30), nullable=False)
    dominant_emotion = Column(String(50), nullable=False)
    sentiment_score = Column(Float, nullable=False)
    
    # Estimation of reach (e.g. twitter follower count, reddit upvotes/thread comments)
    reach_estimate = Column(Integer, default=0, nullable=False)
    
    # Timestamp when the post was created on the social network
    posted_at = Column(DateTime, nullable=False)
    
    # Timestamp when our system ingested and processed the post
    ingested_at = Column(DateTime, default=datetime.utcnow, nullable=False)
