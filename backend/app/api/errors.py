"""Translate domain exceptions into HTTP error responses.

Services raise meaningful exceptions (``ConversationNotFoundError`` ...)
without knowing about HTTP. This module maps each one to a status code and a
safe, customer-friendly message in FastAPI's standard ``{"detail": ...}`` shape.
Registering handlers once keeps endpoints free of repetitive try/except blocks.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.services.chat_service import (
    AssistantUnavailableError,
    ConversationLimitReachedError,
    ConversationNotFoundError,
)

ERROR_RESPONSES: dict[type[Exception], tuple[int, str]] = {
    ConversationNotFoundError: (
        status.HTTP_404_NOT_FOUND,
        "Conversation not found.",
    ),
    ConversationLimitReachedError: (
        status.HTTP_409_CONFLICT,
        "This conversation has reached its message limit. Please start a new conversation.",
    ),
    AssistantUnavailableError: (
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "The assistant is temporarily unavailable. Please try again in a moment.",
    ),
}


def _make_handler(status_code: int, detail: str):
    """Create an exception handler that always returns this status and message."""

    async def handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": detail})

    return handler


def register_exception_handlers(app: FastAPI) -> None:
    for exception_class, (status_code, detail) in ERROR_RESPONSES.items():
        app.add_exception_handler(exception_class, _make_handler(status_code, detail))
