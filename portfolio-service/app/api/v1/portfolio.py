"""Portfolio routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.portfolio import HoldingSync, PositionOut, SummaryOut
from app.services.portfolio_service import PortfolioService

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


def _svc(db: DbSession) -> PortfolioService:
    return PortfolioService(db)


@router.get("/positions", response_model=list[PositionOut])
async def positions(current: CurrentUserDep, db: DbSession) -> list[PositionOut]:
    return [PositionOut.model_validate(p) for p in await _svc(db).positions(current.id)]


@router.get("/summary", response_model=SummaryOut)
async def summary(current: CurrentUserDep, db: DbSession) -> SummaryOut:
    return SummaryOut.model_validate(await _svc(db).summary(current.id))


# Holdings are synced from trading/funds events by the service role.
admin_router = APIRouter(
    prefix="/admin/portfolio",
    tags=["admin"],
    dependencies=[Depends(require_roles("service", "admin"))],
)


@admin_router.put("/holdings", response_model=PositionOut)
async def sync_holding(body: HoldingSync, db: DbSession) -> PositionOut:
    data = body.model_dump()
    data["symbol"] = data["symbol"].upper()
    holding = await _svc(db).sync_holding(data)
    # Return the computed position view for confirmation.
    from app.services.portfolio_service import _position

    return PositionOut.model_validate(_position(holding))
