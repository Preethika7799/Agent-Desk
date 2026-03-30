from __future__ import annotations

from typing import Any


class Tracer:
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []

    def trace(self, event: dict[str, Any]) -> None:
        self._events.append(event)

    def get_events(self) -> list[dict[str, Any]]:
        return list(self._events)


GLOBAL_TRACER = Tracer()
