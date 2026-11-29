"""Lab 1: state, nodes, edges and reducers in 40 lines. Run: uv run python scripts/l1_state_basics.py"""
import operator
from typing import Annotated

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class Plain(TypedDict):
    notes: list[str]                                  # no reducer: last write wins


class Reduced(TypedDict):
    notes: Annotated[list[str], operator.add]         # reducer: writes are concatenated
    messages: Annotated[list, add_messages]           # append, but same id replaces


def build(schema):
    g = StateGraph(schema)
    g.add_node("check_tracking", lambda s: {"notes": ["tracking: DAMAGED at MAN"]})
    g.add_node("check_policy", lambda s: {"notes": ["policy: cap £50"]})
    g.add_edge(START, "check_tracking")               # fan out: both run in the same step
    g.add_edge(START, "check_policy")
    g.add_edge(["check_tracking", "check_policy"], END)
    return g.compile()


try:
    build(Plain).invoke({"notes": []})
except InvalidUpdateError as e:
    print("Plain   ->", type(e).__name__, ":", str(e).splitlines()[0])

out = build(Reduced).invoke({"notes": ["case opened"], "messages": []})
print("Reduced ->", sorted(out["notes"]))

msgs = add_messages([HumanMessage("hi", id="1"), AIMessage("draft", id="2")],
                    [AIMessage("final", id="2")])
print("add_messages same id ->", [(m.id, m.content) for m in msgs])
