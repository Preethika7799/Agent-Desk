from __future__ import annotations

import os

from tavily import TavilyClient

from agentdesk.config import get_settings
from agentdesk.exceptions import ToolError


def web_search(query: str) -> dict:
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise ToolError("TAVILY_API_KEY is not set")
    client = TavilyClient(api_key=api_key)
    max_results = get_settings().tools.tavily_max_results
    try:
        result = client.search(query=query, max_results=max_results)
    except Exception as exc:
        raise ToolError(f"Tavily search failed: {exc}") from exc
    return {"query": query, "results": result.get("results", [])}


def summarize_findings(results: list[dict]) -> dict:
    lines = []
    for item in results[:5]:
        title = str(item.get("title", ""))
        url = str(item.get("url", ""))
        content = str(item.get("content", ""))[:200]
        lines.append(f"- {title} ({url}): {content}")
    return {"summary": "\n".join(lines)}
