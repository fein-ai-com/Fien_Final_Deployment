"""Consent ORM models.

Privacy spec: record consent with purpose, text version, timestamp and
withdrawal path. Consent events are append-only (immutable audit); the current
state is derived from the latest event per (user, purpose).
"""
from __future__ import annotations

import datetime as dt
import enum
import uuid

from sqlalchemy import Boolean, DateTime, Enum, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Purpose(enum.StrEnum):
    terms_of_service = "terms_of_service"
    privacy_policy = "privacy_policy"
    marketing = "marketing"
    ai_processing = "ai_processing"
    data_sharing = "data_sharing"


class ConsentAction(enum.StrEnum):
    granted = "granted"
    withdrawn = "withdrawn"


class ConsentPolicy(Base):
    """A versioned policy document for a purpose. Append a new row per version."""

    __tablename__ = "consent_policies"
    __table_args__ = (
        UniqueConstraint("purpose", "version", name="uq_policy_purpose_version"),
    )

    purpose: Mapped[Purpose] = mapped_column(Enum(Purpose, name="consent_purpose"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    required: Mapped[bool] = mapped_column(Boolean, default=False)


class ConsentRecord(Base):
    """Append-only consent event. Never updated — withdrawal is a new row."""

    __tablename__ = "consent_records"

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    purpose: Mapped[Purpose] = mapped_column(Enum(Purpose, name="consent_purpose"), index=True)
    policy_version: Mapped[int] = mapped_column(Integer)
    action: Mapped[ConsentAction] = mapped_column(Enum(ConsentAction, name="consent_action"))
    occurred_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), index=True
    )
    # provenance, e.g. onboarding | settings
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
