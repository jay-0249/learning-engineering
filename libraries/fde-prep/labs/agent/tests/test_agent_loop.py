"""Labs 2-3: the agent loop and its trajectory, driven by langchain_core fake models."""
from langchain_core.messages import AIMessage, ToolMessage

from parcelops.fakes import FakeToolCallingModel, ai, call, record
from parcelops.graph import build_graph, new_case
from conftest import tool_names


def late_script():
    return [
        ai(call("get_shipment", {"shipment_id": "LK-1002"}, "a"),
           call("get_tracking", {"shipment_id": "LK-1002"}, "b")),
        ai(call("check_credit_eligibility", {"shipment_id": "LK-1002", "reason": "late"}, "c")),
        ai(call("issue_credit", {"shipment_id": "LK-1002", "amount_gbp": 14.5, "reason": "late"}, "d")),
        AIMessage(content="Your next-day parcel is late; I've credited the £14.50 fee."),
        record("LK-1002", "late"),
    ]


async def test_small_credit_runs_without_review(ctx, cfg, saver):
    model = FakeToolCallingModel(messages=iter(late_script()))
    graph = build_graph(model, checkpointer=saver)
    out = await graph.ainvoke(new_case("LK-1002 is late"), cfg, context=ctx, version="v2")
    assert out.interrupts == ()                       # £14.50 <= £25: auto-approved
    s = out.value
    # trajectory test: the exact order of tool calls is part of the contract
    assert tool_names(s["messages"]) == ["get_shipment", "get_tracking",
                                         "check_credit_eligibility", "issue_credit"]
    assert s["steps"] == 4 and s["status"] == "resolved"
    assert s["resolution"]["actions_taken"] == [
        'issue_credit({"amount_gbp": 14.5, "reason": "late", "shipment_id": "LK-1002"})']


async def test_tool_error_goes_back_to_model(ctx, cfg, saver):
    model = FakeToolCallingModel(messages=iter([
        ai(call("get_shipment", {"shipment_id": "LK-9999"}, "a")),
        AIMessage(content="I couldn't find LK-9999. Could you check the tracking id?"),
        record(None, "not_found", needs_human=False),
    ]))
    graph = build_graph(model, checkpointer=saver)
    s = await graph.ainvoke(new_case("Where is LK-9999?"), cfg, context=ctx)
    tm = [m for m in s["messages"] if isinstance(m, ToolMessage)][0]
    assert tm.status == "error" and "No shipment" in tm.content
    assert s["resolution"]["category"] == "not_found"


async def test_reducers_accumulate(ctx, cfg, saver):
    graph = build_graph(FakeToolCallingModel(messages=iter(late_script())), checkpointer=saver)
    await graph.ainvoke(new_case("LK-1002 is late"), cfg, context=ctx)
    history = [snap async for snap in graph.aget_state_history(cfg)]
    steps = [h.values.get("steps") for h in reversed(history)]
    assert steps[-1] == 4 and steps == sorted(steps)   # operator.add only ever grows it
    assert len(history[0].values["audit"]) == 4        # list reducer appended, never replaced


def test_route_function_in_isolation():
    """graph.builder exposes the routing function; test the branch logic without a model."""
    from types import SimpleNamespace
    from parcelops.state import AgentContext
    graph = build_graph(FakeToolCallingModel(messages=iter([])))
    route = graph.builder.branches["agent"]["route"].path.func
    rt = SimpleNamespace(context=AgentContext(db_path="x", max_agent_steps=8))
    mk = lambda *c: {"messages": [ai(*c)], "steps": 1, "cost_usd": 0.0}
    assert route(mk(), rt) == "finalize"
    assert route(mk(call("get_shipment", {}, "1")), rt) == "tools"
    assert route(mk(call("reroute_shipment", {}, "1")), rt) == "review"
    assert route({**mk(call("get_shipment", {}, "1")), "steps": 8}, rt) == "budget_stop"
