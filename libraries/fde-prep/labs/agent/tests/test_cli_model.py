"""Lab 3: the JSON tool protocol wrapper, tested with a stub backend (no real calls)."""
import pytest
from langchain_core.messages import HumanMessage

from parcelops import cli_model
from parcelops.cli_model import ClaudeCLIChatModel, parse_reply
from parcelops.state import Resolution
from parcelops.tools import TOOL_SCHEMAS


class StubLLM:
    def __init__(self, replies):
        self.replies, self.prompts = list(replies), []
        self.usage = type("U", (), {"cost_usd": 0.001})()

    def complete(self, prompt, system=""):
        self.prompts.append((system, prompt))
        return self.replies.pop(0)


@pytest.fixture
def stub(monkeypatch, tmp_path):
    def install(*replies):
        s = StubLLM(replies)
        monkeypatch.setattr(cli_model, "get_llm", lambda: s)
        return ClaudeCLIChatModel(cache_file=str(tmp_path / "cache.json")), s
    return install


def test_parse_reply_tolerates_fences_and_prose():
    assert parse_reply('```json\n{"content": "hi", "tool_calls": []}\n```')["content"] == "hi"
    assert parse_reply('Sure! {"content": "", "tool_calls": []} hope that helps')["tool_calls"] == []


def test_tool_calls_parsed_and_cached(stub):
    model, s = stub('{"content": "", "tool_calls": [{"name": "get_shipment", '
                    '"args": {"shipment_id": "LK-1001"}}]}')
    bound = model.bind_tools(TOOL_SCHEMAS)
    msg = bound.invoke([HumanMessage("LK-1001 broke")])
    assert msg.tool_calls[0]["name"] == "get_shipment"
    assert msg.response_metadata == {"cost_usd": 0.001, "cached": False, "model_name": "haiku"}
    again = bound.invoke([HumanMessage("LK-1001 broke")])          # served from disk cache
    assert again.response_metadata["cached"] and len(s.prompts) == 1
    assert again.tool_calls[0]["id"] == msg.tool_calls[0]["id"]     # stable ids on replay


def test_bad_json_gets_one_repair(stub):
    model, s = stub("I think you should check the tracking.",
                    '{"content": "ok", "tool_calls": []}')
    assert model.invoke([HumanMessage("x")]).content == "ok" and len(s.prompts) == 2


def test_with_structured_output_rides_on_the_protocol(stub):
    model, s = stub('{"content": "", "tool_calls": [{"name": "Resolution", "args": '
                    '{"shipment_id": "LK-1002", "category": "late", "summary": "s", '
                    '"customer_message": "m", "needs_human": false}}]}')
    res = model.with_structured_output(Resolution).invoke([HumanMessage("x")])
    assert isinstance(res, Resolution) and res.category == "late"
    assert "You MUST call exactly one of these tools now: ['Resolution']" in s.prompts[0][0]
