import uuid
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class Unit(Base):
    __tablename__ = "units"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True)
    location = Column(String)

class Depot(Base):
    __tablename__ = "depots"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True)
    location = Column(String)
    depot_type = Column(String, default="Sub Depot") # Mother Depot, Regional Depot, Sub Depot

class Material(Base):
    __tablename__ = "materials"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    part_no = Column(String, unique=True, index=True)
    nomenclature = Column(String)
    unit_of_measure = Column(String)
    # SRS Fields
    stock_head = Column(String, nullable=True)
    category = Column(String, nullable=True)
    section = Column(String, nullable=True)
    applicability = Column(String, nullable=True)
    default_authority = Column(String, nullable=True)

class ScaleMaster(Base):
    __tablename__ = "scale_master"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    deployment_type = Column(String, index=True) # MS1, MS2, PE, etc.
    authorized_qty = Column(Integer, default=0)
