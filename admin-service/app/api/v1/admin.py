"""Admin/ops routes. All endpoints are role-gated; sensitive fields are masked."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.admin import AuditIn, AuditOut, FlagIn, FlagOut
from app.services.admin_service import AdminService, mask_metadata

# Ops staff: support/compliance/admin can read; writes are tighter (below).
router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_roles("support", "compliance", "admin"))],
)


def _svc(db: DbSession) -> AdminService:
    return AdminService(db)


def _mask(events, roles: list[str]) -> list[AuditOut]:
    out = []
    for e in events:
        dto = AuditOut.model_validate(e)
        dto.event_metadata = mask_metadata(dto.event_metadata, roles=roles)
        out.append(dto)
    return out


@router.get("/users/{user_id}/timeline", response_model=list[AuditOut])
async def user_timeline(
    user_id: uuid.UUID, current: CurrentUserDep, db: DbSession
) -> list[AuditOut]:
    return _mask(await _svc(db).timeline(user_id), current.roles)


@router.get("/audit/search", response_model=list[AuditOut])
async def audit_search(
    current: CurrentUserDep,
    db: DbSession,
    user_id: uuid.UUID | None = Query(default=None),
    action: str | None = Query(default=None),
    limit: int = Query(default=50, le=200),
) -> list[AuditOut]:
    events = await _svc(db).search(user_id=user_id, action=action, limit=limit)
    return _mask(events, current.roles)


@router.get("/flags", response_model=list[FlagOut])
async def list_flags(current: CurrentUserDep, db: DbSession) -> list[FlagOut]:
    return [FlagOut.model_validate(f) for f in await _svc(db).list_flags()]


# Writes: audit ingestion (service) and flag changes (admin only).
admin_router = APIRouter(prefix="/admin", tags=["admin-write"])


@admin_router.post(
    "/audit", response_model=AuditOut, dependencies=[Depends(require_roles("service", "admin"))]
)
async def record_audit(body: AuditIn, db: DbSession) -> AuditOut:
    return AuditOut.model_validate(await _svc(db).record(body.model_dump()))


@admin_router.put(
    "/flags/{key}", response_model=FlagOut, dependencies=[Depends(require_roles("admin"))]
)
async def set_flag(key: str, body: FlagIn, db: DbSession) -> FlagOut:
    return FlagOut.model_validate(await _svc(db).set_flag(key, body.enabled, body.description))
