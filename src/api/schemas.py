from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, Field


class WorkflowRequest(BaseModel):
    message: str
    user_id: str


class WorkflowAccepted(BaseModel):
    workflow_id: str
    status: str


class ApprovalDecision(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")
    reason: str | None = None


class ApprovalItem(BaseModel):
    approval_id: str
    workflow_id: str
    reason: str
    context: dict[str, Any]
    status: str


def new_workflow_id() -> str:
    return f"wf-{uuid.uuid4().hex[:10]}"
