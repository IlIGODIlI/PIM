import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.receipt.models import Receipt
from app.voucher.models import Voucher
from app.demand.models import Demand, DemandItem
from app.inventory.models import StockLedger
from app.audit.models import AuditLog

from app.core.sequence import generate_document_sequence

def generate_drs(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID):
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    if not voucher:
        raise HTTPException(status_code=404, detail="Voucher not found")
        
    existing = db.query(Receipt).filter(Receipt.voucher_id == voucher_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="DRS already generated for this voucher")

    drs_num = generate_document_sequence(db, "DRS")
    receipt = Receipt(
        drs_number=drs_num,
        voucher_id=voucher.id,
        status="Pending Inspection"
    )
    db.add(receipt)
    
    log = AuditLog(user_id=user_id, action="DRS Generated", new_value={"receipt_id": str(receipt.id)})
    db.add(log)
    db.commit()
    db.refresh(receipt)
    return receipt

def inspect_receipt(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID, notes: str):
    receipt = db.query(Receipt).filter(Receipt.voucher_id == voucher_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
        
    if receipt.status != "Pending Inspection":
        raise HTTPException(status_code=400, detail="Only Pending Inspection receipts can be inspected")
        
    receipt.status = "Inspected"
    receipt.inspection_notes = notes
    
    log = AuditLog(user_id=user_id, action="Stores Inspected", new_value={"receipt_id": str(receipt.id), "notes": notes})
    db.add(log)
    db.commit()
    db.refresh(receipt)
    return receipt

def post_rv(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID):
    receipt = db.query(Receipt).filter(Receipt.voucher_id == voucher_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
        
    if receipt.status != "Inspected":
        raise HTTPException(status_code=400, detail="Receipt must be Inspected before RV posting")
        
    receipt.status = "Received"
    voucher = db.query(Voucher).filter(Voucher.id == receipt.voucher_id).first()
    demand = db.query(Demand).filter(Demand.id == voucher.demand_id).first()
    
    if demand:
        demand.status = "Completed"
        for item in demand.items:
            issuing_stock = db.query(StockLedger).filter(
                StockLedger.depot_id == demand.issuing_depot_id,
                StockLedger.material_id == item.material_id,
                StockLedger.condition == "Serviceable"
            ).first()
            if issuing_stock:
                issuing_stock.quantity_reserved -= (item.quantity_authorized or 0)
                if issuing_stock.quantity_reserved < 0:
                    issuing_stock.quantity_reserved = 0
                    
    log = AuditLog(user_id=user_id, action="RV Posted (Receipt Acknowledged)", new_value={"receipt_id": str(receipt.id)})
    db.add(log)
    
    from app.audit.models import Notification
    notif = Notification(user_id=user_id, message=f"Receipt Finalized (DRS: {receipt.drs_number})")
    db.add(notif)
    
    db.commit()
    db.refresh(receipt)
    return receipt

def generate_receipt_pdf(db: Session, receipt_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(100, 800, f"ADN Logistics - Daily Receipt Summary (DRS)")
    c.drawString(100, 780, f"DRS Number: {receipt.drs_number}")
    c.drawString(100, 760, f"Status: {receipt.status}")
    c.drawString(100, 740, f"Voucher Reference: {receipt.voucher_id}")
    
    c.save()
    buffer.seek(0)
    return buffer
