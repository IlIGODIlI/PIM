import uuid
from sqlalchemy import Column, String, Float, ForeignKey
from datetime import datetime
from sqlalchemy import Column, String, Float, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class PackingNote(Base):
    __tablename__ = "packing_notes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    packing_note_number = Column(String, unique=True, index=True)
    voucher_id = Column(UUID(as_uuid=True), ForeignKey("vouchers.id"), unique=True)
    packed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    packing_date = Column(DateTime, default=datetime.utcnow)
    
    # SRS Fields
    package_type = Column(String, nullable=True)
    pkg_method = Column(String, nullable=True)
    weight_kgs = Column(Float, nullable=True)
    width_mtr = Column(Float, nullable=True)
    height_mtr = Column(Float, nullable=True)
    volume_mtr = Column(Float, nullable=True)
    remarks = Column(String, nullable=True)
