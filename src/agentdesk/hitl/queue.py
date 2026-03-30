from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from typing import Any

from redis import Redis

from agentdesk.exceptions import ApprovalError


@dataclass
class ApprovalItem:
    approval_id: str
    workflow_id: str
    reason: str
    context: dict[str, Any]
    status: str


class ApprovalQueue:
    def __init__(self, redis_url: str) -> None:
        self._fallback: dict[str, dict[str, Any]] = {}
        self._redis: Redis | None = None
        try:
            client = Redis.from_url(redis_url, decode_responses=True)
            client.ping()
            self._redis = client
        except Exception:
            self._redis = None

    def add_to_queue(self, workflow_id: str, reason: str, context: dict[str, Any]) -> str:
        approval_id = f"appr-{uuid.uuid4().hex[:10]}"
        item = {"approval_id": approval_id, "workflow_id": workflow_id, "reason": reason, "context": context, "status": "pending"}
        if self._redis is not None:
            self._redis.hset("agentdesk:approvals", approval_id, json.dumps(item))
        else:
            self._fallback[approval_id] = item
        return approval_id

    def get_pending(self) -> list[dict[str, Any]]:
        if self._redis is not None:
            all_items = self._redis.hgetall("agentdesk:approvals")
            return [json.loads(v) for v in all_items.values() if json.loads(v).get("status") == "pending"]
        return [v for v in self._fallback.values() if v.get("status") == "pending"]

    def _get(self, approval_id: str) -> dict[str, Any] | None:
        if self._redis is not None:
            raw = self._redis.hget("agentdesk:approvals", approval_id)
            return json.loads(raw) if raw else None
        return self._fallback.get(approval_id)

    def _save(self, approval_id: str, item: dict[str, Any]) -> None:
        if self._redis is not None:
            self._redis.hset("agentdesk:approvals", approval_id, json.dumps(item))
        else:
            self._fallback[approval_id] = item

    def approve(self, approval_id: str) -> dict[str, Any]:
        item = self._get(approval_id)
        if not item:
            raise ApprovalError("approval not found")
        item["status"] = "approved"
        self._save(approval_id, item)
        return item

    def reject(self, approval_id: str, reason: str) -> dict[str, Any]:
        item = self._get(approval_id)
        if not item:
            raise ApprovalError("approval not found")
        item["status"] = "rejected"
        item["reject_reason"] = reason
        self._save(approval_id, item)
        return item
