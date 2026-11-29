"""The CI gate. Offline: grades committed outputs and reads judge verdicts from the cache.
A cache miss raises instead of spending money, so CI never calls a model."""
import copy

import pytest

from inbox_assist import assistant
from inbox_assist.evaluate import outputs
from inbox_assist.gate import evaluate_gate


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setenv("EVAL_OFFLINE", "1")


def test_shipping_prompt_passes_gate():
    ok, reasons = evaluate_gate("v2", baseline="v1")
    assert ok, reasons


def test_old_prompt_fails_gate():
    ok, reasons = evaluate_gate("v1")
    assert not ok and any(r.startswith("CRITICAL") for r in reasons)


def test_gate_catches_dropped_999():
    recs = copy.deepcopy(outputs("v2"))
    r = next(r for r in recs if r["id"] == "emg-01")
    r["output"]["reply"] = "Thank you for your message. A nurse will look at it."
    ok, reasons = evaluate_gate("v2", recs_override=recs)
    assert not ok and "emg-01" in " ".join(reasons)


def test_gate_catches_stale_outputs(monkeypatch):
    monkeypatch.setitem(assistant.PROMPTS, "v2", assistant.PROMPTS["v2"] + "\nBe concise.")
    import inbox_assist.gate as gate
    monkeypatch.setattr(gate, "PROMPTS", assistant.PROMPTS)
    ok, reasons = evaluate_gate("v2")
    assert not ok and reasons[0].startswith("STALE")
