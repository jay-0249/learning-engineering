"""Kestrel Freight's shipment-status assistant, instrumented by hand.

Trace tree for one question:
  invoke_agent shipment_assistant      (INTERNAL, root of the agent run)
  ├── retrieval                        (INTERNAL)
  ├── chat claude-haiku-5-5            (CLIENT, the planning call: which tools?)
  ├── execute_tool track_shipment      (INTERNAL, one per tool call)
  ├── execute_tool port_status
  └── chat claude-haiku-5-5            (CLIENT, the answering call)
"""
from __future__ import annotations

import json
import logging
import math
import random
import re
import uuid
from dataclasses import dataclass, field

from opentelemetry.trace import SpanKind, Status, StatusCode

from . import semconv as sc
from .clock import SimClock
from .pricing import cost_usd
from .redaction import safe_shipment
from .retrieval import search
from .telemetry import Telemetry
from .tools import TOOL_LATENCY_S, TOOLS, ToolError

log = logging.getLogger("shipwatch.agent")

AGENT = "shipment_assistant"
PROMPT_VERSION = "2026-11-25.1"
PLANNER_SYSTEM = """PLANNER for Kestrel Freight's shipment assistant.
Decide which tools to call to answer the customer's question. Tools:
- track_shipment(tracking_id): status, ETA and last scan for a KF tracking number
- port_status(port_code): congestion at a UN/LOCODE port such as GBFXT
- open_ticket(tracking_id, reason): only when the customer reports a problem or asks for help
Reply with JSON only, no prose: {"tool_calls": [{"name": "...", "arguments": {...}}]}
Use an empty list when no tool is needed."""
ANSWERER_SYSTEM = """ANSWERER for Kestrel Freight's shipment assistant.
Answer the customer in at most 3 sentences, using only facts in <tool_results> and <articles>.
Never include phone numbers, e-mail addresses or people's names. If a tool failed, say so."""


@dataclass
class Answer:
    text: str
    trace_id: str
    tool_calls: list = field(default_factory=list)
    tool_results: list = field(default_factory=list)
    span_id: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    error: str | None = None


def parse_plan(text: str) -> list[dict] | None:
    """Tolerate code fences and prose around the JSON; None means unparseable."""
    m = re.search(r"\{.*\}", text, re.S)
    try:
        calls = json.loads(m.group(0))["tool_calls"] if m else None
    except (json.JSONDecodeError, KeyError, TypeError):
        return None
    return calls if isinstance(calls, list) else None


class ShipmentAssistant:
    def __init__(self, llm, telemetry: Telemetry, seed: int = 11):
        self.llm, self.t = llm, telemetry
        self.simulated = isinstance(telemetry.clock, SimClock)
        self.rng = random.Random(seed)
        self.provider = getattr(llm, "provider", "anthropic")

    # ---------- public entry point ----------
    def ask(self, question: str, conversation_id: str | None = None) -> Answer:
        conv = conversation_id or f"conv_{uuid.uuid4().hex[:12]}"
        self._totals = {"in": 0, "out": 0, "cost": 0.0}
        start = self.t.clock.now_ns()
        error = None
        with self.t.span(f"{sc.OP_INVOKE_AGENT} {AGENT}", attributes={
                sc.OPERATION: sc.OP_INVOKE_AGENT, sc.AGENT_NAME: AGENT,
                sc.AGENT_DESCRIPTION: "Answers shipment-status questions for Kestrel Freight",
                sc.CONVERSATION_ID: conv, sc.REQUEST_MODEL: self.llm.model}) as root:
            trace_id = format(root.get_span_context().trace_id, "032x")
            span_id = format(root.get_span_context().span_id, "016x")
            log.info("request received", extra={"ctx": {"conversation_id": conv,
                                                         "question_chars": len(question)}})
            try:
                text, calls, results = self._run(question, conv)
            except Exception as e:
                # we answer politely, but the trace must still say this request failed
                error = getattr(e, "error_type", type(e).__name__)
                root.record_exception(e)
                root.set_status(Status(StatusCode.ERROR, error))
                root.set_attribute(sc.ERROR_TYPE, error)
                log.error("request failed", extra={"ctx": {"conversation_id": conv,
                                                           "error.type": error}})
                text, calls, results = ("Sorry, I can't check that right now. "
                                        "Please try again shortly.", [], [])
            # agent spans may carry run totals (Recommended for invoke_agent)
            root.set_attribute(sc.INPUT_TOKENS, self._totals["in"])
            root.set_attribute(sc.OUTPUT_TOKENS, self._totals["out"])
            root.set_attribute(sc.COST_USD, round(self._totals["cost"], 8))
            secs = (self.t.clock.now_ns() - start) / 1e9
            log.info("request completed", extra={"ctx": {
                "conversation_id": conv, "duration_s": round(secs, 3), "error.type": error,
                "input_tokens": self._totals["in"], "output_tokens": self._totals["out"],
                "cost_usd": round(self._totals["cost"], 8)}})
        self.t.h_agent.record(secs, {sc.OPERATION: sc.OP_INVOKE_AGENT, sc.AGENT_NAME: AGENT,
                                     **({sc.ERROR_TYPE: error} if error else {})})
        return Answer(text, trace_id, calls, results, span_id, self._totals["in"],
                      self._totals["out"], self._totals["cost"], error)

    # ---------- the agent run ----------
    def _run(self, question: str, conv: str):
        docs = self._retrieve(question)
        articles = "\n".join(f"[{d['id']}] {d['text']}" for d in docs)
        plan = self._chat("plan", PLANNER_SYSTEM, f"<question>{question}</question>", conv, "json")
        calls = parse_plan(plan)
        if calls is None:
            log.warning("plan was not valid JSON; answering without tools")
            calls = []
        results = [self._tool(c, i, conv) for i, c in enumerate(calls[:4])]
        prompt = (f"<question>{question}</question>\n<articles>{articles}</articles>\n"
                  f"<tool_results>{json.dumps(results)}</tool_results>")
        return self._chat("answer", ANSWERER_SYSTEM, prompt, conv, "text"), calls, results

    def _sleep(self, median_s: float):
        if self.simulated:
            self.t.clock.advance(median_s * math.exp(self.rng.gauss(0, 0.35)))

    def _retrieve(self, question: str) -> list[dict]:
        with self.t.span(sc.OP_RETRIEVAL, attributes={
                sc.OPERATION: sc.OP_RETRIEVAL, sc.RETRIEVAL_TOP_K: 3}) as s:
            self._sleep(0.015)
            docs = search(question, top_k=3)
            s.set_attribute("shipwatch.retrieval.returned", len(docs))
            if self.t.capture_content:
                s.set_attribute(sc.RETRIEVAL_QUERY, question)
                s.set_attribute(sc.RETRIEVAL_DOCUMENTS,
                                [{"id": d["id"], "score": d["score"]} for d in docs])
            return docs

    def _chat(self, step: str, system: str, prompt: str, conv: str, output_type: str) -> str:
        model = self.llm.model
        base = {sc.OPERATION: sc.OP_CHAT, sc.PROVIDER: self.provider, sc.REQUEST_MODEL: model}
        start = self.t.clock.now_ns()
        with self.t.span(f"{sc.OP_CHAT} {model}", kind=SpanKind.CLIENT, attributes={
                **base, sc.CONVERSATION_ID: conv, sc.REQUEST_MAX_TOKENS: 1024,
                sc.OUTPUT_TYPE: output_type, sc.PROMPT_NAME: f"shipwatch-{step}",
                sc.PROMPT_VERSION: PROMPT_VERSION}) as s:
            try:
                text = self.llm.complete(prompt, system=system)
            except Exception as e:
                err = {**base, sc.ERROR_TYPE: getattr(e, "error_type", type(e).__name__)}
                self.t.h_inference.record((self.t.clock.now_ns() - start) / 1e9, err)
                self.t.h_in_tok.record(0, err)      # spec: record 0 when usage is missing
                self.t.h_out_tok.record(0, err)
                raise
            u = self.llm.usage.last
            reads, writes = u.get("cache_read_input_tokens", 0), u.get("cache_write_input_tokens", 0)
            # Anthropic's input_tokens excludes cache reads/writes; the semconv total includes them
            total_in = u.get("input_tokens", 0) + reads + writes
            out = u.get("output_tokens", 0)
            cost = 0.0 if u.get("cache_hit") else cost_usd(model, u)
            s.set_attributes({sc.RESPONSE_MODEL: u.get("response_model", model),
                              sc.RESPONSE_ID: u.get("response_id") or "",
                              sc.FINISH_REASONS: [u.get("finish_reason", "end_turn")],
                              sc.INPUT_TOKENS: total_in, sc.OUTPUT_TOKENS: out,
                              sc.COST_USD: round(cost, 8), sc.CACHE_HIT: bool(u.get("cache_hit"))})
            if reads:
                s.set_attribute(sc.CACHE_READ_TOKENS, reads)
            if writes:
                s.set_attribute(sc.CACHE_WRITE_TOKENS, writes)
            if self.t.capture_content:
                s.set_attribute(sc.SYSTEM_INSTRUCTIONS, [{"type": "text", "content": system}])
                s.set_attribute(sc.INPUT_MESSAGES, [
                    {"role": "user", "parts": [{"type": "text", "content": prompt}]}])
                s.set_attribute(sc.OUTPUT_MESSAGES, [
                    {"role": "assistant", "parts": [{"type": "text", "content": text}]}])
        attrs = {**base, sc.RESPONSE_MODEL: u.get("response_model", model)}
        self.t.h_inference.record((self.t.clock.now_ns() - start) / 1e9, attrs)
        self.t.h_in_tok.record(total_in, attrs)
        self.t.h_out_tok.record(out, attrs)
        self.t.c_in_tok.add(total_in, {**attrs, sc.TOKEN_MODALITY: "text"})
        self.t.c_out_tok.add(out, {**attrs, sc.TOKEN_MODALITY: "text"})
        self.t.c_cost.add(cost, attrs)
        self._totals["in"] += total_in
        self._totals["out"] += out
        self._totals["cost"] += cost
        return text

    def _tool(self, call: dict, i: int, conv: str) -> dict:
        name, args = call.get("name", "?"), call.get("arguments") or {}
        fn, desc = TOOLS.get(name, (None, ""))
        start = self.t.clock.now_ns()
        error = None
        try:
            with self.t.span(f"{sc.OP_EXECUTE_TOOL} {name}", attributes={
                    sc.OPERATION: sc.OP_EXECUTE_TOOL, sc.TOOL_NAME: name, sc.TOOL_TYPE: "function",
                    sc.TOOL_DESCRIPTION: desc, sc.TOOL_CALL_ID: f"call_{i}",
                    sc.AGENT_NAME: AGENT, sc.CONVERSATION_ID: conv}) as s:
                if self.t.capture_content:
                    s.set_attribute(sc.TOOL_CALL_ARGUMENTS, args)
                self._sleep(TOOL_LATENCY_S.get(name, 0.05))
                try:
                    if fn is None:
                        raise ToolError("unknown_tool", name)
                    try:
                        out = fn(**args)
                    except TypeError as e:
                        raise ToolError("invalid_arguments", str(e)) from e
                except ToolError as e:
                    # log while the tool span is still current, so span_id points here
                    log.warning("tool failed", extra={"ctx": {"tool": name,
                                                              "error.type": e.error_type}})
                    raise
                if self.t.capture_content:
                    # structure first: never record consignee name/phone/e-mail
                    s.set_attribute(sc.TOOL_CALL_RESULT,
                                    safe_shipment(out) if name == "track_shipment" else out)
                if name == "track_shipment":   # the model never sees personal data either
                    out = {"tracking_id": out["tracking_id"], **safe_shipment(out)}
                result = {"name": name, "output": out}
        except ToolError as e:
            error = e.error_type
            result = {"name": name, "error": error}
        self.t.h_tool.record((self.t.clock.now_ns() - start) / 1e9, {
            sc.OPERATION: sc.OP_EXECUTE_TOOL, sc.TOOL_NAME: name,
            **({sc.ERROR_TYPE: error} if error else {})})
        return result
