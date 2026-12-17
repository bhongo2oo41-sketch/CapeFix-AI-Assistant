"""Customer chat endpoints.

Resource design (REST):

    POST /conversations                    start a conversation      -> 201
    GET  /conversations/{id}/messages      list its messages         -> 200
    POST /conversations/{id}/messages      send a message, get reply -> 201

Every request after the first must include the ``X-Conversation-Token`` header.
"""

import uuid

from fastapi import APIRouter, status

from app.api.deps import ChatServiceDep, ConversationToken
from app.schemas.chat import (
    ConversationCreated,
    MessageCreate,
    MessageExchange,
    MessageList,
    MessageRead,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])

NOT_FOUND = {status.HTTP_404_NOT_FOUND: {"description": "Unknown conversation or invalid token"}}


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ConversationCreated)
def start_conversation(chat: ChatServiceDep) -> ConversationCreated:
    """Start a new conversation and receive its access token."""
    conversation, token = chat.start_conversation()
    return ConversationCreated(
        id=conversation.id,
        token=token,
        status=conversation.status,
        created_at=conversation.created_at,
    )


@router.get("/{conversation_id}/messages", response_model=MessageList, responses=NOT_FOUND)
def list_messages(
    conversation_id: uuid.UUID, chat: ChatServiceDep, token: ConversationToken = None
) -> MessageList:
    """Return the conversation's messages, oldest first."""
    messages = chat.list_messages(conversation_id, token)
    return MessageList(messages=[MessageRead.model_validate(m) for m in messages])


@router.post(
    "/{conversation_id}/messages",
    status_code=status.HTTP_201_CREATED,
    response_model=MessageExchange,
    responses={
        **NOT_FOUND,
        status.HTTP_409_CONFLICT: {"description": "Conversation message limit reached"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "The AI assistant is unavailable"},
    },
)
def send_message(
    conversation_id: uuid.UUID,
    body: MessageCreate,
    chat: ChatServiceDep,
    token: ConversationToken = None,
) -> MessageExchange:
    """Send a customer message and receive the assistant's reply."""
    user_message, assistant_message = chat.send_message(conversation_id, token, body.content)
    return MessageExchange(
        user_message=MessageRead.model_validate(user_message),
        assistant_message=MessageRead.model_validate(assistant_message),
    )
