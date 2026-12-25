"""Live Zerodha orders: placement, idempotency, rejections, order book, cancel."""
import pytest

INIT = "/api/v1/broker/link/initiate"
CB = "/api/v1/broker/link/callback"
ORDERS = "/api/v1/broker/orders"


async def _link(client, hdr):
    init = await client.post(INIT, json={}, headers=hdr)
    r = await client.post(CB, json={"state": init.json()["state"], "auth_code": "reqtok1"}, headers=hdr)
    assert r.status_code == 200, r.text


def _h(hdr, key):
    return {**hdr, "Idempotency-Key": key}


BUY_INFY = {"exchange": "NSE", "symbol": "infy", "side": "BUY", "quantity": 2, "order_type": "MARKET"}


@pytest.mark.asyncio
async def test_market_buy_is_sent_as_delivery_with_market_protection(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000001")
    await _link(client, hdr)
    r = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k1"))
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["status"] == "placed" and body["broker_order_id"] == "250000000000001"
    assert (body["symbol"], body["product"]) == ("INFY", "CNC")
    sent = fake_kite.orders[0]
    assert sent["tradingsymbol"] == "INFY" and sent["exchange"] == "NSE"
    assert sent["transaction_type"] == "BUY" and sent["quantity"] == "2"
    assert sent["product"] == "CNC" and sent["validity"] == "DAY" and sent["order_type"] == "MARKET"
    assert sent["market_protection"] == "-1" and "price" not in sent
    assert sent["tag"] == "fiensi"


@pytest.mark.asyncio
async def test_limit_sell_sends_price(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000002")
    await _link(client, hdr)
    r = await client.post(ORDERS, json={"exchange": "BSE", "symbol": "M&M", "side": "SELL", "quantity": 1,
                                        "order_type": "LIMIT", "price": 2999.5}, headers=_h(hdr, "k2"))
    assert r.status_code == 201, r.text
    sent = fake_kite.orders[0]
    assert sent["order_type"] == "LIMIT" and sent["price"] == "2999.50" and "market_protection" not in sent
    assert sent["exchange"] == "BSE" and sent["tradingsymbol"] == "M&M"


@pytest.mark.asyncio
async def test_same_idempotency_key_never_sends_twice(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000003")
    await _link(client, hdr)
    a = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "same"))
    b = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "same"))
    assert a.status_code == b.status_code == 201
    assert a.json()["id"] == b.json()["id"]
    assert len(fake_kite.orders) == 1


@pytest.mark.asyncio
async def test_idempotency_key_required(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000004")
    await _link(client, hdr)
    r = await client.post(ORDERS, json=BUY_INFY, headers=hdr)
    assert r.status_code == 400 and r.json()["error"]["code"] == "IDEMPOTENCY_KEY_REQUIRED"
    assert not fake_kite.orders


@pytest.mark.asyncio
@pytest.mark.parametrize("bad", [
    {"order_type": "LIMIT"},                 # limit without price
    {"quantity": 0},
    {"exchange": "NFO"},                     # derivatives not offered
    {"symbol": "INFY; DROP"},
    {"side": "SHORT"},
])
async def test_invalid_tickets_are_refused_before_zerodha(client, auth_header, fake_kite, bad):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000005")
    await _link(client, hdr)
    r = await client.post(ORDERS, json={**BUY_INFY, **bad}, headers=_h(hdr, "bad"))
    assert r.status_code == 422, r.text
    assert not fake_kite.orders


@pytest.mark.asyncio
async def test_zerodha_rejection_is_reported_and_recorded(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000006")
    await _link(client, hdr)
    fake_kite.reject_order = ("MarginException", "Insufficient funds. Required margin is 3000.00")
    r = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k6"))
    assert r.status_code == 422 and r.json()["error"]["code"] == "BROKER_ORDER_REJECTED"
    assert "Insufficient funds" in r.json()["error"]["message"]
    again = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k6"))  # same key: recorded result
    assert again.json()["status"] == "rejected"


@pytest.mark.asyncio
async def test_network_failure_is_unconfirmed_and_not_resent(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000007")
    await _link(client, hdr)
    fake_kite.fail_network = True
    r = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k7"))
    assert r.status_code == 502 and r.json()["error"]["code"] == "BROKER_ORDER_UNCONFIRMED"
    fake_kite.fail_network = False
    retry = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k7"))
    assert retry.json()["status"] == "unknown"   # the retry did not place a second order
    assert not fake_kite.orders


@pytest.mark.asyncio
async def test_order_needs_a_linked_account(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000008")
    r = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k8"))
    assert r.status_code == 409 and r.json()["error"]["code"] == "BROKER_NOT_LINKED"


@pytest.mark.asyncio
async def test_expired_session_on_order(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000009")
    await _link(client, hdr)
    fake_kite.valid_tokens.clear()
    r = await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "k9"))
    assert r.status_code == 409 and r.json()["error"]["code"] == "BROKER_SESSION_EXPIRED"
    assert not fake_kite.orders


@pytest.mark.asyncio
async def test_order_book_and_cancel(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000010")
    await _link(client, hdr)
    await client.post(ORDERS, json=BUY_INFY, headers=_h(hdr, "a"))
    await client.post(ORDERS, json={**BUY_INFY, "symbol": "TCS"}, headers=_h(hdr, "b"))
    book = (await client.get(ORDERS, headers=hdr)).json()
    assert [o["symbol"] for o in book] == ["TCS", "INFY"]  # newest first
    assert all(o["cancellable"] for o in book)
    oid = book[1]["order_id"]
    r = await client.delete(f"{ORDERS}/{oid}", headers=hdr)
    assert r.status_code == 200 and r.json()["status"] == "cancel_requested"
    book = (await client.get(ORDERS, headers=hdr)).json()
    infy = next(o for o in book if o["order_id"] == oid)
    assert infy["status"] == "CANCELLED" and infy["cancellable"] is False
    again = await client.delete(f"{ORDERS}/{oid}", headers=hdr)
    assert again.status_code == 422 and again.json()["error"]["code"] == "BROKER_ORDER_REJECTED"


@pytest.mark.asyncio
async def test_cancel_rejects_non_numeric_id(client, auth_header, fake_kite):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000011")
    await _link(client, hdr)
    r = await client.delete(f"{ORDERS}/../session", headers=hdr)
    assert r.status_code in (400, 404)


@pytest.mark.asyncio
async def test_orders_unauthenticated(client):
    assert (await client.post(ORDERS, json=BUY_INFY)).status_code == 401
    assert (await client.get(ORDERS)).status_code == 401
