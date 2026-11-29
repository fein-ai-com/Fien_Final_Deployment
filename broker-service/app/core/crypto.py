"""Encryption at rest for broker access tokens.

Tokens are stored encrypted (Fernet: AES-128-CBC + HMAC-SHA256) so a database
dump alone doesn't expose a live trading session. The key comes from
BROKER_TOKEN_ENCRYPTION_KEY, or is derived from the Kite API secret when that
isn't set (fine for local use; set a dedicated key in production).
"""
from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings


def _fernet() -> Fernet:
    s = get_settings()
    material = (
        s.token_encryption_key.get_secret_value() if s.token_encryption_key
        else "fien-broker-token-v1:" + (s.kite_api_secret.get_secret_value() if s.kite_api_secret else "")
    )
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(material.encode()).digest()))


def encrypt(token: str) -> str:
    return _fernet().encrypt(token.encode()).decode()


def decrypt(blob: str) -> str | None:
    """None if the blob can't be decrypted (e.g. the key changed)."""
    try:
        return _fernet().decrypt(blob.encode()).decode()
    except (InvalidToken, ValueError):
        return None
