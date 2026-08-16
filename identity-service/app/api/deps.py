"""FastAPI dependency wiring (constructor injection of repos/services)."""
from __future__ import annotations

import uuid
from typing import Annotated

import jwt
from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.core.errors import InvalidToken, PermissionDenied
from app.db.base import get_session
from app.models.user import Role, User
from app.repositories.user_repository import SessionRepository, UserRepository
from app.services.auth_service import AuthService

DbSession = Annotated[AsyncSession, Depends(get_session)]


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UserRepository(db), SessionRepository(db))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


class CurrentUser:
    """Decoded access-token claims for the requesting principal."""

    def __init__(self, user_id: uuid.UUID, roles: list[str], session_id: str) -> None:
        self.id = user_id
        self.roles = roles
        self.session_id = session_id


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> CurrentUser:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise InvalidToken("Missing bearer token.")
    token = authorization.split(" ", 1)[1]
    try:
        claims = security.decode_access_token(token)
    except jwt.PyJWTError as exc:  # expired, bad signature, malformed
        raise InvalidToken() from exc
    if claims.get("type") != "access":
        raise InvalidToken("Wrong token type.")
    return CurrentUser(
        user_id=uuid.UUID(claims["sub"]),
        roles=claims.get("roles", []),
        session_id=claims.get("sid", ""),
    )


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def require_roles(*allowed: Role):
    allowed_values = {r.value for r in allowed}

    async def _checker(user: CurrentUserDep) -> CurrentUser:
        if allowed_values and not allowed_values.intersection(user.roles):
            raise PermissionDenied()
        return user

    return _checker


async def load_user(db: DbSession, current: CurrentUserDep) -> User:
    user = await UserRepository(db).get_by_id(current.id)
    if user is None:
        raise InvalidToken("User no longer exists.")
    return user


LoadUserDep = Annotated[User, Depends(load_user)]
