"""AI assistant models: RAG knowledge base + audited chat turns.

Guardrails (ai_assistant_rag_spec): no autonomous orders, no hidden advice, no
hallucinated facts — summaries must cite retrieved items. Every turn is audited
with its safety decision (allowed/caution/refused/escalated)."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ResponseStatus(enum.StrEnum):
    allowed = "allowed"
    caution = "caution"
    refused = "refused"
    escalated = "escalated"


class KnowledgeDoc(Base):
    __tablename__ = "knowledge_docs"

    title: Mapped[str] = mapped_column(String(300))
    content: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(200))
    tags: Mapped[str] = mapped_column(String(300), default="")  # space-separated keywords


class ChatTurn(Base):
    """Audited record of one user prompt + assistant response."""

    __tablename__ = "chat_turns"

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    prompt: Mapped[str] = mapped_column(Text)
    response: Mapped[str] = mapped_column(Text)
    status: Mapped[ResponseStatus] = mapped_column(Enum(ResponseStatus, name="ai_response_status"))
    citations: Mapped[str] = mapped_column(Text, default="")  # comma-separated doc ids
