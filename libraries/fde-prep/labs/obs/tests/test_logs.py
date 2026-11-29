"""Structured logs carry the same trace_id as the spans (correlation)."""
import io
import json

from shipwatch.logging_setup import configure_logging


def test_logs_are_json_and_correlated(rig):
    buf = io.StringIO()
    configure_logging(stream=buf)
    ans = rig.agent.ask("Where is KF99999999?", conversation_id="conv_logs")
    lines = [json.loads(line) for line in buf.getvalue().splitlines()]
    msgs = [line["msg"] for line in lines]
    assert msgs == ["request received", "tool failed", "request completed"]
    assert {line["trace_id"] for line in lines} == {ans.trace_id}
    tool_line = lines[1]
    assert tool_line["level"] == "warning" and tool_line["error.type"] == "tracking_id_not_found"
    tool_span = rig.by_name("execute_tool track_shipment")[0]
    assert tool_line["span_id"] == tool_span["span_id"]        # points at the failing step
    done = lines[2]
    assert done["conversation_id"] == "conv_logs" and done["input_tokens"] == ans.input_tokens


def test_logs_redact_pii():
    import logging
    buf = io.StringIO()
    configure_logging(stream=buf)
    logging.getLogger("shipwatch.test").info(
        "callback", extra={"ctx": {"note": "call +44 7700 900123 or mail a@b.co.uk"}})
    line = json.loads(buf.getvalue())
    assert line["note"] == "call [PHONE] or mail [EMAIL]"
    assert "trace_id" not in line          # no active span, so no correlation id
