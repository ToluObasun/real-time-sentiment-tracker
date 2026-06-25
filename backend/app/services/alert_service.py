# backend/app/services/alert_service.py
# Service that evaluates scores and creates alert entries in the database.

import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.core.config import settings

logger = logging.getLogger("sentiment_system.alert")

class AlertService:
    """
    Service to validate sentiment thresholds and trigger database Alerts.
    """
    def check_and_trigger_alert(
        self, 
        db: Session, 
        conv_id: int, 
        negative_score: float, 
        dominant_emotion: str
    ) -> Alert | None:
        """
        Checks if the negative sentiment score crosses the alert threshold (default 0.75).
        If triggered, creates a new Alert record and saves it to PostgreSQL.
        """
        # Read threshold from settings (e.g. 0.75)
        threshold = settings.ALERT_THRESHOLD

        if negative_score >= threshold:
            logger.info(
                f"Negative sentiment threshold breached for conversation {conv_id}. "
                f"Score: {negative_score:.2f} >= {threshold:.2f}. Triggering Alert..."
            )
            
            # Map dominant emotion to specific alert types
            emotion_lower = dominant_emotion.lower()
            if emotion_lower == "anger":
                alert_type = "high_anger"
            elif emotion_lower == "frustration":
                alert_type = "high_frustration"
            else:
                alert_type = "critical_negative"

            try:
                # Construct the database Alert record
                new_alert = Alert(
                    conv_id=conv_id,
                    alert_type=alert_type,
                    trigger_score=negative_score,
                    trigger_emotion=dominant_emotion,
                    status="unresolved",
                    triggered_at=datetime.utcnow()
                )
                
                # Save to database
                db.add(new_alert)
                db.commit()
                db.refresh(new_alert)
                
                logger.info(f"Database Alert {new_alert.alert_id} successfully created.")
                return new_alert

            except Exception as e:
                logger.error(f"Failed to create alert in database: {e}")
                db.rollback()
                return None
                
        return None

# Create a singleton service instance
alert_service = AlertService()
