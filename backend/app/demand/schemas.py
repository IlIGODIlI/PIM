from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class DemandItemBase(BaseModel):
    material_id: UUID
    quantity_demanded: int = Field(..., gt=0)
    part_no: Optional[str] = None
    condition: Optional[str] = "Serviceable"
    precedence: Optional[str] = None
    type_of_issue: Optional[str] = None
    authority: Optional[str] = None

class DemandItemCreate(DemandItemBase):
    pass

class DemandItemResponse(DemandItemBase):
    id: UUID
    quantity_authorized: Optional[int] = None
    class Config:
        orm_mode = True

class DemandBase(BaseModel):
    requesting_unit_id: UUID
    issuing_depot_id: UUID
    control_officer_notes: Optional[str] = None
    brigade: Optional[str] = None

class DemandValidation(BaseModel):
    notes: Optional[str] = None

class DemandCreate(DemandBase):
    items: List[DemandItemCreate]

class DemandUpdate(BaseModel):
    requesting_unit_id: Optional[UUID] = None
    issuing_depot_id: Optional[UUID] = None
    precedence: Optional[str] = None
    type_of_issue: Optional[str] = None
    authority: Optional[str] = None
    brigade: Optional[str] = None
    items: Optional[List[DemandItemCreate]] = None

class DemandResponse(DemandBase):
    id: UUID
    demand_number: str
    created_by: UUID
    status: str
    demand_date: datetime
    items: List[DemandItemResponse]

    class Config:
        orm_mode = True
