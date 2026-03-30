# Design decisions

- LangGraph is used for explicit stateful orchestration, conditional routing, and resumable flow.
- Supervisor owns completion decisions; specialist agents only execute intent-scoped tasks.
- Stripe runs in test mode for real API integration without real money movement.
- Calendar uses deterministic in-memory store with conflict checks, making behavior testable.
- Redis stores workflow snapshots and approval queue for pause/resume behavior.
