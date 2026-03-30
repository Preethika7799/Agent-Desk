from __future__ import annotations

from typing import Any

from agentdesk.config import AgentDeskSettings
from agentdesk.tools.registry import ToolRegistry


async def billing_node(state: dict[str, Any], tools: ToolRegistry, settings: AgentDeskSettings) -> dict[str, Any]:
    entities = dict(state.get("entities", {}))
    user_id = str(state.get("user_id", "u123"))
    amount = int(float(entities.get("amount", 0)) * 100) if entities.get("amount") else None

    balance = tools.call("lookup_balance", patient_id=user_id)
    outstanding = int(balance.get("outstanding_cents", 0))
    pay_amount = amount if amount is not None else outstanding

    needs_approval = pay_amount > int(settings.hitl.payment_threshold * 100)
    approval_reason = ""
    payment_result: dict[str, Any] = {"balance": balance}

    if needs_approval:
        approval_reason = f"Payment amount ${pay_amount/100:.2f} exceeds threshold ${settings.hitl.payment_threshold:.2f}"
    else:
        payment_result["payment_link"] = tools.call("create_payment_link", patient_id=user_id, amount_cents=pay_amount)

    tool_results = dict(state.get("tool_results", {}))
    tool_results[f"billing_{state.get('current_intent', 'BILLING')}"] = payment_result

    trace = list(state.get("agent_trace", []))
    trace.append({"agent": "billing", "action": "process_payment", "amount_cents": pay_amount, "needs_approval": needs_approval})
    return {
        "tool_results": tool_results,
        "needs_approval": needs_approval,
        "approval_reason": approval_reason,
        "status": "waiting_approval" if needs_approval else "running",
        "step_index": int(state.get("step_index", 0)) + (0 if needs_approval else 1),
        "current_agent": "billing",
        "agent_trace": trace,
    }
