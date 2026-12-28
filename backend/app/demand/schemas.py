from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class DemandItemBase(BaseModel):
    material_id: UUID
    quantity_demanded: int = Field(..., gt=0, le=1_000_000)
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
    model_config = ConfigDict(from_attributes=True)

class DemandBase(BaseModel):
    requesting_unit_id: UUID
    issuing_depot_id: UUID
    control_officer_notes: Optional[str] = None
    brigade: Optional[str] = None

class DemandValidation(BaseModel):
    notes: Optional[str] = None

class DemandCreate(DemandBase):
    items: List[DemandItemCreate] = Field(..., max_length=200)

class DemandUpdate(BaseModel):
    requesting_unit_id: Optional[UUID] = None
    issuing_depot_id: Optional[UUID] = None
    brigade: Optional[str] = None
    items: Optional[List[DemandItemCreate]] = None

class DemandResponse(DemandBase):
    id: UUID
    demand_number: str
    created_by: UUID
    status: str
    demand_date: datetime
    items: List[DemandItemResponse]

    model_config = ConfigDict(from_attributes=True)
