import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.receipt import service
from fastapi.responses import StreamingResponse

def get_current_user_id() -> uuid.UUID:
    return uuid.UUID('00000000-0000-0000-0000-00000000000a')

router = APIRouter()

@router.post("/generate-drs/{voucher_id}")
def generate_drs(voucher_id: uuid.UUID, db: Session = Depends(get_db), user_id: uuid.UUID = Depends(get_current_user_id)):
    return service.generate_drs(db=db, voucher_id=voucher_id, user_id=user_id)

@router.post("/{voucher_id}/inspect")
def inspect_receipt(voucher_id: uuid.UUID, data: dict, db: Session = Depends(get_db), user_id: uuid.UUID = Depends(get_current_user_id)):
    notes = data.get("notes", "")
    return service.inspect_receipt(db=db, voucher_id=voucher_id, user_id=user_id, notes=notes)

@router.post("/{voucher_id}/post-rv")
def post_rv(voucher_id: uuid.UUID, db: Session = Depends(get_db), user_id: uuid.UUID = Depends(get_current_user_id)):
    return service.post_rv(db=db, voucher_id=voucher_id, user_id=user_id)

@router.get("/{receipt_id}/pdf")
def download_receipt_pdf(
    receipt_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    pdf_buffer = service.generate_receipt_pdf(db=db, receipt_id=receipt_id)
    return StreamingResponse(pdf_buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=receipt_{receipt_id}.pdf"})
