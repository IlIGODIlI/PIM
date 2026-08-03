import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.packing.models import PackingNote
from app.voucher.models import Voucher
from app.audit.models import AuditLog
from app.core.sequence import generate_document_sequence

def create_packing_note(
    db: Session, voucher_id: uuid.UUID, 
    weight_kgs: float, volume_mtr: float, width_mtr: float, height_mtr: float,
    package_type: str, pkg_method: str, remarks: str,
    user_id: uuid.UUID
):
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    if not voucher:
        raise HTTPException(status_code=404, detail="Voucher not found")
        
    existing = db.query(PackingNote).filter(PackingNote.voucher_id == voucher_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Packing note already generated for this voucher")

    note = PackingNote(
        packing_note_number=generate_document_sequence(db, "PKN"),
        voucher_id=voucher.id,
        weight_kgs=weight_kgs,
        volume_mtr=volume_mtr,
        width_mtr=width_mtr,
        height_mtr=height_mtr,
        package_type=package_type,
        pkg_method=pkg_method,
        remarks=remarks
    )
    db.add(note)
    
    log = AuditLog(user_id=user_id, action="Packing Note Created", new_value={"packing_note_id": str(note.id)})
    db.add(log)
    
    db.commit()
    db.refresh(note)
    return note

def generate_packing_pdf(db: Session, voucher_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from fastapi import HTTPException
    
    note = db.query(PackingNote).filter(PackingNote.voucher_id == voucher_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Packing note not found for this voucher. Please generate it first.")
        
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    demand = voucher.demand
    from app.master.models import Unit
    unit = db.query(Unit).filter(Unit.id == demand.requesting_unit_id).first()
    consignee_name = unit.name if unit else "15 JAK LI"
    item = demand.items[0] if demand.items else None
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Outer Box (Dynamically sized to fit content nicely, e.g. height 350)
    box_top = 800
    box_bottom = 450
    c.rect(50, box_bottom, 500, box_top - box_bottom)
    
    # Title
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(300, 780, "PACKING NOTE")
    c.line(250, 778, 350, 778) # Underline
    
    # Top fields setup
    c.setFont("Helvetica", 10)
    left_lbl = 60
    left_val = 160
    right_lbl = 300
    right_val = 400
    
    y = 740
    c.drawString(left_lbl, y, "Packing Note No:")
    c.drawString(left_val, y, f"{note.packing_note_number}")
    c.drawString(right_lbl, y, "Packing Date   :")
    c.drawString(right_val, y, f"{note.packing_date.strftime('%Y-%m-%d') if note.packing_date else '-'}")
    
    y -= 25
    c.drawString(left_lbl, y, "Package Type   :")
    c.drawString(left_val, y, f"{note.package_type or '-'}")
    c.drawString(right_lbl, y, "Consignee      :")
    c.drawString(right_val, y, f"{consignee_name}")
    
    y -= 30
    c.drawString(left_lbl, y, "The under mentioned packages have been loaded in good condition")
    
    y -= 15
    # Dashed line
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 20
    # Headers
    c.drawString(55, y, "Cos Sec")
    c.drawString(110, y, "IV No")
    c.drawString(190, y, "Part No")
    c.drawString(270, y, "Nomenclature")
    c.drawString(370, y, "A/U")
    c.drawString(410, y, "IV Qty")
    c.drawString(470, y, "Pkg S/No")
    
    y -= 15
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 20
    # Item row
    c.drawString(55, y, "Auto")
    c.drawString(110, y, f"{voucher.voucher_number}")
    c.drawString(190, y, f"{str(item.part_no)[:8] if item and item.part_no else '-'}")
    c.drawString(270, y, "Auto populated")
    c.drawString(370, y, "Nos")
    c.drawString(410, y, f"{item.quantity_demanded if item else '1'}")
    c.drawString(470, y, "-")
    
    y -= 35
    # Total
    c.drawString(270, y, "Total")
    
    y -= 15
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 35
    c.drawString(left_lbl, y, "Packed By      :")
    y -= 25
    c.drawString(left_lbl, y, "Cheked By      :")
    
    c.save()
    buffer.seek(0)
    return buffer
