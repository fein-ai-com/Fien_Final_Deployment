"""Demo/paper-trading models: simulated cash, orders, holdings (F07)."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

START_CASH = 100000  # ₹1,00,000 paper money


class Side(enum.StrEnum):
    buy = "buy"
    sell = "sell"


class DemoAccount(Base):
    __tablename__ = "demo_accounts"
    __table_args__ = (UniqueConstraint("user_id", name="uq_demo_account_user"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    cash_balance: Mapped[float] = mapped_column(Numeric(18, 2), default=START_CASH)
    starting_cash: Mapped[float] = mapped_column(Numeric(18, 2), default=START_CASH)


class DemoHolding(Base):
    __tablename__ = "demo_holdings"
    __table_args__ = (UniqueConstraint("user_id", "symbol", name="uq_demo_holding"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    symbol: Mapped[str] = mapped_column(String(32))
    quantity: Mapped[int] = mapped_column(default=0)
    avg_price: Mapped[float] = mapped_column(Numeric(18, 4), default=0)


class DemoOrder(Base):
    """Simulated order — filled immediately at the supplied price."""

    __tablename__ = "demo_orders"

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    symbol: Mapped[str] = mapped_column(String(32))
    side: Mapped[Side] = mapped_column(Enum(Side, name="demo_side"))
    quantity: Mapped[int] = mapped_column()
    price: Mapped[float] = mapped_column(Numeric(18, 4))
    status: Mapped[str] = mapped_column(String(20), default="filled")
