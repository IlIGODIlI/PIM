import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.audit.service import record
from app.core.sequence import generate_document_sequence
from app.demand.models import Demand, DemandItem
from app.demand.schemas import DemandCreate, DemandItemCreate, DemandUpdate
from app.master.models import Depot, Material, ScaleMaster, Unit


def get_or_404(db: Session, demand_id: uuid.UUID) -> Demand:
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    return demand


def _move(db: Session, demand: Demand, expected: str, new: str) -> None:
    """Change status only if it is still what we expect.

    If two people act at once, one update matches no row and gets a 409.
    """
    changed = (
        db.query(Demand)
        .filter(Demand.id == demand.id, Demand.status == expected)
        .update({"status": new}, synchronize_session="fetch")
    )
    if not changed:
        raise HTTPException(status_code=409, detail=f"Only {expected} demands can become {new}")


def _require_known(db: Session, model, record_id, name: str) -> None:
    if not db.get(model, record_id):
        raise HTTPException(status_code=422, detail=f"Unknown {name}")


def _add_items(db: Session, demand: Demand, items: list[DemandItemCreate]) -> None:
    for item in items:
        _require_known(db, Material, item.material_id, "material")
        db.add(DemandItem(demand_id=demand.id, **item.model_dump()))


def create_draft(db: Session, demand_in: DemandCreate, user_id: uuid.UUID) -> Demand:
    _require_known(db, Unit, demand_in.requesting_unit_id, "unit")
    _require_known(db, Depot, demand_in.issuing_depot_id, "depot")
    demand = Demand(
        demand_number=generate_document_sequence(db, "DMD"),
        requesting_unit_id=demand_in.requesting_unit_id,
        issuing_depot_id=demand_in.issuing_depot_id,
        brigade=demand_in.brigade,
        created_by=user_id,
        status="Draft",
    )
    db.add(demand)
    db.flush()
    _add_items(db, demand, demand_in.items)
    record(db, user_id, f"{demand.demand_number} drafted", demand.id)
    db.commit()
    return demand


def update_draft(db: Session, demand_id: uuid.UUID, demand_in: DemandUpdate, user_id: uuid.UUID) -> Demand:
    demand = get_or_404(db, demand_id)
    if demand.status != "Draft":
        raise HTTPException(status_code=409, detail="Only Draft demands can be edited")
    if demand_in.requesting_unit_id:
        _require_known(db, Unit, demand_in.requesting_unit_id, "unit")
        demand.requesting_unit_id = demand_in.requesting_unit_id
    if demand_in.issuing_depot_id:
        _require_known(db, Depot, demand_in.issuing_depot_id, "depot")
        demand.issuing_depot_id = demand_in.issuing_depot_id
    if demand_in.brigade is not None:
        demand.brigade = demand_in.brigade
    if demand_in.items is not None:
        db.query(DemandItem).filter(DemandItem.demand_id == demand_id).delete()
        _add_items(db, demand, demand_in.items)
    record(db, user_id, f"{demand.demand_number} edited", demand.id)
    db.commit()
    db.refresh(demand)
    return demand


def delete_draft(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID) -> None:
    demand = get_or_404(db, demand_id)
    if demand.status != "Draft":
        raise HTTPException(status_code=409, detail="Only Draft demands can be deleted")
    record(db, user_id, f"{demand.demand_number} deleted", demand.id)
    db.query(DemandItem).filter(DemandItem.demand_id == demand_id).delete()
    db.delete(demand)
    db.commit()


def submit_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID) -> Demand:
    demand = get_or_404(db, demand_id)
    if not demand.items:
        raise HTTPException(status_code=400, detail="Add at least one item first")
    _move(db, demand, "Draft", "Submitted")
    record(db, user_id, f"{demand.demand_number} submitted", demand.id)
    db.commit()
    return demand


def approve_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID, notes: str | None = None) -> Demand:
    demand = get_or_404(db, demand_id)
    if demand.created_by == user_id:
        raise HTTPException(status_code=403, detail="You can't approve your own demand")
    _move(db, demand, "Submitted", "Approved")
    demand.control_officer_notes = notes
    for item in demand.items:
        scale = db.query(ScaleMaster).filter(ScaleMaster.material_id == item.material_id).first()
        item.quantity_authorized = (
            min(item.quantity_demanded, scale.authorized_qty) if scale else item.quantity_demanded
        )
    record(db, user_id, f"{demand.demand_number} approved", demand.id, {"notes": notes}, demand.created_by)
    db.commit()
    return demand


def reject_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID, notes: str | None = None) -> Demand:
    if not (notes or "").strip():
        raise HTTPException(status_code=422, detail="Give a reason for the rejection")
    demand = get_or_404(db, demand_id)
    _move(db, demand, "Submitted", "Rejected")
    demand.control_officer_notes = notes
    record(db, user_id, f"{demand.demand_number} rejected", demand.id, {"notes": notes}, demand.created_by)
    db.commit()
    return demand


def generate_demand_pdf(db: Session, demand_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(100, 800, f"ADN Logistics - Material Demand")
    c.drawString(100, 780, f"Demand Number: {demand.demand_number}")
    c.drawString(100, 760, f"Status: {demand.status}")
    c.drawString(100, 740, f"Precedence: {demand.items[0].precedence or '-'} | Authority: {demand.items[0].authority or '-'}" if demand.items else "")
    
    y = 700
    c.drawString(100, y, "Part No | Requested | Authorized")
    y -= 20
    for item in demand.items:
        auth = item.quantity_authorized if item.quantity_authorized is not None else "Pending"
        c.drawString(100, y, f"{item.part_no} | {item.quantity_demanded} | {auth}")
        y -= 20
        
    c.save()
    buffer.seek(0)
    return buffer
