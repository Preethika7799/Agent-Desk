from __future__ import annotations

from fastapi import APIRouter, Depends

from api.dependencies import get_runner
from agentdesk.graph.runner import WorkflowRunner
from agentdesk.observability.metrics import GLOBAL_METRICS

router = APIRouter(prefix="/api/v1", tags=["history"])


@router.get("/history")
def get_history(_runner: WorkflowRunner = Depends(get_runner)) -> list[dict]:
    return GLOBAL_METRICS.list_all()
