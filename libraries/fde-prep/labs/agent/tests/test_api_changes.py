"""API changes in LangGraph 1.x that this lab relies on (verified against installed versions)."""
import warnings

from langchain_core.messages import AIMessage, HumanMessage

from parcelops.fakes import FakeToolCallingModel, ai, call


def test_create_react_agent_is_deprecated():
    from langgraph.prebuilt import create_react_agent
    from langgraph.warnings import LangGraphDeprecatedSinceV10
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        create_react_agent(FakeToolCallingModel(messages=iter([])), tools=[])
    assert any(issubclass(x.category, LangGraphDeprecatedSinceV10) and
               "create_agent" in str(x.message) for x in w)


def test_create_agent_is_the_replacement():
    from langchain.agents import create_agent
    from langchain.tools import tool

    @tool
    def get_eta(shipment_id: str) -> str:
        """ETA for a shipment."""
        return "Thursday"

    model = FakeToolCallingModel(messages=iter([
        ai(call("get_eta", {"shipment_id": "LK-1002"}, "1")), AIMessage(content="Thursday.")]))
    out = create_agent(model, tools=[get_eta]).invoke({"messages": [HumanMessage("eta?")]})
    assert out["messages"][-1].content == "Thursday."
    assert [m.type for m in out["messages"]] == ["human", "ai", "tool", "ai"]
