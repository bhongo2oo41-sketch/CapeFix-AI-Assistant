"""Integration test: the health endpoint against the real test database."""

import pytest

from app import __version__

pytestmark = pytest.mark.integration


def test_health_reports_ok_with_real_database(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "version": __version__}
