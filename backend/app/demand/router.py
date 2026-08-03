import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.demand import schemas, service, models

# Mocking current_user dependency for MVP
def get_current_user_id() -> uuid.UUID:
    # In a real app, this parses the JWT token
    # For MVP we will just return a placeholder user ID
    return uuid.UUID('00000000-0000-0000-0000-00000000000a')

router = APIRouter()

@router.post("/", response_model=schemas.DemandResponse)
def create_draft_demand(
    demand_in: schemas.DemandCreate, 
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.create_draft(db=db, demand_in=demand_in, user_id=user_id)

@router.get("/", response_model=List[schemas.DemandResponse])
def list_demands(
    skip: int = Query(0, alias="page"), 
    limit: int = 10,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Demand)
    if status:
        query = query.filter(models.Demand.status == status)
    # Basic pagination logic (skip logic simplified for MVP)
    demands = query.offset(skip * limit).limit(limit).all()
    return demands

@router.get("/{demand_id}", response_model=schemas.DemandResponse)
def get_demand(demand_id: uuid.UUID, db: Session = Depends(get_db)):
    demand = db.query(models.Demand).filter(models.Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    return demand

@router.put("/{demand_id}", response_model=schemas.DemandResponse)
def update_draft_demand(
    demand_id: uuid.UUID,
    demand_in: schemas.DemandUpdate,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.update_draft(db=db, demand_id=demand_id, demand_in=demand_in, user_id=user_id)

@router.delete("/{demand_id}")
def delete_draft_demand(
    demand_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    service.delete_draft(db=db, demand_id=demand_id, user_id=user_id)
    return {"message": "Draft deleted successfully"}

@router.post("/{demand_id}/submit", response_model=schemas.DemandResponse)
def submit_demand(
    demand_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.submit_demand(db=db, demand_id=demand_id, user_id=user_id)

@router.post("/{demand_id}/approve", response_model=schemas.DemandResponse)
def approve_demand(
    demand_id: uuid.UUID,
    validation_in: schemas.DemandValidation,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.approve_demand(db=db, demand_id=demand_id, user_id=user_id, notes=validation_in.notes)

@router.post("/{demand_id}/reject", response_model=schemas.DemandResponse)
def reject_demand(
    demand_id: uuid.UUID,
    validation_in: schemas.DemandValidation,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.reject_demand(db=db, demand_id=demand_id, user_id=user_id, notes=validation_in.notes)
