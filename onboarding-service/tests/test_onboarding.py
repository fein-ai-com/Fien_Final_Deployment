"""Onboarding state-machine tests."""
import uuid

import pytest

ME = "/api/v1/onboarding/me"
ADV = "/api/v1/onboarding/me/advance"
KYC = "/api/v1/onboarding/me/kyc"


@pytest.mark.asyncio
async def test_starts_at_profile(client, auth_header):
    r = await client.get(ME, headers=auth_header())
    assert r.status_code == 200
    assert r.json()["current_step"] == "profile"
    assert r.json()["kyc_status"] == "not_started"


@pytest.mark.asyncio
async def test_advance_walks_steps(client, auth_header):
    hdr = auth_header()
    assert (await client.post(ADV, headers=hdr)).json()["current_step"] == "consent_check"
    assert (await client.post(ADV, headers=hdr)).json()["current_step"] == "kyc"


@pytest.mark.asyncio
async def test_cannot_pass_kyc_until_verified(client, auth_header):
    hdr = auth_header()
    await client.post(ADV, headers=hdr)  # consent_check
    await client.post(ADV, headers=hdr)  # kyc
    r = await client.post(ADV, headers=hdr)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ONBOARDING_KYC_NOT_VERIFIED"


@pytest.mark.asyncio
async def test_kyc_submit_sets_pending(client, auth_header):
    r = await client.post(KYC, json={"reference": "prov_123"}, headers=auth_header())
    assert r.status_code == 202
    assert r.json()["kyc_status"] == "pending"


@pytest.mark.asyncio
async def test_admin_can_verify_then_user_advances_past_kyc(client, auth_header):
    uid = str(uuid.uuid4())
    user = auth_header(user_id=uid)
    await client.post(ADV, headers=user)  # consent_check
    await client.post(ADV, headers=user)  # kyc
    await client.post(KYC, json={"reference": "p"}, headers=user)

    r = await client.post(
        f"/api/v1/admin/onboarding/users/{uid}/kyc",
        json={"status": "verified"},
        headers=auth_header(roles=["compliance"]),
    )
    assert r.status_code == 200 and r.json()["kyc_status"] == "verified"
    assert (await client.post(ADV, headers=user)).json()["current_step"] == "broker_link"


@pytest.mark.asyncio
async def test_admin_route_requires_role(client, auth_header):
    r = await client.post(
        f"/api/v1/admin/onboarding/users/{uuid.uuid4()}/kyc",
        json={"status": "verified"},
        headers=auth_header(roles=["user"]),
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ME)).status_code == 401
