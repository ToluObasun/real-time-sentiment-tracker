# backend/app/api/routes/alerts.py
# API routes for listing and resolving supervisor distress alerts.

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.models.alert import Alert

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("/active")
def list_active_alerts(db: Session = Depends(get_db)):
    """
    Returns a list of all unresolved (active) supervisor alerts.
    """
    active_alerts = db.query(Alert).filter(Alert.status == "unresolved").order_by(Alert.triggered_at.desc()).all()
    
    results = []
    for alert in active_alerts:
        results.append({
            "alert_id": alert.alert_id,
            "conv_id": alert.conv_id,
            "alert_type": alert.alert_type,
            "trigger_score": alert.trigger_score,
            "trigger_emotion": alert.trigger_emotion,
            "status": alert.status,
            "triggered_at": alert.triggered_at.isoformat()
        })
    return results

@router.put("/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """
    Resolves an active alert. Supervisor logs when they intervene or review 
    the distressed conversation.
    """
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if alert.status == "resolved":
        return {
            "status": "already_resolved",
            "alert_id": alert.alert_id,
            "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
        }

    try:
        # Update alert state in PostgreSQL
        alert.status = "resolved"
        alert.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        
        return {
            "status": "resolved",
            "alert_id": alert.alert_id,
            "resolved_at": alert.resolved_at.isoformat()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {e}")
