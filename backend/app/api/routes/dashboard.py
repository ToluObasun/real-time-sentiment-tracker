# backend/app/api/routes/dashboard.py
# API routes serving aggregate supervisor metrics and trend analytics.

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.conversation import Conversation
from app.models.social_mention import SocialMention
from app.models.alert import Alert

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/kpis")
def get_dashboard_kpis(db: Session = Depends(get_db)):
    """
    Calculates primary KPIs for the supervisor dashboard:
    - Active Conversations count
    - Active Distress Alerts count
    - Composite Brand Health Score (0-100) based on social mention sentiments
    """
    # 1. Count active conversations
    active_convs = db.query(Conversation).filter(Conversation.status == "active").count()

    # 2. Count active alerts
    active_alerts = db.query(Alert).filter(Alert.status == "unresolved").count()

    # 3. Calculate Brand Health Score (0-100)
    # Formula: (Positive mentions + 0.5 * Neutral mentions) / Total mentions * 100
    mentions = db.query(SocialMention).all()
    total_mentions = len(mentions)
    
    if total_mentions == 0:
        # Default baseline brand health if no mentions ingested yet
        brand_health_score = 75.0
    else:
        pos_count = sum(1 for m in mentions if m.primary_sentiment.lower() == "positive")
        neu_count = sum(1 for m in mentions if m.primary_sentiment.lower() == "neutral")
        brand_health_score = round(((pos_count + (0.5 * neu_count)) / total_mentions) * 100.0, 1)

    return {
        "active_conversations": active_convs,
        "active_alerts": active_alerts,
        "brand_health_score": brand_health_score
    }

@router.get("/trends")
def get_sentiment_trends(db: Session = Depends(get_db)):
    """
    Returns time-series sentiment trend data over the last 24 hours.
    Averages sentiment scores in 2-hour increments to build Recharts graphs.
    """
    now = datetime.utcnow()
    past_24h = now - timedelta(hours=24)

    # Fetch conversations started in the last 24 hours
    convs = db.query(Conversation).filter(Conversation.started_at >= past_24h).all()

    # Initialize 12 time blocks (2-hour ranges)
    trend_blocks = {}
    for i in range(0, 24, 2):
        block_time = past_24h + timedelta(hours=i)
        trend_blocks[block_time.strftime("%H:00")] = []

    # Map conversation scores to corresponding time blocks
    for conv in convs:
        # Find closest 2-hour bracket
        hour_diff = int((conv.started_at - past_24h).total_seconds() / 3600)
        # Round down to even hour
        bracket_hour = (hour_diff // 2) * 2
        block_time = past_24h + timedelta(hours=bracket_hour)
        block_key = block_time.strftime("%H:00")
        
        if block_key in trend_blocks:
            trend_blocks[block_key].append(conv.overall_sentiment_score)

    # Format output array for Recharts consumption
    chart_data = []
    for time_label, scores in sorted(trend_blocks.items()):
        avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0
        # Convert sentiment (-1.0 to 1.0) into a percentage satisfaction metric (0 to 100)
        satisfaction_pct = round(((avg_score + 1.0) / 2.0) * 100.0, 1)
        
        chart_data.append({
            "time": time_label,
            "sentiment_score": avg_score,
            "satisfaction_percentage": satisfaction_pct
        })

    return chart_data
