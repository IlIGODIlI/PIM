import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.demand.models import Demand, DemandItem
from app.demand.schemas import DemandCreate, DemandUpdate
from app.audit.models import AuditLog

def generate_demand_number(db: Session) -> str:
    count = db.query(Demand).count()
    return f"DMD-{1000 + count + 1}"
from app.core.sequence import generate_document_sequence

def log_audit(db: Session, user_id: uuid.UUID, action: str, old_val: dict = None, new_val: dict = None):
    log = AuditLog(user_id=user_id, action=action, old_value=old_val, new_value=new_val)
    db.add(log)
    
    # Spawn real-time notification
    from app.audit.models import Notification
    doc_id = new_val.get("id") or old_val.get("id") if new_val or old_val else "Unknown"
    notif = Notification(
        user_id=user_id,
        message=f"{action} (ID: {doc_id})"
    )
    db.add(notif)
    db.commit()

def create_draft(db: Session, demand_in: DemandCreate, user_id: uuid.UUID):
    demand_num = generate_document_sequence(db, "DMD")
    demand = Demand(
        demand_number=demand_num,
        requesting_unit_id=demand_in.requesting_unit_id,
        issuing_depot_id=demand_in.issuing_depot_id,
        brigade=demand_in.brigade,
        created_by=user_id,
        status="Draft"
    )
    db.add(demand)
    db.flush()

    for item in demand_in.items:
        db_item = DemandItem(
            demand_id=demand.id,
            material_id=item.material_id,
            quantity_demanded=item.quantity_demanded,
            part_no=item.part_no,
            condition=item.condition,
            precedence=item.precedence,
            type_of_issue=item.type_of_issue,
            authority=item.authority
        )
        db.add(db_item)
    
    db.commit()
    db.refresh(demand)
    log_audit(db, user_id, "Draft Created", new_val={"id": str(demand.id)})
    return demand

def update_draft(db: Session, demand_id: uuid.UUID, demand_in: DemandUpdate, user_id: uuid.UUID):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Draft":
        raise HTTPException(status_code=400, detail="Only Draft demands can be edited")

    if demand_in.requesting_unit_id:
        demand.requesting_unit_id = demand_in.requesting_unit_id
    if demand_in.issuing_depot_id:
        demand.issuing_depot_id = demand_in.issuing_depot_id
    if demand_in.brigade is not None:
        demand.brigade = demand_in.brigade
    
    if demand_in.items is not None:
        db.query(DemandItem).filter(DemandItem.demand_id == demand_id).delete()
        for item in demand_in.items:
            db_item = DemandItem(
                demand_id=demand.id,
                material_id=item.material_id,
                quantity_demanded=item.quantity_demanded,
                part_no=item.part_no,
                condition=item.condition,
                precedence=item.precedence,
                type_of_issue=item.type_of_issue,
                authority=item.authority
            )
            db.add(db_item)
            
    db.commit()
    db.refresh(demand)
    log_audit(db, user_id, "Draft Edited", new_val={"id": str(demand.id)})
    return demand

def delete_draft(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Draft":
        raise HTTPException(status_code=400, detail="Only Draft demands can be deleted")
    
    db.query(DemandItem).filter(DemandItem.demand_id == demand_id).delete()
    db.delete(demand)
    db.commit()
    log_audit(db, user_id, "Draft Deleted", old_val={"id": str(demand.id)})

def submit_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Draft":
        raise HTTPException(status_code=400, detail="Only Draft demands can be submitted")
    if not demand.items:
        raise HTTPException(status_code=400, detail="Cannot submit a demand without items")
        
    demand.status = "Submitted"
    db.commit()
    db.refresh(demand)
    log_audit(db, user_id, "Draft Submitted", new_val={"id": str(demand.id), "status": "Submitted"})
    return demand

def approve_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID, notes: str = None):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Submitted":
        raise HTTPException(status_code=400, detail="Only Submitted demands can be approved")
        
    demand.status = "Approved"
    if notes:
        demand.control_officer_notes = notes
    from app.master.models import ScaleMaster
    
    # Check Scale Authorization Engine
    for item in demand.items:
        scale = db.query(ScaleMaster).filter(ScaleMaster.material_id == item.material_id).first()
        if scale:
            item.quantity_authorized = min(item.quantity_demanded, scale.authorized_qty)
        else:
            item.quantity_authorized = item.quantity_demanded

    db.commit()
    db.refresh(demand)
    log_audit(db, user_id, "Demand Approved", new_val={"id": str(demand.id), "status": "Approved", "notes": notes})
    return demand

def reject_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID, notes: str = None):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Submitted":
        raise HTTPException(status_code=400, detail="Only Submitted demands can be rejected")
        
    demand.status = "Rejected"
    if notes:
        demand.control_officer_notes = notes
    db.commit()
    db.refresh(demand)
    log_audit(db, user_id, "Demand Rejected", new_val={"id": str(demand.id), "status": "Rejected", "notes": notes})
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
    c.drawString(100, 740, f"Precedence: {demand.precedence} | Authority: {demand.authority}")
    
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
