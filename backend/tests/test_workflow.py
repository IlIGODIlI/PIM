import re
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.database import SessionLocal
from app.core.sequence import generate_document_sequence
from app.inventory.models import NonAvailabilityCertificate, StockLedger
from app.main import app
from app.voucher.service import reserve_stock

UNIT_ID = "11111111-1111-1111-1111-11111111111a"
DEPOT_ID = "22222222-2222-2222-2222-22222222222a"
BOOTS = "a0000000-0000-0000-0000-000000000001"  # 20 in stock


def draft(unit, quantity=5, material=BOOTS, expect=201):
    return unit("POST", "/demands/", expect, json={
        "requesting_unit_id": UNIT_ID, "issuing_depot_id": DEPOT_ID,
        "items": [{"material_id": material, "quantity_demanded": quantity}]})


def approved(unit, officer, quantity=5):
    demand = draft(unit, quantity)
    unit("POST", f"/demands/{demand['id']}/submit")
    officer("POST", f"/demands/{demand['id']}/approve", json={})
    return demand["id"]


def stock():
    with SessionLocal() as db:
        row = db.query(StockLedger).filter_by(depot_id=uuid.UUID(DEPOT_ID), material_id=uuid.UUID(BOOTS)).one()
        return row.quantity_available, row.quantity_reserved


def test_full_journey(unit, officer, keeper, operations):
    demand = approved(unit, officer)
    voucher = keeper("POST", f"/vouchers/from-demand/{demand}")["id"]
    assert stock() == (15, 5)
    operations("POST", f"/traffic/gate-pass/from-voucher/{voucher}", 409)  # not packed yet
    keeper("POST", f"/packing/from-voucher/{voucher}")
    operations("POST", f"/traffic/convoy-note/{voucher}")
    operations("POST", f"/traffic/gate-pass/from-voucher/{voucher}")
    unit("POST", f"/receipts/generate-drs/{voucher}")
    unit("POST", f"/receipts/{voucher}/post-rv", 409)  # not inspected yet
    unit("POST", f"/receipts/{voucher}/inspect", json={"notes": "all good"})
    unit("POST", f"/receipts/{voucher}/post-rv")
    assert unit("GET", f"/demands/{demand}")["status"] == "Completed"
    assert stock() == (15, 0)

    actions = [event["action"] for event in unit("GET", f"/audit/timeline/{demand}")]
    assert len(actions) == 10 and "drafted" in actions[0] and "received" in actions[-1]
    assert unit("GET", "/audit/notifications")

    for path in (f"/demands/{demand}/pdf", f"/vouchers/{voucher}/pdf", f"/packing/from-voucher/{voucher}/pdf",
                 f"/traffic/gate-pass/from-voucher/{voucher}/pdf", f"/traffic/convoy-note/{voucher}/pdf"):
        assert keeper("GET", path).content.startswith(b"%PDF")


def test_shortfall_is_certified_and_released_correctly(unit, officer, keeper, operations):
    demand = approved(unit, officer, quantity=30)
    voucher = keeper("POST", f"/vouchers/from-demand/{demand}")["id"]
    assert stock() == (0, 20)
    with SessionLocal() as db:
        assert db.query(NonAvailabilityCertificate).one().shortfall_qty == 10
    keeper("POST", f"/packing/from-voucher/{voucher}")
    operations("POST", f"/traffic/gate-pass/from-voucher/{voucher}")
    unit("POST", f"/receipts/generate-drs/{voucher}")
    unit("POST", f"/receipts/{voucher}/inspect", json={})
    unit("POST", f"/receipts/{voucher}/post-rv")
    assert stock() == (0, 0)


def test_authorised_quantity_is_capped_by_the_scale(unit, officer):
    demand = approved(unit, officer, quantity=500)
    assert unit("GET", f"/demands/{demand}")["items"][0]["quantity_authorized"] == 100


def test_steps_cannot_be_skipped_or_repeated(unit, officer, keeper):
    demand = draft(unit)["id"]
    officer("POST", f"/demands/{demand}/approve", 409, json={})
    keeper("POST", f"/vouchers/from-demand/{demand}", 409)
    unit("POST", f"/demands/{demand}/submit")
    unit("POST", f"/demands/{demand}/submit", 409)
    officer("POST", f"/demands/{demand}/reject", 422, json={"notes": " "})
    officer("POST", f"/demands/{demand}/approve", json={})
    keeper("POST", f"/vouchers/from-demand/{demand}")
    keeper("POST", f"/vouchers/from-demand/{demand}", 409)
    assert stock() == (15, 5)


def test_unknown_material_is_refused(unit):
    draft(unit, material=str(uuid.uuid4()), expect=422)


def test_roles_are_enforced(unit, officer, keeper, operations):
    demand = draft(unit)["id"]
    unit("POST", f"/demands/{demand}/submit")
    for user in (unit, keeper, operations):
        user("POST", f"/demands/{demand}/approve", 403, json={})
    officer("POST", f"/demands/{demand}/approve", json={})
    for user in (unit, officer, operations):
        user("POST", f"/vouchers/from-demand/{demand}", 403)
    for user in (officer, keeper, operations):
        draft(user, expect=403)
    unit("GET", "/analytics/dashboard-stats", 403)


def test_every_route_needs_a_login(client):
    """Checks new routes automatically, so nobody has to remember to protect them."""
    checked = 0
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if path in ("/", "/auth/login"):
                continue
            url = re.sub(r"\{[^}]+\}", str(uuid.uuid4()), path)
            assert client.request(method, url).status_code == 401, f"{method} {path} is open"
            checked += 1
    assert checked > 20


@pytest.mark.parametrize("token", ["garbage", "eyJhbGciOiJub25lIn0.eyJzdWIiOiJhZG1pbiJ9."])
def test_forged_tokens_are_refused(client, token):
    assert client.get("/demands/", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_wrong_password_and_unknown_user_look_the_same(client):
    replies = [client.post("/auth/login", data={"username": name, "password": "nope"}) for name in ("admin", "ghost")]
    assert {(r.status_code, r.text) for r in replies} == {(401, replies[0].text)}


def in_parallel(work, times=12):
    with ThreadPoolExecutor(times) as pool:
        return list(pool.map(lambda _: work(), range(times)))


def test_stock_is_never_promised_twice():
    def take():
        with SessionLocal() as db:
            taken = reserve_stock(db, uuid.UUID(DEPOT_ID), uuid.UUID(BOOTS), "Serviceable", 3)
            db.commit()
            return taken

    assert sum(in_parallel(take)) == 20  # 12 people want 36, only 20 exist
    assert stock() == (0, 20)


def test_document_numbers_are_unique():
    def number():
        with SessionLocal() as db:
            value = generate_document_sequence(db, "TST")
            db.commit()
            return value

    assert len(set(in_parallel(number))) == 12


def test_repeated_wrong_passwords_are_blocked(client):
    def attempt(name, password):
        return client.post("/auth/login", data={"username": name, "password": password}).status_code

    assert [attempt("admin", "guess") for _ in range(10)] == [401] * 10
    assert attempt("ADMIN", "test-password") == attempt("admin", "test-password") == 429
    assert attempt("unit", "test-password") == 200  # other users are not affected
