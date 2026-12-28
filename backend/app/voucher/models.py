import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class Voucher(Base):
    __tablename__ = "vouchers"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    voucher_number = Column(String, unique=True, index=True)
    demand_id = Column(UUID(as_uuid=True), ForeignKey("demands.id"), unique=True)
    generated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    issue_date = Column(DateTime, default=datetime.utcnow)
    
    demand = relationship("Demand")
