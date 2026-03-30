from __future__ import annotations

import asyncio
import json
import os
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx

from agentdesk.config import AgentDeskSettings
from agentdesk.exceptions import ProviderError
from agentdesk.providers.base import LLMProvider, LLMResponse, Message, TokenUsage


class OllamaProvider(LLMProvider):
    def __init__(self, settings: AgentDeskSettings) -> None:
        self._settings = settings
        self._base = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    async def chat(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        return await asyncio.to_thread(self.chat_sync, messages, **kwargs)

    def chat_sync(self, messages: list[Message], **kwargs: Any) -> LLMResponse:
        model = str(kwargs.get("model", self._settings.llm.model))
        payload = {
            "model": model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": {"temperature": self._settings.llm.temperature},
        }
        start = time.perf_counter()
        try:
            with httpx.Client(timeout=self._settings.llm.timeout_seconds) as client:
                r = client.post(f"{self._base}/api/chat", json=payload)
                r.raise_for_status()
                data = r.json()
        except Exception as exc:
            raise ProviderError(f"Ollama chat failed: {exc}") from exc
        return LLMResponse(
            content=str((data.get("message") or {}).get("content", "")),
            model=model,
            usage=TokenUsage(int(data.get("prompt_eval_count") or 0), int(data.get("eval_count") or 0), int(data.get("prompt_eval_count") or 0) + int(data.get("eval_count") or 0)),
            latency_ms=(time.perf_counter() - start) * 1000,
        )

    async def stream(self, messages: list[Message], **kwargs: Any) -> AsyncIterator[str]:
        payload = {
            "model": str(kwargs.get("model", self._settings.llm.model)),
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": True,
        }
        try:
            async with httpx.AsyncClient(timeout=self._settings.llm.timeout_seconds) as client:
                async with client.stream("POST", f"{self._base}/api/chat", json=payload) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        item = json.loads(line)
                        text = (item.get("message") or {}).get("content")
                        if text:
                            yield text
        except Exception as exc:
            raise ProviderError(f"Ollama stream failed: {exc}") from exc

    async def embed(self, texts: list[str]) -> list[list[float]]:
        out: list[list[float]] = []
        async with httpx.AsyncClient(timeout=self._settings.llm.timeout_seconds) as client:
            for t in texts:
                r = await client.post(f"{self._base}/api/embeddings", json={"model": "nomic-embed-text", "prompt": t})
                r.raise_for_status()
                out.append([float(x) for x in r.json().get("embedding", [])])
        return out
