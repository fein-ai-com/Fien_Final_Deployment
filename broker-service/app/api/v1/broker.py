"""Broker connection routes."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Header, status

from app.api.deps import CurrentUserDep, DbSession
from app.core.errors import BadRequest
from app.schemas.broker import (
    BrokerFundsOut,
    BrokerHoldingOut,
    BrokerOrderIn,
    BrokerOrderOut,
    BrokerOrderRequestOut,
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


@router.post("/orders", response_model=BrokerOrderRequestOut, status_code=status.HTTP_201_CREATED)
async def place_order(
    body: BrokerOrderIn,
    current: CurrentUserDep,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> BrokerOrderRequestOut:
    """Place a REAL delivery (CNC) order in the linked Zerodha account."""
    if not idempotency_key or len(idempotency_key) > 80:
        raise BadRequest("IDEMPOTENCY_KEY_REQUIRED", "Idempotency-Key header (max 80 chars) is required.")
    req = await _svc(db).place_order(current.id, idempotency_key=idempotency_key, ticket=body)
    return BrokerOrderRequestOut.model_validate(req)


@router.get("/orders", response_model=list[BrokerOrderOut])
async def list_orders(current: CurrentUserDep, db: DbSession) -> list[BrokerOrderOut]:
    """Today's order book from the linked Zerodha account, newest first."""
    return [BrokerOrderOut.model_validate(o) for o in await _svc(db).list_orders(current.id)]


@router.delete("/orders/{order_id}")
async def cancel_order(order_id: str, current: CurrentUserDep, db: DbSession) -> dict:
    """Ask Zerodha to cancel an open order."""
    return await _svc(db).cancel_order(current.id, order_id)
