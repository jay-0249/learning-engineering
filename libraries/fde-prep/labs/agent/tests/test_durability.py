"""Lab 4: a durable SQLite checkpointer survives a restart; replays are idempotent."""
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import Command

from parcelops.fakes import ScriptedChatModel, damaged_credit_script
from parcelops.graph import build_graph, new_case
from conftest import credits


async def test_resume_in_a_fresh_process_equivalent(tmp_path, ctx, cfg, db):
    ckpt = str(tmp_path / "ckpt.db")
    # "process 1": run until the approval pause, then close everything
    async with AsyncSqliteSaver.from_conn_string(ckpt) as saver:
        g1 = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
        out = await g1.ainvoke(new_case("LK-1001 arrived smashed"), cfg, context=ctx, version="v2")
        assert out.interrupts
    # "process 2": new connection, new graph object, same thread_id
    async with AsyncSqliteSaver.from_conn_string(ckpt) as saver:
        g2 = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
        assert (await g2.aget_state(cfg)).next == ("review",)
        s = await g2.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}),
                             cfg, context=ctx, durability="sync")
        assert s["status"] == "resolved"
    assert credits(db, "LK-1001") == [(40.0, "damaged")]


async def test_replaying_the_tools_node_does_not_double_credit(ctx, cfg, saver, db):
    """Re-run the tools step from the checkpoint before it (what a crash resume does)."""
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver)
    await graph.ainvoke(new_case("LK-1001 arrived smashed"), cfg, context=ctx)
    await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}), cfg,
                        context=ctx)
    history = [h async for h in graph.aget_state_history(cfg)]
    before_tools = next(h for h in history if h.next == ("tools",) and h.values.get("decisions"))
    s = await graph.ainvoke(None, before_tools.config, context=ctx)   # time-travel replay
    assert credits(db, "LK-1001") == [(40.0, "damaged")]
    assert '"already_done"' in [m for m in s["messages"] if m.type == "tool"][-1].content
