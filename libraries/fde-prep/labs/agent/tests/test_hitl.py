"""Lab 5: interrupt() before risky writes; resume with Command(resume=...)."""
import pydantic
import pytest
from langchain_core.messages import ToolMessage
from langgraph.types import Command

from parcelops.fakes import ScriptedChatModel, damaged_credit_script
from parcelops.graph import build_graph, new_case
from conftest import credits


async def pause(ctx, cfg, saver):
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
    out = await graph.ainvoke(new_case("LK-1001 arrived smashed"), cfg, context=ctx, version="v2")
    return graph, out


async def test_pauses_before_write_with_typed_schema(ctx, cfg, saver, db):
    graph, out = await pause(ctx, cfg, saver)
    (intr,) = out.interrupts
    assert intr.value["actions"] == [{"id": "c4", "tool": "issue_credit", "args": {
        "shipment_id": "LK-1001", "amount_gbp": 40.0, "reason": "damaged"}}]
    assert intr.response_schema["title"] == "ReviewResponse"   # a UI can render a form
    assert (await graph.aget_state(cfg)).next == ("review",)
    assert credits(db, "LK-1001") == []                         # nothing written yet


async def test_approve(ctx, cfg, saver, db):
    graph, _ = await pause(ctx, cfg, saver)
    s = await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}),
                            cfg, context=ctx)
    assert credits(db, "LK-1001") == [(40.0, "damaged")] and s["status"] == "resolved"


async def test_reject_writes_nothing_and_tells_model(ctx, cfg, saver, db):
    graph, _ = await pause(ctx, cfg, saver)
    s = await graph.ainvoke(Command(resume={"decisions": {"c4": {
        "action": "reject", "note": "photos needed first"}}}), cfg, context=ctx)
    tm = [m for m in s["messages"] if isinstance(m, ToolMessage)][-1]
    assert tm.content == "REJECTED by reviewer: photos needed first"
    assert credits(db, "LK-1001") == [] and s["resolution"]["actions_taken"] == []


async def test_edit_changes_args(ctx, cfg, saver, db):
    graph, _ = await pause(ctx, cfg, saver)
    await graph.ainvoke(Command(resume={"decisions": {"c4": {
        "action": "edit", "args": {"amount_gbp": 30.0}}}}), cfg, context=ctx)
    assert credits(db, "LK-1001") == [(30.0, "damaged")]


async def test_missing_decision_defaults_to_reject(ctx, cfg, saver, db):
    graph, _ = await pause(ctx, cfg, saver)
    await graph.ainvoke(Command(resume={"decisions": {}}), cfg, context=ctx)
    assert credits(db, "LK-1001") == []


async def test_bad_resume_payload_is_rejected_and_thread_survives(ctx, cfg, saver, db):
    graph, _ = await pause(ctx, cfg, saver)
    with pytest.raises(pydantic.ValidationError):
        await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "yes"}}}),
                            cfg, context=ctx)
    assert (await graph.aget_state(cfg)).next == ("review",)     # still waiting
    await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}),
                        cfg, context=ctx)
    assert credits(db, "LK-1001") == [(40.0, "damaged")]
