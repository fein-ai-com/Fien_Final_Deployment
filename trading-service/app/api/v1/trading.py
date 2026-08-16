"""Trading routes. Submit/cancel use an Idempotency-Key header."""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Header, status

from app.api.deps import CurrentUserDep, DbSession
from app.core.errors import BadRequest
from app.schemas.trading import OrderOut, OrderTicket, PreviewOut
from app.services.trading_service import TradingService

router = APIRouter(prefix="/trading", tags=["trading"])


def _svc(db: DbSession) -> TradingService:
    return TradingService(db)


@router.post("/orders/preview", response_model=PreviewOut)
async def preview(body: OrderTicket, current: CurrentUserDep, db: DbSession) -> PreviewOut:
    return PreviewOut.model_validate(
        _svc(db).preview(
            symbol=body.symbol.upper(), side=body.side,
            quantity=body.quantity, price=body.limit_price,
        )
    )


@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def submit(
    body: OrderTicket,
    current: CurrentUserDep,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> OrderOut:
    if not idempotency_key:
        raise BadRequest("IDEMPOTENCY_KEY_REQUIRED", "Idempotency-Key header is required.")
    order = await _svc(db).submit(
        current.id, idempotency_key=idempotency_key, symbol=body.symbol.upper(),
        side=body.side, quantity=body.quantity, price=body.limit_price,
    )
    return OrderOut.model_validate(order)


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(current: CurrentUserDep, db: DbSession) -> list[OrderOut]:
    return [OrderOut.model_validate(o) for o in await _svc(db).list_orders(current.id)]


@router.get("/orders/{order_id}", response_model=OrderOut)
async def get_order(order_id: uuid.UUID, current: CurrentUserDep, db: DbSession) -> OrderOut:
    return OrderOut.model_validate(await _svc(db).get(current.id, order_id))


@router.delete("/orders/{order_id}", response_model=OrderOut)
async def cancel(order_id: uuid.UUID, current: CurrentUserDep, db: DbSession) -> OrderOut:
    return OrderOut.model_validate(await _svc(db).cancel(current.id, order_id))
