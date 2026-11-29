"""fien.si Broker Connection Service configuration. Secrets from env/secret manager only."""
from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, PostgresDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="BROKER_", case_sensitive=False, extra="ignore"
    )

    environment: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    service_name: str = "broker-service"

    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://broker:broker@localhost:5432/broker"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # Verifies access tokens minted by identity-service (shared HS256 in prototype).
    jwt_secret: str = Field(
        default="dev-only-insecure-change-me-32-bytes-minimum!!", min_length=32
    )
    jwt_algorithm: str = "HS256"

    # Zerodha Kite Connect. Accepts KITE_API_KEY / KITE_API_SECRET (as in the
    # root .env) or the BROKER_-prefixed names. Without them, linking returns
    # BROKER_NOT_CONFIGURED.
    kite_api_key: str | None = Field(
        default=None, validation_alias=AliasChoices("BROKER_KITE_API_KEY", "KITE_API_KEY")
    )
    kite_api_secret: SecretStr | None = Field(
        default=None, validation_alias=AliasChoices("BROKER_KITE_API_SECRET", "KITE_API_SECRET")
    )
    kite_base_url: str = "https://api.kite.trade"
    kite_login_url: str = "https://kite.zerodha.com/connect/login"
    kite_timeout_seconds: float = 15.0

    # Key for encrypting stored access tokens (see app/core/crypto.py).
    token_encryption_key: SecretStr | None = None

    @field_validator("kite_api_key", "kite_api_secret", "token_encryption_key", mode="before")
    @classmethod
    def _blank_is_none(cls, v: object) -> object:
        return None if isinstance(v, str) and not v.strip() else v


@lru_cache
def get_settings() -> Settings:
    return Settings()
