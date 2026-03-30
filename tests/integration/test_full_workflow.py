import pytest

from agentdesk.config import reset_settings_cache
from agentdesk.graph.builder import build_graph
from agentdesk.graph.runner import WorkflowRunner
from agentdesk.tools.registry import GLOBAL_TOOL_REGISTRY


@pytest.mark.asyncio
async def test_full_workflow(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    from agentdesk.providers.base import LLMResponse, TokenUsage

    class DummyLLM:
        async def chat(self, messages, **kwargs):
            return LLMResponse(
                '{"intents": ["SCHEDULING", "BILLING"], "entities": {"amount": 1500}, "confidence": 0.9}',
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
        "messages": [{"role": "user", "content": "reschedule and pay"}],
        "user_request": "reschedule and pay",
        "intents": [],
        "entities": {},
        "current_intent": "",
        "current_agent": "",
        "workflow_id": "wf-int-1",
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
    assert out["status"] in {"running", "completed", "waiting_approval"}
