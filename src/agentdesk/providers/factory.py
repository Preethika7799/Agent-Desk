from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from agentdesk.config import AgentDeskSettings
from agentdesk.exceptions import ProviderError
from agentdesk.providers.anthropic_provider import AnthropicProvider
from agentdesk.providers.base import LLMProvider, LLMResponse, Message
from agentdesk.providers.ollama_provider import OllamaProvider
from agentdesk.providers.openai_provider import OpenAIProvider


@dataclass
class ProviderCostTracker:
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    call_count: int = 0

    def record(self, response: LLMResponse) -> None:
        self.total_cost_usd += response.cost_usd
        self.total_tokens += response.usage.total_tokens
        self.call_count += 1


@dataclass
class ProviderBundle:
    llm: LLMProvider
    costs: ProviderCostTracker = field(default_factory=ProviderCostTracker)


class RetryingProvider(LLMProvider):
    def __init__(self, inner: LLMProvider, tracker: ProviderCostTracker) -> None:
        self._inner = inner
        self._tracker = tracker

    @retry(reraise=True, stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=6), retry=retry_if_exception_type(ProviderError))
    async def chat(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        out = await self._inner.chat(messages, **kwargs)
        self._tracker.record(out)
        return out

    def chat_sync(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        out = self._inner.chat_sync(messages, **kwargs)
        self._tracker.record(out)
        return out

    async def stream(self, messages: list[Message], **kwargs: Any):
        async for chunk in self._inner.stream(messages, **kwargs):
            yield chunk

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return await self._inner.embed(texts)


class ProviderFactory:
    @staticmethod
    def create(settings: AgentDeskSettings) -> ProviderBundle:
        p = settings.llm.provider
        if p == "openai":
            inner: LLMProvider = OpenAIProvider(settings)
        elif p == "anthropic":
            inner = AnthropicProvider(settings)
        elif p == "ollama":
            inner = OllamaProvider(settings)
        else:
            raise ProviderError(f"Unsupported provider: {p}")
        tracker = ProviderCostTracker()
        return ProviderBundle(llm=RetryingProvider(inner, tracker), costs=tracker)
