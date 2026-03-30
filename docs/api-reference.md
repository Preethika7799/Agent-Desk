# API reference

- `POST /api/v1/workflow` create workflow.
- `GET /api/v1/workflow/{workflow_id}` get full state.
- `GET /api/v1/approvals` list pending approvals.
- `POST /api/v1/approvals/{approval_id}` approve/reject and resume.
- `GET /api/v1/history` workflow metrics history.
- `GET /health` service health.
- `WS /ws/workflow/{workflow_id}` live status stream.
