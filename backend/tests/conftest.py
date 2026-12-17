"""Shared pytest configuration and fixtures.

This file is loaded by pytest before any test module, which lets us point the
application at the TEST database *before* any app code reads its settings.
Tests can therefore never touch the development database.
"""

import os
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://capefix:capefix@localhost:5432/capefix_test",
)

# Real environment variables take priority over the .env file in pydantic-settings.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["ENVIRONMENT"] = "test"
# Tests must never call a real (paid) AI model, whatever your local .env says.
os.environ["LLM_PROVIDER"] = "fake"

from app.main import create_app  # noqa: E402  (must come after the env setup above)


@pytest.fixture
def app() -> Iterator[FastAPI]:
    """A fresh application per test, so dependency overrides never leak."""
    application = create_app()
    yield application
    application.dependency_overrides.clear()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """HTTP client that calls the app in-process (no real server needed)."""
    with TestClient(app) as test_client:
        yield test_client
