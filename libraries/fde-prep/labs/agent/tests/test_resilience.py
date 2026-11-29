"""Lab 6: RetryPolicy, TimeoutPolicy, error_handler; Lab 10: step and recursion limits."""
import pytest
from langchain_core.messages import ToolMessage
from langgraph.errors import GraphRecursionError

from parcelops import tools
from parcelops.fakes import FakeToolCallingModel, ScriptedChatModel, ai, call, record
from parcelops.graph import build_graph, new_case
from parcelops.state import AgentContext


def tracking_script():
    return [ai(call("get_tracking", {"shipment_id": "LK-1002"}, "t1")),
            ai(text="Held at Leeds by snow."), record("LK-1002", "late")]


async def test_transient_failures_are_retried(ctx, cfg, saver):
    tools.FAULTS.carrier_failures = 2          # 503, 503, then OK
    graph = build_graph(ScriptedChatModel(script=tracking_script()), checkpointer=saver)
    s = await graph.ainvoke(new_case("Where is LK-1002?"), cfg, context=ctx)
    assert tools.CARRIER_CALLS["n"] == 3 and s["status"] == "resolved"


async def test_exhausted_retries_hand_off_to_a_human(ctx, cfg, saver):
    tools.FAULTS.carrier_failures = 99
    graph = build_graph(ScriptedChatModel(script=tracking_script()), checkpointer=saver)
    s = await graph.ainvoke(new_case("Where is LK-1002?"), cfg, context=ctx)
    assert tools.CARRIER_CALLS["n"] == 3                  # max_attempts=3, then error_handler
    tm = [m for m in s["messages"] if isinstance(m, ToolMessage)][-1]
    assert tm.tool_call_id == "t1" and "upstream unavailable" in tm.content
    assert s["status"] == "needs_human" and s["resolution"]["needs_human"] is True


async def test_timeouts_count_as_retryable_failures(ctx, cfg, saver):
    tools.FAULTS.carrier_delay_s = 1.0
    graph = build_graph(ScriptedChatModel(script=tracking_script()), checkpointer=saver,
                        tools_timeout=0.2)
    s = await graph.ainvoke(new_case("Where is LK-1002?"), cfg, context=ctx)
    assert "NodeTimeoutError" in s["audit"][-1]["error"] and s["status"] == "needs_human"


def looping_model():
    """A model stuck in a loop: always asks for the same lookup."""
    return ScriptedChatModel(script=[ai(call("get_shipment", {"shipment_id": "LK-1002"}, "x"))])


async def test_step_budget_stops_cleanly(db, cfg, saver):
    ctx = AgentContext(db_path=db, max_agent_steps=3)
    graph = build_graph(looping_model(), checkpointer=saver)
    s = await graph.ainvoke(new_case("LK-1002?"), cfg, context=ctx)
    assert s["steps"] == 3 and s["status"] == "needs_human"
    assert s["audit"][-1]["tool"] == "budget_stop"
    # the looping model can't write a record either, so finalize's fallback kicks in
    assert s["resolution"]["summary"] == "Model could not produce a valid record."


async def test_recursion_limit_is_the_hard_backstop(db, saver):
    ctx = AgentContext(db_path=db, max_agent_steps=1000)   # app budget effectively off
    graph = build_graph(looping_model(), checkpointer=saver)
    with pytest.raises(GraphRecursionError):
        await graph.ainvoke(new_case("LK-1002?"), {"configurable": {"thread_id": "r"},
                                                   "recursion_limit": 7}, context=ctx)


async def test_bugs_are_not_disguised_as_outages(ctx, cfg, saver):
    """Bug we hit: resuming without context= gave AttributeError, and a catch-all error_handler
    quietly turned it into 'upstream unavailable, needs_human'. Now only outages are handled."""
    from langgraph.types import Command
    from parcelops.fakes import damaged_credit_script
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
    await graph.ainvoke(new_case("LK-1001 smashed"), cfg, context=ctx)
    with pytest.raises(AttributeError, match="db_path"):
        await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}), cfg)
