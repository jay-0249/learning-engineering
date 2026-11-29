"""PII never reaches the exporter, even with content capture switched on."""
import json

import pytest

from shipwatch import semconv as sc
from shipwatch.redaction import redact, redact_text

PII = ["Priya Raman", "+44 7700 900123", "priya.raman@example.co.uk"]


@pytest.mark.parametrize("text,expected", [
    ("mail priya.raman@example.co.uk now", "mail [EMAIL] now"),
    ("ring +44 7700 900123", "ring [PHONE]"),
    ("ring 07700 900123 today", "ring [PHONE] today"),
    ("card 4242 4242 4242 4242 ok", "card [CARD] ok"),
    ("order 1234 5678 9012 3456", "order 1234 5678 9012 3456"),   # fails Luhn: not a card
    ("Where is KF20418833?", "Where is KF20418833?"),             # tracking ids survive
    ("ETA 2026-11-29, wait 31 h", "ETA 2026-11-29, wait 31 h"),   # dates survive
])
def test_redact_text(text, expected):
    assert redact_text(text) == expected


def test_redact_is_recursive_and_keeps_types():
    v = redact({"a": ["x@y.io", ("+31 6 12345678",)], "n": 3})
    assert v == {"a": ["[EMAIL]", ("[PHONE]",)], "n": 3}


def test_regex_alone_misses_names():
    # the lesson behind the allow-list: a name is just two capitalised words
    assert "Priya Raman" in redact_text("consignee Priya Raman")


def test_exported_spans_hold_no_pii_with_capture_on(monkeypatch, rig_factory):
    monkeypatch.setenv("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "SPAN_ONLY")
    r = rig_factory()
    q = "I'm Priya Raman, call me on +44 7700 900123 or priya.raman@example.co.uk about KF20418833"
    r.agent.ask(q)
    dump = json.dumps(r.spans())
    assert "KF20418833" in dump                       # still useful for debugging
    assert "+44 7700 900123" not in dump and "priya.raman@example.co.uk" not in dump
    tool = r.by_name("execute_tool track_shipment")[0]["attributes"]
    assert "consignee" not in tool[sc.TOOL_CALL_RESULT]   # allow-list dropped the name field
    assert "phone" not in json.dumps(tool[sc.TOOL_CALL_RESULT])


def test_name_typed_by_user_leaks_into_captured_prompt(monkeypatch, rig_factory):
    """Honest limit: a name the customer types is free text; regex can't know it."""
    monkeypatch.setenv("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "SPAN_ONLY")
    r = rig_factory()
    r.agent.ask("I'm Priya Raman, where is KF20418833?")
    assert "Priya Raman" in json.dumps(r.spans())


def test_redaction_can_be_disabled_and_then_leaks(monkeypatch, rig_factory):
    monkeypatch.setenv("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "SPAN_ONLY")
    r = rig_factory(redact=False)
    r.agent.ask("call me on +44 7700 900123 about KF20418833")
    assert "+44 7700 900123" in json.dumps(r.spans())


def test_default_no_content_means_no_question_text(rig):
    rig.agent.ask("call me on +44 7700 900123 about KF20418833")
    assert "7700" not in json.dumps(rig.spans())
