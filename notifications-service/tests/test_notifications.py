"""Notification tests."""
import uuid

import pytest

DISPATCH = "/api/v1/notifications/dispatch"
ME = "/api/v1/notifications/me"
UID = str(uuid.uuid4())


async def _send(client, auth_header, template="welcome", context=None, channel="in_app"):
    return await client.post(
        DISPATCH,
        json={"user_id": UID, "template": template, "context": context or {"name": "Ada"}, "channel": channel},
        headers=auth_header(roles=["service"]),
    )


@pytest.mark.asyncio
async def test_dispatch_renders_template(client, auth_header):
    r = await _send(client, auth_header)
    assert r.status_code == 201
    assert r.json()["title"] == "Welcome to fien.si"
    assert "Ada" in r.json()["body"]
    assert r.json()["status"] == "delivered"  # in_app delivered immediately


@pytest.mark.asyncio
async def test_unknown_template_rejected(client, auth_header):
    r = await _send(client, auth_header, template="nope")
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "NOTIF_UNKNOWN_TEMPLATE"


@pytest.mark.asyncio
async def test_missing_context_rejected(client, auth_header):
    r = await _send(client, auth_header, template="order_filled", context={"side": "buy"})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "NOTIF_MISSING_CONTEXT"


@pytest.mark.asyncio
async def test_list_and_unread_count(client, auth_header):
    await _send(client, auth_header)
    await _send(client, auth_header)
    user = auth_header(user_id=UID)
    assert len((await client.get(ME, headers=user)).json()) == 2
    assert (await client.get(f"{ME}/unread-count", headers=user)).json()["unread"] == 2


@pytest.mark.asyncio
async def test_mark_read_and_read_all(client, auth_header):
    await _send(client, auth_header)
    n2 = (await _send(client, auth_header)).json()["id"]
    user = auth_header(user_id=UID)
    await client.post(f"{ME}/read/{n2}", headers=user)
    assert (await client.get(f"{ME}/unread-count", headers=user)).json()["unread"] == 1
    await client.post(f"{ME}/read-all", headers=user)
    assert (await client.get(f"{ME}/unread-count", headers=user)).json()["unread"] == 0


@pytest.mark.asyncio
async def test_dispatch_requires_service_role(client, auth_header):
    r = await client.post(DISPATCH, json={"user_id": UID, "template": "welcome", "context": {"name": "x"}}, headers=auth_header(roles=["user"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ME)).status_code == 401
