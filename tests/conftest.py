from __future__ import annotations

import pytest

from agentdesk.config import AgentDeskSettings, LLMConfig
from agentdesk.providers.base import LLMResponse, Message, TokenUsage


class DummyLLM:
    async def chat(self, messages: list[Message], **kwargs):
        _ = kwargs
        text = messages[-1].content.lower()
        if "reschedule" in text and "pay" in text:
            content = '{"intents": ["SCHEDULING", "BILLING"], "entities": {"amount": 200}, "confidence": 0.9}'
        elif "pay" in text:
            content = '{"intents": ["BILLING"], "entities": {"amount": 1500}, "confidence": 0.9}'
        else:
            content = '{"intents": ["SCHEDULING"], "entities": {}, "confidence": 0.9}'
        return LLMResponse(content=content, model="dummy", usage=TokenUsage(10, 5, 15))

    def chat_sync(self, messages: list[Message], **kwargs):
        raise NotImplementedError

    async def stream(self, messages: list[Message], **kwargs):
        yield "x"

    async def embed(self, texts: list[str]):
        return [[0.1] * 3 for _ in texts]


@pytest.fixture
def settings() -> AgentDeskSettings:
    return AgentDeskSettings(llm=LLMConfig(provider="openai", model="gpt-4o-mini"))


@pytest.fixture
def dummy_llm() -> DummyLLM:
    return DummyLLM()
