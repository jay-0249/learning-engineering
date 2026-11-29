"""HTTP entry point with W3C trace-context propagation.

The web front end that calls us already started a trace; its `traceparent` header
(version-traceid-spanid-flags) lets our spans join that trace instead of starting a
new one, so one trace shows browser -> API -> agent -> LLM.

    uv run python -m shipwatch.http_entry      # POST {"question": "..."} to :8088/ask
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from opentelemetry import context
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

PROP = TraceContextTextMapPropagator()


def handle(agent, headers: dict, body: dict) -> tuple[int, dict, dict]:
    token = context.attach(PROP.extract(carrier=headers))
    try:
        ans = agent.ask(body["question"], conversation_id=body.get("conversation_id"))
    finally:
        context.detach(token)
    status = 503 if ans.error else 200
    # hand the trace id back so support staff can quote it ("trace 4bf9...")
    return status, {"x-trace-id": ans.trace_id}, {"answer": ans.text, "trace_id": ans.trace_id}


def serve(agent, port: int = 8088):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            status, hdrs, out = handle(agent, dict(self.headers), body)
            self.send_response(status)
            for k, v in {**hdrs, "content-type": "application/json"}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(out).encode())

    HTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    from opentelemetry.sdk.trace.export import ConsoleSpanExporter

    from .agent import ShipmentAssistant
    from .llms import CachedLLM
    from .logging_setup import configure_logging
    from .telemetry import setup_telemetry

    configure_logging()
    serve(ShipmentAssistant(CachedLLM(), setup_telemetry(span_exporters=[ConsoleSpanExporter()])))
