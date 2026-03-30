from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from agentdesk.tools.stripe_tool import check_payment_status, create_payment_link, lookup_balance

mcp = FastMCP("agentdesk-payment")


@mcp.tool()
def lookup_balance_tool(patient_id: str) -> dict:
    return lookup_balance(patient_id)


@mcp.tool()
def create_payment_link_tool(patient_id: str, amount_cents: int) -> dict:
    return create_payment_link(patient_id, amount_cents)


@mcp.tool()
def check_payment_status_tool(payment_link_id: str) -> dict:
    return check_payment_status(payment_link_id)
