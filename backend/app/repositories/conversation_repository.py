"""Database access for conversations and messages.

Repositories only *flush* (send SQL so IDs and defaults are filled in); they
never *commit*. Committing is a business decision made by the service layer,
which may need several repository calls to succeed or fail together.
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Conversation, Message, MessageRole


class ConversationRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, *, token_hash: str) -> Conversation:
        conversation = Conversation(token_hash=token_hash)
        self.session.add(conversation)
        self.session.flush()
        self.session.refresh(conversation)  # Load server-generated values (created_at)
        return conversation

    def get(self, conversation_id: uuid.UUID) -> Conversation | None:
        return self.session.get(Conversation, conversation_id)

    def add_message(
        self,
        *,
        conversation_id: uuid.UUID,
        role: MessageRole,
        content: str,
        model: str | None = None,
        prompt_tokens: int | None = None,
        completion_tokens: int | None = None,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )
        self.session.add(message)
        self.session.flush()
        self.session.refresh(message)
        return message

    def list_messages(self, conversation_id: uuid.UUID) -> list[Message]:
        """All messages of a conversation, oldest first."""
        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        return list(self.session.scalars(query))

    def recent_messages(self, conversation_id: uuid.UUID, limit: int) -> list[Message]:
        """The ``limit`` most recent messages, returned oldest first.

        We fetch newest-first (so LIMIT keeps the latest ones), then reverse.
        """
        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        return list(reversed(self.session.scalars(query).all()))

    def count_messages(self, conversation_id: uuid.UUID) -> int:
        query = select(func.count()).where(Message.conversation_id == conversation_id)
        return self.session.scalar(query) or 0
