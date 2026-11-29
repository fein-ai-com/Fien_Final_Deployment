"""Guarded RAG pipeline: classify -> policy -> retrieve -> generate -> safety -> audit.

Policy gates always run first and never reach the model. With an OpenAI key
configured, answers are generated from the retrieved documents and cite them;
without one (or if the API call fails) the generator only restates retrieved
documents and, with none, declines rather than inventing facts."""
from __future__ import annotations

import logging
import re
import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import ChatTurn, KnowledgeDoc, ResponseStatus
from app.services import llm

logger = logging.getLogger("ai.audit")

DISCLAIMER = "Educational information only, not personalized financial advice."

# Policy gates (ai_assistant_rag_spec: forbidden/gated behavior).
_REFUSE_TERMS = ("place an order", "buy now", "execute trade", "guaranteed return", "sure profit")
_ESCALATE_TERMS = ("complaint", "fraud", "lawsuit", "hacked", "unauthorized transaction")

_STOPWORDS = frozenset(
    "the and for are but not you your yours with what when where which who whom why how "
    "this that these those there their them they then than from into onto about over under "
    "can could should would will shall may might must does did doing done have has had "
    "was were been being its it's also just only very more most some any all each every "
    "much many such own same other tell explain give show please want need know like "
    "get got make let help mean means is an a of to in on at by or as be do me my i".split()
)


def _excerpt(text: str, limit: int = 280) -> str:
    """First sentence(s) of a document, cut at a sentence or word boundary."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = cut.rfind(". ")
    return cut[: end + 1] if end > limit // 2 else cut.rsplit(" ", 1)[0] + "…"


class AIService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def add_doc(self, data: dict) -> KnowledgeDoc:
        row = KnowledgeDoc(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def _retrieve(self, query: str, limit: int = 3) -> list[KnowledgeDoc]:
        # Strip punctuation ("fund?" -> "fund") and filler words; keep 3-letter
        # finance terms like SIP, ETF, EMI, PPF, NPS.
        terms = list(dict.fromkeys(
            t for t in re.findall(r"[a-z0-9]+", query.lower())
            if len(t) >= 3 and t not in _STOPWORDS
        ))
        if not terms:
            return []
        conds = []
        for t in terms:
            like = f"%{t}%"
            conds.append(KnowledgeDoc.content.ilike(like))
            conds.append(KnowledgeDoc.tags.ilike(like))
            conds.append(KnowledgeDoc.title.ilike(like))
        rows = await self._db.execute(select(KnowledgeDoc).where(or_(*conds)).limit(50))

        # Rank candidates: a term in the title beats tags beats body text.
        def score(d: KnowledgeDoc) -> int:
            title, tags, body = d.title.lower(), (d.tags or "").lower(), d.content.lower()
            return sum(3 * (t in title) + 2 * (t in tags) + (t in body) for t in terms)

        scored = sorted(((score(d), d) for d in rows.scalars().all()), key=lambda x: x[0], reverse=True)
        if not scored:
            return []
        # Drop weak incidental matches (e.g. one shared word in the body).
        floor = max(1, scored[0][0] // 2)
        return [d for s, d in scored if s >= floor][:limit]

    async def _recent_turns(self, user_id: uuid.UUID, n: int = 3) -> list[tuple[str, str]]:
        """Last few answered turns (oldest first) so follow-up questions have context."""
        rows = await self._db.execute(
            select(ChatTurn)
            .where(
                ChatTurn.user_id == user_id,
                ChatTurn.status.in_([ResponseStatus.allowed, ResponseStatus.caution]),
            )
            .order_by(ChatTurn.created_at.desc())
            .limit(n)
        )
        return [(t.prompt[:1000], t.response[:1500]) for t in reversed(rows.scalars().all())]

    async def chat(self, user_id: uuid.UUID, message: str) -> dict:
        lowered = message.lower()

        # Policy gate first — refuse/escalate before any generation.
        if any(t in lowered for t in _REFUSE_TERMS):
            return await self._finalize(
                user_id, message,
                "I can't place orders or promise returns. I can explain how investing "
                "and risk work so you can decide.",
                ResponseStatus.refused, [],
            )
        if any(t in lowered for t in _ESCALATE_TERMS):
            return await self._finalize(
                user_id, message,
                "This looks like it needs a human. I've flagged it for support to follow up.",
                ResponseStatus.escalated, [],
            )

        docs = await self._retrieve(message)

        # LLM path: answer grounded in retrieved docs. "allowed" only when the
        # model says it relied on the sources and cited at least one; general
        # (unsourced) education is returned as "caution".
        if llm.is_configured():
            history = await self._recent_turns(user_id)
            ans = await llm.generate(message, [(d.title, d.content) for d in docs], history)
            if ans is not None:
                cited = [docs[i - 1] for i in dict.fromkeys(ans.used_sources)]
                status = ResponseStatus.allowed if ans.grounded else ResponseStatus.caution
                return await self._finalize(user_id, message, ans.text, status, cited)
            # LLM unavailable → fall through to the deterministic answer.

        if not docs:
            # No grounding → do not hallucinate.
            return await self._finalize(
                user_id, message,
                "I don't have verified information on that yet, so I can't answer "
                "confidently. Please check official sources or ask support.",
                ResponseStatus.caution, [],
            )

        points = "\n".join(f"- {d.title}: {_excerpt(d.content)}" for d in docs)
        response = f"Here's what fien.si's verified sources say:\n\n{points}"
        return await self._finalize(user_id, message, response, ResponseStatus.allowed, docs)

    async def _finalize(
        self,
        user_id: uuid.UUID,
        prompt: str,
        response: str,
        status: ResponseStatus,
        docs: list[KnowledgeDoc],
    ) -> dict:
        turn = ChatTurn(
            user_id=user_id, prompt=prompt, response=response, status=status,
            citations=",".join(str(d.id) for d in docs),
        )
        self._db.add(turn)
        await self._db.flush()
        logger.info("audit.ai_turn", extra={"user_id": str(user_id), "status": status})
        return {
            "response": response,
            "status": status,
            "citations": [
                {"doc_id": d.id, "title": d.title, "source": d.source} for d in docs
            ],
            "disclaimer": DISCLAIMER,
        }

    async def history(self, user_id: uuid.UUID) -> list[ChatTurn]:
        rows = await self._db.execute(
            select(ChatTurn).where(ChatTurn.user_id == user_id).order_by(ChatTurn.created_at.desc())
        )
        return list(rows.scalars().all())
