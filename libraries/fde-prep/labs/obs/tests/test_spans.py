"""The trace tree and its gen_ai.* attributes, asserted through an in-memory exporter."""
from shipwatch import semconv as sc
from shipwatch.llms import LLMError

Q = "Where is KF20419077? Is Felixstowe GBFXT congested?"


def test_trace_tree_shape(rig):
    rig.agent.ask(Q, conversation_id="conv_test1")
    spans = rig.spans()
    # the root and its first child can start in the same nanosecond: break ties by depth
    names = [s["name"] for s in sorted(spans, key=lambda s: (s["start_ns"], s["parent_id"] is not None))]
    assert names == ["invoke_agent shipment_assistant", "retrieval", "chat fake-haiku",
                     "execute_tool track_shipment", "execute_tool port_status", "chat fake-haiku"]
    root = rig.by_name("invoke_agent shipment_assistant")[0]
    assert root["parent_id"] is None
    assert all(s["parent_id"] == root["span_id"] for s in spans if s["span_id"] != root["span_id"])
    assert len({s["trace_id"] for s in spans}) == 1


def test_inference_span_attributes(rig):
    rig.agent.ask(Q)
    plan, answer = sorted(rig.by_name("chat fake-haiku"), key=lambda s: s["start_ns"])
    a = plan["attributes"]
    assert plan["kind"] == "CLIENT"
    assert a[sc.OPERATION] == "chat"
    assert a[sc.PROVIDER] == "shipwatch.fake"
    assert a[sc.REQUEST_MODEL] == "fake-haiku" and a[sc.RESPONSE_MODEL] == "fake-haiku"
    assert a[sc.OUTPUT_TYPE] == "json" and answer["attributes"][sc.OUTPUT_TYPE] == "text"
    assert a[sc.FINISH_REASONS] == ["end_turn"]
    assert a[sc.INPUT_TOKENS] > 0 and a[sc.OUTPUT_TOKENS] > 0
    assert a[sc.PROMPT_NAME] == "shipwatch-plan"
    # content is opt-in: nothing captured by default
    assert sc.INPUT_MESSAGES not in a and sc.SYSTEM_INSTRUCTIONS not in a


def test_tool_and_retrieval_attributes(rig):
    rig.agent.ask(Q, conversation_id="conv_x")
    tool = rig.by_name("execute_tool track_shipment")[0]["attributes"]
    assert tool[sc.OPERATION] == "execute_tool"
    assert tool[sc.TOOL_NAME] == "track_shipment" and tool[sc.TOOL_TYPE] == "function"
    assert tool[sc.TOOL_CALL_ID] == "call_0" and tool[sc.CONVERSATION_ID] == "conv_x"
    ret = rig.by_name("retrieval")[0]
    assert ret["kind"] == "INTERNAL"
    assert ret["attributes"][sc.OPERATION] == "retrieval"
    assert ret["attributes"][sc.RETRIEVAL_TOP_K] == 3
    assert sc.RETRIEVAL_QUERY not in ret["attributes"]


def test_tool_error_marks_tool_span_not_request(rig):
    ans = rig.agent.ask("Where is KF99999999?")
    tool = rig.by_name("execute_tool track_shipment")[0]
    assert tool["status"] == "ERROR"
    assert tool["attributes"][sc.ERROR_TYPE] == "tracking_id_not_found"
    assert any(e["name"] == "exception" for e in tool["events"])
    root = rig.by_name("invoke_agent shipment_assistant")[0]
    assert root["status"] == "UNSET" and ans.error is None


def test_llm_failure_marks_request_failed(rig_factory):
    r = rig_factory(fault=lambda t: (1.0, 1.0))          # every LLM call fails
    ans = r.agent.ask(Q)
    root = r.by_name("invoke_agent shipment_assistant")[0]
    chat = r.by_name("chat fake-haiku")[0]
    assert ans.error in {"429", "timeout", "overloaded"}
    assert root["status"] == "ERROR" and root["attributes"][sc.ERROR_TYPE] == ans.error
    assert chat["status"] == "ERROR" and chat["attributes"][sc.ERROR_TYPE] == ans.error
    assert ans.text.startswith("Sorry")
    assert isinstance(LLMError("429"), Exception)


def test_durations_come_from_the_clock(rig):
    rig.agent.ask(Q)
    root = rig.by_name("invoke_agent shipment_assistant")[0]
    kids = [s for s in rig.spans() if s["parent_id"] == root["span_id"]]
    # children sit inside the parent, and the simulated LLM calls take real-looking time
    assert all(root["start_ns"] <= k["start_ns"] <= k["end_ns"] <= root["end_ns"] for k in kids)
    chat_s = sum((k["end_ns"] - k["start_ns"]) / 1e9 for k in kids if k["name"].startswith("chat"))
    assert 0.5 < chat_s < 15


def test_content_capture_opt_in(monkeypatch, rig_factory):
    monkeypatch.setenv("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "span_only")  # case-insensitive
    r = rig_factory()
    r.agent.ask(Q)
    plan = sorted(r.by_name("chat fake-haiku"), key=lambda s: s["start_ns"])[0]["attributes"]
    assert plan[sc.INPUT_MESSAGES][0]["role"] == "user"
    assert plan[sc.SYSTEM_INSTRUCTIONS][0]["type"] == "text"
    ret = r.by_name("retrieval")[0]["attributes"]
    assert ret[sc.RETRIEVAL_QUERY] == Q
    assert {"id", "score"} <= set(ret[sc.RETRIEVAL_DOCUMENTS][0])


def test_invalid_capture_value_means_no_content(monkeypatch, rig_factory):
    monkeypatch.setenv("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "yes please")
    r = rig_factory()
    r.agent.ask(Q)
    assert all(sc.INPUT_MESSAGES not in s["attributes"] for s in r.spans())
