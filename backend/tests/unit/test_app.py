"""Unit tests for application-level configuration (docs, CORS)."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

ALLOWED_ORIGIN = "http://localhost:5173"


def make_client(**overrides) -> TestClient:
    settings = Settings(_env_file=None, cors_origins=[ALLOWED_ORIGIN], **overrides)
    return TestClient(create_app(settings))


def test_api_docs_available_outside_production():
    client = make_client(environment="development")

    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200


def test_api_docs_disabled_in_production():
    client = make_client(environment="production")

    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def _preflight(client: TestClient, origin: str):
    """Simulate the OPTIONS request a browser sends before a cross-origin call."""
    return client.options(
        "/api/v1/health",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )


def test_cors_allows_configured_frontend_origin():
    response = _preflight(make_client(), ALLOWED_ORIGIN)

    assert response.headers.get("access-control-allow-origin") == ALLOWED_ORIGIN


def test_cors_rejects_unknown_origin():
    response = _preflight(make_client(), "https://evil.example")

    assert "access-control-allow-origin" not in response.headers
