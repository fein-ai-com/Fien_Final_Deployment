"""End-to-end auth flow: register -> login -> me -> refresh-rotation -> logout."""
from __future__ import annotations

import pytest

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
REFRESH = "/api/v1/auth/refresh"
LOGOUT = "/api/v1/auth/logout"
ME = "/api/v1/auth/me"

CREDS = {"email": "alice@example.com", "password": "sup3r-secret-pw"}


async def _register_and_login(client) -> dict:
    r = await client.post(REGISTER, json={**CREDS, "full_name": "Alice"})
    assert r.status_code == 201, r.text
    r = await client.post(LOGIN, json=CREDS)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.asyncio
async def test_register_then_login_returns_token_pair(client):
    tokens = await _register_and_login(client)
    assert tokens["token_type"] == "Bearer"
    assert tokens["access_token"] and tokens["refresh_token"]
    assert tokens["expires_in"] == 900


@pytest.mark.asyncio
async def test_duplicate_email_is_conflict(client):
    await client.post(REGISTER, json=CREDS)
    r = await client.post(REGISTER, json=CREDS)
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "AUTH_EMAIL_TAKEN"
    assert r.json()["error"]["request_id"]  # envelope carries request id


@pytest.mark.asyncio
async def test_wrong_password_is_unauthorized(client):
    await client.post(REGISTER, json=CREDS)
    r = await client.post(LOGIN, json={**CREDS, "password": "wrong-password"})
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_me_requires_bearer_token(client):
    tokens = await _register_and_login(client)
    r = await client.get(ME, headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert r.status_code == 200
    assert r.json()["email"] == CREDS["email"]
    assert r.json()["role"] == "user"

    assert (await client.get(ME)).status_code == 401


@pytest.mark.asyncio
async def test_refresh_rotates_and_old_token_is_revoked(client):
    tokens = await _register_and_login(client)
    old_refresh = tokens["refresh_token"]

    r = await client.post(REFRESH, json={"refresh_token": old_refresh})
    assert r.status_code == 200
    new_refresh = r.json()["refresh_token"]
    assert new_refresh != old_refresh

    # Old refresh token must no longer work (rotation revokes it).
    r = await client.post(REFRESH, json={"refresh_token": old_refresh})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_logout_revokes_session(client):
    tokens = await _register_and_login(client)
    r = await client.post(LOGOUT, json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 204
    r = await client.post(REFRESH, json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 401
