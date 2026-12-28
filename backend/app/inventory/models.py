import uuid
from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class StockLedger(Base):
    __tablename__ = "stock_ledger"
    # The database refuses impossible stock even if application code has a bug
    __table_args__ = (
        UniqueConstraint("depot_id", "material_id", "condition"),
        CheckConstraint("quantity_available >= 0"),
        CheckConstraint("quantity_reserved >= 0"),
    )
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    depot_id = Column(UUID(as_uuid=True), ForeignKey("depots.id"))
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    condition = Column(String, default="Serviceable") # Serviceable, Unserviceable, Repairable
    quantity_available = Column(Integer, default=0)
    quantity_reserved = Column(Integer, default=0)

class NonAvailabilityCertificate(Base):
    __tablename__ = "nacs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nac_number = Column(String, unique=True, index=True)
    voucher_id = Column(UUID(as_uuid=True), ForeignKey("vouchers.id"), nullable=True)
    demand_id = Column(UUID(as_uuid=True), ForeignKey("demands.id"))
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    shortfall_qty = Column(Integer)

class Warehouse(Base):
    __tablename__ = "warehouses"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    depot_id = Column(UUID(as_uuid=True), ForeignKey("depots.id"))
    name = Column(String)

class Bin(Base):
    __tablename__ = "bins"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"))
    aisle = Column(String)
    rack = Column(String)
    shelf = Column(String)
    bin_number = Column(String)

class BinCard(Base):
    __tablename__ = "bin_cards"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bin_id = Column(UUID(as_uuid=True), ForeignKey("bins.id"))
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    balance = Column(Integer, default=0)
    
class AccountCard(Base):
    __tablename__ = "account_cards"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    depot_id = Column(UUID(as_uuid=True), ForeignKey("depots.id"))
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"))
    total_balance = Column(Integer, default=0)
