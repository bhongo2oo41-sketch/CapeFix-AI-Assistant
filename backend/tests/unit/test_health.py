"""Unit tests for the health endpoint, using a fake database session.

FastAPI's ``dependency_overrides`` swaps the real ``get_db`` for a fake, so we
can simulate a database outage without stopping a real database.
"""

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import __version__
from app.core.db import get_db


class FakeSession:
    """Minimal stand-in for a SQLAlchemy Session."""

    def __init__(self, error: Exception | None = None):
        self.error = error

    def execute(self, *args, **kwargs):
        if self.error:
            raise self.error


def test_health_ok_when_database_responds(app, client: TestClient):
    app.dependency_overrides[get_db] = lambda: FakeSession()

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "version": __version__}


def test_health_returns_503_when_database_unavailable(app, client: TestClient, caplog):
    outage = OperationalError("SELECT 1", {}, Exception("connection refused"))
    app.dependency_overrides[get_db] = lambda: FakeSession(error=outage)

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "database": "unavailable",
        "version": __version__,
    }
    assert "Database health check failed" in caplog.text
