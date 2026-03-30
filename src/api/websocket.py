from __future__ import annotations

from collections import defaultdict

from fastapi import WebSocket


class WSManager:
    def __init__(self) -> None:
        self._conns: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, workflow_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._conns[workflow_id].append(ws)

    def disconnect(self, workflow_id: str, ws: WebSocket) -> None:
        if workflow_id in self._conns and ws in self._conns[workflow_id]:
            self._conns[workflow_id].remove(ws)

    async def publish(self, workflow_id: str, payload: dict) -> None:
        for ws in list(self._conns.get(workflow_id, [])):
            await ws.send_json(payload)


WS_MANAGER = WSManager()
