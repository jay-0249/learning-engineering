"""Quality signals in production: a sampled online LLM judge and user feedback.

Both are recorded as OpenTelemetry events (log records) that carry the trace and span
id of the answer they describe, so a dashboard can join "thumbs down" or "ungrounded"
back to the exact trace.
"""
from __future__ import annotations

import hashlib
import json
import re

from opentelemetry import trace
from opentelemetry.trace import NonRecordingSpan, SpanContext, TraceFlags

from . import semconv as sc
from .redaction import redact_text

JUDGE_SYSTEM = """JUDGE for a shipment-status assistant. Decide if the ANSWER is grounded:
every factual claim (status, dates, places, ticket numbers, waiting times) must appear in
TOOL_RESULTS or ARTICLES. Missing details are fine; invented or contradicted ones are not.
Reply with JSON only: {"score": <0.0-1.0>, "label": "grounded" | "ungrounded", "reason": "<12 words max>"}"""


def should_judge(trace_id_hex: str, rate: float) -> bool:
    """Deterministic per trace: reruns judge the same traces, and every service that
    sees this trace id makes the same choice."""
    h = int(hashlib.sha256(trace_id_hex.encode()).hexdigest()[:8], 16)
    return h / 0xFFFFFFFF < rate


def judge(llm, question: str, tool_results: list, articles: str, answer: str) -> dict:
    prompt = (f"<QUESTION>{question}</QUESTION>\n<TOOL_RESULTS>{json.dumps(tool_results)}"
              f"</TOOL_RESULTS>\n<ARTICLES>{articles}</ARTICLES>\n<ANSWER>{answer}</ANSWER>")
    raw = llm.complete(prompt, system=JUDGE_SYSTEM)
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        d = json.loads(m.group(0))
        return {"score": float(d["score"]), "label": str(d["label"]), "reason": str(d.get("reason", ""))}
    except (AttributeError, ValueError, KeyError, TypeError):
        return {"score": float("nan"), "label": "judge_error", "reason": raw[:80]}


def _ctx(trace_id_hex: str, span_id_hex: str):
    sc_ = SpanContext(int(trace_id_hex, 16), int(span_id_hex, 16), is_remote=True,
                      trace_flags=TraceFlags(TraceFlags.SAMPLED))
    return trace.set_span_in_context(NonRecordingSpan(sc_))


def emit_evaluation(telemetry, trace_id_hex: str, span_id_hex: str, name: str, result: dict,
                    response_id: str | None = None) -> None:
    attrs = {sc.EVAL_NAME: name, sc.EVAL_SCORE: result["score"], sc.EVAL_LABEL: result["label"],
             sc.EVAL_EXPLANATION: result.get("reason", "")}
    if response_id:
        attrs[sc.RESPONSE_ID] = response_id
    if result["label"] == "judge_error":
        attrs[sc.ERROR_TYPE] = "judge_error"
    telemetry.events.emit(event_name=sc.EVAL_EVENT, attributes=attrs,
                          context=_ctx(trace_id_hex, span_id_hex))


def record_feedback(telemetry, trace_id_hex: str, span_id_hex: str, vote: str,
                    comment: str = "") -> None:
    """vote is 'up' or 'down'. Users type anything into comments, so scrub them here
    (the span exporter's redaction does not see log records). Never put the comment on
    a metric: unbounded text = unbounded cardinality."""
    assert vote in {"up", "down"}
    telemetry.events.emit(event_name="shipwatch.user_feedback",
                          attributes={"shipwatch.feedback.vote": vote,
                                      "shipwatch.feedback.comment": redact_text(comment[:500])},
                          context=_ctx(trace_id_hex, span_id_hex))
    telemetry.c_feedback.add(1, {"shipwatch.feedback.vote": vote})
