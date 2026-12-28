import uuid
from datetime import datetime
from sqlalchemy import Column, String, ForeignKey, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class GatePass(Base):
    __tablename__ = "gate_passes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pass_number = Column(String, unique=True, index=True)
    voucher_id = Column(UUID(as_uuid=True), ForeignKey("vouchers.id"), unique=True)
    generated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    issue_date = Column(DateTime, default=datetime.utcnow)
    
    # SRS Fields
    desp_mode = Column(String, nullable=True)
    veh_type = Column(String, nullable=True)
    tot_no_of_veh = Column(Integer, nullable=True)
    destination = Column(String, nullable=True)
    driver_name = Column(String, nullable=True)
    escort_by = Column(String, nullable=True)
    
    # New Fields
    consignee = Column(String, nullable=True)
    weight = Column(String, nullable=True)
    qty = Column(String, nullable=True)
    no_of_pkgs_loaded = Column(String, nullable=True)
    loaded_by_no = Column(String, nullable=True)
    loaded_by_rank = Column(String, nullable=True)
    loaded_by_name = Column(String, nullable=True)
    checked_by_no = Column(String, nullable=True)
    checked_by_rank = Column(String, nullable=True)
    checked_by_name = Column(String, nullable=True)
    escort_by_no = Column(String, nullable=True)
    escort_by_rank = Column(String, nullable=True)
    escort_by_name = Column(String, nullable=True)
    collection_party_id_no = Column(String, nullable=True)
    collection_party_id_type = Column(String, nullable=True)
    collection_party_contact_no = Column(String, nullable=True)
    authority = Column(String, nullable=True)

class ConvoyNote(Base):
    __tablename__ = "convoy_notes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    note_number = Column(String, unique=True, index=True)
    voucher_id = Column(UUID(as_uuid=True), ForeignKey("vouchers.id"), unique=True)
    generated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    issue_date = Column(DateTime, default=datetime.utcnow)
