from __future__ import annotations

import asyncio
import os
import time
from collections.abc import AsyncIterator
from typing import Any

from anthropic import Anthropic, AsyncAnthropic

from agentdesk.config import AgentDeskSettings
from agentdesk.exceptions import ProviderError
from agentdesk.providers.base import LLMProvider, LLMResponse, Message, TokenUsage


class AnthropicProvider(LLMProvider):
    def __init__(self, settings: AgentDeskSettings) -> None:
        self._settings = settings
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise ProviderError("ANTHROPIC_API_KEY is not set")
        self._sync = Anthropic(api_key=key, timeout=settings.llm.timeout_seconds)
        self._async = AsyncAnthropic(api_key=key, timeout=settings.llm.timeout_seconds)

    def _split(self, messages: list[Message]) -> tuple[str, list[dict[str, str]]]:
        system = ""
        rest: list[dict[str, str]] = []
        for m in messages:
            if m.role == "system":
                system = m.content
            else:
                rest.append({"role": m.role, "content": m.content})
        return system, rest

    async def chat(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        return await asyncio.to_thread(self.chat_sync, messages, **kwargs)

    def chat_sync(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        model = str(kwargs.get("model", self._settings.llm.model))
        system, rest = self._split(messages)
        start = time.perf_counter()
        try:
            resp = self._sync.messages.create(
                model=model,
                system=system,
                messages=rest,  # type: ignore[arg-type]
                max_tokens=int(kwargs.get("max_tokens", self._settings.llm.max_tokens)),
                temperature=float(kwargs.get("temperature", self._settings.llm.temperature)),
            )
        except Exception as exc:
            raise ProviderError(f"Anthropic chat failed: {exc}") from exc
        text = "".join([c.text for c in resp.content if c.type == "text"])
        it = int(getattr(resp.usage, "input_tokens", 0) or 0)
        ot = int(getattr(resp.usage, "output_tokens", 0) or 0)
        return LLMResponse(text, model, TokenUsage(it, ot, it + ot), latency_ms=(time.perf_counter() - start) * 1000)

    async def stream(self, messages: list[Message], **kwargs: Any) -> AsyncIterator[str]:
        model = str(kwargs.get("model", self._settings.llm.model))
        system, rest = self._split(messages)
        try:
            async with self._async.messages.stream(
                model=model,
                system=system,
                messages=rest,  # type: ignore[arg-type]
                max_tokens=int(kwargs.get("max_tokens", self._settings.llm.max_tokens)),
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except Exception as exc:
            raise ProviderError(f"Anthropic stream failed: {exc}") from exc

    async def embed(self, texts: list[str]) -> list[list[float]]:
        from agentdesk.providers.openai_provider import OpenAIProvider

        return await OpenAIProvider(self._settings).embed(texts)
