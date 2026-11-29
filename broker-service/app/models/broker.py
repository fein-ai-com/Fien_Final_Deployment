"""Broker connection models. Normalized connection statuses per
api_design_standards.md; provider tokens are never stored raw — only a reference
to the secret store (auth/identity + config_secrets specs)."""
from __future__ import annotations

import datetime as dt
import enum
import uuid

from sqlalchemy import DateTime, Enum, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConnectionStatus(enum.StrEnum):
    not_linked = "not_linked"
    linking = "linking"
    active = "active"
    expired = "expired"
    revoked = "revoked"
    error = "error"


class BrokerConnection(Base):
    __tablename__ = "broker_connections"
    __table_args__ = (UniqueConstraint("user_id", name="uq_broker_connection_user"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    broker: Mapped[str] = mapped_column(String(40), default="zerodha")
    status: Mapped[ConnectionStatus] = mapped_column(
        Enum(ConnectionStatus, name="broker_connection_status"),
        default=ConnectionStatus.not_linked,
    )
    external_account_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    # Pointer into the secret manager — NOT the access/refresh token itself.
    token_reference: Mapped[str | None] = mapped_column(String(160), nullable=True)
    token_expires_at: Mapped[dt.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_error: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # Broker access token, encrypted at rest (app/core/crypto.py). Never returned by the API.
    access_token_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    account_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
