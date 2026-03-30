from __future__ import annotations

import json
import re
from typing import Any

from agentdesk.providers.base import LLMProvider, Message

_ALLOWED = {"SCHEDULING", "BILLING", "INQUIRY", "COMPLAINT", "RESEARCH"}


def _extract_json(text: str) -> dict[str, Any] | None:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if not m:
            return None
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return None


async def receptionist_node(state: dict[str, Any], llm: LLMProvider) -> dict[str, Any]:
    req = state.get("user_request", "")
    system = (
        "Classify intents from: SCHEDULING, BILLING, INQUIRY, COMPLAINT, RESEARCH. "
        "Return strict JSON: {intents: list[str], entities: object, confidence: float}."
    )
    resp = await llm.chat([Message("system", system), Message("user", req)], temperature=0.0, max_tokens=300)
    parsed = _extract_json(resp.content) or {}
    intents = [i for i in [str(x).upper() for x in parsed.get("intents", [])] if i in _ALLOWED]
    if not intents:
        intents = ["INQUIRY"]
    entities = parsed.get("entities", {}) if isinstance(parsed.get("entities", {}), dict) else {}
    trace = list(state.get("agent_trace", []))
    trace.append({"agent": "receptionist", "action": "classified", "intents": intents})
    return {
        "intents": intents,
        "entities": entities,
        "current_agent": "receptionist",
        "agent_trace": trace,
        "total_tokens": int(state.get("total_tokens", 0)) + resp.usage.total_tokens,
        "total_cost_usd": float(state.get("total_cost_usd", 0.0)) + resp.cost_usd,
    }
