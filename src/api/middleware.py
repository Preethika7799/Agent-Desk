from __future__ import annotations

import uuid
from collections import defaultdict, deque
from collections.abc import Callable
import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        cid = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
        request.state.correlation_id = cid
        resp = await call_next(request)
        resp.headers["X-Correlation-ID"] = cid
        return resp


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: object, per_minute: int = 120) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self._per_minute = per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.url.path.startswith("/health"):
            return await call_next(request)
        key = request.client.host if request.client else "unknown"
        now = time.time()
        q = self._hits[key]
        while q and q[0] < now - 60:
            q.popleft()
        if len(q) >= self._per_minute:
            return Response(status_code=429, content=b"rate limited")
        q.append(now)
        return await call_next(request)
