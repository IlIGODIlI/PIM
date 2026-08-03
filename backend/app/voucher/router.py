import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.voucher import service

# Mocking current_user dependency for MVP
def get_current_user_id() -> uuid.UUID:
    return uuid.UUID('00000000-0000-0000-0000-00000000000a')

router = APIRouter()

@router.get("/")
def list_vouchers(db: Session = Depends(get_db)):
    from app.voucher.models import Voucher
    return db.query(Voucher).all()

@router.post("/from-demand/{demand_id}")
def generate_voucher(
    demand_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id)
):
    voucher = service.create_voucher_from_demand(db=db, demand_id=demand_id, user_id=user_id)
    return voucher

@router.get("/{voucher_id}/pdf")
def download_voucher_pdf(
    voucher_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    pdf_buffer = service.generate_voucher_pdf(db=db, voucher_id=voucher_id)
    return StreamingResponse(pdf_buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=voucher_{voucher_id}.pdf"})
