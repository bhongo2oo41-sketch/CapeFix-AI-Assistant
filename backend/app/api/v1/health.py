"""Health-check endpoint.

Used by developers, uptime monitors and hosting platforms to see whether the
API is running and can reach its database.
"""

from typing import Literal

from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from app import __version__
from app.api.deps import DbSession
from app.services.health_service import is_database_available

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["ok", "unavailable"]
    version: str


@router.get(
    "/health",
    response_model=HealthResponse,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": HealthResponse}},
)
def health_check(db: DbSession, response: Response) -> HealthResponse:
    """Report API and database health.

    Returns **200** when everything works and **503 Service Unavailable** when
    the database cannot be reached, so monitors can alert on the status code.
    """
    if is_database_available(db):
        return HealthResponse(status="ok", database="ok", version=__version__)

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(status="degraded", database="unavailable", version=__version__)
