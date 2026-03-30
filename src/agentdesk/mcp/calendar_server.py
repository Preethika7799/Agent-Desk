from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from agentdesk.tools.calendar_tool import book_appointment, cancel_appointment, check_availability, reschedule_appointment

mcp = FastMCP("agentdesk-calendar")


@mcp.tool()
def check_availability_tool(start_iso: str, end_iso: str) -> dict:
    return check_availability({"start_iso": start_iso, "end_iso": end_iso})


@mcp.tool()
def book_appointment_tool(user_id: str, datetime_iso: str, provider: str, appointment_type: str) -> dict:
    return book_appointment(user_id, datetime_iso, provider, appointment_type)


@mcp.tool()
def reschedule_tool(appointment_id: str, new_datetime_iso: str) -> dict:
    return reschedule_appointment(appointment_id, new_datetime_iso)


@mcp.tool()
def cancel_tool(appointment_id: str) -> dict:
    return cancel_appointment(appointment_id)
