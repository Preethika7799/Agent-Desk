import pytest

from agentdesk.agents.research import research_node


class FakeTools:
    def call(self, name: str, **kwargs):
        if name == "web_search":
            return {"results": [{"title": "x", "url": "u", "content": "c"}]}
        if name == "summarize_findings":
            return {"summary": "ok"}
        raise KeyError


@pytest.mark.asyncio
async def test_research_uses_tools():
    out = await research_node({"user_request": "what plans", "tool_results": {}, "current_intent": "INQUIRY", "step_index": 0, "agent_trace": []}, FakeTools())
    assert "research_INQUIRY" in out["tool_results"]
