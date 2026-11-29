"""Structured JSON logs that carry the current trace_id/span_id (correlation ids).

A log line with a trace_id is a pointer: from "request failed" in your log search you
jump straight to the trace that shows which step failed and why.
"""
import json
import logging
import sys
from datetime import datetime, timezone

from opentelemetry import trace

from .redaction import redact


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        ctx = trace.get_current_span().get_span_context()
        doc = {
            "ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname.lower(),
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if ctx.is_valid:
            doc["trace_id"] = format(ctx.trace_id, "032x")
            doc["span_id"] = format(ctx.span_id, "016x")
        doc.update(getattr(record, "ctx", {}) or {})
        if record.exc_info:
            doc["exception"] = self.formatException(record.exc_info)
        return json.dumps(redact(doc), default=str)


def configure_logging(level: int = logging.INFO, stream=None) -> logging.Handler:
    handler = logging.StreamHandler(stream or sys.stderr)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger("shipwatch")
    root.handlers[:] = [handler]
    root.setLevel(level)
    root.propagate = False
    return handler
