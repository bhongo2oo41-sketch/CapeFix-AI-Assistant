"""Health checks for the application's dependencies."""

import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def is_database_available(session: Session) -> bool:
    """Return True if a trivial query succeeds against the database.

    Errors are logged (for the operator) but not raised, so the health endpoint
    can report a clean status instead of crashing.
    """
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Database health check failed")
        return False
    return True
