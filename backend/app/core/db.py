"""Database engine and session management.

Key ideas:

* **Engine** – one per application. Holds a *pool* of reusable connections.
* **Session** – one per request. Tracks the objects you load and change, and
  sends them to the database when you commit. Always closed afterwards so its
  connection goes back to the pool.

The engine is created lazily (on first use) rather than at import time, so
importing this module never connects to a database. That keeps tests and
tooling simple.
"""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def create_db_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine with sensible production defaults."""
    return create_engine(
        database_url,
        pool_pre_ping=True,  # Detect connections dropped by the server before using them
        connect_args={"connect_timeout": 5},  # Fail fast if the database is unreachable
    )


@lru_cache
def get_engine() -> Engine:
    return create_db_engine(str(get_settings().database_url))


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,  # Objects stay usable after commit (handy for responses)
    )


def get_db() -> Iterator[Session]:
    """FastAPI dependency that provides one database session per request.

    Code that changes data is responsible for calling ``session.commit()``.
    If an error escapes, uncommitted changes are rolled back.
    """
    session = get_session_factory()()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
