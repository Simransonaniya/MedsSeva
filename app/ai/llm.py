import logging
from abc import ABC, abstractmethod
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        ...


class MockProvider(LLMProvider):
    """Used when no HF_TOKEN is configured, or as a safe fallback.
    Produces a simple templated response instead of calling any external API."""

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        return (
            "Based on the information available, here is what I found. "
            "Please see the details below, and remember to consult a doctor for "
            "personalized medical advice."
        )


class HuggingFaceProvider(LLMProvider):
    def __init__(self) -> None:
        from huggingface_hub import InferenceClient

        self._client = InferenceClient(model=settings.PRIMARY_MODEL, token=settings.HF_TOKEN or None)

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        import anyio

        def _call() -> str:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
            response = self._client.chat_completion(
                messages=messages,
                max_tokens=400,
                temperature=0.4,
            )
            return response.choices[0].message.content

        try:
            with anyio.fail_after(settings.LLM_TIMEOUT_SECONDS):
                return await anyio.to_thread.run_sync(_call)
        except Exception as exc:  # noqa: BLE001
            logger.error("HuggingFace generation failed: %s", exc)
            raise


_provider_instance: Optional[LLMProvider] = None


def get_llm_provider() -> LLMProvider:
    global _provider_instance
    if _provider_instance is not None:
        return _provider_instance

    if settings.LLM_PROVIDER == "huggingface" and settings.HF_TOKEN:
        try:
            _provider_instance = HuggingFaceProvider()
            logger.info("Using HuggingFaceProvider with model %s", settings.PRIMARY_MODEL)
            return _provider_instance
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to initialize HuggingFaceProvider, falling back to Mock: %s", exc)

    logger.warning("Using MockProvider (no valid HF_TOKEN configured)")
    _provider_instance = MockProvider()
    return _provider_instance
