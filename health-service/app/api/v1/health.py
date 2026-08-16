"""Financial health routes."""
from __future__ import annotations

from fastapi import APIRouter, status

from app.api.deps import CurrentUserDep, DbSession
from app.core.errors import NotFound
from app.schemas.health import HealthInputs, ReportOut
from app.services.health_service import HealthService

router = APIRouter(prefix="/health", tags=["financial-health"])


def _svc(db: DbSession) -> HealthService:
    return HealthService(db)


@router.post("/assess", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
async def assess(body: HealthInputs, current: CurrentUserDep, db: DbSession) -> ReportOut:
    report = await _svc(db).assess(current.id, body.model_dump())
    return ReportOut.model_validate(report)


@router.get("/me/latest", response_model=ReportOut)
async def latest(current: CurrentUserDep, db: DbSession) -> ReportOut:
    report = await _svc(db).latest(current.id)
    if report is None:
        raise NotFound("HEALTH_NO_REPORT", "No health report yet. Run an assessment first.")
    return ReportOut.model_validate(report)


@router.get("/me/history", response_model=list[ReportOut])
async def history(current: CurrentUserDep, db: DbSession) -> list[ReportOut]:
    return [ReportOut.model_validate(r) for r in await _svc(db).history(current.id)]
