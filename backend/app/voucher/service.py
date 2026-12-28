import uuid

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.audit.service import record
from app.core.sequence import generate_document_sequence
from app.demand.service import _move, get_or_404
from app.inventory.models import NonAvailabilityCertificate, StockLedger
from app.voucher.models import Voucher


def reserve_stock(db: Session, depot_id, material_id, condition: str, wanted: int) -> int:
    """Move up to ``wanted`` units from available to reserved. Returns how many moved.

    The WHERE clause rechecks the amount inside the update itself. If another
    voucher took stock in the meantime, no row matches and we look again, so the
    same item can't be promised twice.
    """
    where = (StockLedger.depot_id == depot_id, StockLedger.material_id == material_id,
             StockLedger.condition == condition)
    for _ in range(50):
        available = db.query(StockLedger.quantity_available).filter(*where).scalar() or 0
        take = min(available, wanted)
        if take <= 0:
            return 0
        moved = db.execute(
            update(StockLedger)
            .where(*where, StockLedger.quantity_available >= take)
            .values(quantity_available=StockLedger.quantity_available - take,
                    quantity_reserved=StockLedger.quantity_reserved + take)
            .execution_options(synchronize_session=False)
        ).rowcount
        if moved:
            return take
    raise HTTPException(status_code=503, detail="Stock is changing too quickly. Please try again.")


def create_voucher_from_demand(db: Session, demand_id: uuid.UUID, user_id: uuid.UUID) -> Voucher:
    demand = get_or_404(db, demand_id)
    _move(db, demand, "Approved", "Vouchered")

    voucher = Voucher(voucher_number=generate_document_sequence(db, "IVR"),
                      demand_id=demand.id, generated_by=user_id)
    db.add(voucher)
    db.flush()

    # A fixed order stops two vouchers from each waiting for a row the other holds
    for item in sorted(demand.items, key=lambda i: (str(i.material_id), i.condition or "")):
        wanted = item.quantity_authorized or 0
        item.quantity_reserved = reserve_stock(
            db, demand.issuing_depot_id, item.material_id, item.condition, wanted)
        if item.quantity_reserved < wanted:
            db.add(NonAvailabilityCertificate(
                nac_number=generate_document_sequence(db, "NAC"),
                voucher_id=voucher.id,
                demand_id=demand.id,
                material_id=item.material_id,
                shortfall_qty=wanted - item.quantity_reserved,
            ))

    record(db, user_id, f"{voucher.voucher_number} issued for {demand.demand_number}", demand.id,
           notify=demand.created_by)
    db.commit()
    db.refresh(voucher)
    return voucher


def get_voucher_or_404(db: Session, voucher_id: uuid.UUID) -> Voucher:
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    if not voucher:
        raise HTTPException(status_code=404, detail="Voucher not found")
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
    unit_name = unit.name if unit else "Unknown unit"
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
    p.drawString(left_x + 80, y-line_height, f": {unit.location if unit else '-'}")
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
        p.drawString(412, text_y, str(item.quantity_reserved or 0))
        p.drawString(462, text_y, str((item.quantity_authorized or 0) - (item.quantity_reserved or 0)))
        p.drawString(512, text_y, "Nos")
        
        current_y -= item_row_height
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer
