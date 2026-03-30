import pytest

from agentdesk.agents.receptionist import receptionist_node


@pytest.mark.asyncio
async def test_receptionist_multi_intent(dummy_llm):
    state = {"user_request": "reschedule and pay", "agent_trace": [], "total_tokens": 0, "total_cost_usd": 0.0}
    out = await receptionist_node(state, dummy_llm)
    assert out["intents"] == ["SCHEDULING", "BILLING"]
