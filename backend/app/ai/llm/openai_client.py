"""LLM client backed by the OpenAI SDK.

Uses the Chat Completions API because it is also supported by most
OpenAI-compatible providers, so ``OPENAI_BASE_URL`` can point elsewhere.
"""

import logging
from collections.abc import Sequence

import openai

from app.ai.llm.base import ChatMessage, LLMError, LLMResponse

logger = logging.getLogger(__name__)


class OpenAIClient:
    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str | None = None,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
        client: openai.OpenAI | None = None,  # Injectable for tests
    ):
        self.model = model
        # The SDK retries temporary failures (connection errors, 429, 5xx) itself,
        # with exponential backoff, up to max_retries times.
        self._client = client or openai.OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
            max_retries=max_retries,
        )

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        try:
            completion = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
            )
        except openai.OpenAIError as exc:
            # Log the technical detail for us; callers get one generic error type.
            logger.warning("LLM request failed: %s", type(exc).__name__)
            raise LLMError("The language model request failed") from exc

        content = completion.choices[0].message.content if completion.choices else None
        if not content:
            raise LLMError("The language model returned an empty reply")

        usage = completion.usage
        return LLMResponse(
            content=content,
            model=completion.model,
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=usage.completion_tokens if usage else None,
        )
