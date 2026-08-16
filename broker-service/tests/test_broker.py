"""Broker connection lifecycle tests."""
import pytest

ME = "/api/v1/broker/me"
INIT = "/api/v1/broker/link/initiate"
CB = "/api/v1/broker/link/callback"
HEALTH = "/api/v1/broker/me/health"


@pytest.mark.asyncio
async def test_starts_not_linked(client, auth_header):
    r = await client.get(ME, headers=auth_header())
    assert r.status_code == 200 and r.json()["status"] == "not_linked"


@pytest.mark.asyncio
async def test_full_link_flow(client, auth_header):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000001")
    init = await client.post(INIT, json={"broker": "angelone"}, headers=hdr)
    assert init.status_code == 200 and init.json()["status"] == "linking"
    state = init.json()["state"]
    assert init.json()["login_url"].startswith("https://")

    cb = await client.post(CB, json={"state": state, "auth_code": "code1234"}, headers=hdr)
    assert cb.status_code == 200
    body = cb.json()
    assert body["status"] == "active" and body["external_account_id"]
    assert body["token_expires_at"]


@pytest.mark.asyncio
async def test_callback_rejects_bad_state(client, auth_header):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000002")
    await client.post(INIT, json={}, headers=hdr)
    r = await client.post(CB, json={"state": "wrong", "auth_code": "x"}, headers=hdr)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "BROKER_LINK_STATE_INVALID"


@pytest.mark.asyncio
async def test_health_reflects_active(client, auth_header):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000003")
    init = await client.post(INIT, json={}, headers=hdr)
    await client.post(CB, json={"state": init.json()["state"], "auth_code": "code5678"}, headers=hdr)
    r = await client.get(HEALTH, headers=hdr)
    assert r.json()["healthy"] is True and r.json()["status"] == "active"


@pytest.mark.asyncio
async def test_unlink_revokes(client, auth_header):
    hdr = auth_header(user_id="aaaaaaaa-0000-0000-0000-000000000004")
    init = await client.post(INIT, json={}, headers=hdr)
    await client.post(CB, json={"state": init.json()["state"], "auth_code": "c"}, headers=hdr)
    r = await client.post("/api/v1/broker/unlink", headers=hdr)
    assert r.json()["status"] == "revoked"
    assert (await client.get(HEALTH, headers=hdr)).json()["healthy"] is False


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ME)).status_code == 401
