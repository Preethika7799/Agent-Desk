# MCP guide

AgentDesk ships three MCP servers:
- `agentdesk.mcp.calendar_server`
- `agentdesk.mcp.payment_server`
- `agentdesk.mcp.search_server`

Each server exposes typed tools with input arguments and returns structured dictionaries.

Run a server (example):

```bash
python -c "from agentdesk.mcp.calendar_server import mcp; mcp.run()"
```

To add tools:
1. Implement tool function under `src/agentdesk/tools/`.
2. Register it in a server module using `@mcp.tool()`.
3. Add tests for both direct tool and server-exposed function.
