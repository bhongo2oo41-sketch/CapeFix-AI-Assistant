"""Application configuration.

All configuration comes from environment variables (or a local `.env` file),
never from hard-coded values. Pydantic validates every value at startup, so a
missing or malformed setting stops the app immediately with a clear error
instead of failing later in the middle of a request.
"""

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import PostgresDsn, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings.

    Each field maps to an environment variable of the same name, case-insensitive
    (e.g. ``database_url`` <- ``DATABASE_URL``).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore unrelated variables present in .env
    )

    app_name: str = "CapeFix AI Assistant API"
    environment: Literal["development", "test", "production"] = "development"

    # Required: no default, so the app refuses to start without it.
    database_url: PostgresDsn

    # Comma-separated in the environment, e.g. "http://a.com,http://b.com".
    # NoDecode stops pydantic-settings from expecting JSON for this list.
    cors_origins: Annotated[list[str], NoDecode] = []

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_comma_separated(cls, value: object) -> object:
        """Turn ``"a, b"`` into ``["a", "b"]``; leave lists unchanged."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    """Return the settings, created once and then cached.

    Use this (or FastAPI's ``Depends(get_settings)``) everywhere instead of
    instantiating ``Settings`` directly, so tests can override it in one place.
    """
    return Settings()
