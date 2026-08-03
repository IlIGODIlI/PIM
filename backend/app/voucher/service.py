import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.voucher.models import Voucher
from app.demand.models import Demand
from app.audit.models import AuditLog
from app.core.sequence import generate_document_sequence

def generate_voucher_number(db: Session) -> str:
    count = db.query(Voucher).count()
    return f"VCH-{2000 + count + 1}"

def create_voucher_from_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID):
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail="Demand not found")
    if demand.status != "Approved":
        raise HTTPException(status_code=400, detail="Only Approved demands can be vouchered")
        
    # Check if voucher already exists
    existing_voucher = db.query(Voucher).filter(Voucher.demand_id == demand_id).first()
    if existing_voucher:
        raise HTTPException(status_code=400, detail="Voucher already generated for this demand")

    vch_num = generate_document_sequence(db, "IVR")
    voucher = Voucher(
        voucher_number=vch_num,
        demand_id=demand.id,
        generated_by=user_id
    )
    db.add(voucher)
    db.flush()
    
    from app.inventory.models import StockLedger, NonAvailabilityCertificate
    for item in demand.items:
        # Filter for the requested condition (defaults to Serviceable)
        ledger = db.query(StockLedger).filter(
            StockLedger.depot_id == demand.issuing_depot_id,
            StockLedger.material_id == item.material_id,
            StockLedger.condition == item.condition
        ).first()
        
        req_qty = item.quantity_authorized
        available = ledger.quantity_available if ledger else 0
        
        if available >= req_qty:
            if ledger:
                ledger.quantity_available -= req_qty
                ledger.quantity_reserved += req_qty
        else:
            if ledger and available > 0:
                ledger.quantity_available -= available
                ledger.quantity_reserved += available
                
            shortfall = req_qty - available
            if shortfall > 0:
                nac_num = generate_document_sequence(db, "NAC")
                nac = NonAvailabilityCertificate(
                    nac_number=nac_num,
                    voucher_id=voucher.id,
                    demand_id=demand.id,
                    material_id=item.material_id,
                    shortfall_qty=shortfall
                )
                db.add(nac)
    
    demand.status = "Vouchered"
    
    log = AuditLog(user_id=user_id, action="Voucher Generated", new_value={"voucher_id": str(voucher.id)})
    db.add(log)
    
    db.commit()
    db.refresh(voucher)
    return voucher

def generate_voucher_pdf(db: Session, voucher_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    if not voucher:
        raise HTTPException(status_code=404, detail="Voucher not found")
        
    demand = voucher.demand
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer)
    
    # Title
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(300, 800, "ISSUE VOUCHER")
    p.line(240, 798, 360, 798)
    
    # Outer Box
    p.rect(50, 620, 500, 160)
    
    from app.master.models import Unit, Depot
    unit = db.query(Unit).filter(Unit.id == demand.requesting_unit_id).first()
    depot = db.query(Depot).filter(Depot.id == demand.issuing_depot_id).first()
    unit_name = unit.name if unit else "15 JAK LI"
    depot_name = depot.name if depot else "Central Depot"

    # Left Column
    p.setFont("Helvetica", 10)
    y = 760
    left_x = 60
    mid_x = 300
    line_height = 20
    
    p.drawString(left_x, y, "From")
    p.drawString(left_x + 80, y, f": {unit_name}")
    p.drawString(left_x, y-line_height, "NRS")
    p.drawString(left_x + 80, y-line_height, ": Jammu Tawi")
    p.drawString(left_x, y-2*line_height, "Authority")
    p.drawString(left_x + 80, y-2*line_height, f": {demand.items[0].authority if demand.items else 'N/A'}")
    p.drawString(left_x, y-3*line_height, "Demand No")
    p.drawString(left_x + 80, y-3*line_height, f": {demand.demand_number}")
    p.drawString(left_x, y-4*line_height, "Voucher No")
    p.drawString(left_x + 80, y-4*line_height, f": {voucher.voucher_number}")
    p.drawString(left_x, y-5*line_height, "SUS No")
    p.drawString(left_x + 80, y-5*line_height, ": N/A")
    p.drawString(left_x, y-6*line_height, "Wt in Ton")
    p.drawString(left_x + 80, y-6*line_height, ": Auto")
    
    # Right Column
    p.drawString(mid_x, y, "To")
    p.drawString(mid_x + 80, y, f": {depot_name}")
    p.drawString(mid_x, y-line_height, "Type of Issue")
    p.drawString(mid_x + 80, y-line_height, f": {demand.items[0].type_of_issue if demand.items else 'N/A'}")
    p.drawString(mid_x, y-2*line_height, "Spl Instrs")
    p.drawString(mid_x + 80, y-2*line_height, ": None")
    p.drawString(mid_x, y-3*line_height, "Demand Dt")
    p.drawString(mid_x + 80, y-3*line_height, f": {demand.demand_date.strftime('%Y-%m-%d')}")
    p.drawString(mid_x, y-4*line_height, "Voucher Dt")
    p.drawString(mid_x + 80, y-4*line_height, f": {voucher.issue_date.strftime('%Y-%m-%d')}")
    p.drawString(mid_x, y-5*line_height, "Total Pkg")
    p.drawString(mid_x + 80, y-5*line_height, ": Auto")
    p.drawString(mid_x, y-6*line_height, "Mode of Des")
    p.drawString(mid_x + 80, y-6*line_height, ": Auto")
    
    # Table Header Grid
    table_y = 600
    # The header has 2 rows (40 pt total height)
    p.rect(50, table_y - 40, 500, 40)
    p.line(50, table_y - 20, 550, table_y - 20)
    
    cols = [50, 90, 150, 200, 300, 350, 410, 460, 510, 550]
    for x in cols:
        p.line(x, table_y, x, table_y - 40)
        
    p.setFont("Helvetica-Bold", 9)
    p.drawString(52, table_y - 14, "Cos Sec")
    p.drawString(92, table_y - 14, "Part Num")
    p.drawString(152, table_y - 14, "Mtrl No")
    p.drawString(202, table_y - 14, "Nomenclature")
    p.drawString(302, table_y - 14, "Serial No")
    p.drawString(352, table_y - 14, "Demanded")
    p.drawString(412, table_y - 14, "Issued")
    p.drawString(462, table_y - 14, "Bal Qty")
    p.drawString(512, table_y - 14, "A/U")
    
    p.drawString(52, table_y - 34, "Rate")
    p.drawString(92, table_y - 34, "Value")
    
    # Draw Items and their grid
    p.setFont("Helvetica", 9)
    item_row_height = 20
    current_y = table_y - 40
    
    for i, item in enumerate(demand.items):
        # Draw bottom line of this row
        p.line(50, current_y - item_row_height, 550, current_y - item_row_height)
        # Draw vertical lines for this row
        for x in cols:
            p.line(x, current_y, x, current_y - item_row_height)
            
        # Draw outer borders for this row (left and right) are covered by cols, but let's be safe
        text_y = current_y - 14
        p.drawString(52, text_y, "Auto")
        p.drawString(92, text_y, str(item.part_no or '-')[:8])
        p.drawString(152, text_y, str(item.material_id)[:6])
        p.drawString(202, text_y, "Auto populated")
        p.drawString(302, text_y, "-")
        p.drawString(352, text_y, str(item.quantity_demanded))
        p.drawString(412, text_y, str(item.quantity_authorized or item.quantity_demanded))
        p.drawString(462, text_y, "0")
        p.drawString(512, text_y, "Nos")
        
        current_y -= item_row_height
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer
