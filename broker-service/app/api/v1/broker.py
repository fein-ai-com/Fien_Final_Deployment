"""Broker connection routes."""
from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUserDep, DbSession
from app.schemas.broker import (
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
    conn, state = await _svc(db).initiate(current.id, body.broker)
    return LinkInitiateOut(
        login_url=f"https://broker.example.com/oauth/authorize?state={state}",
        state=state,
        status=conn.status,
    )


@router.post("/link/callback", response_model=ConnectionOut)
async def callback(body: LinkCallbackIn, current: CurrentUserDep, db: DbSession) -> ConnectionOut:
    conn = await _svc(db).callback(current.id, state=body.state, auth_code=body.auth_code)
    return ConnectionOut.model_validate(conn)


@router.post("/unlink", response_model=ConnectionOut)
async def unlink(current: CurrentUserDep, db: DbSession) -> ConnectionOut:
    return ConnectionOut.model_validate(await _svc(db).unlink(current.id))
