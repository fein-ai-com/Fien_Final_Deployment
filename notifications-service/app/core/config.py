"""fien.si Notifications Service configuration. Secrets from env/secret manager only."""
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="NOTIFICATIONS_", case_sensitive=False, extra="ignore"
    )

    environment: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    service_name: str = "notifications-service"

    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://notifications:notifications@localhost:5432/notifications"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # Verifies access tokens minted by identity-service (shared HS256 in prototype).
    jwt_secret: str = Field(
        default="dev-only-insecure-change-me-32-bytes-minimum!!", min_length=32
    )
    jwt_algorithm: str = "HS256"


@lru_cache
def get_settings() -> Settings:
    return Settings()
