import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.traffic.models import GatePass, ConvoyNote
from app.voucher.models import Voucher
from app.audit.service import record
from app.demand.service import _move
from app.packing.models import PackingNote
from app.voucher.service import get_voucher_or_404

from app.core.sequence import generate_document_sequence

def create_gate_pass(
    db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID,
    desp_mode: str, veh_type: str, tot_no_of_veh: int,
    destination: str, driver_name: str, escort_by: str,
    consignee: str, weight: str, qty: str, no_of_pkgs_loaded: str,
    loaded_by_no: str, loaded_by_rank: str, loaded_by_name: str,
    checked_by_no: str, checked_by_rank: str, checked_by_name: str,
    escort_by_no: str, escort_by_rank: str, escort_by_name: str,
    collection_party_id_no: str, collection_party_id_type: str,
    collection_party_contact_no: str, authority: str
):
    voucher = get_voucher_or_404(db, voucher_id)
    if not db.query(PackingNote).filter(PackingNote.voucher_id == voucher_id).first():
        raise HTTPException(status_code=409, detail="Pack the stores before dispatching them")
    _move(db, voucher.demand, "Vouchered", "Dispatched")
        
    pass_num = generate_document_sequence(db, "GP")
    pass_obj = GatePass(
        pass_number=pass_num,
        voucher_id=voucher.id,
        generated_by=user_id,
        desp_mode=desp_mode,
        veh_type=veh_type,
        tot_no_of_veh=tot_no_of_veh,
        destination=destination,
        driver_name=driver_name,
        escort_by=escort_by,
        consignee=consignee,
        weight=weight,
        qty=qty,
        no_of_pkgs_loaded=no_of_pkgs_loaded,
        loaded_by_no=loaded_by_no,
        loaded_by_rank=loaded_by_rank,
        loaded_by_name=loaded_by_name,
        checked_by_no=checked_by_no,
        checked_by_rank=checked_by_rank,
        checked_by_name=checked_by_name,
        escort_by_no=escort_by_no,
        escort_by_rank=escort_by_rank,
        escort_by_name=escort_by_name,
        collection_party_id_no=collection_party_id_no,
        collection_party_id_type=collection_party_id_type,
        collection_party_contact_no=collection_party_contact_no,
        authority=authority
    )
    db.add(pass_obj)
    
    record(db, user_id, f"{pass_num} dispatched", voucher.demand_id, notify=voucher.demand.created_by)
    db.commit()
    db.refresh(pass_obj)
    return pass_obj

def generate_gatepass_pdf(db: Session, voucher_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from fastapi import HTTPException
    
    pass_obj = db.query(GatePass).filter(GatePass.voucher_id == voucher_id).first()
    if not pass_obj:
        raise HTTPException(status_code=404, detail="Gate pass not found for this voucher. Please generate it first.")
        
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    demand = voucher.demand
    from app.master.models import Unit, Depot
    unit = db.query(Unit).filter(Unit.id == demand.requesting_unit_id).first()
    depot = db.query(Depot).filter(Depot.id == demand.issuing_depot_id).first()
    
    unit_name = unit.name if unit else "Unknown unit"
    depot_name = depot.name if depot else "Central Depot"
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Outer Box
    box_top = 800
    box_bottom = 200
    c.rect(40, box_bottom, 530, box_top - box_bottom)
    
    # Title
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(305, 780, "GATE PASS ( OWN COLLECTION )")
    c.line(210, 778, 400, 778) # Underline
    
    # Top Fields
    c.setFont("Helvetica", 10)
    y = 740
    
    c.drawString(50, y, "Gate Entry No :")
    c.drawString(130, y, f"{pass_obj.pass_number[-6:]}")
    
    c.drawString(240, y, "Gate in Date   :")
    c.drawString(320, y, f"{pass_obj.issue_date.strftime('%d-%m-%Y') if pass_obj.issue_date else ''}")
    
    c.drawString(410, y, "Gate in Time   :")
    c.drawString(490, y, f"{pass_obj.issue_date.strftime('%H:%M') if pass_obj.issue_date else ''}")
    
    y -= 30
    c.drawString(50, y, "Challan Number:")
    c.drawString(130, y, f"{voucher.voucher_number[-6:] if voucher and voucher.voucher_number else ''}")
    
    c.drawString(240, y, "Convoy Number:")
    # Look for a convoy note if any
    convoy_note = db.query(ConvoyNote).filter(ConvoyNote.voucher_id == voucher_id).first()
    c.drawString(330, y, f"{convoy_note.note_number[-6:] if convoy_note else '-'}")
    
    y -= 30
    c.drawString(50, y, "From")
    c.drawString(130, y, f": {unit_name}")
    
    c.drawString(240, y, "To")
    c.drawString(320, y, f": {depot_name}")
    
    c.drawString(410, y, "Mode of Tpt    :")
    c.drawString(490, y, f"{pass_obj.desp_mode or '-'}")
    
    y -= 30
    c.drawString(50, y, "Authority")
    c.drawString(130, y, f": {pass_obj.authority or '-'}")
    
    c.drawString(240, y, "Service No")
    c.drawString(320, y, f": {pass_obj.escort_by_no or '-'}")
    
    c.drawString(410, y, "Escort Name   :")
    c.drawString(490, y, f"{pass_obj.escort_by_name or '-'}")
    
    y -= 30
    c.drawString(50, y, "Escort ID No")
    c.drawString(130, y, f": {pass_obj.escort_by_no or '-'}")  # Assuming escort ID No is Army No for now if not provided
    
    c.drawString(240, y, "Escort ID Type :")
    c.drawString(320, y, "Service ID")
    
    c.drawString(410, y, "No of IVs")
    c.drawString(490, y, f"1")
    
    y -= 25
    c.setDash(3, 3)
    c.line(45, y, 565, y)
    c.setDash(1, 0)
    
    # Table Header
    y -= 25
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Collection Party")
    c.drawString(180, y, "ID Type  ID No")
    c.drawString(280, y, "Contact")
    c.drawString(350, y, "Parcel")
    c.drawString(400, y, "No of")
    c.drawString(450, y, "Gate Out")
    c.drawString(510, y, "Gate Out")
    
    y -= 15
    c.drawString(50, y, "Name")
    c.drawString(280, y, "No")
    c.drawString(350, y, "No")
    c.drawString(400, y, "Pkg")
    c.drawString(450, y, "Date")
    c.drawString(510, y, "Time")
    
    y -= 15
    c.setDash(3, 3)
    c.line(45, y, 565, y)
    c.setDash(1, 0)
    
    # Table Data Row
    c.setFont("Helvetica", 10)
    y -= 20
    c.drawString(50, y, f"{pass_obj.driver_name or '-'}")
    c.drawString(180, y, f"{pass_obj.collection_party_id_type or '-'}  {pass_obj.collection_party_id_no or '-'}")
    c.drawString(280, y, f"{pass_obj.collection_party_contact_no or '-'}")
    c.drawString(350, y, f"1") # Assuming 1 parcel
    c.drawString(400, y, f"{pass_obj.no_of_pkgs_loaded or '1'}")
    c.drawString(450, y, f"-")
    c.drawString(510, y, f"-")
    
    y -= 25
    c.setDash(3, 3)
    c.line(45, y, 565, y)
    c.setDash(1, 0)
    
    # Footer Signatures
    c.setFont("Helvetica-Bold", 10)
    y = box_bottom + 50
    c.drawString(100, y, "Gate Security    :")
    c.drawString(250, y, "Tfc JCO/NCO IC")
    c.drawString(450, y, "Tfc Offr")
    
    c.save()
    buffer.seek(0)
    return buffer

def create_convoy_note(db: Session, voucher_id: uuid.UUID, user_id: uuid.UUID):
    voucher = get_voucher_or_404(db, voucher_id)
    if db.query(ConvoyNote).filter(ConvoyNote.voucher_id == voucher_id).first():
        raise HTTPException(status_code=409, detail="A convoy note already exists for this voucher")
        
    note_num = generate_document_sequence(db, "ICN")
    note_obj = ConvoyNote(
        note_number=note_num,
        voucher_id=voucher.id,
        generated_by=user_id
    )
    db.add(note_obj)
    
    record(db, user_id, f"{note_num} convoy note issued", voucher.demand_id)
    db.commit()
    db.refresh(note_obj)
    return note_obj

def generate_convoy_pdf(db: Session, voucher_id: uuid.UUID):
    import io
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from fastapi import HTTPException
    
    note_obj = db.query(ConvoyNote).filter(ConvoyNote.voucher_id == voucher_id).first()
    if not note_obj:
        raise HTTPException(status_code=404, detail="Convoy Note not found for this voucher. Please generate it first.")
        
    voucher = db.query(Voucher).filter(Voucher.id == voucher_id).first()
    demand = voucher.demand
    from app.master.models import Unit, Depot
    unit = db.query(Unit).filter(Unit.id == demand.requesting_unit_id).first()
    depot = db.query(Depot).filter(Depot.id == demand.issuing_depot_id).first()
    
    unit_name = unit.name if unit else "Unknown unit"
    depot_name = depot.name if depot else "Central Depot"
    
    gate_pass = db.query(GatePass).filter(GatePass.voucher_id == voucher_id).first()
    desp_mode = gate_pass.desp_mode if gate_pass else "Road"
    item = demand.items[0] if demand.items else None
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Outer Box
    box_top = 800
    box_bottom = 350
    c.rect(50, box_bottom, 500, box_top - box_bottom)
    
    # Title
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(300, 780, "CONVOY NOTE")
    c.line(220, 778, 380, 778) # Underline
    
    # Top fields
    c.setFont("Helvetica", 10)
    y = 740
    
    c.drawString(60, y, "To")
    c.drawString(130, y, f": {depot_name}")
    
    c.drawString(320, y, "From")
    c.drawString(410, y, f": {unit_name}")
    
    y -= 25
    c.drawString(60, y, "Desp Mode")
    c.drawString(130, y, f": {desp_mode}")
    
    c.drawString(320, y, "Convoy Note No:")
    c.drawString(410, y, f"{note_obj.note_number}")
    
    y -= 25
    c.drawString(320, y, "Convoy Note Dt:")
    c.drawString(410, y, f"{note_obj.issue_date.strftime('%Y-%m-%d') if note_obj.issue_date else '-'}")
    
    y -= 30
    c.drawString(60, y, "The under mentioned packages have been loaded in good condition")
    
    y -= 15
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 20
    # Headers
    c.drawString(60, y, "Wagon No")
    c.drawString(140, y, "Section / Part No Nomenclature")
    c.drawString(350, y, "Tonnage")
    c.drawString(420, y, "No of Pkgs")
    c.drawString(490, y, "IV No & Dt")
    
    y -= 15
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 20
    c.drawString(60, y, "Auto")
    c.drawString(140, y, f"{str(item.part_no)[:8] if item and item.part_no else '-'} - Auto populated")
    c.drawString(350, y, "1 ton")
    c.drawString(420, y, f"{item.quantity_demanded if item else '1'}")
    c.drawString(490, y, f"{voucher.voucher_number[-4:] if voucher.voucher_number else '-'}")
    
    y -= 35
    c.drawString(250, y, "Total")
    
    y -= 15
    c.setDash(3, 3)
    c.line(55, y, 545, y)
    c.setDash(1, 0)
    
    y -= 30
    c.drawString(60, y, "The wagons loaded sealed and lock with pad lock MM Key with S/Key in the presence of stn")
    y -= 15
    c.drawString(60, y, "bd")
    
    y -= 25
    c.drawString(60, y, "Please sign and retun one copy duly receipted copy")
    
    y -= 45
    c.drawString(100, y, "Loaded by     :")
    y -= 40
    c.drawString(100, y, "Checked By   :")
    
    c.save()
    buffer.seek(0)
    return buffer
