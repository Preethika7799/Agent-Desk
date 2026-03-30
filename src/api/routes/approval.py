from __future__ import annotations

from fastapi import APIRouter, Depends

from api.dependencies import get_runner
from api.schemas import ApprovalDecision
from agentdesk.graph.runner import WorkflowRunner

router = APIRouter(prefix="/api/v1", tags=["approvals"])


@router.get("/approvals")
def list_approvals(runner: WorkflowRunner = Depends(get_runner)) -> list[dict]:
    return runner.approval_queue.get_pending()


@router.post("/approvals/{approval_id}")
async def decide_approval(approval_id: str, payload: ApprovalDecision, runner: WorkflowRunner = Depends(get_runner)) -> dict:
    approved = payload.decision == "approve"
    return await runner.resume_after_approval(approval_id, approved, payload.reason)
