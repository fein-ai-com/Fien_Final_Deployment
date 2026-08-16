"""DI wiring + access-token verification (tokens minted by identity-service)."""
from __future__ import annotations

import uuid
from typing import Annotated

import jwt
from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.errors import InvalidToken, PolicyNotFound
from app.db.base import get_session
from app.repositories.consent_repository import PolicyRepository, RecordRepository
from app.services.consent_service import ConsentService

_settings = get_settings()
DbSession = Annotated[AsyncSession, Depends(get_session)]


def get_consent_service(db: DbSession) -> ConsentService:
    return ConsentService(PolicyRepository(db), RecordRepository(db))


ConsentServiceDep = Annotated[ConsentService, Depends(get_consent_service)]


class CurrentUser:
    def __init__(self, user_id: uuid.UUID, roles: list[str]) -> None:
        self.id = user_id
        self.roles = roles


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> CurrentUser:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise InvalidToken("Missing bearer token.")
    token = authorization.split(" ", 1)[1]
    try:
        claims = jwt.decode(token, _settings.jwt_secret, algorithms=[_settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise InvalidToken() from exc
    if claims.get("type") != "access":
        raise InvalidToken("Wrong token type.")
    return CurrentUser(uuid.UUID(claims["sub"]), claims.get("roles", []))


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def require_roles(*allowed: str):
    allowed_set = set(allowed)

    async def _checker(user: CurrentUserDep) -> CurrentUser:
        if allowed_set and not allowed_set.intersection(user.roles):
            raise InvalidToken("Insufficient role.")
        return user

    return _checker


__all__ = ["ConsentServiceDep", "CurrentUserDep", "PolicyNotFound", "require_roles"]
