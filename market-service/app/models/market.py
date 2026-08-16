"""Market data models. Quotes/news always carry source + timestamp (market spec)."""
from __future__ import annotations

import datetime as dt
import enum

from sqlalchemy import Boolean, DateTime, Enum, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class NewsScope(enum.StrEnum):
    market_wide = "market_wide"
    portfolio_related = "portfolio_related"


class Instrument(Base):
    __tablename__ = "instruments"
    __table_args__ = (UniqueConstraint("symbol", name="uq_instrument_symbol"),)

    symbol: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(200))
    exchange: Mapped[str] = mapped_column(String(20))
    sector: Mapped[str | None] = mapped_column(String(80), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Quote(Base):
    """Latest cached quote per symbol. Upserted by the provider adapter."""

    __tablename__ = "quotes"
    __table_args__ = (UniqueConstraint("symbol", name="uq_quote_symbol"),)

    symbol: Mapped[str] = mapped_column(String(32), index=True)
    price: Mapped[float] = mapped_column(Numeric(18, 4))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    source: Mapped[str] = mapped_column(String(60))
    as_of: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True))
    delayed: Mapped[bool] = mapped_column(Boolean, default=True)


class NewsItem(Base):
    __tablename__ = "news"

    external_id: Mapped[str] = mapped_column(String(120), index=True)  # for dedup
    title: Mapped[str] = mapped_column(String(400))
    url: Mapped[str] = mapped_column(String(800))
    source: Mapped[str] = mapped_column(String(120))
    published_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), index=True)
    scope: Mapped[NewsScope] = mapped_column(
        Enum(NewsScope, name="news_scope"), default=NewsScope.market_wide
    )
    symbol: Mapped[str | None] = mapped_column(String(32), nullable=True)
