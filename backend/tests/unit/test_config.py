"""Unit tests for settings loading and validation."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def load_settings() -> Settings:
    # _env_file=None: ignore any local .env so tests only see what they set.
    return Settings(_env_file=None)


def test_cors_origins_are_parsed_from_comma_separated_string(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:5173, https://capefix.example ,")

    settings = load_settings()

    assert settings.cors_origins == ["http://localhost:5173", "https://capefix.example"]


def test_missing_database_url_fails_fast(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError, match="database_url"):
        load_settings()


def test_non_postgres_database_url_is_rejected(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "mysql://user:pass@localhost/db")

    with pytest.raises(ValidationError):
        load_settings()


def test_unknown_environment_is_rejected(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "staging")

    with pytest.raises(ValidationError, match="environment"):
        load_settings()


def test_is_production_flag(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")

    assert load_settings().is_production is True


def test_openai_provider_requires_api_key_and_model(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MODEL", "")  # Empty values count as missing

    with pytest.raises(ValidationError, match="OPENAI_API_KEY, LLM_MODEL"):
        load_settings()


def test_api_key_is_hidden_when_settings_are_printed(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-super-secret")
    monkeypatch.setenv("LLM_MODEL", "test-model")

    settings = load_settings()

    assert "sk-super-secret" not in repr(settings)
    assert settings.openai_api_key.get_secret_value() == "sk-super-secret"
