"""Integration tests for ChatService against the real test database."""

import uuid

import pytest

from app.ai.llm import FakeLLMClient, LLMError
from app.core.config import Settings
from app.models import MessageRole
from app.services.chat_service import (
    AssistantUnavailableError,
    ChatService,
    ConversationLimitReachedError,
    ConversationNotFoundError,
)

pytestmark = pytest.mark.integration


def make_service(db_session, llm=None, **settings_overrides) -> ChatService:
    settings = Settings(_env_file=None, **settings_overrides)
    return ChatService(session=db_session, llm=llm or FakeLLMClient(), settings=settings)


def test_start_conversation_stores_only_token_hash(db_session):
    service = make_service(db_session)

    conversation, token = service.start_conversation()

    assert conversation.id is not None
    assert conversation.token_hash != token
    assert service.get_conversation(conversation.id, token) == conversation


def test_send_message_stores_both_messages_and_returns_reply(db_session):
    service = make_service(db_session, llm=FakeLLMClient(replies=["We can help with that!"]))
    conversation, token = service.start_conversation()

    user_message, assistant_message = service.send_message(
        conversation.id, token, "My geyser is leaking"
    )

    assert user_message.role == MessageRole.USER
    assert assistant_message.role == MessageRole.ASSISTANT
    assert assistant_message.content == "We can help with that!"
    assert assistant_message.model == "fake-model"
    assert service.list_messages(conversation.id, token) == [user_message, assistant_message]


def test_prompt_includes_system_prompt_and_conversation_history(db_session):
    llm = FakeLLMClient(replies=["Reply 1", "Reply 2"])
    service = make_service(db_session, llm=llm)
    conversation, token = service.start_conversation()

    service.send_message(conversation.id, token, "Hello")
    service.send_message(conversation.id, token, "Do you paint houses?")

    second_prompt = llm.calls[1]
    assert second_prompt[0].role == "system"
    assert [(m.role, m.content) for m in second_prompt[1:]] == [
        ("user", "Hello"),
        ("assistant", "Reply 1"),
        ("user", "Do you paint houses?"),
    ]


def test_only_recent_history_is_sent_to_the_llm(db_session):
    llm = FakeLLMClient()
    service = make_service(db_session, llm=llm, chat_history_limit=3)
    conversation, token = service.start_conversation()

    for i in range(3):
        service.send_message(conversation.id, token, f"Message {i}")

    last_prompt = llm.calls[-1]
    assert len(last_prompt) == 1 + 3  # system prompt + 3 most recent messages
    assert last_prompt[-1].content == "Message 2"


def test_customer_message_is_kept_when_assistant_fails(db_session):
    service = make_service(db_session, llm=FakeLLMClient(error=LLMError("timeout")))
    conversation, token = service.start_conversation()

    with pytest.raises(AssistantUnavailableError):
        service.send_message(conversation.id, token, "Is anyone there?")

    messages = service.list_messages(conversation.id, token)
    assert [(m.role, m.content) for m in messages] == [(MessageRole.USER, "Is anyone there?")]


def test_message_limit_is_enforced(db_session):
    service = make_service(db_session, max_messages_per_conversation=4)
    conversation, token = service.start_conversation()
    service.send_message(conversation.id, token, "One")
    service.send_message(conversation.id, token, "Two")

    with pytest.raises(ConversationLimitReachedError):
        service.send_message(conversation.id, token, "Three")


@pytest.mark.parametrize("token", [None, "", "wrong-token"])
def test_invalid_token_is_treated_as_not_found(db_session, token):
    service = make_service(db_session)
    conversation, _ = service.start_conversation()

    with pytest.raises(ConversationNotFoundError):
        service.get_conversation(conversation.id, token)


def test_unknown_conversation_is_not_found(db_session):
    service = make_service(db_session)

    with pytest.raises(ConversationNotFoundError):
        service.get_conversation(uuid.uuid4(), "any-token")
