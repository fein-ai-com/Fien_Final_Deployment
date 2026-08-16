"""Onboarding routes under /api/v1."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.onboarding import KycDecision, KycSubmit, OnboardingOut
from app.services.onboarding_service import OnboardingService

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


def _svc(db: DbSession) -> OnboardingService:
    return OnboardingService(db)


@router.get("/me", response_model=OnboardingOut)
async def my_state(current: CurrentUserDep, db: DbSession) -> OnboardingOut:
    return OnboardingOut.model_validate(await _svc(db).get_or_create(current.id))


@router.post("/me/advance", response_model=OnboardingOut)
async def advance(current: CurrentUserDep, db: DbSession) -> OnboardingOut:
    return OnboardingOut.model_validate(await _svc(db).advance(current.id))


@router.post("/me/kyc", response_model=OnboardingOut, status_code=status.HTTP_202_ACCEPTED)
async def submit_kyc(body: KycSubmit, current: CurrentUserDep, db: DbSession) -> OnboardingOut:
    return OnboardingOut.model_validate(await _svc(db).submit_kyc(current.id, body.reference))


admin_router = APIRouter(
    prefix="/admin/onboarding",
    tags=["admin"],
    dependencies=[Depends(require_roles("admin", "compliance", "support"))],
)


@admin_router.post("/users/{user_id}/kyc", response_model=OnboardingOut)
async def set_kyc(user_id: uuid.UUID, body: KycDecision, db: DbSession) -> OnboardingOut:
    return OnboardingOut.model_validate(await _svc(db).set_kyc_status(user_id, body.status))
