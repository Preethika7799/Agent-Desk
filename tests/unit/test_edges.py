from agentdesk.graph.edges import check_needs_approval, route_next_agent


def test_route_next_agent_scheduler():
    state = {"status": "running", "plan": [{"agent": "scheduler"}], "step_index": 0}
    assert route_next_agent(state) == "scheduler"


def test_check_needs_approval():
    assert check_needs_approval({"needs_approval": True}) == "needs_approval"
