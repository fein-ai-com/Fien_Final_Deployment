"""Retrieval fixes + LLM generation path (OpenAI mocked, no network)."""
import pytest

from app.services import llm
from app.services.llm import LLMAnswer

CHAT = "/api/v1/ai/chat"
KB = "/api/v1/admin/ai/knowledge"

DOCS = [
    {"title": "Emergency fund", "content": "Keep 6 months of expenses in liquid savings. It protects you from selling investments in a crisis.",
     "source": "fien.si KB", "tags": "emergency savings liquidity"},
    {"title": "Diversification", "content": "Diversification spreads risk across assets and sectors.",
     "source": "fien.si KB", "tags": "risk diversification portfolio"},
]


async def _seed(client, auth_header):
    for d in DOCS:
        await client.post(KB, json=d, headers=auth_header(roles=["compliance"]))


def _fake_llm(monkeypatch, answer):
    calls = []

    async def fake_generate(question, sources, history):
        calls.append({"question": question, "sources": sources, "history": history})
        return answer(sources) if callable(answer) else answer

    monkeypatch.setattr(llm, "is_configured", lambda: True)
    monkeypatch.setattr(llm, "generate", fake_generate)
    return calls


@pytest.mark.asyncio
async def test_punctuation_does_not_break_retrieval(client, auth_header):
    await _seed(client, auth_header)
    r = await client.post(CHAT, json={"message": "What is an emergency fund?"}, headers=auth_header())
    body = r.json()
    assert body["status"] == "allowed"
    assert body["citations"][0]["title"] == "Emergency fund"  # best match ranked first


@pytest.mark.asyncio
async def test_llm_grounded_answer_cites_used_sources(client, auth_header, monkeypatch):
    await _seed(client, auth_header)
    calls = _fake_llm(monkeypatch, LLMAnswer("Keep 6 months of expenses aside [1].", [1], True))
    r = await client.post(CHAT, json={"message": "how big should my emergency fund be?"}, headers=auth_header())
    body = r.json()
    assert body["status"] == "allowed"
    assert body["response"] == "Keep 6 months of expenses aside [1]."
    assert [c["title"] for c in body["citations"]] == [calls[0]["sources"][0][0]]


@pytest.mark.asyncio
async def test_llm_general_answer_is_caution(client, auth_header, monkeypatch):
    _fake_llm(monkeypatch, LLMAnswer("Generally, an index fund tracks a market index.", [], False))
    r = await client.post(CHAT, json={"message": "what is an index fund"}, headers=auth_header())
    body = r.json()
    assert body["status"] == "caution"
    assert body["citations"] == []


@pytest.mark.asyncio
async def test_llm_failure_falls_back_to_retrieval(client, auth_header, monkeypatch):
    await _seed(client, auth_header)
    _fake_llm(monkeypatch, None)
    r = await client.post(CHAT, json={"message": "explain diversification"}, headers=auth_header())
    body = r.json()
    assert body["status"] == "allowed"
    assert body["response"].startswith("Here's what fien.si's verified sources say")


@pytest.mark.asyncio
async def test_policy_gate_never_reaches_llm(client, auth_header, monkeypatch):
    calls = _fake_llm(monkeypatch, LLMAnswer("should not be used", [], False))
    r = await client.post(CHAT, json={"message": "place an order for TCS now"}, headers=auth_header())
    assert r.json()["status"] == "refused"
    assert calls == []


@pytest.mark.asyncio
async def test_follow_up_gets_conversation_history(client, auth_header, monkeypatch):
    calls = _fake_llm(monkeypatch, LLMAnswer("An answer.", [], False))
    hdr = auth_header(user_id="66666666-6666-6666-6666-666666666666")
    await client.post(CHAT, json={"message": "what is a SIP"}, headers=hdr)
    await client.post(CHAT, json={"message": "how often should I do it"}, headers=hdr)
    assert calls[1]["history"] == [("what is a SIP", "An answer.")]


def test_blank_api_key_counts_as_unset(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setenv("OPENAI_API_KEY", "  ")
    assert Settings().openai_api_key is None
