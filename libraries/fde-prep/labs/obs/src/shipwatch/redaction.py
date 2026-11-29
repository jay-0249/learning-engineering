"""Keep personal data out of telemetry.

Two layers, because each misses things the other catches:
  1. Structure (allow-list): only known-safe fields of a tool result are ever captured.
  2. Patterns (regex): scrub e-mails, phone numbers and card numbers from free text,
     applied in the exporter so nothing leaves the process unscrubbed.
Regex alone cannot find a person's name; the allow-list is what protects names.
"""
import re
from typing import Any, Sequence

from opentelemetry.sdk.trace import Event, ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<![\w+])\+\d{1,3}(?:[ -]?\d){6,12}\b|\b0\d{2,4}[ -]?\d{3}[ -]?\d{3,4}\b")
CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")

# fields of a shipment that are safe to record (no consignee, phone, e-mail, signer)
SAFE_SHIPMENT_FIELDS = {"status", "origin", "destination", "vessel", "eta", "last_scan",
                        "hold_reason", "delay_reason", "exception", "delivered_at"}


def _luhn_ok(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
        alt = not alt
    return total % 10 == 0


def _card(m: re.Match) -> str:
    digits = re.sub(r"\D", "", m.group(0))
    return "[CARD]" if _luhn_ok(digits) else m.group(0)


def redact_text(s: str) -> str:
    s = EMAIL.sub("[EMAIL]", s)
    s = CARD.sub(_card, s)
    return PHONE.sub("[PHONE]", s)


def redact(value: Any) -> Any:
    """Recursively scrub strings inside str / dict / list / tuple values."""
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(redact(v) for v in value)
    return value


def safe_shipment(record: dict) -> dict:
    return {k: v for k, v in record.items() if k in SAFE_SHIPMENT_FIELDS}


class RedactingSpanExporter(SpanExporter):
    """Wrap any exporter; every attribute and event attribute is scrubbed on the way out."""

    def __init__(self, inner: SpanExporter):
        self.inner = inner

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        clean = []
        for s in spans:
            events = [Event(e.name, redact(dict(e.attributes or {})), e.timestamp) for e in s.events]
            clean.append(ReadableSpan(
                name=s.name, context=s.context, parent=s.parent, resource=s.resource,
                attributes=redact(dict(s.attributes or {})), events=events, links=s.links,
                kind=s.kind, status=s.status, start_time=s.start_time, end_time=s.end_time,
                instrumentation_scope=s.instrumentation_scope))
        return self.inner.export(clean)

    def shutdown(self) -> None:
        self.inner.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return self.inner.force_flush(timeout_millis)
