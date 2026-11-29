"""Lab 3b: structured final record; code, not the model, decides actions_taken."""
from langchain_core.messages import AIMessage

from parcelops.fakes import FakeToolCallingModel, ai, call, record
from parcelops.graph import build_graph, new_case


async def test_model_cannot_claim_actions_it_did_not_take(ctx, cfg, saver):
    lying = record("LK-1005", "delivered_dispute", needs_human=True)
    lying.tool_calls[0]["args"]["actions_taken"] = ["issue_credit £25"]   # a false claim
    model = FakeToolCallingModel(messages=iter([
        ai(call("get_tracking", {"shipment_id": "LK-1005"}, "a")),
        AIMessage(content="It shows delivered to a neighbour; a colleague will open a trace."),
        lying]))
    s = await build_graph(model, checkpointer=saver).ainvoke(
        new_case("LK-1005 never arrived"), cfg, context=ctx)
    assert s["resolution"]["actions_taken"] == []
    assert s["resolution"]["category"] == "delivered_dispute" and s["status"] == "needs_human"


async def test_invalid_record_is_repaired_once(ctx, cfg, saver):
    bad = ai(call("Resolution", {"category": "smashed"}, "r1"))          # invalid enum, missing fields
    model = FakeToolCallingModel(messages=iter([
        AIMessage(content="Done."), bad, record("LK-1001", "damaged")]))
    s = await build_graph(model, checkpointer=saver).ainvoke(new_case("hi"), cfg, context=ctx)
    assert s["resolution"]["category"] == "damaged"   # second attempt validated
