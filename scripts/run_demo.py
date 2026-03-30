from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

from agentdesk.graph.runner import WorkflowRunner  # noqa: E402


SCENARIOS = {
    "1": "I'd like to book an appointment for next Tuesday at 2pm",
    "2": "I need to reschedule my appointment from Thursday to Friday, and also pay my outstanding balance of $200",
    "3": "I'd like to pay my full balance of $1500",
    "4": "What insurance plans do you accept? And can I book a consultation?",
    "5": "Book me for tomorrow at 3pm",
}


async def run_once(runner: WorkflowRunner, message: str, user_id: str = "u123") -> None:
    wf = f"wf-demo-{abs(hash(message)) % 100000}"
    state = {
        "messages": [{"role": "user", "content": message}],
        "user_request": message,
        "intents": [],
        "entities": {},
        "current_intent": "",
        "current_agent": "",
        "workflow_id": wf,
        "status": "running",
        "plan": [],
        "step_index": 0,
        "tool_results": {},
        "needs_approval": False,
        "approval_reason": "",
        "approved": None,
        "total_tokens": 0,
        "total_cost_usd": 0.0,
        "agent_trace": [],
        "user_id": user_id,
        "error": "",
    }
    out = await runner.run(state)
    print("\n=== Workflow Result ===")
    print(json.dumps({"workflow_id": wf, "status": out.get("status"), "plan": out.get("plan"), "trace": out.get("agent_trace"), "tool_results": out.get("tool_results")}, indent=2))

    if out.get("status") == "waiting_approval":
        pending = runner.approval_queue.get_pending()
        print("\nPending approvals:")
        print(json.dumps(pending, indent=2))
        if pending:
            decision = input("Approve now? (y/n): ").strip().lower()
            approved = decision == "y"
            resumed = await runner.resume_after_approval(pending[0]["approval_id"], approved, "manual decision")
            print("\n=== Resumed Result ===")
            print(json.dumps({"status": resumed.get("status"), "trace": resumed.get("agent_trace")}, indent=2))


async def main() -> None:
    runner = WorkflowRunner()
    print("AgentDesk interactive demo")
    while True:
        print("\nPick scenario:")
        for k, v in SCENARIOS.items():
            print(f"  {k}. {v}")
        print("  c. custom message")
        print("  q. quit")
        choice = input("> ").strip().lower()
        if choice == "q":
            return
        if choice == "c":
            msg = input("Message: ")
        else:
            msg = SCENARIOS.get(choice)
            if not msg:
                print("Invalid choice")
                continue
        await run_once(runner, msg)


if __name__ == "__main__":
    asyncio.run(main())
