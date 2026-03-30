from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from api.middleware import CorrelationIdMiddleware, RateLimitMiddleware
from api.routes import approval, health, history, status, workflow
from api.websocket import WS_MANAGER
from agentdesk.config import get_settings
from agentdesk.observability.logger import configure_logging

configure_logging()
settings = get_settings()

app = FastAPI(title="AgentDesk API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.api.cors_origins, allow_methods=["*"], allow_headers=["*"], allow_credentials=True)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(RateLimitMiddleware, per_minute=settings.api.rate_limit_per_minute)

app.include_router(health.router)
app.include_router(workflow.router)
app.include_router(status.router)
app.include_router(approval.router)
app.include_router(history.router)


@app.websocket("/ws/workflow/{workflow_id}")
async def workflow_ws(websocket: WebSocket, workflow_id: str) -> None:
    await WS_MANAGER.connect(workflow_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        WS_MANAGER.disconnect(workflow_id, websocket)
