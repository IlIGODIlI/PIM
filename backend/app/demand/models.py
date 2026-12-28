import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Demand(Base):
    __tablename__ = "demands"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    demand_number = Column(String, unique=True, index=True)
    requesting_unit_id = Column(UUID(as_uuid=True), ForeignKey("units.id"))
    issuing_depot_id = Column(UUID(as_uuid=True), ForeignKey("depots.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    status = Column(String, default="Draft") # Draft, Submitted, UnderValidation, Approved
    demand_date = Column(DateTime, default=datetime.utcnow)
    
    # These fields moved to DemandItem for row-level granularity
    control_officer_notes = Column(String, nullable=True)
    brigade = Column(String, nullable=True)
    
    items = relationship("DemandItem", back_populates="demand")

class DemandItem(Base):
    __tablename__ = "demand_items"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    demand_id = Column(UUID(as_uuid=True), ForeignKey("demands.id"))
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    quantity_demanded = Column(Integer)
    quantity_authorized = Column(Integer, nullable=True)
    quantity_reserved = Column(Integer, default=0)  # what was really set aside, which can be less
    part_no = Column(String, nullable=True)
    condition = Column(String, default="Serviceable")
    precedence = Column(String, nullable=True)
    type_of_issue = Column(String, nullable=True)
    authority = Column(String, nullable=True)

    demand = relationship("Demand", back_populates="items")
