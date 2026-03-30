from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import Lock

from agentdesk.exceptions import ToolError


@dataclass
class Appointment:
    appointment_id: str
    user_id: str
    start_iso: str
    end_iso: str
    provider: str
    appointment_type: str


class InMemoryCalendarStore:
    def __init__(self) -> None:
        self._items: dict[str, Appointment] = {}
        self._lock = Lock()

    def _parse(self, iso: str) -> datetime:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(UTC)

    def check_availability(self, start_iso: str, end_iso: str) -> list[str]:
        start = self._parse(start_iso)
        end = self._parse(end_iso)
        if end <= start:
            raise ToolError("end must be after start")
        slots: list[str] = []
        current = start
        while current < end:
            nxt = current + timedelta(minutes=30)
            conflict = any(not (nxt <= self._parse(a.start_iso) or current >= self._parse(a.end_iso)) for a in self._items.values())
            if not conflict:
                slots.append(current.isoformat())
            current = nxt
        return slots

    def book_appointment(self, user_id: str, start_iso: str, provider: str, appointment_type: str) -> dict:
        end_iso = (self._parse(start_iso) + timedelta(minutes=30)).isoformat()
        if not self.check_availability(start_iso, end_iso):
            raise ToolError("requested slot unavailable")
        with self._lock:
            appointment_id = f"apt-{len(self._items)+1:04d}"
            self._items[appointment_id] = Appointment(appointment_id, user_id, start_iso, end_iso, provider, appointment_type)
        return {"appointment_id": appointment_id, "start_iso": start_iso, "end_iso": end_iso, "provider": provider}

    def reschedule_appointment(self, appointment_id: str, new_start_iso: str) -> dict:
        with self._lock:
            if appointment_id not in self._items:
                raise ToolError("appointment not found")
            ap = self._items[appointment_id]
            new_end = (self._parse(new_start_iso) + timedelta(minutes=30)).isoformat()
            tmp = self._items.pop(appointment_id)
            available = bool(self.check_availability(new_start_iso, new_end))
            self._items[appointment_id] = tmp
            if not available:
                raise ToolError("new slot unavailable")
            ap.start_iso = new_start_iso
            ap.end_iso = new_end
            self._items[appointment_id] = ap
        return {"appointment_id": appointment_id, "start_iso": ap.start_iso, "end_iso": ap.end_iso}

    def cancel_appointment(self, appointment_id: str) -> dict:
        with self._lock:
            ap = self._items.pop(appointment_id, None)
            if ap is None:
                raise ToolError("appointment not found")
        return {"appointment_id": appointment_id, "cancelled": True}


GLOBAL_CALENDAR = InMemoryCalendarStore()


def check_availability(date_range: dict) -> dict:
    return {"slots": GLOBAL_CALENDAR.check_availability(date_range["start_iso"], date_range["end_iso"])}


def book_appointment(user_id: str, datetime_iso: str, provider: str, appointment_type: str) -> dict:
    return GLOBAL_CALENDAR.book_appointment(user_id, datetime_iso, provider, appointment_type)


def reschedule_appointment(appointment_id: str, new_datetime_iso: str) -> dict:
    return GLOBAL_CALENDAR.reschedule_appointment(appointment_id, new_datetime_iso)


def cancel_appointment(appointment_id: str) -> dict:
    return GLOBAL_CALENDAR.cancel_appointment(appointment_id)
