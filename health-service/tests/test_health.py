"""Financial health scoring tests."""
import pytest

ASSESS = "/api/v1/health/assess"
LATEST = "/api/v1/health/me/latest"

HEALTHY = {
    "monthly_income": 100000, "monthly_expenses": 50000, "total_debt": 0,
    "monthly_debt_payment": 0, "savings": 500000, "emergency_fund": 300000,
    "has_insurance": True, "dependents": 1, "goal_amount": 1200000, "goal_horizon_months": 24,
}
STRESSED = {
    "monthly_income": 50000, "monthly_expenses": 48000, "total_debt": 800000,
    "monthly_debt_payment": 25000, "savings": 0, "emergency_fund": 0,
    "has_insurance": False, "dependents": 3, "goal_amount": 0, "goal_horizon_months": 0,
}


@pytest.mark.asyncio
async def test_healthy_profile_scores_high(client, auth_header):
    r = await client.post(ASSESS, json=HEALTHY, headers=auth_header())
    assert r.status_code == 201
    body = r.json()
    assert body["score"] >= 80 and body["band"] == "excellent"
    assert body["inputs_self_reported"] is True
    assert body["report_version"] == "1.0"


@pytest.mark.asyncio
async def test_stressed_profile_flags_risks(client, auth_header):
    r = await client.post(ASSESS, json=STRESSED, headers=auth_header())
    body = r.json()
    assert body["band"] in ("fair", "needs_attention")
    assert len(body["top_risks"]) >= 1 and len(body["actions"]) >= 1


@pytest.mark.asyncio
async def test_dimensions_present(client, auth_header):
    r = await client.post(ASSESS, json=HEALTHY, headers=auth_header())
    dims = r.json()["dimensions"]
    assert set(dims) == {"cashflow", "emergency_readiness", "debt_burden", "protection", "goal_readiness"}


@pytest.mark.asyncio
async def test_latest_returns_most_recent(client, auth_header):
    hdr = auth_header(user_id="66666666-6666-6666-6666-666666666666")
    await client.post(ASSESS, json=STRESSED, headers=hdr)
    await client.post(ASSESS, json=HEALTHY, headers=hdr)
    assert (await client.get(LATEST, headers=hdr)).json()["band"] == "excellent"


@pytest.mark.asyncio
async def test_latest_404_when_none(client, auth_header):
    r = await client.get(LATEST, headers=auth_header(user_id="77777777-7777-7777-7777-777777777777"))
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "HEALTH_NO_REPORT"


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.post(ASSESS, json=HEALTHY)).status_code == 401
