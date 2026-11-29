"""Head vs tail sampling.

Head sampling decides when the trace STARTS (cheap, but blind: it cannot know the trace
will fail). Tail sampling decides when the trace ENDS (sees errors and latency, but must
buffer every span until then). In production tail sampling usually lives in an
OpenTelemetry Collector (tail_sampling processor); this in-process version shows the
idea and works because one process owns the whole trace.
"""
from __future__ import annotations

import threading
from collections import OrderedDict
from dataclasses import dataclass

from opentelemetry.sdk.trace import ReadableSpan, SpanProcessor
from opentelemetry.sdk.trace.export import SpanExporter
from opentelemetry.sdk.trace.sampling import Decision, TraceIdRatioBased

from . import semconv as sc
from .telemetry import span_to_dict


def head_keep(trace_id_hex: str, rate: float) -> bool:
    """Exactly the SDK's TraceIdRatioBased decision (lower 64 bits of the trace id)."""
    d = TraceIdRatioBased(rate).should_sample(None, int(trace_id_hex, 16), "x").decision
    return d == Decision.RECORD_AND_SAMPLE


@dataclass
class TailPolicy:
    slow_s: float = 8.0          # keep anything slower than this
    baseline_rate: float = 0.05  # plus a random 5% of healthy traffic, for comparison

    def decide(self, spans: list[dict]) -> str:
        """Returns the reason a trace is kept, or 'drop'."""
        if any(s["status"] == "ERROR" and s["attributes"].get(sc.OPERATION) == sc.OP_INVOKE_AGENT
               for s in spans):
            return "error"
        if any(s["status"] == "ERROR" for s in spans):
            return "tool_error"
        root = next((s for s in spans if s["parent_id"] is None), None)
        if root and (root["end_ns"] - root["start_ns"]) / 1e9 >= self.slow_s:
            return "slow"
        if head_keep(spans[0]["trace_id"], self.baseline_rate):
            return "baseline"
        return "drop"


class TailSamplingProcessor(SpanProcessor):
    """Buffer spans per trace; when the local root ends, apply the policy and export
    the whole trace or none of it. max_traces bounds memory if roots never end."""

    def __init__(self, exporter: SpanExporter, policy: TailPolicy | None = None,
                 max_traces: int = 10_000):
        self.exporter, self.policy, self.max = exporter, policy or TailPolicy(), max_traces
        self.buf: OrderedDict[int, list[ReadableSpan]] = OrderedDict()
        self.lock = threading.Lock()
        self.kept: dict[str, int] = {}

    def on_start(self, span, parent_context=None) -> None:
        pass

    def on_end(self, span: ReadableSpan) -> None:
        tid = span.context.trace_id
        with self.lock:
            self.buf.setdefault(tid, []).append(span)
            if len(self.buf) > self.max:
                self.buf.popitem(last=False)            # evict the oldest incomplete trace
                self.kept["evicted"] = self.kept.get("evicted", 0) + 1
            if span.parent is not None and not span.parent.is_remote:
                return                                   # not the local root yet
            spans = self.buf.pop(tid)
        reason = self.policy.decide([span_to_dict(s) for s in spans])
        self.kept[reason] = self.kept.get(reason, 0) + 1
        if reason != "drop":
            self.exporter.export(spans)

    def shutdown(self) -> None:
        self.exporter.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return True
