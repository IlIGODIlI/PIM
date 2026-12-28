import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.audit.models import AuditLog, Notification
from app.auth.dependencies import get_current_user
from app.core.database import get_db
from app.demand.models import Demand
from app.demand.router import visible_demand
from app.users.models import User

router = APIRouter()


@router.get("/timeline/{demand_id}")
def timeline(demand: Demand = Depends(visible_demand), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).filter(AuditLog.demand_id == demand.id).order_by(AuditLog.timestamp).all()
    return [{"action": log.action, "timestamp": log.timestamp, "user_id": log.user_id, "details": log.new_value}
            for log in logs]


@router.get("/notifications")
def notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (db.query(Notification).filter(Notification.user_id == user.id)
            .order_by(Notification.created_at.desc()).limit(20).all())


@router.post("/notifications/{notification_id}/read")
def mark_read(notification_id: uuid.UUID, db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    notification = db.query(Notification).filter(
        Notification.id == notification_id, Notification.user_id == user.id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    notification.is_read = 1
    db.commit()
    return {"status": "success"}
