from __future__ import annotations

from typing import Any

from agentdesk.tools.registry import ToolRegistry


async def research_node(state: dict[str, Any], tools: ToolRegistry) -> dict[str, Any]:
    query = str(state.get("user_request", ""))
    search = tools.call("web_search", query=query)
    summary = tools.call("summarize_findings", results=list(search.get("results", [])))
    tool_results = dict(state.get("tool_results", {}))
    key = f"research_{state.get('current_intent', 'RESEARCH')}"
    tool_results[key] = {"search": search, "summary": summary}
    trace = list(state.get("agent_trace", []))
    trace.append({"agent": "research", "action": "searched", "query": query})
    return {"tool_results": tool_results, "step_index": int(state.get("step_index", 0)) + 1, "current_agent": "research", "agent_trace": trace}
