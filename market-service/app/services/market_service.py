"""Market data logic: instrument search, quote upsert/lookup, news dedup."""
from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFound
from app.models.market import Instrument, NewsItem, Quote


class MarketService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def upsert_instrument(self, data: dict) -> Instrument:
        existing = (
            await self._db.execute(
                select(Instrument).where(Instrument.symbol == data["symbol"])
            )
        ).scalar_one_or_none()
        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
            return existing
        row = Instrument(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def search_instruments(self, q: str | None, limit: int) -> list[Instrument]:
        stmt = select(Instrument).where(Instrument.is_active.is_(True))
        if q:
            like = f"%{q.upper()}%"
            stmt = stmt.where(
                or_(Instrument.symbol.ilike(like), Instrument.name.ilike(like))
            )
        return list((await self._db.execute(stmt.limit(limit))).scalars().all())

    async def upsert_quote(self, data: dict) -> Quote:
        existing = (
            await self._db.execute(select(Quote).where(Quote.symbol == data["symbol"]))
        ).scalar_one_or_none()
        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
            return existing
        row = Quote(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def get_quote(self, symbol: str) -> Quote:
        row = (
            await self._db.execute(select(Quote).where(Quote.symbol == symbol))
        ).scalar_one_or_none()
        if row is None:
            raise NotFound("MARKET_QUOTE_UNAVAILABLE", f"No quote for {symbol}.")
        return row

    async def ingest_news(self, data: dict) -> NewsItem:
        # Dedup by external_id (market spec: deduplicate similar stories).
        existing = (
            await self._db.execute(
                select(NewsItem).where(NewsItem.external_id == data["external_id"])
            )
        ).scalar_one_or_none()
        if existing:
            return existing
        row = NewsItem(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def list_news(self, symbol: str | None, limit: int) -> list[NewsItem]:
        stmt = select(NewsItem).order_by(NewsItem.published_at.desc())
        if symbol:
            stmt = stmt.where(NewsItem.symbol == symbol)
        return list((await self._db.execute(stmt.limit(limit))).scalars().all())
