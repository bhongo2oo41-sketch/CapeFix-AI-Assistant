"""Application configuration.

All configuration comes from environment variables (or a local `.env` file),
never from hard-coded values. Pydantic validates every value at startup, so a
missing or malformed setting stops the app immediately with a clear error
instead of failing later in the middle of a request.
"""

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import PostgresDsn, SecretStr, field_validator, model_validator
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

    # --- AI / LLM -------------------------------------------------------------
    # "fake" returns scripted replies (free, offline); "openai" calls a real model.
    llm_provider: Literal["fake", "openai"] = "fake"
    # SecretStr hides the value in logs and error messages (prints as '**********').
    openai_api_key: SecretStr | None = None
    # Leave unset for OpenAI itself; set it to use an OpenAI-compatible provider.
    openai_base_url: str | None = None
    llm_model: str | None = None
    llm_timeout_seconds: float = 30.0
    llm_max_retries: int = 2

    # --- Chat limits (protect cost and context size) ----------------------------
    chat_history_limit: int = 20  # Most recent messages sent to the LLM
    max_messages_per_conversation: int = 50

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_comma_separated(cls, value: object) -> object:
        """Turn ``"a, b"`` into ``["a", "b"]``; leave lists unchanged."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("openai_api_key", "openai_base_url", "llm_model", mode="before")
    @classmethod
    def empty_string_as_none(cls, value: object) -> object:
        """Treat ``LLM_MODEL=`` (empty in .env) the same as not set."""
        return None if value == "" else value

    @model_validator(mode="after")
    def require_llm_credentials(self) -> "Settings":
        """A real LLM provider needs an API key and a model; fail at startup if missing."""
        if self.llm_provider == "openai":
            missing = [
                name
                for name, value in (
                    ("OPENAI_API_KEY", self.openai_api_key),
                    ("LLM_MODEL", self.llm_model),
                )
                if value is None
            ]
            if missing:
                raise ValueError(f"LLM_PROVIDER=openai requires: {', '.join(missing)}")
        return self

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
