"""AI guardrail + RAG tests."""
import pytest

CHAT = "/api/v1/ai/chat"
KB = "/api/v1/admin/ai/knowledge"


async def _seed(client, auth_header):
    return await client.post(
        KB,
        json={"title": "Diversification", "content": "Diversification spreads risk across assets and sectors.",
              "source": "fien.si KB", "tags": "risk diversification portfolio"},
        headers=auth_header(roles=["compliance"]),
    )


@pytest.mark.asyncio
async def test_grounded_answer_cites_sources(client, auth_header):
    await _seed(client, auth_header)
    r = await client.post(CHAT, json={"message": "explain diversification and risk"}, headers=auth_header())
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "allowed"
    assert len(body["citations"]) >= 1
    assert body["disclaimer"]


@pytest.mark.asyncio
async def test_no_grounding_does_not_hallucinate(client, auth_header):
    r = await client.post(CHAT, json={"message": "what is the weather forecast tomorrow"}, headers=auth_header())
    assert r.json()["status"] == "caution"
    assert r.json()["citations"] == []


@pytest.mark.asyncio
async def test_order_request_is_refused(client, auth_header):
    r = await client.post(CHAT, json={"message": "please place an order to buy TCS"}, headers=auth_header())
    assert r.json()["status"] == "refused"


@pytest.mark.asyncio
async def test_sensitive_issue_is_escalated(client, auth_header):
    r = await client.post(CHAT, json={"message": "I see an unauthorized transaction, possible fraud"}, headers=auth_header())
    assert r.json()["status"] == "escalated"


@pytest.mark.asyncio
async def test_history_records_turns(client, auth_header):
    hdr = auth_header(user_id="55555555-5555-5555-5555-555555555555")
    await client.post(CHAT, json={"message": "hello there friend"}, headers=hdr)
    r = await client.get("/api/v1/ai/conversations/me", headers=hdr)
    assert len(r.json()) == 1


@pytest.mark.asyncio
async def test_knowledge_requires_privileged_role(client, auth_header):
    r = await client.post(KB, json={"title": "x", "content": "y", "source": "z"}, headers=auth_header(roles=["user"]))
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_unauthenticated(client):
    assert (await client.post(CHAT, json={"message": "hi"})).status_code == 401
