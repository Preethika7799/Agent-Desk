from __future__ import annotations

from typing import Any

from agentdesk.config import AgentDeskSettings


def check_needs_approval(state: dict[str, Any], settings: AgentDeskSettings) -> bool:
    if state.get("current_intent") == "COMPLAINT" and settings.hitl.complaint_always_approval:
        return True
    return bool(state.get("needs_approval", False))


def get_approval_reason(state: dict[str, Any], settings: AgentDeskSettings) -> str:
    if state.get("approval_reason"):
        return str(state["approval_reason"])
    if state.get("current_intent") == "COMPLAINT":
        return "Complaint requires human review"
    return f"Requires approval per threshold ${settings.hitl.payment_threshold:.2f}"
