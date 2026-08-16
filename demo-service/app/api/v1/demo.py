"""Demo/paper-trading routes."""
from __future__ import annotations

from fastapi import APIRouter, status

from app.api.deps import CurrentUserDep, DbSession
from app.schemas.demo import AccountOut, HoldingOut, OrderIn, OrderOut, TopUp
from app.services.demo_service import DemoService

router = APIRouter(prefix="/demo", tags=["demo"])


def _svc(db: DbSession) -> DemoService:
    return DemoService(db)


@router.get("/account", response_model=AccountOut)
async def account(current: CurrentUserDep, db: DbSession) -> AccountOut:
    return AccountOut.model_validate(await _svc(db).get_account(current.id))


@router.get("/holdings", response_model=list[HoldingOut])
async def holdings(current: CurrentUserDep, db: DbSession) -> list[HoldingOut]:
    return [HoldingOut.model_validate(h) for h in await _svc(db).holdings(current.id)]


@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def place_order(body: OrderIn, current: CurrentUserDep, db: DbSession) -> OrderOut:
    order = await _svc(db).place_order(
        current.id, symbol=body.symbol.upper(), side=body.side,
        quantity=body.quantity, price=body.price,
    )
    return OrderOut.model_validate(order)


@router.post("/reset", response_model=AccountOut)
async def reset(current: CurrentUserDep, db: DbSession) -> AccountOut:
    return AccountOut.model_validate(await _svc(db).reset(current.id))


@router.post("/topup", response_model=AccountOut)
async def top_up(body: TopUp, current: CurrentUserDep, db: DbSession) -> AccountOut:
    return AccountOut.model_validate(await _svc(db).top_up(current.id, body.amount))
