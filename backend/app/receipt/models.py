import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class Receipt(Base):
    __tablename__ = "receipts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    drs_number = Column(String, unique=True, index=True)
    voucher_id = Column(UUID(as_uuid=True), ForeignKey("vouchers.id"), unique=True)
    receipt_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="Pending Inspection") # Pending Inspection, Inspected, Received
    inspection_notes = Column(String, nullable=True)
