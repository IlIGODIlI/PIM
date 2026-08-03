from fastapi import FastAPI
from app.auth.router import router as auth_router
from app.demand.router import router as demand_router
from app.voucher.router import router as voucher_router
from app.packing.router import router as packing_router
from app.traffic.router import router as traffic_router
from app.receipt.router import router as receipt_router
from app.core.database import engine, Base
from app.users import models as user_models
from app.audit import models as audit_models
from app.master import models as master_models
from app.demand import models as demand_models
from app.voucher import models as voucher_models
from app.packing import models as packing_models
from app.traffic import models as traffic_models
from app.receipt import models as receipt_models
from app.inventory import models as inventory_models

# Initialize DB tables (for development MVP)
user_models.Base.metadata.create_all(bind=engine)
audit_models.Base.metadata.create_all(bind=engine)
master_models.Base.metadata.create_all(bind=engine)
demand_models.Base.metadata.create_all(bind=engine)
voucher_models.Base.metadata.create_all(bind=engine)
packing_models.Base.metadata.create_all(bind=engine)
traffic_models.Base.metadata.create_all(bind=engine)
receipt_models.Base.metadata.create_all(bind=engine)
inventory_models.Base.metadata.create_all(bind=engine)

from fastapi.middleware.cors import CORSMiddleware

from app.analytics.router import router as analytics_router
from app.audit.router import router as audit_router

app = FastAPI(title="ADN Logistics Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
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
