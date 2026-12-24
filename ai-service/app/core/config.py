"""fien.si AI Assistant Service configuration. Secrets from env/secret manager only."""
from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, PostgresDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="AI_", case_sensitive=False, extra="ignore"
    )

    environment: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    service_name: str = "ai-service"

    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://ai:ai@localhost:5432/ai"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # Verifies access tokens minted by identity-service (shared HS256 in prototype).
    jwt_secret: str = Field(
        default="dev-only-insecure-change-me-32-bytes-minimum!!", min_length=32
    )
    jwt_algorithm: str = "HS256"

    # LLM answer generation (optional). Without a key the assistant answers from
    # retrieved knowledge-base documents only. Accepts AI_OPENAI_API_KEY or OPENAI_API_KEY.
    openai_api_key: SecretStr | None = Field(
        default=None, validation_alias=AliasChoices("AI_OPENAI_API_KEY", "OPENAI_API_KEY")
    )
    openai_model: str = "gpt-5.4-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_timeout_seconds: float = 45.0

    @field_validator("openai_api_key", mode="before")
    @classmethod
    def _blank_key_is_none(cls, v: object) -> object:
        return None if isinstance(v, str) and not v.strip() else v


@lru_cache
def get_settings() -> Settings:
    return Settings()
