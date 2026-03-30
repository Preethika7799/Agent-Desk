from __future__ import annotations

from fastapi import APIRouter, Depends

from api.dependencies import get_runner
from api.schemas import WorkflowAccepted, WorkflowRequest, new_workflow_id
from api.websocket import WS_MANAGER
from agentdesk.graph.runner import WorkflowRunner

router = APIRouter(prefix="/api/v1", tags=["workflow"])


def _initial_state(workflow_id: str, req: WorkflowRequest) -> dict:
    return {
        "messages": [{"role": "user", "content": req.message}],
        "user_request": req.message,
        "intents": [],
        "entities": {},
        "current_intent": "",
        "current_agent": "",
        "workflow_id": workflow_id,
        "status": "running",
        "plan": [],
        "step_index": 0,
        "tool_results": {},
        "needs_approval": False,
        "approval_reason": "",
        "approved": None,
        "total_tokens": 0,
        "total_cost_usd": 0.0,
        "agent_trace": [],
        "user_id": req.user_id,
        "error": "",
    }


@router.post("/workflow", response_model=WorkflowAccepted)
async def create_workflow(req: WorkflowRequest, runner: WorkflowRunner = Depends(get_runner)) -> WorkflowAccepted:
    workflow_id = new_workflow_id()
    state = _initial_state(workflow_id, req)
    result = await runner.run(state)
    await WS_MANAGER.publish(workflow_id, {"workflow_id": workflow_id, "status": result.get("status"), "trace": result.get("agent_trace", [])})
    return WorkflowAccepted(workflow_id=workflow_id, status=str(result.get("status", "running")))
