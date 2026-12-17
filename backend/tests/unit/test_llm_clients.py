"""Unit tests for the LLM clients and factory. No network calls are made."""

from types import SimpleNamespace

import httpx2
import openai
import pytest

from app.ai.llm import (
    ChatMessage,
    FakeLLMClient,
    LLMError,
    OpenAIClient,
    build_llm_client,
)
from app.core.config import Settings

PROMPT = [ChatMessage(role="user", content="Hello")]


def make_sdk(create):
    """A stand-in for ``openai.OpenAI`` exposing only ``chat.completions.create``."""
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def make_completion(content: str | None):
    return SimpleNamespace(
        model="test-model",
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(prompt_tokens=12, completion_tokens=5),
    )


# --- FakeLLMClient -----------------------------------------------------------


def test_fake_client_returns_scripted_replies_and_records_calls():
    fake = FakeLLMClient(replies=["First", "Second"])

    assert fake.complete(PROMPT).content == "First"
    assert fake.complete(PROMPT).content == "Second"
    assert len(fake.calls) == 2


def test_fake_client_can_simulate_failure():
    fake = FakeLLMClient(error=LLMError("down"))

    with pytest.raises(LLMError):
        fake.complete(PROMPT)


# --- OpenAIClient ------------------------------------------------------------


def test_openai_client_sends_messages_and_maps_response():
    received = {}

    def create(**kwargs):
        received.update(kwargs)
        return make_completion("Hi there!")

    client = OpenAIClient(api_key="test", model="test-model", client=make_sdk(create))

    response = client.complete(PROMPT)

    assert received["model"] == "test-model"
    assert received["messages"] == [{"role": "user", "content": "Hello"}]
    assert response.content == "Hi there!"
    assert (response.prompt_tokens, response.completion_tokens) == (12, 5)


def test_openai_client_translates_sdk_errors_into_llm_error():
    def create(**kwargs):
        raise openai.APITimeoutError(request=httpx2.Request("POST", "https://api.test"))

    client = OpenAIClient(api_key="test", model="test-model", client=make_sdk(create))

    with pytest.raises(LLMError):
        client.complete(PROMPT)


def test_openai_client_rejects_empty_reply():
    client = OpenAIClient(
        api_key="test", model="test-model", client=make_sdk(lambda **_: make_completion(None))
    )

    with pytest.raises(LLMError, match="empty"):
        client.complete(PROMPT)


# --- Factory -----------------------------------------------------------------


def test_factory_builds_fake_client_by_default():
    assert isinstance(build_llm_client(Settings(_env_file=None)), FakeLLMClient)


def test_factory_builds_openai_client_when_configured():
    settings = Settings(
        _env_file=None, llm_provider="openai", openai_api_key="sk-test", llm_model="test-model"
    )

    client = build_llm_client(settings)

    assert isinstance(client, OpenAIClient)
    assert client.model == "test-model"
