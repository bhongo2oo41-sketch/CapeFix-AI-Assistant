"""Integration tests for database migrations."""

import pytest
from alembic import command
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration


def _vector_extension_installed(engine: Engine) -> bool:
    with engine.connect() as connection:
        query = text("SELECT count(*) FROM pg_extension WHERE extname = 'vector'")
        return connection.execute(query).scalar_one() == 1


def test_pgvector_extension_is_installed(engine):
    assert _vector_extension_installed(engine)


def test_migrations_downgrade_and_upgrade_cleanly(engine, alembic_config):
    """Every migration must be reversible, so a bad deploy can be rolled back."""
    command.downgrade(alembic_config, "base")
    assert not _vector_extension_installed(engine)

    command.upgrade(alembic_config, "head")
    assert _vector_extension_installed(engine)


def test_models_and_migrations_are_in_sync(engine, alembic_config):
    """Fails if someone changes a model but forgets to write a migration."""
    command.check(alembic_config)
