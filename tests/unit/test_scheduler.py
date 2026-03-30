import pytest

from agentdesk.agents.scheduler import scheduler_node
from agentdesk.tools.registry import GLOBAL_TOOL_REGISTRY


@pytest.mark.asyncio
async def test_scheduler_books_slot():
    state = {"entities": {}, "user_id": "u1", "tool_results": {}, "current_intent": "SCHEDULING", "step_index": 0, "agent_trace": []}
    out = await scheduler_node(state, GLOBAL_TOOL_REGISTRY)
    assert "scheduler_SCHEDULING" in out["tool_results"]
