"""Admin ops tests: audit ingest/search, masking, flags, RBAC."""
import uuid

import pytest

AUDIT = "/api/v1/admin/audit"
SEARCH = "/api/v1/admin/audit/search"
FLAGS = "/api/v1/admin/flags"
UID = str(uuid.uuid4())


async def _record(client, auth_header, **meta):
    payload = {"user_id": UID, "action": "kyc_verified", "resource": "onboarding",
               "source_service": "onboarding-service", "event_metadata": meta}
    return await client.post(AUDIT, json=payload, headers=auth_header(roles=["service"]))


@pytest.mark.asyncio
async def test_record_and_search(client, auth_header):
    await _record(client, auth_header, note="ok")
    r = await client.get(f"{SEARCH}?action=kyc_verified", headers=auth_header(roles=["compliance"]))
    assert r.status_code == 200 and len(r.json()) == 1


@pytest.mark.asyncio
async def test_support_sees_masked_sensitive_fields(client, auth_header):
    await _record(client, auth_header, pan="ABCDE1234F", note="visible")
    r = await client.get(f"{SEARCH}", headers=auth_header(roles=["support"]))
    meta = r.json()[0]["event_metadata"]
    assert meta["pan"] == "***masked***" and meta["note"] == "visible"


@pytest.mark.asyncio
async def test_compliance_sees_unmasked(client, auth_header):
    await _record(client, auth_header, pan="ABCDE1234F")
    r = await client.get(f"{SEARCH}", headers=auth_header(roles=["compliance"]))
    assert r.json()[0]["event_metadata"]["pan"] == "ABCDE1234F"


@pytest.mark.asyncio
async def test_user_timeline(client, auth_header):
    await _record(client, auth_header, note="x")
    r = await client.get(f"/api/v1/admin/users/{UID}/timeline", headers=auth_header(roles=["admin"]))
    assert len(r.json()) == 1


@pytest.mark.asyncio
async def test_flag_upsert_admin_only(client, auth_header):
    r = await client.put(f"{FLAGS}/new_ui", json={"enabled": True, "description": "New UI"}, headers=auth_header(roles=["admin"]))
    assert r.status_code == 200 and r.json()["enabled"] is True
    # support cannot toggle flags
    r = await client.put(f"{FLAGS}/new_ui", json={"enabled": False}, headers=auth_header(roles=["support"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_plain_user_denied(client, auth_header):
    assert (await client.get(FLAGS, headers=auth_header(roles=["user"]))).status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(FLAGS)).status_code == 401
