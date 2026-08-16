"""Consent service configuration. Secrets from env/secret manager only."""
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="CONSENT_", case_sensitive=False, extra="ignore"
    )

    environment: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: str = "INFO"

    api_v1_prefix: str = "/api/v1"
    service_name: str = "consent-service"

    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://consent:consent@localhost:5432/consent"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # Validates access tokens minted by identity-service (shared HS256 secret in
    # the prototype; move to asymmetric/JWKS for real multi-service trust).
    jwt_secret: str = Field(
        default="dev-only-insecure-change-me-32-bytes-minimum!!", min_length=32
    )
    jwt_algorithm: str = "HS256"


@lru_cache
def get_settings() -> Settings:
    return Settings()
