from __future__ import annotations

from dataclasses import dataclass

from agentdesk.config import AgentDeskSettings


@dataclass
class EscalationRules:
    payment_threshold: float
    complaint_always_approval: bool


def load_rules(settings: AgentDeskSettings) -> EscalationRules:
    return EscalationRules(settings.hitl.payment_threshold, settings.hitl.complaint_always_approval)
