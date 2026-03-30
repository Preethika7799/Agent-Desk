from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from agentdesk.tools.registry import ToolRegistry


async def scheduler_node(state: dict[str, Any], tools: ToolRegistry) -> dict[str, Any]:
    entities = dict(state.get("entities", {}))
    user_id = str(state.get("user_id", "unknown"))
    action = str(entities.get("scheduling_action", "book")).lower()

    now = datetime.now(UTC).replace(second=0, microsecond=0)
    requested = str(entities.get("datetime_iso", (now + timedelta(days=1, hours=2)).isoformat()))
    provider = str(entities.get("provider", "default_provider"))
    appointment_type = str(entities.get("appointment_type", "consultation"))

    result: dict[str, Any]
    if action == "reschedule" and "appointment_id" in entities:
        result = tools.call("reschedule_appointment", appointment_id=str(entities["appointment_id"]), new_datetime_iso=requested)
    elif action == "cancel" and "appointment_id" in entities:
        result = tools.call("cancel_appointment", appointment_id=str(entities["appointment_id"]))
    else:
        availability = tools.call("check_availability", date_range={"start_iso": requested, "end_iso": (now + timedelta(days=2)).isoformat()})
        slots = list(availability.get("slots", []))
        if requested not in slots and slots:
            requested = slots[0]
        result = tools.call("book_appointment", user_id=user_id, datetime_iso=requested, provider=provider, appointment_type=appointment_type)
        result["suggested_alternative_used"] = requested != str(entities.get("datetime_iso", requested))

    tool_results = dict(state.get("tool_results", {}))
    key = f"scheduler_{state.get('current_intent', 'SCHEDULING')}"
    tool_results[key] = result

    trace = list(state.get("agent_trace", []))
    trace.append({"agent": "scheduler", "action": action, "result": result})
    return {"tool_results": tool_results, "step_index": int(state.get("step_index", 0)) + 1, "current_agent": "scheduler", "agent_trace": trace}
