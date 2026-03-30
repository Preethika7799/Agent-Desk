from agentdesk.graph.builder import build_graph
from agentdesk.hitl.queue import ApprovalQueue


class DummyLLM:
    async def chat(self, messages, **kwargs):
        from agentdesk.providers.base import LLMResponse, TokenUsage

        return LLMResponse('{"intents": ["SCHEDULING"], "entities": {}, "confidence": 1}', 'm', TokenUsage())

    def chat_sync(self, messages, **kwargs):
        raise NotImplementedError

    async def stream(self, messages, **kwargs):
        yield "x"

    async def embed(self, texts):
        return [[0.1]]


class DummyTools:
    def call(self, name, **kwargs):
        return {}


def test_graph_builder_compiles(settings):
    q = ApprovalQueue(settings.redis.url)
    graph = build_graph(settings, DummyLLM(), DummyTools(), q)
    assert graph is not None
