"""Broker connection routes."""
from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUserDep, DbSession
from app.schemas.broker import (
    BrokerFundsOut,
    BrokerHoldingOut,
    ConnectionOut,
    HealthOut,
    LinkCallbackIn,
    LinkInitiateIn,
    LinkInitiateOut,
)
from app.services.broker_service import BrokerService

router = APIRouter(prefix="/broker", tags=["broker"])


def _svc(db: DbSession) -> BrokerService:
    return BrokerService(db)


@router.get("/me", response_model=ConnectionOut)
async def my_connection(current: CurrentUserDep, db: DbSession) -> ConnectionOut:
    return ConnectionOut.model_validate(await _svc(db).get_or_create(current.id))


@router.get("/me/health", response_model=HealthOut)
async def connection_health(current: CurrentUserDep, db: DbSession) -> HealthOut:
    return HealthOut.model_validate(await _svc(db).health(current.id))


@router.post("/link/initiate", response_model=LinkInitiateOut)
async def initiate(body: LinkInitiateIn, current: CurrentUserDep, db: DbSession) -> LinkInitiateOut:
    conn, state, login_url = await _svc(db).initiate(current.id, body.broker)
    return LinkInitiateOut(login_url=login_url, state=state, status=conn.status)


@router.post("/link/callback", response_model=ConnectionOut)
async def callback(body: LinkCallbackIn, current: CurrentUserDep, db: DbSession) -> ConnectionOut:
    conn = await _svc(db).callback(current.id, state=body.state, auth_code=body.auth_code)
    return ConnectionOut.model_validate(conn)


@router.post("/unlink", response_model=ConnectionOut)
async def unlink(current: CurrentUserDep, db: DbSession) -> ConnectionOut:
    return ConnectionOut.model_validate(await _svc(db).unlink(current.id))


@router.get("/me/holdings", response_model=list[BrokerHoldingOut])
async def broker_holdings(current: CurrentUserDep, db: DbSession) -> list[BrokerHoldingOut]:
    """Live holdings from the linked Zerodha account."""
    return [BrokerHoldingOut.model_validate(h) for h in await _svc(db).holdings(current.id)]


@router.get("/me/funds", response_model=BrokerFundsOut)
async def broker_funds(current: CurrentUserDep, db: DbSession) -> BrokerFundsOut:
    """Live equity funds (cash, net, used margin) from the linked Zerodha account."""
    return BrokerFundsOut.model_validate(await _svc(db).funds(current.id))
