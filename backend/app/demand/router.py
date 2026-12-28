import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, selectinload

from app.auth.dependencies import CONTROL_OFFICER, UNIT, get_current_user, require
from app.core.database import get_db
from app.demand import models, schemas, service
from app.users.models import User

router = APIRouter()


def visible_demand(demand_id: uuid.UUID, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)) -> models.Demand:
    """Units only see their own demands. 404 rather than 403, so IDs can't be probed."""
    demand = service.get_or_404(db, demand_id)
    if user.role.name == UNIT and demand.created_by != user.id:
        raise HTTPException(status_code=404, detail="Demand not found")
    return demand


@router.post("/", response_model=schemas.DemandResponse, status_code=201)
def create(body: schemas.DemandCreate, db: Session = Depends(get_db), user: User = Depends(require(UNIT))):
    return service.create_draft(db, body, user.id)


@router.get("/", response_model=List[schemas.DemandResponse])
def list_demands(page: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
                 status: Optional[str] = None, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    query = db.query(models.Demand).options(selectinload(models.Demand.items))
    if user.role.name == UNIT:
        query = query.filter(models.Demand.created_by == user.id)
    if status:
        query = query.filter(models.Demand.status == status)
    # Without a fixed order, pages can repeat or skip rows
    query = query.order_by(models.Demand.demand_date.desc(), models.Demand.id)
    return query.offset(page * limit).limit(limit).all()


@router.get("/{demand_id}", response_model=schemas.DemandResponse)
def get_demand(demand: models.Demand = Depends(visible_demand)):
    return demand


@router.put("/{demand_id}", response_model=schemas.DemandResponse)
def update(body: schemas.DemandUpdate, demand: models.Demand = Depends(visible_demand),
           db: Session = Depends(get_db), user: User = Depends(require(UNIT))):
    return service.update_draft(db, demand.id, body, user.id)


@router.delete("/{demand_id}", status_code=204)
def delete(demand: models.Demand = Depends(visible_demand), db: Session = Depends(get_db),
           user: User = Depends(require(UNIT))):
    service.delete_draft(db, demand.id, user.id)


@router.post("/{demand_id}/submit", response_model=schemas.DemandResponse)
def submit(demand: models.Demand = Depends(visible_demand), db: Session = Depends(get_db),
           user: User = Depends(require(UNIT))):
    return service.submit_demand(db, demand.id, user.id)


@router.post("/{demand_id}/approve", response_model=schemas.DemandResponse)
def approve(demand_id: uuid.UUID, body: schemas.DemandValidation, db: Session = Depends(get_db),
            user: User = Depends(require(CONTROL_OFFICER))):
    return service.approve_demand(db, demand_id, user.id, body.notes)


@router.post("/{demand_id}/reject", response_model=schemas.DemandResponse)
def reject(demand_id: uuid.UUID, body: schemas.DemandValidation, db: Session = Depends(get_db),
           user: User = Depends(require(CONTROL_OFFICER))):
    return service.reject_demand(db, demand_id, user.id, body.notes)


@router.get("/{demand_id}/pdf")
def pdf(demand: models.Demand = Depends(visible_demand), db: Session = Depends(get_db)):
    return StreamingResponse(service.generate_demand_pdf(db, demand.id), media_type="application/pdf")
