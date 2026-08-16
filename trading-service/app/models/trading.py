"""Live trading models. Normalized order statuses per api_design_standards.md;
raw broker references stored separately (broker_trading_spec.md)."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Side(enum.StrEnum):
    buy = "buy"
    sell = "sell"


class OrderStatus(enum.StrEnum):
    draft = "draft"
    validated = "validated"
    submitted = "submitted"
    open = "open"
    partially_filled = "partially_filled"
    filled = "filled"
    cancelled = "cancelled"
    rejected = "rejected"
    failed = "failed"


class Order(Base):
    __tablename__ = "orders"
    # Idempotency: a submit with a seen key returns the existing order.
    __table_args__ = (
        UniqueConstraint("user_id", "idempotency_key", name="uq_order_idempotency"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    idempotency_key: Mapped[str] = mapped_column(String(80))
    symbol: Mapped[str] = mapped_column(String(32))
    side: Mapped[Side] = mapped_column(Enum(Side, name="order_side"))
    quantity: Mapped[int] = mapped_column()
    limit_price: Mapped[float] = mapped_column(Numeric(18, 4))
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, name="order_status"), default=OrderStatus.submitted
    )
    broker_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reject_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
