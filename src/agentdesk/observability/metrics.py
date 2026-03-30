from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass
class WorkflowMetric:
    workflow_id: str
    latency_ms: float
    cost_usd: float
    token_count: int
    status: str
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class MetricsStore:
    def __init__(self) -> None:
        self._items: dict[str, WorkflowMetric] = {}

    def upsert(self, metric: WorkflowMetric) -> None:
        self._items[metric.workflow_id] = metric

    def list_all(self) -> list[dict[str, Any]]:
        return [m.__dict__ for m in self._items.values()]


GLOBAL_METRICS = MetricsStore()
