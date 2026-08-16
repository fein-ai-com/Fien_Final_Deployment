"""Password hashing and JWT issuance/verification.

- Passwords: Argon2id (never store plaintext or provider tokens — auth spec).
- Access tokens: short-lived, scoped JWT carrying roles.
- Refresh tokens: opaque, random, hashed-at-rest, rotated & revocable (handled
  in the session repository, not here).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import secrets
import uuid
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import get_settings

_settings = get_settings()
_hasher = PasswordHasher(
    time_cost=_settings.argon2_time_cost,
    memory_cost=_settings.argon2_memory_cost,
    parallelism=_settings.argon2_parallelism,
)


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        _hasher.verify(password_hash, password)
        return True
    except VerifyMismatchError:
        return False


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)


def _now() -> dt.datetime:
    return dt.datetime.now(tz=dt.UTC)


def create_access_token(*, subject: str, roles: list[str], session_id: str) -> str:
    now = _now()
    payload: dict[str, Any] = {
        "sub": subject,
        "roles": roles,
        "sid": session_id,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + dt.timedelta(seconds=_settings.access_token_ttl_seconds)).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, _settings.jwt_secret, algorithm=_settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """Raises jwt.PyJWTError on invalid/expired tokens."""
    return jwt.decode(token, _settings.jwt_secret, algorithms=[_settings.jwt_algorithm])


def generate_refresh_token() -> str:
    """Opaque high-entropy token handed to the client."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """Store only the hash, so a DB leak can't replay sessions."""
    return hashlib.sha256(token.encode()).hexdigest()
