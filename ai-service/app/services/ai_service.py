"""Guarded RAG pipeline: classify -> policy -> retrieve -> generate -> safety -> audit.

Deterministic for the prototype (no live LLM). The generator only restates
retrieved documents and always cites them; with no retrieved docs it declines
rather than inventing facts."""
from __future__ import annotations

import logging
import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import ChatTurn, KnowledgeDoc, ResponseStatus

logger = logging.getLogger("ai.audit")

DISCLAIMER = "Educational information only, not personalized financial advice."

# Policy gates (ai_assistant_rag_spec: forbidden/gated behavior).
_REFUSE_TERMS = ("place an order", "buy now", "execute trade", "guaranteed return", "sure profit")
_ESCALATE_TERMS = ("complaint", "fraud", "lawsuit", "hacked", "unauthorized transaction")


class AIService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def add_doc(self, data: dict) -> KnowledgeDoc:
        row = KnowledgeDoc(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def _retrieve(self, query: str, limit: int = 3) -> list[KnowledgeDoc]:
        terms = [t for t in query.lower().split() if len(t) > 3]
        if not terms:
            return []
        conds = []
        for t in terms:
            like = f"%{t}%"
            conds.append(KnowledgeDoc.content.ilike(like))
            conds.append(KnowledgeDoc.tags.ilike(like))
            conds.append(KnowledgeDoc.title.ilike(like))
        rows = await self._db.execute(select(KnowledgeDoc).where(or_(*conds)).limit(limit))
        return list(rows.scalars().all())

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
        if not docs:
            # No grounding → do not hallucinate.
            return await self._finalize(
                user_id, message,
                "I don't have verified information on that yet, so I can't answer "
                "confidently. Please check official sources or ask support.",
                ResponseStatus.caution, [],
            )

        summary = " ".join(f"{d.title}: {d.content[:160]}" for d in docs)
        response = f"Here's what verified sources say. {summary}"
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
