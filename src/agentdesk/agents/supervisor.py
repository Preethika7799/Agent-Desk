from __future__ import annotations

from typing import Any


_AGENT_FOR_INTENT = {
    "SCHEDULING": "scheduler",
    "BILLING": "billing",
    "INQUIRY": "research",
    "RESEARCH": "research",
    "COMPLAINT": "research",
}


def _build_plan(intents: list[str]) -> list[dict[str, Any]]:
    return [{"agent": _AGENT_FOR_INTENT[i], "intent": i, "status": "pending"} for i in intents]


async def supervisor_node(state: dict[str, Any]) -> dict[str, Any]:
    plan = list(state.get("plan", []))
    if not plan:
        plan = _build_plan(list(state.get("intents", [])))

    idx = int(state.get("step_index", 0))
    tool_results = dict(state.get("tool_results", {}))
    if idx > 0 and idx - 1 < len(plan):
        prev = plan[idx - 1]
        key = f"{prev['agent']}_{prev['intent']}"
        prev["status"] = "done" if key in tool_results else prev.get("status", "done")

    complete = idx >= len(plan)
    status = "completed" if complete and state.get("status") != "failed" else state.get("status", "running")
    if status not in {"completed", "failed", "waiting_approval"}:
        status = "running"

    trace = list(state.get("agent_trace", []))
    trace.append({"agent": "supervisor", "action": "review", "step_index": idx, "status": status})

    current_intent = ""
    if idx < len(plan):
        current_intent = str(plan[idx]["intent"])

    return {
        "plan": plan,
        "current_agent": "supervisor",
        "current_intent": current_intent,
        "status": status,
        "agent_trace": trace,
    }
