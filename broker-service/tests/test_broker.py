"""Zerodha (Kite Connect) link lifecycle, against an in-process fake Kite API."""
import datetime as dt
from urllib.parse import parse_qs, urlparse

import pytest

from app.core.config import get_settings
from app.services import kite

ME = "/api/v1/broker/me"
INIT = "/api/v1/broker/link/initiate"
CB = "/api/v1/broker/link/callback"
HEALTH = "/api/v1/broker/me/health"
HOLDINGS = "/api/v1/broker/me/holdings"
FUNDS = "/api/v1/broker/me/funds"
UNLINK = "/api/v1/broker/unlink"


async def _link(client, hdr, request_token="reqtok1"):
    init = await client.post(INIT, json={}, headers=hdr)
    assert init.status_code == 200, init.text
    return await client.post(CB, json={"state": init.json()["state"], "auth_code": request_token}, headers=hdr)


@pytest.mark.asyncio
async def test_starts_not_linked(client, auth_header):
    r = await client.get(ME, headers=auth_header())
    assert r.status_code == 200 and r.json()["status"] == "not_linked"
    assert r.json()["broker"] == "zerodha"


@pytest.mark.asyncio
async def test_initiate_returns_kite_login_url_with_state(client, auth_header):
    r = await client.post(INIT, json={"broker": "zerodha"}, headers=auth_header())
    body = r.json()
    assert r.status_code == 200 and body["status"] == "linking"
    url = urlparse(body["login_url"])
    assert (url.scheme, url.netloc, url.path) == ("https", "kite.zerodha.com", "/connect/login")
    q = parse_qs(url.query)
    assert q["api_key"] == ["testkey123"] and q["v"] == ["3"]
    # state comes back to our redirect URL via redirect_params
    assert parse_qs(q["redirect_params"][0])["state"] == [body["state"]]


@pytest.mark.asyncio
async def test_full_link_flow_exchanges_token_and_hides_it(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000001")
    cb = await _link(client, hdr)
    assert cb.status_code == 200, cb.text
    body = cb.json()
    assert body["status"] == "active"
    assert body["external_account_id"] == "AB1234" and body["account_name"] == "Asha Rao"
    assert body["token_expires_at"]
    assert ("POST", "/session/token") in fake_kite.calls
    # The access token never appears in any API response.
    assert "acc_reqtok1" not in cb.text
    assert "acc_reqtok1" not in (await client.get(ME, headers=hdr)).text


@pytest.mark.asyncio
async def test_rejected_login_marks_error(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000002")
    fake_kite.reject_login = "Token is invalid or has expired."
    cb = await _link(client, hdr)
    assert cb.status_code == 400 and cb.json()["error"]["code"] == "BROKER_LINK_FAILED"
    me = (await client.get(ME, headers=hdr)).json()
    assert me["status"] == "error" and "invalid" in me["last_error"]


@pytest.mark.asyncio
async def test_callback_rejects_bad_state(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000003")
    await client.post(INIT, json={}, headers=hdr)
    r = await client.post(CB, json={"state": "wrong", "auth_code": "x"}, headers=hdr)
    assert r.status_code == 400 and r.json()["error"]["code"] == "BROKER_LINK_STATE_INVALID"
    assert ("POST", "/session/token") not in fake_kite.calls  # never exchanged


@pytest.mark.asyncio
async def test_holdings_and_funds_come_from_kite(client, auth_header):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000004")
    await _link(client, hdr)
    h = (await client.get(HOLDINGS, headers=hdr)).json()
    assert h == [{"symbol": "INFY", "exchange": "NSE", "quantity": 6, "average_price": 1400.0,
                  "last_price": 1500.0, "pnl": 600.0, "day_change_percentage": 1.2}]
    f = (await client.get(FUNDS, headers=hdr)).json()
    assert f == {"available_cash": 30000.0, "net": 25000.5, "used_margin": 4999.5}


@pytest.mark.asyncio
async def test_health_checks_session_with_kite_and_detects_expiry(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000005")
    await _link(client, hdr)
    r = (await client.get(HEALTH, headers=hdr)).json()
    assert r["healthy"] is True and r["status"] == "active"
    fake_kite.valid_tokens.clear()  # Zerodha ended the session (e.g. 6 AM reset)
    r = (await client.get(HEALTH, headers=hdr)).json()
    assert r["healthy"] is False and r["status"] == "expired"
    assert (await client.get(HOLDINGS, headers=hdr)).json()["error"]["code"] == "BROKER_NOT_LINKED"


@pytest.mark.asyncio
async def test_expired_session_on_data_call(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000006")
    await _link(client, hdr)
    fake_kite.valid_tokens.clear()
    r = await client.get(FUNDS, headers=hdr)
    assert r.status_code == 409 and r.json()["error"]["code"] == "BROKER_SESSION_EXPIRED"
    assert (await client.get(ME, headers=hdr)).json()["status"] == "expired"


@pytest.mark.asyncio
async def test_unlink_invalidates_session_at_kite(client, auth_header, fake_kite):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000007")
    await _link(client, hdr)
    r = await client.post(UNLINK, headers=hdr)
    assert r.json()["status"] == "revoked"
    assert ("DELETE", "/session/token") in fake_kite.calls and not fake_kite.valid_tokens
    assert (await client.get(HEALTH, headers=hdr)).json()["healthy"] is False


@pytest.mark.asyncio
async def test_not_configured(client, auth_header, monkeypatch):
    monkeypatch.setattr(get_settings(), "kite_api_key", None)
    r = await client.post(INIT, json={}, headers=auth_header())
    assert r.status_code == 503 and r.json()["error"]["code"] == "BROKER_NOT_CONFIGURED"


@pytest.mark.asyncio
async def test_unsupported_broker(client, auth_header):
    r = await client.post(INIT, json={"broker": "angelone"}, headers=auth_header())
    assert r.status_code == 400 and r.json()["error"]["code"] == "BROKER_UNSUPPORTED"


def test_session_expiry_is_next_6am_ist():
    ist = kite.IST
    before = dt.datetime(2026, 11, 29, 5, 0, tzinfo=ist)
    after = dt.datetime(2026, 11, 29, 9, 0, tzinfo=ist)
    assert kite.session_expiry(before).astimezone(ist) == dt.datetime(2026, 11, 29, 6, 0, tzinfo=ist)
    assert kite.session_expiry(after).astimezone(ist) == dt.datetime(2026, 11, 30, 6, 0, tzinfo=ist)


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ME)).status_code == 401
    assert (await client.get(HOLDINGS)).status_code == 401
