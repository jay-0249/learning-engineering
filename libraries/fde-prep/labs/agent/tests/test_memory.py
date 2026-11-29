"""Lab 8: a Store gives memory across threads (cases), keyed by customer."""
from langchain_core.messages import AIMessage, SystemMessage
from langgraph.store.memory import InMemoryStore

from parcelops.fakes import ScriptedChatModel, damaged_credit_script, record
from parcelops.graph import build_graph, new_case
from langgraph.types import Command


class Spy(ScriptedChatModel):
    seen: list = []

    def _generate(self, messages, *args, **kw):
        self.seen.append(messages[0].content if isinstance(messages[0], SystemMessage) else "")
        return super()._generate(messages, *args, **kw)


async def test_second_case_sees_first(ctx, saver):
    store = InMemoryStore()
    graph = build_graph(ScriptedChatModel(script=damaged_credit_script()), checkpointer=saver,
                        store=store)
    c1 = {"configurable": {"thread_id": "case-1"}}
    await graph.ainvoke(new_case("LK-1001 smashed"), c1, context=ctx)
    await graph.ainvoke(Command(resume={"decisions": {"c4": {"action": "approve"}}}), c1, context=ctx)
    assert [i.key for i in await store.asearch(("customers", "C-202"))] == ["LK-1001"]

    spy = Spy(script=[AIMessage(content="Delivered to a neighbour."),
                      record("LK-1005", "delivered_dispute")])
    spy.seen = []
    g2 = build_graph(spy, checkpointer=saver, store=store)
    await g2.ainvoke(new_case("LK-1005 never came"), {"configurable": {"thread_id": "case-2"}},
                     context=ctx)
    assert "Previous cases for this customer: LK-1001: damaged" in spy.seen[0]
