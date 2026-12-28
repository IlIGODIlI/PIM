import uuid

from sqlalchemy.orm import Session

from app.audit.models import AuditLog, Notification


def record(db: Session, user_id: uuid.UUID, action: str, demand_id: uuid.UUID,
           details: dict | None = None, notify: uuid.UUID | None = None) -> None:
    """Add an audit entry to the current transaction.

    It never commits. The change and its audit entry are saved together or not at all.
    """
    db.add(AuditLog(user_id=user_id, action=action, demand_id=demand_id, new_value=details or {}))
    if notify:
        db.add(Notification(user_id=notify, message=action))
