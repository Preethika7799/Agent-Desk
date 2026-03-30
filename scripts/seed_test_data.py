from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

from agentdesk.observability.metrics import GLOBAL_METRICS, WorkflowMetric  # noqa: E402


if __name__ == "__main__":
    GLOBAL_METRICS.upsert(WorkflowMetric("wf-seed-1", 2100, 0.02, 1200, "completed"))
    GLOBAL_METRICS.upsert(WorkflowMetric("wf-seed-2", 4200, 0.05, 2600, "waiting_approval"))
    print(json.dumps(GLOBAL_METRICS.list_all(), indent=2))
