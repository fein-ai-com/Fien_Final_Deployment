"""Financial brain models. Memory is user-visible and editable, consent-based
(financial_brain_behavior_outcome_spec). Simulations are educational estimates."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Boolean, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MemoryKind(enum.StrEnum):
    event = "event"
    lesson = "lesson"
    goal = "goal"
    behavior = "behavior"


class Memory(Base):
    __tablename__ = "brain_memories"

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    kind: Mapped[MemoryKind] = mapped_column(Enum(MemoryKind, name="memory_kind"))
    text: Mapped[str] = mapped_column(Text)
    tag: Mapped[str | None] = mapped_column(String(60), nullable=True)  # e.g. panic_sell
    user_visible: Mapped[bool] = mapped_column(Boolean, default=True)
