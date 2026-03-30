from __future__ import annotations

import asyncio
import os
import time
from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI, OpenAI

from agentdesk.config import AgentDeskSettings
from agentdesk.exceptions import ProviderError
from agentdesk.providers.base import LLMProvider, LLMResponse, Message, TokenUsage


def _estimate_cost(model: str, pt: int, ct: int) -> float:
    prices: dict[str, tuple[float, float]] = {"gpt-4o-mini": (0.15, 0.6), "gpt-4o": (2.5, 10.0)}
    key = "gpt-4o-mini" if "mini" in model else "gpt-4o"
    inp, out = prices[key]
    return (pt / 1_000_000) * inp + (ct / 1_000_000) * out


class OpenAIProvider(LLMProvider):
    def __init__(self, settings: AgentDeskSettings) -> None:
        self._settings = settings
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ProviderError("OPENAI_API_KEY is not set")
        self._sync = OpenAI(api_key=api_key, base_url=settings.llm.base_url, timeout=settings.llm.timeout_seconds)
        self._async = AsyncOpenAI(api_key=api_key, base_url=settings.llm.base_url, timeout=settings.llm.timeout_seconds)

    async def chat(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        return await asyncio.to_thread(self.chat_sync, messages, **kwargs)

    def chat_sync(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        model = str(kwargs.get("model", self._settings.llm.model))
        start = time.perf_counter()
        try:
            resp = self._sync.chat.completions.create(
                model=model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=float(kwargs.get("temperature", self._settings.llm.temperature)),
                max_tokens=int(kwargs.get("max_tokens", self._settings.llm.max_tokens)),
            )
        except Exception as exc:
            raise ProviderError(f"OpenAI chat failed: {exc}") from exc
        usage = resp.usage
        pt = usage.prompt_tokens if usage else 0
        ct = usage.completion_tokens if usage else 0
        return LLMResponse(
            content=resp.choices[0].message.content or "",
            model=model,
            usage=TokenUsage(pt, ct, (usage.total_tokens if usage else pt + ct)),
            cost_usd=_estimate_cost(model, pt, ct),
            latency_ms=(time.perf_counter() - start) * 1000,
        )

    async def stream(self, messages: list[Message], **kwargs: Any) -> AsyncIterator[str]:
        model = str(kwargs.get("model", self._settings.llm.model))
        try:
            stream = await self._async.chat.completions.create(
                model=model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=float(kwargs.get("temperature", self._settings.llm.temperature)),
                max_tokens=int(kwargs.get("max_tokens", self._settings.llm.max_tokens)),
                stream=True,
            )
            async for chunk in stream:
                text = chunk.choices[0].delta.content
                if text:
                    yield text
        except Exception as exc:
            raise ProviderError(f"OpenAI stream failed: {exc}") from exc

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            resp = await self._async.embeddings.create(model="text-embedding-3-small", input=texts)
        except Exception as exc:
            raise ProviderError(f"OpenAI embed failed: {exc}") from exc
        ordered = sorted(resp.data, key=lambda x: x.index)
        return [list(d.embedding) for d in ordered]
