"""Broker connection models. Normalized connection statuses per
api_design_standards.md; provider tokens are never stored raw — only a reference
to the secret store (auth/identity + config_secrets specs)."""
from __future__ import annotations

import datetime as dt
import enum
import uuid

from sqlalchemy import DateTime, Enum, Float, Integer, String, Text, UniqueConstraint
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


class OrderRequestStatus(enum.StrEnum):
    pending = "pending"      # recorded, being sent to Zerodha
    placed = "placed"        # Zerodha accepted it and returned an order id
    rejected = "rejected"    # Zerodha refused it (margin, holdings, invalid symbol, ...)
    unknown = "unknown"      # network failed mid-send: check the Zerodha order book


class BrokerOrderRequest(Base):
    """One live order a user asked us to send to their broker.

    The (user, idempotency key) pair is unique, so a retried or double-clicked
    submit never reaches Zerodha twice.
    """

    __tablename__ = "broker_order_requests"
    __table_args__ = (UniqueConstraint("user_id", "idempotency_key", name="uq_broker_order_idem"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    idempotency_key: Mapped[str] = mapped_column(String(80))
    broker: Mapped[str] = mapped_column(String(40), default="zerodha")
    account_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    exchange: Mapped[str] = mapped_column(String(10))
    symbol: Mapped[str] = mapped_column(String(40))
    side: Mapped[str] = mapped_column(String(4))
    quantity: Mapped[int] = mapped_column(Integer)
    order_type: Mapped[str] = mapped_column(String(10))
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    product: Mapped[str] = mapped_column(String(10), default="CNC")
    status: Mapped[OrderRequestStatus] = mapped_column(
        Enum(OrderRequestStatus, name="broker_order_request_status"),
        default=OrderRequestStatus.pending,
    )
    broker_order_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    message: Mapped[str | None] = mapped_column(String(300), nullable=True)
