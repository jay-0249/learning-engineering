"""W3C traceparent: our root span joins the caller's trace."""
from shipwatch.http_entry import handle

TRACE = "4bf92f3577b34da6a3ce929d0e0e4736"
PARENT = "00f067aa0ba902b7"


def test_joins_incoming_trace(rig):
    status, hdrs, out = handle(rig.agent, {"traceparent": f"00-{TRACE}-{PARENT}-01"},
                               {"question": "Where is KF20418833?"})
    assert status == 200 and hdrs["x-trace-id"] == TRACE == out["trace_id"]
    root = rig.by_name("invoke_agent shipment_assistant")[0]
    assert root["trace_id"] == TRACE and root["parent_id"] == PARENT
    assert {s["trace_id"] for s in rig.spans()} == {TRACE}


def test_no_header_starts_new_trace(rig):
    _, hdrs, _ = handle(rig.agent, {}, {"question": "Where is KF20418833?"})
    root = rig.by_name("invoke_agent shipment_assistant")[0]
    assert root["parent_id"] is None and hdrs["x-trace-id"] != TRACE


def test_malformed_header_is_ignored(rig):
    _, hdrs, _ = handle(rig.agent, {"traceparent": "00-zzzz-1234-01"}, {"question": "hi"})
    assert rig.by_name("invoke_agent shipment_assistant")[0]["parent_id"] is None
