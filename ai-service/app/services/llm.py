"""Minimal OpenAI Chat Completions client for grounded answer generation.

Uses httpx directly (no SDK dependency). Any failure — no key, network error,
rate limit, malformed output — returns None so the caller can fall back to the
deterministic retrieval answer instead of erroring the chat.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass

import httpx

from app.core.config import get_settings

logger = logging.getLogger("ai.llm")

SYSTEM_PROMPT = """You are the fien.si assistant, an educational guide to personal finance and \
investing for retail investors in India (INR, NSE/BSE, SEBI-regulated products).

Rules you must always follow:
- Educate; never give personalised buy/sell/hold calls on specific securities, never promise \
or imply guaranteed returns, and never claim to place or execute orders.
- Prefer the numbered SOURCES provided. When you use one, cite it inline like [1] or [2].
- If the sources don't cover the question you may give brief, widely accepted general \
financial education, but say clearly that it isn't from fien.si's verified sources.
- If the question is outside personal finance and investing, politely say it's outside \
what you can help with.
- Never invent statistics, prices, dates, product names or regulations.
- Be concise: at most about 180 words, plain text, short paragraphs or "- " bullet points.

Reply ONLY with a JSON object of this shape:
{"answer": "<your reply>", "used_sources": [<numbers of the sources you cited>], \
"grounded": <true if the answer is based on the sources, false otherwise>}"""


@dataclass
class LLMAnswer:
    text: str
    used_sources: list[int]
    grounded: bool


def is_configured() -> bool:
    return get_settings().openai_api_key is not None


async def generate(
    question: str,
    sources: list[tuple[str, str]],
    history: list[tuple[str, str]],
) -> LLMAnswer | None:
    """Ask the model to answer `question` using numbered `sources` (title, content).

    `history` is prior (user prompt, assistant reply) pairs, oldest first.
    """
    settings = get_settings()
    if settings.openai_api_key is None:
        return None

    source_block = (
        "\n\n".join(f"[{i}] {title}\n{content}" for i, (title, content) in enumerate(sources, 1))
        or "(no matching sources in the knowledge base)"
    )
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for prompt, reply in history:
        messages.append({"role": "user", "content": prompt})
        messages.append({"role": "assistant", "content": reply})
    messages.append(
        {"role": "user", "content": f"SOURCES:\n{source_block}\n\nQUESTION:\n{question}"}
    )

    try:
        async with httpx.AsyncClient(timeout=settings.openai_timeout_seconds) as client:
            r = await client.post(
                f"{settings.openai_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key.get_secret_value()}"},
                json={
                    "model": settings.openai_model,
                    "messages": messages,
                    "response_format": {"type": "json_object"},
                    # Generous: reasoning models spend part of this budget thinking.
                    "max_completion_tokens": 4000,
                },
            )
        if r.status_code != 200:
            logger.warning(
                "llm.http_error",
                extra={"status": r.status_code, "body": r.text[:300]},
            )
            return None
        content = r.json()["choices"][0]["message"]["content"] or ""
        data = json.loads(content)
        text = str(data.get("answer", "")).strip()
        if not text:
            return None
        used = [
            int(n) for n in data.get("used_sources", [])
            if isinstance(n, int | float | str) and str(n).isdigit() and 1 <= int(n) <= len(sources)
        ]
        return LLMAnswer(text=text, used_sources=used, grounded=bool(data.get("grounded")) and bool(used))
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
        logger.warning("llm.failed", extra={"error": type(exc).__name__})
        return None
