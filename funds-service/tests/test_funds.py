"""Funds tests: deposit init, signed webhook credit, no double-credit, balance."""
import pytest

from app.services.funds_service import sign_event

DEP = "/api/v1/funds/deposits"
BAL = "/api/v1/funds/balance"
HOOK = "/api/v1/webhooks/funds/payment"
UID = "33333333-3333-3333-3333-333333333333"


async def _deposit(client, auth_header, amount=5000):
    return await client.post(DEP, json={"amount": amount}, headers=auth_header(user_id=UID))


@pytest.mark.asyncio
async def test_deposit_is_pending_not_in_available(client, auth_header):
    r = await _deposit(client, auth_header)
    assert r.status_code == 201 and r.json()["status"] == "pending"
    bal = (await client.get(BAL, headers=auth_header(user_id=UID))).json()
    assert bal["available_balance"] == 0.0 and bal["pending_deposits"] == 5000.0


@pytest.mark.asyncio
async def test_signed_webhook_credits_balance(client, auth_header):
    ref = (await _deposit(client, auth_header)).json()["provider_reference"]
    sig = sign_event(ref, "evt1")
    r = await client.post(
        HOOK,
        json={"provider_reference": ref, "event_id": "evt1", "signature": sig},
        headers=auth_header(roles=["service"]),
    )
    assert r.status_code == 200 and r.json()["status"] == "ledger_posted"
    assert (await client.get(BAL, headers=auth_header(user_id=UID))).json()["available_balance"] == 5000.0


@pytest.mark.asyncio
async def test_bad_signature_rejected(client, auth_header):
    ref = (await _deposit(client, auth_header)).json()["provider_reference"]
    r = await client.post(
        HOOK,
        json={"provider_reference": ref, "event_id": "evt1", "signature": "bad"},
        headers=auth_header(roles=["service"]),
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "PAYMENT_WEBHOOK_SIGNATURE_INVALID"


@pytest.mark.asyncio
async def test_duplicate_webhook_does_not_double_credit(client, auth_header):
    ref = (await _deposit(client, auth_header)).json()["provider_reference"]
    sig = sign_event(ref, "evt1")
    payload = {"provider_reference": ref, "event_id": "evt1", "signature": sig}
    svc = auth_header(roles=["service"])
    await client.post(HOOK, json=payload, headers=svc)
    await client.post(HOOK, json=payload, headers=svc)  # replay
    bal = (await client.get(BAL, headers=auth_header(user_id=UID))).json()
    assert bal["available_balance"] == 5000.0  # credited once


@pytest.mark.asyncio
async def test_webhook_requires_service_role(client, auth_header):
    r = await client.post(HOOK, json={"provider_reference": "x", "event_id": "e", "signature": "s"}, headers=auth_header(roles=["user"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(BAL)).status_code == 401
