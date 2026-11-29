"""OpenTelemetry wiring: providers, exporters, instruments and a span helper.

Nothing here touches the global providers, so tests can build a fresh, isolated
Telemetry per test (with an in-memory exporter) and assert exact attributes.
"""
from __future__ import annotations

import gzip
import json
import os
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Sequence

from opentelemetry import trace
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import SimpleLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import (BatchSpanProcessor, SimpleSpanProcessor,
                                            SpanExporter, SpanExportResult)
from opentelemetry.trace import SpanKind

from . import semconv as sc
from .clock import WallClock
from .redaction import RedactingSpanExporter

CONTENT_MODES = {"NO_CONTENT", "SPAN_ONLY", "EVENT_ONLY", "SPAN_AND_EVENT"}


def content_mode() -> str:
    """OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT, parsed as the spec says:
    case-insensitive, and anything unrecognised means NO_CONTENT."""
    v = os.environ.get("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT", "NO_CONTENT").upper()
    return v if v in CONTENT_MODES else "NO_CONTENT"


def span_to_dict(s: ReadableSpan) -> dict:
    """One flat JSON-able record per span (our file format and the input to spanstats)."""
    return {
        "trace_id": format(s.context.trace_id, "032x"),
        "span_id": format(s.context.span_id, "016x"),
        "parent_id": format(s.parent.span_id, "016x") if s.parent else None,
        "name": s.name, "kind": s.kind.name,
        "start_ns": s.start_time, "end_ns": s.end_time,
        "status": s.status.status_code.name,
        "attributes": {k: (list(v) if isinstance(v, tuple) else v)
                       for k, v in (s.attributes or {}).items()},
        "events": [{"name": e.name, "attributes": dict(e.attributes or {})} for e in s.events],
        "service": s.resource.attributes.get("service.name"),
    }


class JsonlFileSpanExporter(SpanExporter):
    """Append one JSON object per span to a file: greppable, diffable, no backend needed."""

    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.gz = path.endswith(".gz")
        self.f = gzip.open(path, "at", encoding="utf-8") if self.gz else open(path, "a", encoding="utf-8")

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        for s in spans:
            self.f.write(json.dumps(span_to_dict(s), default=str) + "\n")
        if not self.gz:              # flushing a gzip stream per span would wreck compression
            self.f.flush()
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        self.f.close()


@dataclass
class Telemetry:
    tracer_provider: TracerProvider
    meter_provider: MeterProvider
    logger_provider: LoggerProvider
    clock: object

    def __post_init__(self):
        self.tracer = self.tracer_provider.get_tracer("shipwatch", "0.1.0")
        self.meter = self.meter_provider.get_meter("shipwatch", "0.1.0")
        self.events = self.logger_provider.get_logger("shipwatch", "0.1.0")
        m, D, T = self.meter, sc.DURATION_BUCKETS, sc.TOKEN_BUCKETS
        self.h_inference = m.create_histogram(sc.M_INFERENCE_DURATION, unit="s",
                                              explicit_bucket_boundaries_advisory=D)
        self.h_tool = m.create_histogram(sc.M_TOOL_DURATION, unit="s",
                                         explicit_bucket_boundaries_advisory=D)
        self.h_agent = m.create_histogram(sc.M_AGENT_DURATION, unit="s",
                                          explicit_bucket_boundaries_advisory=D)
        self.h_in_tok = m.create_histogram(sc.M_OP_INPUT_TOKENS, unit="{token}",
                                           explicit_bucket_boundaries_advisory=T)
        self.h_out_tok = m.create_histogram(sc.M_OP_OUTPUT_TOKENS, unit="{token}",
                                            explicit_bucket_boundaries_advisory=T)
        self.c_in_tok = m.create_counter(sc.M_USAGE_INPUT_TOKENS, unit="{token}")
        self.c_out_tok = m.create_counter(sc.M_USAGE_OUTPUT_TOKENS, unit="{token}")
        self.c_cost = m.create_counter("shipwatch.cost", unit="USD")
        self.c_feedback = m.create_counter("shipwatch.feedback", unit="{vote}")
        self.capture_content = content_mode() in {"SPAN_ONLY", "SPAN_AND_EVENT"}

    @contextmanager
    def span(self, name: str, kind: SpanKind = SpanKind.INTERNAL, attributes: dict | None = None):
        """Start a span on our clock, make it current, record errors the semconv way."""
        s = self.tracer.start_span(name, kind=kind, attributes=attributes,
                                   start_time=self.clock.now_ns())
        try:
            with trace.use_span(s, end_on_exit=False, record_exception=True,
                                set_status_on_exception=True):
                yield s
        except Exception as e:
            s.set_attribute(sc.ERROR_TYPE, getattr(e, "error_type", type(e).__name__))
            raise
        finally:
            s.end(end_time=self.clock.now_ns())

    def shutdown(self):
        self.tracer_provider.shutdown()
        self.meter_provider.shutdown()
        self.logger_provider.shutdown()


def setup_telemetry(*, service_name: str = "shipwatch", environment: str = "dev",
                    span_exporters: Sequence[SpanExporter] = (), span_processors=(),
                    metric_readers=(), log_exporters=(), sampler=None, batch: bool = False,
                    redact: bool = True, clock=None) -> Telemetry:
    resource = Resource.create({"service.name": service_name, "service.version": "0.1.0",
                                "deployment.environment.name": environment})
    tp = TracerProvider(resource=resource, **({"sampler": sampler} if sampler else {}))
    for p in span_processors:
        tp.add_span_processor(p)
    for exp in span_exporters:
        exp = RedactingSpanExporter(exp) if redact else exp
        tp.add_span_processor(BatchSpanProcessor(exp) if batch else SimpleSpanProcessor(exp))
    mp = MeterProvider(resource=resource, metric_readers=list(metric_readers))
    lp = LoggerProvider(resource=resource)
    for exp in log_exporters:
        lp.add_log_record_processor(SimpleLogRecordProcessor(exp))
    return Telemetry(tp, mp, lp, clock or WallClock())


__all__ = ["Telemetry", "setup_telemetry", "span_to_dict", "JsonlFileSpanExporter",
           "content_mode", "SpanKind"]
