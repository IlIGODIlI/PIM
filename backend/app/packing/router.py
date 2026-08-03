import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.packing import service

def get_current_user_id() -> uuid.UUID:
    return uuid.UUID('00000000-0000-0000-0000-00000000000a')

router = APIRouter()

@router.post("/from-voucher/{voucher_id}")
def generate_packing_note(
    voucher_id: uuid.UUID,
    weight_kgs: float = 0.0,
    volume_mtr: float = 0.0,
    width_mtr: float = 0.0,
    height_mtr: float = 0.0,
    package_type: str = "Box",
    pkg_method: str = "Standard",
    remarks: str = "",
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    return service.create_packing_note(
        db=db, voucher_id=voucher_id, 
        weight_kgs=weight_kgs, volume_mtr=volume_mtr, width_mtr=width_mtr, height_mtr=height_mtr,
        package_type=package_type, pkg_method=pkg_method, remarks=remarks,
        user_id=user_id
    )
from fastapi.responses import StreamingResponse

@router.get("/from-voucher/{voucher_id}/pdf")
def download_packing_pdf(
    voucher_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    pdf_buffer = service.generate_packing_pdf(db=db, voucher_id=voucher_id)
    return StreamingResponse(pdf_buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=packing_{voucher_id}.pdf"})
