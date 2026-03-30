import pytest

from agentdesk.agents.billing import billing_node
from agentdesk.config import AgentDeskSettings
from agentdesk.tools.registry import GLOBAL_TOOL_REGISTRY


@pytest.mark.asyncio
async def test_billing_approval_trigger(settings: AgentDeskSettings):
    state = {"entities": {"amount": 1500}, "user_id": "u123", "tool_results": {}, "current_intent": "BILLING", "step_index": 0, "agent_trace": []}
    out = await billing_node(state, GLOBAL_TOOL_REGISTRY, settings)
    assert out["needs_approval"] is True
