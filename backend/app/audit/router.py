import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.audit.models import AuditLog

router = APIRouter()

@router.get("/timeline/{document_id}")
def get_timeline(document_id: str, db: Session = Depends(get_db)):
    # Simple Python-side filtering for MVP
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.asc()).all()
    
    timeline = []
    for log in logs:
        if log.new_value and str(document_id) in str(log.new_value):
            timeline.append({
                "action": log.action,
                "timestamp": log.timestamp,
                "user_id": log.user_id,
                "details": log.new_value
            })
            
    return timeline

from app.audit.models import Notification

@router.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    # For MVP, fetching all notifications. In reality, filter by user_id
    notifs = db.query(Notification).order_by(Notification.created_at.desc()).limit(20).all()
    return notifs

@router.post("/notifications/{notif_id}/read")
def mark_notification_read(notif_id: uuid.UUID, db: Session = Depends(get_db)):
    notif = db.query(Notification).filter(Notification.id == notif_id).first()
    if notif:
        notif.is_read = 1
        db.commit()
    return {"status": "success"}
