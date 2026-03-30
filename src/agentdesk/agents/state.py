from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_request: str
    intents: list[str]
    entities: dict
    current_intent: str
    current_agent: str
    workflow_id: str
    status: Literal["running", "waiting_approval", "completed", "failed"]
    plan: list[dict]
    step_index: int
    tool_results: dict
    needs_approval: bool
    approval_reason: str
    approved: bool | None
    total_tokens: int
    total_cost_usd: float
    agent_trace: list[dict]
    user_id: str
    error: str
