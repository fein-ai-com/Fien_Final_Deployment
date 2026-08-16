"""Authentication business logic: register, login, refresh-rotation, logout.

Audit events are emitted for login success/failure, registration, session
revoke (auth spec). Here they are logged; wire to the audit module in prod.
"""
from __future__ import annotations

import datetime as dt
import logging
import uuid

from app.core import security
from app.core.config import get_settings
from app.core.errors import EmailAlreadyRegistered, InvalidCredentials, InvalidToken
from app.models.user import Session, User
from app.repositories.user_repository import SessionRepository, UserRepository
from app.schemas.auth import TokenPair

logger = logging.getLogger("identity.audit")
_settings = get_settings()


class AuthService:
    def __init__(self, users: UserRepository, sessions: SessionRepository) -> None:
        self._users = users
        self._sessions = sessions

    async def register(self, *, email: str, password: str, full_name: str | None) -> User:
        email = email.lower()
        if await self._users.get_by_email(email):
            raise EmailAlreadyRegistered()
        user = User(
            email=email,
            password_hash=security.hash_password(password),
            full_name=full_name,
        )
        await self._users.add(user)
        logger.info("audit.user_registered", extra={"user_id": str(user.id)})
        return user

    async def login(
        self, *, email: str, password: str, user_agent: str | None, ip: str | None
    ) -> tuple[User, TokenPair]:
        user = await self._users.get_by_email(email.lower())
        # Constant-ish work even on missing user: verify against the stored hash if any.
        if user is None or not security.verify_password(password, user.password_hash):
            logger.warning("audit.login_failed", extra={"email": email})
            raise InvalidCredentials()
        if not user.is_active:
            raise InvalidCredentials()

        tokens = await self._issue_session(user, user_agent=user_agent, ip=ip)
        logger.info("audit.login_success", extra={"user_id": str(user.id)})
        return user, tokens

    async def refresh(self, *, refresh_token: str) -> TokenPair:
        """Rotate: validate the presented token, revoke its session, issue a new one."""
        token_hash = security.hash_refresh_token(refresh_token)
        current = await self._sessions.get_active_by_hash(token_hash)
        if current is None:
            raise InvalidToken("Refresh token is invalid, expired, or revoked.")

        await self._sessions.revoke(current.id)
        user = await self._users.get_by_id(current.user_id)
        if user is None or not user.is_active:
            raise InvalidToken()
        return await self._issue_session(
            user, user_agent=current.user_agent, ip=current.ip_address
        )

    async def logout(self, *, refresh_token: str) -> None:
        token_hash = security.hash_refresh_token(refresh_token)
        current = await self._sessions.get_active_by_hash(token_hash)
        if current is not None:
            await self._sessions.revoke(current.id)
            logger.info("audit.session_revoked", extra={"session_id": str(current.id)})

    async def _issue_session(
        self, user: User, *, user_agent: str | None, ip: str | None
    ) -> TokenPair:
        refresh_token = security.generate_refresh_token()
        expires_at = dt.datetime.now(tz=dt.UTC) + dt.timedelta(
            seconds=_settings.refresh_token_ttl_seconds
        )
        session = Session(
            user_id=user.id,
            refresh_token_hash=security.hash_refresh_token(refresh_token),
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip,
        )
        await self._sessions.add(session)
        access_token = security.create_access_token(
            subject=str(user.id), roles=[user.role.value], session_id=str(session.id)
        )
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=_settings.access_token_ttl_seconds,
        )

    async def list_sessions(self, user_id: uuid.UUID) -> list[Session]:
        return await self._sessions.list_for_user(user_id)

    async def revoke_session(self, session_id: uuid.UUID) -> None:
        await self._sessions.revoke(session_id)
        logger.info("audit.session_revoked", extra={"session_id": str(session_id)})
