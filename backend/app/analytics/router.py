from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.demand.models import Demand
from app.voucher.models import Voucher

from app.auth.dependencies import CONTROL_OFFICER, OPERATIONS, STORE_KEEPER, require

# Totals cover every unit, so units themselves can't read them
router = APIRouter(dependencies=[Depends(require(CONTROL_OFFICER, STORE_KEEPER, OPERATIONS))])

@router.get("/dashboard-stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Demand).count()
    completed = db.query(Demand).filter(Demand.status == 'Completed').count()
    active = db.query(Demand).filter(Demand.status == 'Draft').count()
    vouchers = db.query(Voucher).count()
    
    return {
        "total_demands": total,
        "completed_demands": completed,
        "active_drafts": active,
        "vouchers_generated": vouchers
    }

@router.get("/search")
def search_items(q: str, db: Session = Depends(get_db)):
    results = []
    # Search Demands
    demands = db.query(Demand).filter(Demand.demand_number.ilike(f"%{q}%")).all()
    for d in demands:
        results.append({
            "id": str(d.id),
            "type": "Demand",
            "reference_number": d.demand_number,
            "status": d.status
        })
    
    # Search Vouchers
    vouchers = db.query(Voucher).filter(Voucher.voucher_number.ilike(f"%{q}%")).all()
    for v in vouchers:
        results.append({
            "id": str(v.id),
            "type": "Voucher",
            "reference_number": v.voucher_number,
            "status": "Generated"
        })
    return results
