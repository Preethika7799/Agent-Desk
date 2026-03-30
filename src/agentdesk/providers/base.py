from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Message:
    role: str
    content: str


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResponse:
    content: str
    model: str
    usage: TokenUsage = field(default_factory=TokenUsage)
    cost_usd: float = 0.0
    latency_ms: float = 0.0
    raw: dict[str, Any] | None = None


class LLMProvider(ABC):
    @abstractmethod
    async def chat(self, messages: list[Message], **kwargs: Any) -> LLMResponse: ...

    @abstractmethod
    def chat_sync(self, messages: list[Message], **kwargs: Any) -> LLMResponse: ...

    @abstractmethod
    async def stream(self, messages: list[Message], **kwargs: Any) -> AsyncIterator[str]: ...

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]: ...
