import uuid
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.traffic.service import create_gate_pass
from app.voucher.models import Voucher

db = SessionLocal()
try:
    voucher = db.query(Voucher).first()
    uid = uuid.UUID('00000000-0000-0000-0000-00000000000a')
    create_gate_pass(
        db, voucher.id, uid,
        desp_mode="Road", veh_type="Truck", tot_no_of_veh=1,
        destination="Central Depot", driver_name="John", escort_by="Smith"
    )
    print("Success")
except Exception as e:
    import traceback
    traceback.print_exc()
finally:
    db.close()
