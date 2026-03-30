# Agent graph architecture

```mermaid
flowchart LR
START --> receptionist --> supervisor
supervisor -->|SCHEDULING| scheduler --> supervisor
supervisor -->|BILLING| billing -->|needs approval| human_approval --> supervisor
billing -->|no approval| supervisor
supervisor -->|INQUIRY/RESEARCH| research --> supervisor
supervisor -->|all done| END
```

State is carried through `AgentState` and persisted after each invocation in Redis by `WorkflowRunner`.
