import pytest

from agentdesk.agents.supervisor import supervisor_node


@pytest.mark.asyncio
async def test_supervisor_plan_builds():
    state = {"intents": ["SCHEDULING", "BILLING"], "plan": [], "step_index": 0, "tool_results": {}, "agent_trace": []}
    out = await supervisor_node(state)
    assert len(out["plan"]) == 2
    assert out["plan"][0]["agent"] == "scheduler"
