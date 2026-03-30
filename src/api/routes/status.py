from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from api.dependencies import get_runner
from agentdesk.graph.runner import WorkflowRunner

router = APIRouter(prefix="/api/v1", tags=["status"])


@router.get("/workflow/{workflow_id}")
def get_workflow_status(workflow_id: str, runner: WorkflowRunner = Depends(get_runner)) -> dict:
    state = runner.get_state(workflow_id)
    if not state:
        raise HTTPException(status_code=404, detail="workflow not found")
    return state
