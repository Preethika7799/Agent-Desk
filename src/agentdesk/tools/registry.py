from __future__ import annotations

from collections.abc import Callable
from typing import Any

from agentdesk.tools.calendar_tool import (
    book_appointment,
    cancel_appointment,
    check_availability,
    reschedule_appointment,
)
from agentdesk.tools.email_tool import send_email
from agentdesk.tools.search_tool import summarize_findings, web_search
from agentdesk.tools.stripe_tool import (
    check_payment_status,
    create_payment_link,
    create_payment_plan,
    lookup_balance,
)

ToolFunc = Callable[..., dict[str, Any]]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolFunc] = {
            "check_availability": check_availability,
            "book_appointment": book_appointment,
            "reschedule_appointment": reschedule_appointment,
            "cancel_appointment": cancel_appointment,
            "lookup_balance": lookup_balance,
            "create_payment_link": create_payment_link,
            "check_payment_status": check_payment_status,
            "create_payment_plan": create_payment_plan,
            "web_search": web_search,
            "summarize_findings": summarize_findings,
            "send_email": send_email,
        }

    def call(self, name: str, **kwargs: Any) -> dict[str, Any]:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name](**kwargs)


GLOBAL_TOOL_REGISTRY = ToolRegistry()
