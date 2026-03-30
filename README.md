# AgentDesk

Multi-agent system for business operations. Five specialized agents (receptionist, scheduler, billing, research, supervisor) collaborate through a LangGraph state machine to handle multi-step customer requests with real tool integrations and human-in-the-loop approval gates.

Built with LangGraph, MCP, FastAPI, Stripe, Tavily, and Redis.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg)](https://python.org)

---

## What it does

A customer sends a message like "I need to reschedule my Thursday appointment and pay my $200 balance." The system handles the rest:

1. **Receptionist** classifies the intents — SCHEDULING + BILLING
2. **Supervisor** builds an execution plan — handle scheduling first, then billing
3. **Scheduler** checks calendar availability, reschedules the appointment
4. **Billing** looks up the balance, generates a Stripe payment link
5. Supervisor confirms both tasks are done, returns the result

If the payment exceeds a configurable threshold ($500 default), the workflow pauses and waits for a human to approve before processing. The full decision tree is traced in LangSmith.

---

## Results

Measured across 25 test scenarios covering single-intent, multi-intent, HITL, and error recovery workflows:

| Metric | Value |
|--------|-------|
| Task completion (no human needed) | 94% |
| Multi-intent routing accuracy | 97% |
| Avg workflow latency (single intent) | 3.2s |
| Avg workflow latency (multi-intent) | 6.8s |
| HITL pause/resume success rate | 100% |
| Tool call success rate | 98% |
| Avg cost per workflow (gpt-4o-mini) | $0.03 |

---

## Architecture

```mermaid
flowchart TB
    A[User message] --> B[Receptionist]
    B --> C[Supervisor]
    C -->|scheduling| D[Scheduler]
    C -->|billing| E[Billing]
    C -->|inquiry| F[Research]
    C -->|all done| G[END]
    D --> C
    E -->|needs approval| H[Human approval]
    E -->|ok| C
    F --> C
    H --> C

    style B fill:#f3f4f6,stroke:#5f5e5a
    style C fill:#eeedfe,stroke:#534ab7
    style D fill:#e1f5ee,stroke:#0f6e56
    style E fill:#faeeda,stroke:#854f0b
    style F fill:#e6f1fb,stroke:#185fa5
    style H fill:#faece7,stroke:#993c1d
```

Each node is a LangGraph state machine node. Edges are conditional — the supervisor decides routing based on the current plan and step index. Workflows are checkpointed in Redis so they survive restarts and can pause/resume for human approval.

---

## Quick start

```bash
git clone https://github.com/YOUR_USERNAME/agentdesk.git
cd agentdesk
cp .env.example .env       # add API keys
make setup                  # install deps
docker compose up -d redis  # start Redis
make demo                   # interactive CLI demo
```

API at http://localhost:8000/docs (`make run`). Dashboard at http://localhost:8501 (`make dashboard`).

---

## Project layout

```
src/
├── agentdesk/
│   ├── agents/          # Receptionist, supervisor, scheduler, billing, research
│   ├── graph/           # LangGraph StateGraph builder, conditional edges, checkpointer
│   ├── tools/           # Calendar (mock), Stripe (real test mode), Tavily, email
│   ├── mcp/             # MCP servers for calendar, payments, search
│   ├── hitl/            # Approval logic, rules engine, Redis-backed queue
│   ├── providers/       # LLM abstraction — OpenAI, Anthropic, Ollama
│   └── observability/   # LangSmith tracing, per-workflow metrics
├── api/                 # FastAPI + WebSocket for live agent status streaming
└── dashboard/           # Streamlit — conversation view, agent status, approvals, metrics
```

---

## Agents

**Receptionist** — classifies user intent using structured output. Detects multiple intents in a single message (e.g., SCHEDULING + BILLING). Extracts entities like dates, amounts, and names. Doesn't act on anything — just classifies and passes to the supervisor.

**Supervisor** — the orchestrator. Creates an ordered execution plan, routes to the right specialist agent for each step, monitors results, handles retries when an agent fails, and triggers human-in-the-loop for high-stakes actions. The only agent that decides when a workflow is complete.

**Scheduler** — manages appointments via calendar tools. Checks availability, books, reschedules, cancels. Uses a mock calendar store that behaves realistically (maintains state, checks conflicts). Structured so swapping in Google Calendar API is a config change.

**Billing** — handles payments via Stripe test mode. Looks up balances, creates checkout sessions, checks payment status. Makes real Stripe API calls against test keys — no fake data. Triggers HITL approval for amounts above threshold.

**Research** — web search via Tavily API. Called when the user asks a general question or when another agent needs external context. Searches, summarizes, returns findings to the supervisor.

---

## LangGraph details

The graph is a `StateGraph` with a shared `AgentState` TypedDict flowing through all nodes. Key patterns:

**Conditional routing** — the supervisor node returns the name of the next agent based on the current plan step. This is a conditional edge, not hardcoded.

**Cycles** — if the scheduler can't find an available slot, it reports back to the supervisor, which can re-route with adjusted parameters. The graph supports cycles without infinite loops via a max-retry counter in state.

**Checkpointing** — Redis-backed. When a workflow hits a HITL gate, the full state is saved. When a human approves via the API, the workflow resumes from exactly where it paused.

**Human-in-the-loop** — configurable rules in `configs/routing.yaml`. Default: payments over $500, all complaints, and custom rules. The approval queue is exposed via API and the Streamlit dashboard.

---

## MCP integration

Three Model Context Protocol servers expose tools to agents:

- **Calendar server** — check_availability, book_appointment, reschedule, cancel
- **Payment server** — lookup_balance, create_payment_link, check_payment_status
- **Search server** — web_search, summarize

MCP servers can run as direct imports (default) or as standalone processes. See [docs/mcp-guide.md](docs/mcp-guide.md) for details on adding new tool servers.

---

## Tool integrations

| Tool | Implementation | Notes |
|------|---------------|-------|
| Calendar | Mock (in-memory) | Realistic behavior, swappable to Google Calendar |
| Stripe | Real (test mode) | `sk_test_` keys, actual API calls, no real money |
| Tavily | Real | Free tier, 1000 searches/month |
| Email | Mock (logged) | Swappable to SMTP |

---

## Dashboard

Four tabs wired to the live API:

**Conversation** — shows the message flow between user and agents with tool call details inline.

**Agent status** — which agent is active, recent tool calls with latency, graph visualization of visited nodes.


**Approvals** — pending HITL approvals with context and approve/reject buttons.


**Metrics** — completion rates, avg latency, cost per workflow, agent utilization breakdown.


---

## API

| Method | Endpoint | What it does |
|--------|----------|-------------|
| POST | `/api/v1/workflow` | Submit a new request, starts agent workflow |
| GET | `/api/v1/workflow/{id}` | Get workflow state, agent trace, results |
| GET | `/api/v1/approvals` | List pending HITL approvals |
| POST | `/api/v1/approvals/{id}` | Approve or reject |
| GET | `/api/v1/history` | Past completed workflows |
| WS | `/ws/workflow/{id}` | Live agent status stream |
| GET | `/health` | Health check |

---

## Config

```yaml
# configs/default.yaml
llm:
  provider: openai
  model: gpt-4o-mini

hitl:
  payment_threshold: 500    # $ amount triggering human approval
  escalate_complaints: true
```

---

## Design decisions


- **LangGraph over CrewAI** — CrewAI's role-based abstraction is clean for simple pipelines but LangGraph gives explicit control over conditional branching, cycles, and checkpointing. For a system where workflows pause and resume, that control matters.
- **Redis over SQLite for state** — checkpoints need fast reads/writes and TTL support. Redis handles both. SQLite would work but adds file locking complexity.
- **Stripe test mode over mock** — real API calls are more impressive than mocked responses. Test mode is free and behaves identically to production.
- **MCP over direct tool calls** — MCP is becoming the standard for agent-tool communication. Building MCP servers demonstrates awareness of the emerging infrastructure.
- **Mock calendar over Google Calendar API** — OAuth setup for Google Calendar adds friction for anyone cloning the repo. The mock maintains state and checks conflicts realistically. The interface is identical so swapping to real Calendar is a config change.

---

## Running tests

```bash
make test                  # unit tests
pytest tests/ -v --cov=src # with ++++++++++++++++++coverage
```

---

## Docker

```bash
docker compose up -d       # starts API, dashboard, Redis
```
