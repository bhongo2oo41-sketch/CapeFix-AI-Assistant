"""Alembic migration environment.

Alembic runs this file for every command (upgrade, downgrade, revision ...).
It decides which database to connect to and which models describe the
desired schema.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.models import Base  # Importing app.models registers every table on Base.metadata

config = context.config

# Set up Python logging from alembic.ini, without silencing the app's loggers.
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# A URL set programmatically (e.g. by the test suite) wins; otherwise use the
# application's settings, i.e. the DATABASE_URL environment variable.
if not config.get_main_option("sqlalchemy.url"):
    url = str(get_settings().database_url)
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))  # Escape for configparser

# Models' metadata: lets `alembic revision --autogenerate` compare models to the DB.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Generate SQL scripts without connecting (``alembic upgrade --sql``)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Connect to the database and apply migrations."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,  # Migrations are one-off; no need to pool connections
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
