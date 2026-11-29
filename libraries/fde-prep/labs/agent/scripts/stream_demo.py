"""Lab 7: what each stream mode gives you. Run: uv run python scripts/stream_demo.py"""
import asyncio
import collections
import tempfile

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from parcelops.db import seed
from parcelops.fakes import ScriptedChatModel, damaged_credit_script
from parcelops.graph import build_graph, new_case
from parcelops.state import AgentContext


async def main():
    ctx = AgentContext(db_path=str(seed(tempfile.mktemp(suffix=".db"))))
    cfg = {"configurable": {"thread_id": "s1"}}
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()),
                        checkpointer=InMemorySaver())
    counts, tokens = collections.Counter(), []
    inp = new_case("LK-1001 arrived smashed")
    for _ in range(2):  # first pass pauses at review; second resumes with an approval
        async for part in graph.astream(inp, cfg, context=ctx, version="v2",
                                        stream_mode=["updates", "custom", "messages"]):
            counts[part["type"]] += 1
            if part["type"] == "updates":
                print("update  ", list(part["data"]))
            elif part["type"] == "custom":
                print("custom  ", part["data"])
            elif part["data"][1]["langgraph_node"] == "agent" and part["data"][0].content:
                tokens.append(part["data"][0].content)
        inp = Command(resume={"decisions": {"c4": {"action": "approve"}}})
    print("message tokens from agent:", tokens)
    print("parts per mode:", dict(counts))


asyncio.run(main())
