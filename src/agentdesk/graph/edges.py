from __future__ import annotations

from typing import Any


def route_next_agent(state: dict[str, Any]) -> str:
    if state.get("status") == "failed":
        return "end"
    if state.get("status") == "waiting_approval":
        return "end"
    plan = list(state.get("plan", []))
    idx = int(state.get("step_index", 0))
    if idx >= len(plan):
        return "end"
    next_agent = str(plan[idx].get("agent", "research"))
    if next_agent not in {"scheduler", "billing", "research", "human_approval"}:
        return "research"
    return next_agent


def check_needs_approval(state: dict[str, Any]) -> str:
    return "needs_approval" if bool(state.get("needs_approval", False)) else "continue"
