"""Financial brain tests."""
import pytest

MEM = "/api/v1/brain/memories"
SIM = "/api/v1/brain/simulate"
STRESS = "/api/v1/brain/stress-test"


@pytest.mark.asyncio
async def test_memory_crud_and_user_visible(client, auth_header):
    hdr = auth_header(user_id="88888888-8888-8888-8888-888888888888")
    r = await client.post(MEM, json={"kind": "lesson", "text": "Avoid panic selling"}, headers=hdr)
    assert r.status_code == 201
    mid = r.json()["id"]
    assert len((await client.get(MEM, headers=hdr)).json()) == 1
    assert (await client.delete(f"{MEM}/{mid}", headers=hdr)).status_code == 204
    assert (await client.get(MEM, headers=hdr)).json() == []


@pytest.mark.asyncio
async def test_profile_needs_repeated_signal(client, auth_header):
    hdr = auth_header(user_id="99999999-9999-9999-9999-999999999999")
    await client.post(MEM, json={"kind": "behavior", "text": "sold in a dip", "tag": "panic_sell"}, headers=hdr)
    assert (await client.get("/api/v1/brain/profile", headers=hdr)).json()["patterns"] == []
    await client.post(MEM, json={"kind": "behavior", "text": "sold again", "tag": "panic_sell"}, headers=hdr)
    assert "panic_sell" in (await client.get("/api/v1/brain/profile", headers=hdr)).json()["patterns"]


@pytest.mark.asyncio
async def test_simulate_recommends_repay_when_debt_costlier(client, auth_header):
    r = await client.post(SIM, json={"amount": 100000, "annual_return_pct": 8, "debt_interest_pct": 14, "horizon_years": 5}, headers=auth_header())
    body = r.json()
    assert "Repaying debt" in body["recommendation"]
    assert body["invest_future_value"] > 100000 and body["disclaimer"]


@pytest.mark.asyncio
async def test_stress_test_severity(client, auth_header):
    r = await client.post(STRESS, json={"monthly_expenses": 50000, "liquid_savings": 50000, "scenario": "income_loss"}, headers=auth_header())
    body = r.json()
    assert body["months_survivable"] == 1.0 and body["severity"] == "high"
    assert len(body["action_plan"]) >= 1


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(MEM)).status_code == 401
