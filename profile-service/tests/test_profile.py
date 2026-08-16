"""Profile tests."""
import pytest

ME = "/api/v1/profile/me"


@pytest.mark.asyncio
async def test_defaults_on_first_read(client, auth_header):
    r = await client.get(ME, headers=auth_header())
    assert r.status_code == 200
    body = r.json()
    assert body["risk_profile"] == "moderate"
    assert body["base_currency"] == "INR"
    assert body["communication_prefs"]["marketing"] is False


@pytest.mark.asyncio
async def test_partial_update_preserves_other_fields(client, auth_header):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000001")
    await client.put(ME, json={"risk_profile": "aggressive"}, headers=hdr)
    r = await client.put(ME, json={"display_name": "Ada"}, headers=hdr)
    body = r.json()
    assert body["risk_profile"] == "aggressive"  # preserved
    assert body["display_name"] == "Ada"


@pytest.mark.asyncio
async def test_set_goals_and_comms(client, auth_header):
    hdr = auth_header(user_id="bbbbbbbb-0000-0000-0000-000000000002")
    r = await client.put(ME, json={
        "goals": [{"name": "House", "target_amount": 5000000, "horizon_months": 120}],
        "communication_prefs": {"email": True, "push": False, "marketing": True},
    }, headers=hdr)
    body = r.json()
    assert body["goals"][0]["name"] == "House"
    assert body["communication_prefs"]["push"] is False


@pytest.mark.asyncio
async def test_invalid_goal_rejected(client, auth_header):
    r = await client.put(ME, json={"goals": [{"name": "x", "target_amount": -1, "horizon_months": 12}]}, headers=auth_header())
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.get(ME)).status_code == 401
