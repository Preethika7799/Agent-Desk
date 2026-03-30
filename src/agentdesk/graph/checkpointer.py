from __future__ import annotations

from typing import Any

from langgraph.checkpoint.memory import MemorySaver


def build_checkpointer(_settings: Any) -> MemorySaver:
    return MemorySaver()
