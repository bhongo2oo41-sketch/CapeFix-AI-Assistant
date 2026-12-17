"""Integration tests for the conversations API (HTTP -> service -> database)."""

import uuid

import pytest

from app.ai.llm import FakeLLMClient, LLMError, get_llm_client
from app.schemas.chat import MAX_MESSAGE_LENGTH

pytestmark = pytest.mark.integration

BASE = "/api/v1/conversations"


def start(client) -> tuple[str, dict[str, str]]:
    """Start a conversation; return its id and the auth header for later calls."""
    response = client.post(BASE)
    assert response.status_code == 201
    body = response.json()
    return body["id"], {"X-Conversation-Token": body["token"]}


def test_start_conversation_returns_id_and_token(client):
    response = client.post(BASE)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "token", "status", "created_at"}
    assert body["status"] == "active"
    assert "token_hash" not in body


def test_full_chat_flow(client):
    conversation_id, headers = start(client)

    sent = client.post(
        f"{BASE}/{conversation_id}/messages", json={"content": "  Hi there  "}, headers=headers
    )

    assert sent.status_code == 201
    exchange = sent.json()
    assert exchange["user_message"]["content"] == "Hi there"  # Whitespace stripped
    assert exchange["user_message"]["role"] == "user"
    assert exchange["assistant_message"]["role"] == "assistant"

    history = client.get(f"{BASE}/{conversation_id}/messages", headers=headers)

    assert history.status_code == 200
    assert [m["role"] for m in history.json()["messages"]] == ["user", "assistant"]


@pytest.mark.parametrize(
    "headers",
    [{}, {"X-Conversation-Token": "wrong-token"}],
    ids=["missing-token", "wrong-token"],
)
def test_access_without_valid_token_returns_404(client, headers):
    conversation_id, _ = start(client)

    response = client.get(f"{BASE}/{conversation_id}/messages", headers=headers)

    assert response.status_code == 404
    assert response.json() == {"detail": "Conversation not found."}


def test_unknown_conversation_returns_404(client):
    response = client.get(
        f"{BASE}/{uuid.uuid4()}/messages", headers={"X-Conversation-Token": "anything"}
    )

    assert response.status_code == 404


def test_malformed_conversation_id_returns_422(client):
    response = client.get(f"{BASE}/not-a-uuid/messages")

    assert response.status_code == 422


@pytest.mark.parametrize(
    "content",
    ["", "    ", "x" * (MAX_MESSAGE_LENGTH + 1)],
    ids=["empty", "whitespace-only", "too-long"],
)
def test_invalid_message_content_returns_422(client, content):
    conversation_id, headers = start(client)

    response = client.post(
        f"{BASE}/{conversation_id}/messages", json={"content": content}, headers=headers
    )

    assert response.status_code == 422


def test_assistant_failure_returns_503_with_friendly_message(app, client):
    conversation_id, headers = start(client)
    app.dependency_overrides[get_llm_client] = lambda: FakeLLMClient(error=LLMError("down"))

    response = client.post(
        f"{BASE}/{conversation_id}/messages", json={"content": "Hello?"}, headers=headers
    )

    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]
    # The customer's message was still saved.
    history = client.get(f"{BASE}/{conversation_id}/messages", headers=headers).json()
    assert [m["content"] for m in history["messages"]] == ["Hello?"]
