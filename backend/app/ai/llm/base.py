"""The LLM client interface used by the rest of the application.

Services depend on this small interface, not on the OpenAI SDK directly.
That gives us three benefits:

1. Tests use ``FakeLLMClient``: fast, free, deterministic, works offline.
2. The provider can change (OpenAI, an OpenAI-compatible service) through
   configuration, without touching business logic.
3. Provider-specific errors are translated into one ``LLMError`` type, so
   services only need to handle one kind of failure.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, Protocol

Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    """One message in the prompt sent to the model."""

    role: Role
    content: str


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class LLMError(Exception):
    """The model could not produce a reply (network error, timeout, bad key, ...)."""


class LLMClient(Protocol):
    """Anything with a matching ``complete`` method counts as an LLMClient.

    ``Protocol`` is Python's "structural typing": classes don't need to inherit
    from it, they just need the same method signature.
    """

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        """Return the model's reply to ``messages``. Raises ``LLMError`` on failure."""
        ...
