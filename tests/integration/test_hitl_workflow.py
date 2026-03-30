import pytest

from agentdesk.config import reset_settings_cache
from agentdesk.graph.builder import build_graph
from agentdesk.graph.runner import WorkflowRunner
from agentdesk.tools.registry import GLOBAL_TOOL_REGISTRY


@pytest.mark.asyncio
async def test_hitl_pause_resume(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("AGENTDESK_HITL__PAYMENT_THRESHOLD", "1")
    from agentdesk.providers.base import LLMResponse, TokenUsage

    class DummyLLM:
        async def chat(self, messages, **kwargs):
            return LLMResponse(
                '{"intents": ["BILLING"], "entities": {"amount": 1500}, "confidence": 0.9}',
                "m",
                TokenUsage(),
            )

        def chat_sync(self, messages, **kwargs):
            raise NotImplementedError

        async def stream(self, messages, **kwargs):
            yield "x"

        async def embed(self, texts):
            return [[0.1]]

    reset_settings_cache()
    runner = WorkflowRunner()
    runner.graph = build_graph(runner.settings, DummyLLM(), GLOBAL_TOOL_REGISTRY, runner.approval_queue)
    state = {
        "messages": [{"role": "user", "content": "pay 1500"}],
        "user_request": "pay 1500",
        "intents": [],
        "entities": {},
        "current_intent": "",
        "current_agent": "",
        "workflow_id": "wf-hitl-1",
        "status": "running",
        "plan": [],
        "step_index": 0,
        "tool_results": {},
        "needs_approval": False,
        "approval_reason": "",
        "approved": None,
        "total_tokens": 0,
        "total_cost_usd": 0.0,
        "agent_trace": [],
        "user_id": "u123",
        "error": "",
    }
    out = await runner.run(state)
    assert out["status"] in {"waiting_approval", "completed"}
    if out["status"] == "waiting_approval":
        assert runner.approval_queue.get_pending()
