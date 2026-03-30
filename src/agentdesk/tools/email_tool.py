from __future__ import annotations

from datetime import UTC, datetime


def send_email(to: str, subject: str, body: str) -> dict:
    return {
        "to": to,
        "subject": subject,
        "body": body,
        "sent_at": datetime.now(UTC).isoformat(),
        "provider": "mock",
    }
