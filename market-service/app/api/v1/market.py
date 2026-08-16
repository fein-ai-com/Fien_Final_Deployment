"""Market routes. Reads are public to authenticated users; writes are admin/service."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.market import (
    InstrumentIn,
    InstrumentOut,
    NewsIn,
    NewsOut,
    QuoteIn,
    QuoteOut,
)
from app.services.market_service import MarketService

router = APIRouter(prefix="/market", tags=["market"])


def _svc(db: DbSession) -> MarketService:
    return MarketService(db)


@router.get("/instruments", response_model=list[InstrumentOut])
async def search(
    current: CurrentUserDep,
    db: DbSession,
    q: str | None = Query(default=None),
    limit: int = Query(default=20, le=100),
) -> list[InstrumentOut]:
    rows = await _svc(db).search_instruments(q, limit)
    return [InstrumentOut.model_validate(r) for r in rows]


@router.get("/quotes/{symbol}", response_model=QuoteOut)
async def quote(symbol: str, current: CurrentUserDep, db: DbSession) -> QuoteOut:
    return QuoteOut.model_validate(await _svc(db).get_quote(symbol.upper()))


@router.get("/news", response_model=list[NewsOut])
async def news(
    current: CurrentUserDep,
    db: DbSession,
    symbol: str | None = Query(default=None),
    limit: int = Query(default=20, le=100),
) -> list[NewsOut]:
    rows = await _svc(db).list_news(symbol, limit)
    return [NewsOut.model_validate(r) for r in rows]


# Provider/admin ingestion endpoints.
admin_router = APIRouter(
    prefix="/admin/market",
    tags=["admin"],
    dependencies=[Depends(require_roles("admin", "service"))],
)


@admin_router.put("/instruments", response_model=InstrumentOut)
async def upsert_instrument(body: InstrumentIn, db: DbSession) -> InstrumentOut:
    data = body.model_dump()
    data["symbol"] = data["symbol"].upper()
    return InstrumentOut.model_validate(await _svc(db).upsert_instrument(data))


@admin_router.put("/quotes", response_model=QuoteOut)
async def upsert_quote(body: QuoteIn, db: DbSession) -> QuoteOut:
    data = body.model_dump()
    data["symbol"] = data["symbol"].upper()
    return QuoteOut.model_validate(await _svc(db).upsert_quote(data))


@admin_router.post("/news", response_model=NewsOut, status_code=status.HTTP_201_CREATED)
async def ingest_news(body: NewsIn, db: DbSession) -> NewsOut:
    return NewsOut.model_validate(await _svc(db).ingest_news(body.model_dump()))
