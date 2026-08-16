"""Market service tests."""
import pytest

INSTR = "/api/v1/admin/market/instruments"
QUOTES = "/api/v1/admin/market/quotes"
NEWS = "/api/v1/admin/market/news"
AS_OF = "2026-06-23T10:00:00+00:00"


@pytest.mark.asyncio
async def test_instrument_upsert_and_search(client, auth_header):
    admin = auth_header(roles=["admin"])
    await client.put(INSTR, json={"symbol": "tcs", "name": "Tata Consultancy", "exchange": "NSE"}, headers=admin)
    r = await client.get("/api/v1/market/instruments?q=tata", headers=auth_header())
    assert r.status_code == 200 and len(r.json()) == 1
    assert r.json()[0]["symbol"] == "TCS"


@pytest.mark.asyncio
async def test_quote_carries_source_and_timestamp(client, auth_header):
    admin = auth_header(roles=["admin"])
    await client.put(QUOTES, json={"symbol": "INFY", "price": 1500.5, "source": "angel", "as_of": AS_OF}, headers=admin)
    r = await client.get("/api/v1/market/quotes/INFY", headers=auth_header())
    assert r.status_code == 200
    body = r.json()
    assert body["price"] == 1500.5 and body["source"] == "angel" and body["delayed"] is True


@pytest.mark.asyncio
async def test_missing_quote_is_404(client, auth_header):
    r = await client.get("/api/v1/market/quotes/NOPE", headers=auth_header())
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "MARKET_QUOTE_UNAVAILABLE"


@pytest.mark.asyncio
async def test_news_dedup_by_external_id(client, auth_header):
    admin = auth_header(roles=["admin"])
    payload = {"external_id": "n1", "title": "T", "url": "http://x", "source": "Mint", "published_at": AS_OF}
    await client.post(NEWS, json=payload, headers=admin)
    await client.post(NEWS, json=payload, headers=admin)  # duplicate
    r = await client.get("/api/v1/market/news", headers=auth_header())
    assert len([n for n in r.json() if n["external_id"] == "n1"]) == 1


@pytest.mark.asyncio
async def test_writes_require_admin_or_service(client, auth_header):
    r = await client.put(INSTR, json={"symbol": "X", "name": "X", "exchange": "NSE"}, headers=auth_header(roles=["user"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get("/api/v1/market/instruments")).status_code == 401
