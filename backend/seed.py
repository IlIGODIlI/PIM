"""Fill an empty database with fictional demo data.

    python seed.py

Every unit, place and person here is made up.
"""

import os
import secrets
import uuid

from app.auth.dependencies import ALL_ROLES
from app.auth.security import hash_password
from app.core.database import Base, SessionLocal, engine
from app.inventory.models import StockLedger
from app.main import app  # noqa: F401  (imports every model)
from app.master.models import Depot, Material, ScaleMaster, Unit
from app.users.models import Role, User

UNITS = [("11111111-1111-1111-1111-11111111111a", "Alpha Unit", "Northgate"),
         ("11111111-1111-1111-1111-11111111111b", "Bravo Unit", "Easton"),
         ("11111111-1111-1111-1111-11111111111c", "Charlie Unit", "Westfield")]
DEPOTS = [("22222222-2222-2222-2222-22222222222a", "Central Depot", "Midtown"),
          ("33333333-3333-3333-3333-33333333333a", "Northern Depot", "Northgate"),
          ("44444444-4444-4444-4444-44444444444a", "Eastern Depot", "Easton")]
MATERIALS = [("Boots", "Prs"), ("Uniform", "Nos"), ("Sleeping bag", "Nos"), ("Rucksack", "Nos"),
             ("Helmet", "Nos"), ("Winter jacket", "Nos"), ("Gloves", "Prs"), ("Socks", "Prs"),
             ("Belt", "Nos"), ("Cap", "Nos")]


def seed(password: str) -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).first():
            raise SystemExit("The database already has users. Nothing was changed.")
        for unit_id, name, location in UNITS:
            db.add(Unit(id=uuid.UUID(unit_id), name=name, location=location))
        for depot_id, name, location in DEPOTS:
            db.add(Depot(id=uuid.UUID(depot_id), name=name, location=location))
        for number, (name, measure) in enumerate(MATERIALS, 1):
            db.add(Material(id=uuid.UUID(f"a0000000-0000-0000-0000-{number:012d}"),
                            part_no=f"MTRL-{number:02d}", nomenclature=name, unit_of_measure=measure))
        db.flush()
        for number in range(1, len(MATERIALS) + 1):
            material_id = uuid.UUID(f"a0000000-0000-0000-0000-{number:012d}")
            db.add(ScaleMaster(material_id=material_id, deployment_type="Standard", authorized_qty=100))
            for depot_id, *_ in DEPOTS:
                db.add(StockLedger(depot_id=uuid.UUID(depot_id), material_id=material_id,
                                   condition="Serviceable", quantity_available=20 * number))
        hashed = hash_password(password)
        for role_name in ALL_ROLES:
            role = Role(name=role_name)
            db.add(role)
            db.flush()
            db.add(User(username=role_name.lower().replace(" ", "_"), hashed_password=hashed, role_id=role.id))
        db.commit()


if __name__ == "__main__":
    chosen = os.getenv("SEED_PASSWORD") or secrets.token_urlsafe(9)
    seed(chosen)
    print(f"Users: {', '.join(r.lower().replace(' ', '_') for r in ALL_ROLES)}")
    print(f"Password for all of them: {chosen}")
