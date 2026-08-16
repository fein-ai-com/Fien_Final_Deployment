"""Demo paper-trading tests."""
import pytest

ACCT = "/api/v1/demo/account"
ORDERS = "/api/v1/demo/orders"
HOLD = "/api/v1/demo/holdings"


@pytest.mark.asyncio
async def test_new_account_has_starting_cash(client, auth_header):
    r = await client.get(ACCT, headers=auth_header())
    assert r.json()["cash_balance"] == 100000.0


@pytest.mark.asyncio
async def test_buy_reduces_cash_and_creates_holding(client, auth_header):
    hdr = auth_header()
    r = await client.post(ORDERS, json={"symbol": "tcs", "side": "buy", "quantity": 10, "price": 100}, headers=hdr)
    assert r.status_code == 201 and r.json()["status"] == "filled"
    assert (await client.get(ACCT, headers=hdr)).json()["cash_balance"] == 99000.0
    holdings = (await client.get(HOLD, headers=hdr)).json()
    assert holdings[0]["symbol"] == "TCS" and holdings[0]["quantity"] == 10


@pytest.mark.asyncio
async def test_buy_beyond_cash_is_rejected(client, auth_header):
    r = await client.post(ORDERS, json={"symbol": "X", "side": "buy", "quantity": 100, "price": 5000}, headers=auth_header())
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "DEMO_INSUFFICIENT_CASH"


@pytest.mark.asyncio
async def test_sell_more_than_held_is_rejected(client, auth_header):
    r = await client.post(ORDERS, json={"symbol": "X", "side": "sell", "quantity": 1, "price": 10}, headers=auth_header())
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "DEMO_INSUFFICIENT_HOLDING"


@pytest.mark.asyncio
async def test_avg_price_weighted_on_multiple_buys(client, auth_header):
    hdr = auth_header()
    await client.post(ORDERS, json={"symbol": "A", "side": "buy", "quantity": 10, "price": 100}, headers=hdr)
    await client.post(ORDERS, json={"symbol": "A", "side": "buy", "quantity": 10, "price": 200}, headers=hdr)
    h = (await client.get(HOLD, headers=hdr)).json()[0]
    assert h["quantity"] == 20 and h["avg_price"] == 150.0


@pytest.mark.asyncio
async def test_reset_restores_cash_and_clears_holdings(client, auth_header):
    hdr = auth_header()
    await client.post(ORDERS, json={"symbol": "A", "side": "buy", "quantity": 1, "price": 100}, headers=hdr)
    await client.post("/api/v1/demo/reset", headers=hdr)
    assert (await client.get(ACCT, headers=hdr)).json()["cash_balance"] == 100000.0
    assert (await client.get(HOLD, headers=hdr)).json() == []


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ACCT)).status_code == 401
