from __future__ import annotations

from fastapi import Request

from agentdesk.graph.runner import GLOBAL_RUNNER, WorkflowRunner


def get_runner(_request: Request) -> WorkflowRunner:
    return GLOBAL_RUNNER
