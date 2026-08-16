"""Portfolio tests: sync, P/L, allocation."""
import pytest

SYNC = "/api/v1/admin/portfolio/holdings"
POS = "/api/v1/portfolio/positions"
SUM = "/api/v1/portfolio/summary"
UID = "44444444-4444-4444-4444-444444444444"


async def _sync(client, auth_header, **kw):
    payload = {"user_id": UID, "quantity": 10, "avg_cost": 100, "last_price": 120, "sector": "IT"}
    payload.update(kw)
    return await client.put(SYNC, json={"symbol": payload.pop("symbol", "TCS"), **payload}, headers=auth_header(roles=["service"]))


@pytest.mark.asyncio
async def test_sync_computes_unrealized_pl(client, auth_header):
    r = await _sync(client, auth_header)
    assert r.status_code == 200
    assert r.json()["current_value"] == 1200.0
    assert r.json()["unrealized_pl"] == 200.0  # (120-100)*10


@pytest.mark.asyncio
async def test_positions_only_show_held(client, auth_header):
    await _sync(client, auth_header, symbol="TCS")
    await _sync(client, auth_header, symbol="SOLD", quantity=0)
    rows = (await client.get(POS, headers=auth_header(user_id=UID))).json()
    symbols = {r["symbol"] for r in rows}
    assert "TCS" in symbols and "SOLD" not in symbols


@pytest.mark.asyncio
async def test_summary_allocation_weights(client, auth_header):
    await _sync(client, auth_header, symbol="TCS", sector="IT", quantity=10, avg_cost=100, last_price=100)
    await _sync(client, auth_header, symbol="HDFC", sector="BANK", quantity=10, avg_cost=100, last_price=100)
    s = (await client.get(SUM, headers=auth_header(user_id=UID))).json()
    assert s["total_value"] == 2000.0
    weights = {a["sector"]: a["weight"] for a in s["allocation"]}
    assert weights["IT"] == 0.5 and weights["BANK"] == 0.5


@pytest.mark.asyncio
async def test_sync_requires_service_role(client, auth_header):
    r = await client.put(SYNC, json={"user_id": UID, "symbol": "X", "quantity": 1, "avg_cost": 1}, headers=auth_header(roles=["user"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(SUM)).status_code == 401
