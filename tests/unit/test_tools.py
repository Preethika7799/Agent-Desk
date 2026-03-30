from agentdesk.tools.calendar_tool import book_appointment, check_availability


def test_calendar_tool_cycle():
    slots = check_availability({"start_iso": "2030-01-01T10:00:00+00:00", "end_iso": "2030-01-01T11:00:00+00:00"})["slots"]
    assert slots
    out = book_appointment("u1", slots[0], "dr-x", "consult")
    assert out["appointment_id"].startswith("apt-")
