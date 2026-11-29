"""Lab 7: stream modes with the v2 StreamPart format."""
from parcelops.fakes import ScriptedChatModel, damaged_credit_script
from parcelops.graph import build_graph, new_case


async def test_updates_custom_and_messages(ctx, cfg, saver):
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
    parts = [p async for p in graph.astream(new_case("LK-1001 arrived smashed"), cfg,
                                            context=ctx, version="v2",
                                            stream_mode=["updates", "custom", "messages"])]
    kinds = {p["type"] for p in parts}
    assert kinds == {"updates", "custom", "messages"}
    nodes = [n for p in parts if p["type"] == "updates" for n in p["data"]]
    assert nodes == ["agent", "tools", "agent", "tools", "agent", "__interrupt__"]
    custom = [p["data"] for p in parts if p["type"] == "custom"]
    assert custom[0] == {"tool": "get_shipment", "args": {"shipment_id": "LK-1001"},
                         "phase": "start"}
    # messages mode: (chunk, metadata) pairs tagged with the node that called the model
    chunk, meta = next(p["data"] for p in parts if p["type"] == "messages")
    assert meta["langgraph_node"] == "agent"
