"""A fake LLM client for tests and free local development."""

from collections.abc import Sequence

from app.ai.llm.base import ChatMessage, LLMError, LLMResponse

DEFAULT_REPLY = (
    "Thanks for contacting CapeFix Services! (This is a placeholder reply from "
    "the fake AI. Set LLM_PROVIDER=openai to use a real model.)"
)


class FakeLLMClient:
    """Returns scripted replies and records every prompt it receives.

    Args:
        replies: Replies to return in order; once used up, ``DEFAULT_REPLY``.
        error: If given, every call raises this ``LLMError`` instead.
    """

    model = "fake-model"

    def __init__(self, replies: Sequence[str] = (), error: LLMError | None = None):
        self._replies = list(replies)
        self._error = error
        self.calls: list[list[ChatMessage]] = []  # Inspected by tests

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        self.calls.append(list(messages))
        if self._error is not None:
            raise self._error
        content = self._replies.pop(0) if self._replies else DEFAULT_REPLY
        return LLMResponse(content=content, model=self.model, prompt_tokens=0, completion_tokens=0)
