"""Application configuration.

Per docs/04-architecture/config_secrets_management.md: secrets (JWT keys, DB
passwords) come from the environment / secret manager only — never committed.
"""
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="IDENTITY_", case_sensitive=False, extra="ignore"
    )

    environment: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: str = "INFO"

    # API
    api_v1_prefix: str = "/api/v1"
    service_name: str = "identity-service"

    # Database — async driver (asyncpg)
    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://identity:identity@localhost:5432/identity"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # JWT / sessions (docs/04-architecture/auth_identity_spec.md)
    jwt_secret: str = Field(
        default="dev-only-insecure-change-me-32-bytes-minimum!!", min_length=32
    )
    jwt_algorithm: str = "HS256"
    access_token_ttl_seconds: int = 900            # short-lived: 15 min
    refresh_token_ttl_seconds: int = 60 * 60 * 24 * 30  # 30 days, rotated & revocable

    # Password hashing (Argon2id defaults are strong; tune for CPU budget)
    argon2_time_cost: int = 3
    argon2_memory_cost: int = 65536
    argon2_parallelism: int = 4


@lru_cache
def get_settings() -> Settings:
    return Settings()
