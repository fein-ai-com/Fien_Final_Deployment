"""Consent & privacy-preference routes under /api/v1."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status

from app.api.deps import ConsentServiceDep, CurrentUserDep, require_roles
from app.core.errors import PolicyNotFound
from app.models.consent import Purpose
from app.schemas.consent import (
    ConsentDecision,
    ConsentRecordOut,
    ConsentStateOut,
    PolicyCreate,
    PolicyOut,
)

router = APIRouter(prefix="/consent", tags=["consent"])


@router.get("/me", response_model=list[ConsentStateOut])
async def my_consent_state(
    current: CurrentUserDep, svc: ConsentServiceDep
) -> list[ConsentStateOut]:
    """Derived current consent + privacy preferences across all purposes."""
    return await svc.state_for(current.id)


@router.post("/me/decisions", response_model=ConsentRecordOut, status_code=status.HTTP_201_CREATED)
async def record_decision(
    body: ConsentDecision, request: Request, current: CurrentUserDep, svc: ConsentServiceDep
) -> ConsentRecordOut:
    """Grant or withdraw consent for a purpose (append-only)."""
    rec = await svc.record_decision(
        user_id=current.id,
        purpose=body.purpose,
        action=body.action,
        source=body.source,
        ip=request.client.host if request.client else None,
    )
    return ConsentRecordOut.model_validate(rec)


@router.get("/me/history", response_model=list[ConsentRecordOut])
async def my_history(current: CurrentUserDep, svc: ConsentServiceDep) -> list[ConsentRecordOut]:
    rows = await svc._records.history(current.id)  # read-only audit trail
    return [ConsentRecordOut.model_validate(r) for r in rows]


@router.get("/policies/{purpose}", response_model=PolicyOut)
async def active_policy(purpose: Purpose, svc: ConsentServiceDep) -> PolicyOut:
    policy = await svc._policies.active_for(purpose)
    if policy is None:
        raise PolicyNotFound()
    return PolicyOut.model_validate(policy)


# Admin/compliance: publish new policy versions.
admin_router = APIRouter(
    prefix="/admin/consent",
    tags=["admin"],
    dependencies=[Depends(require_roles("admin", "compliance"))],
)


@admin_router.post("/policies", response_model=PolicyOut, status_code=status.HTTP_201_CREATED)
async def publish_policy(body: PolicyCreate, svc: ConsentServiceDep) -> PolicyOut:
    policy = await svc.publish_policy(
        purpose=body.purpose, text=body.text, required=body.required
    )
    return PolicyOut.model_validate(policy)
