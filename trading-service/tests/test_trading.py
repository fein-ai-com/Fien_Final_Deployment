"""Trading tests: preview, idempotent submit, risk reject, cancel."""
import pytest

PREVIEW = "/api/v1/trading/orders/preview"
ORDERS = "/api/v1/trading/orders"
TICKET = {"symbol": "tcs", "side": "buy", "quantity": 10, "limit_price": 100}


@pytest.mark.asyncio
async def test_preview_returns_charges_and_passes(client, auth_header):
    r = await client.post(PREVIEW, json=TICKET, headers=auth_header())
    assert r.status_code == 200
    body = r.json()
    assert body["estimated_value"] == 1000.0 and body["passed"] is True
    assert body["estimated_charges"] > 0


@pytest.mark.asyncio
async def test_submit_requires_idempotency_key(client, auth_header):
    r = await client.post(ORDERS, json=TICKET, headers=auth_header())
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "IDEMPOTENCY_KEY_REQUIRED"


@pytest.mark.asyncio
async def test_submit_opens_order_with_broker_ref(client, auth_header):
    hdr = {**auth_header(), "Idempotency-Key": "k1"}
    r = await client.post(ORDERS, json=TICKET, headers=hdr)
    assert r.status_code == 201
    assert r.json()["status"] == "open" and r.json()["broker_reference"]


@pytest.mark.asyncio
async def test_idempotent_resubmit_returns_same_order(client, auth_header):
    hdr = {**auth_header(user_id="11111111-1111-1111-1111-111111111111"), "Idempotency-Key": "dup"}
    a = await client.post(ORDERS, json=TICKET, headers=hdr)
    b = await client.post(ORDERS, json=TICKET, headers=hdr)
    assert a.json()["id"] == b.json()["id"]
    listing = await client.get(ORDERS, headers=hdr)
    assert len(listing.json()) == 1  # not double-submitted


@pytest.mark.asyncio
async def test_risk_cap_rejects_large_order(client, auth_header):
    hdr = {**auth_header(), "Idempotency-Key": "big"}
    r = await client.post(ORDERS, json={"symbol": "X", "side": "buy", "quantity": 1000, "price": 0, "limit_price": 5000}, headers=hdr)
    assert r.status_code == 201
    assert r.json()["status"] == "rejected" and r.json()["reject_reason"]


@pytest.mark.asyncio
async def test_cancel_open_order(client, auth_header):
    hdr = {**auth_header(user_id="22222222-2222-2222-2222-222222222222"), "Idempotency-Key": "c1"}
    oid = (await client.post(ORDERS, json=TICKET, headers=hdr)).json()["id"]
    r = await client.delete(f"{ORDERS}/{oid}", headers=hdr)
    assert r.status_code == 200 and r.json()["status"] == "cancelled"


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.post(PREVIEW, json=TICKET)).status_code == 401
