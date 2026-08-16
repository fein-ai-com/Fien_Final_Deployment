"""Portfolio models. Portfolio is derived from holdings + prices, never UI state
(portfolio_ledger_spec). Current value carries price source + timestamp."""
from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import DateTime, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Holding(Base):
    __tablename__ = "holdings"
    __table_args__ = (UniqueConstraint("user_id", "symbol", name="uq_holding_user_symbol"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    symbol: Mapped[str] = mapped_column(String(32))
    sector: Mapped[str] = mapped_column(String(80), default="uncategorized")
    quantity: Mapped[int] = mapped_column(default=0)
    avg_cost: Mapped[float] = mapped_column(Numeric(18, 4), default=0)
    # Latest mark — synced from market-service; valuation shows its provenance.
    last_price: Mapped[float] = mapped_column(Numeric(18, 4), default=0)
    price_source: Mapped[str | None] = mapped_column(String(60), nullable=True)
    price_as_of: Mapped[dt.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
