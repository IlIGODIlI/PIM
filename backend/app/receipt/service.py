import uuid

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.audit.service import record
from app.core.sequence import generate_document_sequence
from app.demand.service import _move
from app.inventory.models import StockLedger
from app.receipt.models import Receipt
from app.voucher.service import get_voucher_or_404


def _change_status(db: Session, voucher_id: uuid.UUID, expected: str, values: dict) -> Receipt:
    receipt = db.query(Receipt).filter(Receipt.voucher_id == voucher_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    changed = db.query(Receipt).filter(Receipt.id == receipt.id, Receipt.status == expected).update(
        values, synchronize_session="fetch")
    if not changed:
        raise HTTPException(status_code=409, detail=f"The receipt must be: {expected}")
    return receipt


def generate_drs(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID) -> Receipt:
    voucher = get_voucher_or_404(db, voucher_id)
    if voucher.demand.status != "Dispatched":
        raise HTTPException(status_code=409, detail="Only dispatched stores can be received")
    if db.query(Receipt).filter(Receipt.voucher_id == voucher_id).first():
        raise HTTPException(status_code=409, detail="A receipt already exists for this voucher")
    receipt = Receipt(drs_number=generate_document_sequence(db, "DRS"), voucher_id=voucher.id,
                      status="Pending Inspection")
    db.add(receipt)
    record(db, user_id, f"{receipt.drs_number} arrived", voucher.demand_id)
    db.commit()
    db.refresh(receipt)
    return receipt


def inspect_receipt(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID, notes: str) -> Receipt:
    receipt = _change_status(db, voucher_id, "Pending Inspection",
                             {"status": "Inspected", "inspection_notes": notes})
    record(db, user_id, f"{receipt.drs_number} inspected", get_voucher_or_404(db, voucher_id).demand_id,
           {"notes": notes})
    db.commit()
    db.refresh(receipt)
    return receipt


def post_rv(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID) -> Receipt:
    receipt = _change_status(db, voucher_id, "Inspected", {"status": "Received"})
    demand = get_voucher_or_404(db, voucher_id).demand
    _move(db, demand, "Dispatched", "Completed")
    for item in demand.items:
        # Release exactly what the voucher reserved, not what was authorised
        if item.quantity_reserved:
            db.execute(
                update(StockLedger)
                .where(StockLedger.depot_id == demand.issuing_depot_id,
                       StockLedger.material_id == item.material_id,
                       StockLedger.condition == item.condition)
                .values(quantity_reserved=StockLedger.quantity_reserved - item.quantity_reserved)
                .execution_options(synchronize_session=False)
            )
    record(db, user_id, f"{receipt.drs_number} received", demand.id, notify=demand.created_by)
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
