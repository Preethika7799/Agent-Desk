from __future__ import annotations

from typing import Any

from langgraph.graph import END, StateGraph

from agentdesk.agents.billing import billing_node
from agentdesk.agents.receptionist import receptionist_node
from agentdesk.agents.research import research_node
from agentdesk.agents.scheduler import scheduler_node
from agentdesk.agents.supervisor import supervisor_node
from agentdesk.graph.checkpointer import build_checkpointer
from agentdesk.graph.edges import route_next_agent
from agentdesk.hitl.approval import get_approval_reason
from agentdesk.hitl.queue import ApprovalQueue


def build_graph(settings: Any, llm: Any, tools: Any, approval_queue: ApprovalQueue):
    async def _receptionist(state: dict[str, Any]) -> dict[str, Any]:
        return await receptionist_node(state, llm)

    async def _supervisor(state: dict[str, Any]) -> dict[str, Any]:
        return await supervisor_node(state)

    async def _scheduler(state: dict[str, Any]) -> dict[str, Any]:
        return await scheduler_node(state, tools)

    async def _billing(state: dict[str, Any]) -> dict[str, Any]:
        return await billing_node(state, tools, settings)

    async def _research(state: dict[str, Any]) -> dict[str, Any]:
        return await research_node(state, tools)

    async def _human_approval(state: dict[str, Any]) -> dict[str, Any]:
        if not state.get("needs_approval", False):
            trace = list(state.get("agent_trace", []))
            trace.append({"agent": "human_approval", "action": "not_required"})
            return {"status": "running", "agent_trace": trace}

        if state.get("approved") is True:
            trace = list(state.get("agent_trace", []))
            trace.append({"agent": "human_approval", "action": "approved"})
            return {
                "needs_approval": False,
                "status": "running",
                "step_index": int(state.get("step_index", 0)) + 1,
                "agent_trace": trace,
            }
        if state.get("approved") is False:
            trace = list(state.get("agent_trace", []))
            trace.append({"agent": "human_approval", "action": "rejected"})
            return {"status": "failed", "error": "Approval rejected", "agent_trace": trace}

        reason = get_approval_reason(state, settings)
        approval_id = approval_queue.add_to_queue(str(state.get("workflow_id")), reason, {"state": state})
        trace = list(state.get("agent_trace", []))
        trace.append({"agent": "human_approval", "action": "queued", "approval_id": approval_id, "reason": reason})
        return {"status": "waiting_approval", "approval_reason": reason, "agent_trace": trace}

    graph = StateGraph(dict)
    graph.add_node("receptionist", _receptionist)
    graph.add_node("supervisor", _supervisor)
    graph.add_node("scheduler", _scheduler)
    graph.add_node("billing", _billing)
    graph.add_node("research", _research)
    graph.add_node("human_approval", _human_approval)

    graph.set_entry_point("receptionist")
    graph.add_edge("receptionist", "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_next_agent,
        {
            "scheduler": "scheduler",
            "billing": "billing",
            "research": "research",
            "human_approval": "human_approval",
            "end": END,
        },
    )
    graph.add_edge("scheduler", "supervisor")
    graph.add_edge("billing", "human_approval")
    graph.add_edge("research", "supervisor")
    graph.add_edge("human_approval", "supervisor")
    return graph.compile(checkpointer=build_checkpointer(settings))
