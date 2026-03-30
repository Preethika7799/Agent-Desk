from __future__ import annotations

import json
import time
from typing import Any

from redis import Redis

from agentdesk.config import get_settings
from agentdesk.graph.builder import build_graph
from agentdesk.hitl.queue import ApprovalQueue
from agentdesk.observability.metrics import GLOBAL_METRICS, WorkflowMetric
from agentdesk.observability.tracer import GLOBAL_TRACER
from agentdesk.providers.factory import ProviderFactory
from agentdesk.tools.registry import GLOBAL_TOOL_REGISTRY


class WorkflowRunner:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.bundle = ProviderFactory.create(self.settings)
        self.approval_queue = ApprovalQueue(self.settings.redis.url)
        self._mem_state: dict[str, dict[str, Any]] = {}
        try:
            self.redis = Redis.from_url(self.settings.redis.url, decode_responses=True)
            self.redis.ping()
        except Exception:
            self.redis = None
        self.graph = build_graph(self.settings, self.bundle.llm, GLOBAL_TOOL_REGISTRY, self.approval_queue)

    def _state_key(self, workflow_id: str) -> str:
        return f"agentdesk:workflow:{workflow_id}"

    def _save_state(self, workflow_id: str, state: dict[str, Any]) -> None:
        if self.redis is not None:
            self.redis.set(self._state_key(workflow_id), json.dumps(state))
        else:
            self._mem_state[workflow_id] = state

    def _load_state(self, workflow_id: str) -> dict[str, Any] | None:
        if self.redis is not None:
            raw = self.redis.get(self._state_key(workflow_id))
            return json.loads(raw) if raw else None
        return self._mem_state.get(workflow_id)

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        start = time.perf_counter()
        thread_id = str(state["workflow_id"])
        cfg = {"configurable": {"thread_id": thread_id}}
        out = await self.graph.ainvoke(state, config=cfg)
        elapsed = (time.perf_counter() - start) * 1000
        self._save_state(thread_id, out)
        GLOBAL_METRICS.upsert(WorkflowMetric(thread_id, elapsed, float(out.get("total_cost_usd", 0.0)), int(out.get("total_tokens", 0)), str(out.get("status", "running"))))
        GLOBAL_TRACER.trace({"workflow_id": thread_id, "status": out.get("status"), "latency_ms": elapsed})
        return out

    def get_state(self, workflow_id: str) -> dict[str, Any] | None:
        return self._load_state(workflow_id)

    async def resume_after_approval(self, approval_id: str, approved: bool, reason: str | None = None) -> dict[str, Any]:
        item = self.approval_queue.approve(approval_id) if approved else self.approval_queue.reject(approval_id, reason or "Rejected")
        workflow_id = str(item["workflow_id"])
        state = self.get_state(workflow_id)
        if not state:
            raise ValueError("workflow state not found")
        state["approved"] = approved
        if not approved:
            state["status"] = "failed"
        return await self.run(state)


GLOBAL_RUNNER = WorkflowRunner()
