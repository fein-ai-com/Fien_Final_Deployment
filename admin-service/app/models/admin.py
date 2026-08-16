"""Admin/ops models: append-only audit events + feature flags (admin_console_spec)."""
from __future__ import annotations

import uuid

from sqlalchemy import JSON, Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditEvent(Base):
    """Cross-service audit trail. Append-only; searched by ops with RBAC + masking."""

    __tablename__ = "audit_events"

    actor_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)  # who acted
    user_id: Mapped[uuid.UUID | None] = mapped_column(index=True, nullable=True)  # subject
    action: Mapped[str] = mapped_column(String(80), index=True)
    resource: Mapped[str] = mapped_column(String(80))
    source_service: Mapped[str] = mapped_column(String(60))
    event_metadata: Mapped[dict] = mapped_column(JSON, default=dict)


class FeatureFlag(Base):
    __tablename__ = "feature_flags"
    __table_args__ = (UniqueConstraint("key", name="uq_feature_flag_key"),)

    key: Mapped[str] = mapped_column(String(80), index=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    description: Mapped[str] = mapped_column(String(300), default="")
