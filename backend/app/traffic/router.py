import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.traffic import service
from fastapi.responses import StreamingResponse

def get_current_user_id() -> uuid.UUID:
    return uuid.UUID('00000000-0000-0000-0000-00000000000a')

router = APIRouter()

@router.post("/gate-pass/from-voucher/{voucher_id}")
def generate_gate_pass(
    voucher_id: uuid.UUID,
    desp_mode: str = "",
    veh_type: str = "",
    tot_no_of_veh: int = 1,
    destination: str = "",
    driver_name: str = "",
    escort_by: str = "",
    consignee: str = "",
    weight: str = "",
    qty: str = "",
    no_of_pkgs_loaded: str = "",
    loaded_by_no: str = "",
    loaded_by_rank: str = "",
    loaded_by_name: str = "",
    checked_by_no: str = "",
    checked_by_rank: str = "",
    checked_by_name: str = "",
    escort_by_no: str = "",
    escort_by_rank: str = "",
    escort_by_name: str = "",
    collection_party_id_no: str = "",
    collection_party_id_type: str = "",
    collection_party_contact_no: str = "",
    authority: str = "",
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.create_gate_pass(
        db=db, voucher_id=voucher_id, user_id=user_id,
        desp_mode=desp_mode, veh_type=veh_type, tot_no_of_veh=tot_no_of_veh,
        destination=destination, driver_name=driver_name, escort_by=escort_by,
        consignee=consignee, weight=weight, qty=qty, no_of_pkgs_loaded=no_of_pkgs_loaded,
        loaded_by_no=loaded_by_no, loaded_by_rank=loaded_by_rank, loaded_by_name=loaded_by_name,
        checked_by_no=checked_by_no, checked_by_rank=checked_by_rank, checked_by_name=checked_by_name,
        escort_by_no=escort_by_no, escort_by_rank=escort_by_rank, escort_by_name=escort_by_name,
        collection_party_id_no=collection_party_id_no, collection_party_id_type=collection_party_id_type,
        collection_party_contact_no=collection_party_contact_no, authority=authority
    )

@router.get("/gate-pass/from-voucher/{voucher_id}/pdf")
def download_gatepass_pdf(
    voucher_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    pdf_buffer = service.generate_gatepass_pdf(db=db, voucher_id=voucher_id)
    return StreamingResponse(pdf_buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=gatepass_{voucher_id}.pdf"})

@router.post("/convoy-note/{voucher_id}")
def create_convoy_note(
    voucher_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    try:
        return service.create_convoy_note(db=db, voucher_id=voucher_id, user_id=user_id)
    except Exception as e:
        import traceback
        raise HTTPException(status_code=400, detail=traceback.format_exc())

@router.get("/convoy-note/{voucher_id}/pdf")
def download_convoy_pdf(
    voucher_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    try:
        pdf_buffer = service.generate_convoy_pdf(db=db, voucher_id=voucher_id)
        return StreamingResponse(pdf_buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=convoy_{voucher_id}.pdf"})
    except Exception as e:
        import traceback
        raise HTTPException(status_code=400, detail=traceback.format_exc())
