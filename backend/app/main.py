from fastapi import FastAPI
from app.auth.router import router as auth_router
from app.demand.router import router as demand_router
from app.voucher.router import router as voucher_router
from app.packing.router import router as packing_router
from app.traffic.router import router as traffic_router
from app.receipt.router import router as receipt_router
from app.core.config import settings
from app.core.database import Base, engine
from app.users import models as user_models
from app.audit import models as audit_models
from app.master import models as master_models
from app.demand import models as demand_models
from app.voucher import models as voucher_models
from app.packing import models as packing_models
from app.traffic import models as traffic_models
from app.receipt import models as receipt_models
from app.inventory import models as inventory_models

from fastapi.middleware.cors import CORSMiddleware

from app.analytics.router import router as analytics_router
from app.audit.router import router as audit_router

Base.metadata.create_all(bind=engine)  # there are no migrations yet

app = FastAPI(title="ADN Logistics Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(demand_router, prefix="/demands", tags=["Demands"])
app.include_router(voucher_router, prefix="/vouchers", tags=["Vouchers"])
app.include_router(packing_router, prefix="/packing", tags=["Packing"])
app.include_router(traffic_router, prefix="/traffic", tags=["Traffic"])
app.include_router(receipt_router, prefix="/receipts", tags=["Receipts"])
app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
app.include_router(audit_router, prefix="/audit", tags=["Audit"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the ADN Logistics System"}
