"""Fixtures for integration tests that use the real test database."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.ai.llm import FakeLLMClient, get_llm_client
from app.core.db import create_db_engine, get_db
from tests.conftest import TEST_DATABASE_URL

BACKEND_DIR = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", TEST_DATABASE_URL.replace("%", "%%"))
    return config


@pytest.fixture(scope="session")
def engine(alembic_config: Config) -> Iterator[Engine]:
    """Engine for the test database, migrated to the latest schema once per run."""
    test_engine = create_db_engine(TEST_DATABASE_URL)
    try:
        with test_engine.connect():
            pass
    except OperationalError:
        pytest.fail(
            "Cannot reach the test database. Start it with `docker compose up -d` "
            "from the repository root, or run only unit tests with "
            "`pytest -m 'not integration'`.",
            pytrace=False,
        )
    command.upgrade(alembic_config, "head")
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    """A session whose changes are rolled back after each test.

    The whole test runs inside an outer transaction that is never committed.
    Even if the code under test calls ``commit()``, it only commits a
    SAVEPOINT inside that transaction, so every test starts with a clean DB.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def fake_llm() -> FakeLLMClient:
    """A fake AI; tests can replace it or inspect ``fake_llm.calls``."""
    return FakeLLMClient()


@pytest.fixture
def client(app: FastAPI, db_session: Session, fake_llm: FakeLLMClient) -> Iterator[TestClient]:
    """HTTP client whose requests use the rolled-back test session and the fake AI."""
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_llm_client] = lambda: fake_llm
    with TestClient(app) as test_client:
        yield test_client
