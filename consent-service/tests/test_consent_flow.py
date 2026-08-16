"""Consent flow: publish policy -> grant -> state -> versioning -> withdraw."""
from __future__ import annotations

import uuid

import pytest

POLICIES = "/api/v1/admin/consent/policies"
DECISIONS = "/api/v1/consent/me/decisions"
STATE = "/api/v1/consent/me"


async def _publish(client, auth_header, purpose="marketing", required=False):
    return await client.post(
        POLICIES,
        json={"purpose": purpose, "text": f"{purpose} policy text", "required": required},
        headers=auth_header(roles=["admin"]),
    )


@pytest.mark.asyncio
async def test_publish_requires_admin_or_compliance(client, auth_header):
    r = await _publish(client, auth_header)
    assert r.status_code == 201 and r.json()["version"] == 1

    # plain user is rejected
    r = await client.post(
        POLICIES,
        json={"purpose": "marketing", "text": "x"},
        headers=auth_header(roles=["user"]),
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_publishing_new_version_increments_and_activates(client, auth_header):
    await _publish(client, auth_header)
    r = await _publish(client, auth_header)
    assert r.json()["version"] == 2 and r.json()["is_active"] is True

    r = await client.get("/api/v1/consent/policies/marketing")
    assert r.json()["version"] == 2  # only newest is active


@pytest.mark.asyncio
async def test_grant_then_state_reflects_consent(client, auth_header):
    await _publish(client, auth_header)
    uid = str(uuid.uuid4())
    hdr = auth_header(roles=["user"], user_id=uid)

    r = await client.post(DECISIONS, json={"purpose": "marketing", "action": "granted"}, headers=hdr)
    assert r.status_code == 201

    state = {s["purpose"]: s for s in (await client.get(STATE, headers=hdr)).json()}
    assert state["marketing"]["granted"] is True
    assert state["marketing"]["up_to_date"] is True
    assert state["privacy_policy"]["granted"] is False  # untouched purpose


@pytest.mark.asyncio
async def test_new_policy_version_makes_consent_stale(client, auth_header):
    await _publish(client, auth_header)
    uid = str(uuid.uuid4())
    hdr = auth_header(roles=["user"], user_id=uid)
    await client.post(DECISIONS, json={"purpose": "marketing", "action": "granted"}, headers=hdr)

    await _publish(client, auth_header)  # v2 published after user's v1 grant
    state = {s["purpose"]: s for s in (await client.get(STATE, headers=hdr)).json()}
    assert state["marketing"]["granted"] is True
    assert state["marketing"]["up_to_date"] is False  # consented to old version


@pytest.mark.asyncio
async def test_withdraw_revokes_consent(client, auth_header):
    await _publish(client, auth_header)
    uid = str(uuid.uuid4())
    hdr = auth_header(roles=["user"], user_id=uid)
    await client.post(DECISIONS, json={"purpose": "marketing", "action": "granted"}, headers=hdr)
    await client.post(DECISIONS, json={"purpose": "marketing", "action": "withdrawn"}, headers=hdr)

    state = {s["purpose"]: s for s in (await client.get(STATE, headers=hdr)).json()}
    assert state["marketing"]["granted"] is False

    history = (await client.get("/api/v1/consent/me/history", headers=hdr)).json()
    assert len(history) == 2  # append-only: both events retained


@pytest.mark.asyncio
async def test_decision_without_policy_is_404(client, auth_header):
    hdr = auth_header(roles=["user"])
    r = await client.post(DECISIONS, json={"purpose": "ai_processing", "action": "granted"}, headers=hdr)
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "CONSENT_POLICY_NOT_FOUND"


@pytest.mark.asyncio
async def test_unauthenticated_is_401(client):
    assert (await client.get(STATE)).status_code == 401
