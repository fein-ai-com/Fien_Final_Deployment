"""Profile routes."""
from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUserDep, DbSession
from app.schemas.profile import ProfileOut, ProfileUpdate
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/profile", tags=["profile"])


def _svc(db: DbSession) -> ProfileService:
    return ProfileService(db)


@router.get("/me", response_model=ProfileOut)
async def my_profile(current: CurrentUserDep, db: DbSession) -> ProfileOut:
    return ProfileOut.model_validate(await _svc(db).get_or_create(current.id))


@router.put("/me", response_model=ProfileOut)
async def update_profile(body: ProfileUpdate, current: CurrentUserDep, db: DbSession) -> ProfileOut:
    # Pydantic models -> plain JSON-able structures for the JSON columns.
    changes = body.model_dump(exclude_unset=True)
    profile = await _svc(db).update(current.id, changes)
    return ProfileOut.model_validate(profile)
