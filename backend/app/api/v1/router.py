"""Aggregates all version-1 routers under one ``APIRouter``.

Versioning the URL (``/api/v1``) lets us introduce breaking changes later as
``/api/v2`` without breaking existing clients.
"""

from fastapi import APIRouter

from app.api.v1 import conversations, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(conversations.router)
