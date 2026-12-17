"""LLM client package: interface, implementations and factory."""

from functools import lru_cache

from app.ai.llm.base import ChatMessage, LLMClient, LLMError, LLMResponse
from app.ai.llm.fake import FakeLLMClient
from app.ai.llm.openai_client import OpenAIClient
from app.core.config import Settings, get_settings


def build_llm_client(settings: Settings) -> LLMClient:
    """Create the LLM client selected by ``LLM_PROVIDER``."""
    if settings.llm_provider == "openai":
        # Settings validation already guarantees these; this check also narrows types.
        if settings.openai_api_key is None or settings.llm_model is None:
            raise RuntimeError("OPENAI_API_KEY and LLM_MODEL are required for LLM_PROVIDER=openai")
        return OpenAIClient(
            api_key=settings.openai_api_key.get_secret_value(),
            model=settings.llm_model,
            base_url=settings.openai_base_url,
            timeout_seconds=settings.llm_timeout_seconds,
            max_retries=settings.llm_max_retries,
        )
    return FakeLLMClient()


@lru_cache
def get_llm_client() -> LLMClient:
    """FastAPI dependency: one shared client (it holds a reusable HTTP connection pool)."""
    return build_llm_client(get_settings())


__all__ = [
    "ChatMessage",
    "FakeLLMClient",
    "LLMClient",
    "LLMError",
    "LLMResponse",
    "OpenAIClient",
    "build_llm_client",
    "get_llm_client",
]
