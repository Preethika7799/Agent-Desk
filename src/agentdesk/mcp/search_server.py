from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from agentdesk.tools.search_tool import summarize_findings, web_search

mcp = FastMCP("agentdesk-search")


@mcp.tool()
def web_search_tool(query: str) -> dict:
    return web_search(query)


@mcp.tool()
def summarize_tool(results: list[dict]) -> dict:
    return summarize_findings(results)
