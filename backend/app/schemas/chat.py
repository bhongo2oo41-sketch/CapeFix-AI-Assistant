"""Request and response schemas for the chat API."""

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.models import ConversationStatus, MessageRole

MAX_MESSAGE_LENGTH = 2000

# Whitespace is stripped first, so "   " counts as empty and is rejected.
MessageContent = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_MESSAGE_LENGTH),
]


class MessageCreate(BaseModel):
    """Body of ``POST /conversations/{id}/messages``."""

    content: MessageContent


class MessageRead(BaseModel):
    # from_attributes lets Pydantic read values straight from an ORM object.
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: MessageRole
    content: str
    created_at: datetime


class ConversationCreated(BaseModel):
    """Returned once, when a conversation starts.

    ``token`` is shown only here; the client must store it and send it in the
    ``X-Conversation-Token`` header on every later request.
    """

    id: uuid.UUID
    token: str
    status: ConversationStatus
    created_at: datetime


class MessageList(BaseModel):
    # Wrapping the list in an object lets us add fields later (e.g. pagination)
    # without breaking clients.
    messages: list[MessageRead]


class MessageExchange(BaseModel):
    """The customer's stored message and the assistant's reply."""

    user_message: MessageRead
    assistant_message: MessageRead
