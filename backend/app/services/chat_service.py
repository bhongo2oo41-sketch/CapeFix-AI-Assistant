"""Chat business logic: starting conversations and exchanging messages.

This module knows nothing about HTTP. It raises domain exceptions (below),
which the API layer translates into HTTP status codes.
"""

import logging
import uuid

from sqlalchemy.orm import Session

from app.ai.llm import LLMClient, LLMError
from app.ai.prompts import build_chat_messages
from app.core.config import Settings
from app.core.security import generate_token, hash_token, verify_token
from app.models import Conversation, Message, MessageRole
from app.repositories.conversation_repository import ConversationRepository

logger = logging.getLogger(__name__)


class ConversationNotFoundError(Exception):
    """No conversation with this ID, or the access token is wrong.

    Both cases are deliberately the same error, so callers cannot discover
    which conversation IDs exist.
    """


class ConversationLimitReachedError(Exception):
    """The conversation has reached its maximum number of messages."""


class AssistantUnavailableError(Exception):
    """The AI could not reply. The customer's message has still been saved."""


class ChatService:
    def __init__(self, session: Session, llm: LLMClient, settings: Settings):
        self.session = session
        self.llm = llm
        self.settings = settings
        self.conversations = ConversationRepository(session)

    def start_conversation(self) -> tuple[Conversation, str]:
        """Create a conversation. Returns it with its plain token (shown only once)."""
        token = generate_token()
        conversation = self.conversations.create(token_hash=hash_token(token))
        self.session.commit()
        logger.info("Conversation %s started", conversation.id)
        return conversation, token

    def get_conversation(self, conversation_id: uuid.UUID, token: str | None) -> Conversation:
        """Return the conversation if the token is valid; otherwise raise NotFound."""
        conversation = self.conversations.get(conversation_id)
        if conversation is None or not token or not verify_token(token, conversation.token_hash):
            raise ConversationNotFoundError
        return conversation

    def list_messages(self, conversation_id: uuid.UUID, token: str | None) -> list[Message]:
        conversation = self.get_conversation(conversation_id, token)
        return self.conversations.list_messages(conversation.id)

    def send_message(
        self, conversation_id: uuid.UUID, token: str | None, content: str
    ) -> tuple[Message, Message]:
        """Store the customer's message, get the AI's reply, store and return both."""
        conversation = self.get_conversation(conversation_id, token)

        # Each exchange adds two messages (customer + assistant).
        if self.conversations.count_messages(conversation.id) + 2 > (
            self.settings.max_messages_per_conversation
        ):
            raise ConversationLimitReachedError

        user_message = self.conversations.add_message(
            conversation_id=conversation.id, role=MessageRole.USER, content=content
        )
        # Commit now, so the customer's message is kept even if the AI call fails.
        self.session.commit()

        history = self.conversations.recent_messages(
            conversation.id, limit=self.settings.chat_history_limit
        )
        try:
            reply = self.llm.complete(build_chat_messages(history))
        except LLMError as exc:
            logger.error("Assistant unavailable for conversation %s", conversation.id)
            raise AssistantUnavailableError from exc

        assistant_message = self.conversations.add_message(
            conversation_id=conversation.id,
            role=MessageRole.ASSISTANT,
            content=reply.content,
            model=reply.model,
            prompt_tokens=reply.prompt_tokens,
            completion_tokens=reply.completion_tokens,
        )
        self.session.commit()
        return user_message, assistant_message
