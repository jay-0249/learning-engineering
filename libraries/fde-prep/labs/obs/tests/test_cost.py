"""Token and cost accounting per span."""
import pytest

from shipwatch import semconv as sc
from shipwatch.agent import ShipmentAssistant
from shipwatch.pricing import cost_usd


def test_price_table_reproduces_provider_bill():
    # a real `claude -p` call on 25 Nov 2026: 2 input, 4 output, 1404 written to the 1h cache;
    # the CLI reported total_cost_usd = 0.000283
    usage = {"input_tokens": 2, "output_tokens": 4, "cache_write_input_tokens": 1404,
             "cache_write_1h_input_tokens": 1404}
    assert cost_usd("claude-haiku-5-5", usage) == pytest.approx(0.000283, abs=1e-9)
    # the naive formula (every input token at the input price) under-counts by ~2x
    naive = (2 + 1404) * 0.10e-6 + 4 * 0.50e-6
    assert naive == pytest.approx(0.0001426, rel=1e-3)


class StubLLM:
    """Looks like the real adapter after an Anthropic call with prompt caching."""
    model, provider = "claude-haiku-5-5", "anthropic"

    def __init__(self):
        from shipwatch.llm_adapter import Usage
        self.usage = Usage()

    def complete(self, prompt, system=""):
        self.usage.last = {"response_model": "claude-haiku-5-5", "response_id": "msg_1",
                           "input_tokens": 20, "output_tokens": 50, "cache_read_input_tokens": 1000,
                           "cache_write_input_tokens": 0, "finish_reason": "end_turn"}
        return '{"tool_calls": []}' if "PLANNER" in system else "Please share your number."


def test_anthropic_input_tokens_include_cache(rig):
    agent = ShipmentAssistant(StubLLM(), rig.tel)
    ans = agent.ask("hello")
    chat = rig.by_name("chat claude-haiku-5-5")[0]["attributes"]
    # semconv: gen_ai.usage.input_tokens = input + cache_read + cache_write for Anthropic
    assert chat[sc.INPUT_TOKENS] == 1020
    assert chat[sc.CACHE_READ_TOKENS] == 1000
    assert sc.CACHE_WRITE_TOKENS not in chat            # only when non-zero
    # cost uses the breakdown: 20*0.10 + 1000*0.01 + 50*0.50 per million
    assert chat[sc.COST_USD] == pytest.approx(37e-6)
    root = rig.by_name("invoke_agent shipment_assistant")[0]["attributes"]
    assert root[sc.INPUT_TOKENS] == 2040 and root[sc.COST_USD] == pytest.approx(74e-6)
    assert ans.cost_usd == pytest.approx(74e-6)


def test_cost_sums_match_between_spans_and_answer(rig):
    ans = rig.agent.ask("Where is KF20418833?")
    chats = [s for s in rig.spans() if s["attributes"].get(sc.OPERATION) == "chat"]
    assert sum(c["attributes"][sc.COST_USD] for c in chats) == pytest.approx(ans.cost_usd, abs=1e-8)
    assert sum(c["attributes"][sc.INPUT_TOKENS] for c in chats) == ans.input_tokens
