"""Reusable FastAPI dependencies.

``Annotated`` aliases keep endpoint signatures short and consistent:

    def endpoint(db: DbSession): ...

instead of repeating ``db: Session = Depends(get_db)`` everywhere.
"""

from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.ai.llm import LLMClient, get_llm_client
from app.core.config import Settings, get_settings
from app.core.db import get_db
from app.services.chat_service import ChatService

DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]
LLM = Annotated[LLMClient, Depends(get_llm_client)]


def get_chat_service(db: DbSession, llm: LLM, settings: AppSettings) -> ChatService:
    """Build a ChatService for this request from its dependencies."""
    return ChatService(session=db, llm=llm, settings=settings)


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]

# Optional at the HTTP level: a missing token is treated like a wrong one (404),
# rather than FastAPI's default 422, so we never hint that a conversation exists.
ConversationToken = Annotated[str | None, Header(alias="X-Conversation-Token")]
