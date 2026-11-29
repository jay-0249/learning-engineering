"""Ten real customer questions through the instrumented assistant.

    uv run python scripts/demo.py                 # spans -> runs/demo-spans.jsonl
    OTLP=http://127.0.0.1:6006/v1/traces uv run python scripts/demo.py   # also -> Phoenix
    uv run python scripts/demo.py --fake          # offline, FakeLLM

LLM answers are cached in .cache/llm.json, so a rerun costs nothing.
"""
import json
import os
import sys

from opentelemetry.sdk.trace.export import ConsoleSpanExporter

from shipwatch.agent import ShipmentAssistant
from shipwatch.llms import CachedLLM, FakeLLM
from shipwatch.logging_setup import configure_logging
from shipwatch.telemetry import JsonlFileSpanExporter, setup_telemetry
from shipwatch.spanstats import load_jsonl, summarize

QUESTIONS = [
    "Where is my shipment KF20418833?",
    "Why is KF20419077 stuck? What do I need to do?",
    "Has KF20420150 been delivered and who signed for it?",
    "KF20421502 is late, what's going on?",
    "Is Felixstowe (GBFXT) congested right now?",
    "My container KF20423388 was damaged. Please open a ticket.",
    "Where is KF20499999?",
    "How long do customs holds usually take to clear?",
    "When will KF20422019 reach Rotterdam, and is NLRTM busy?",
    "Hi, I'm Tom, my number is +44 7700 900456 - any news on KF20419077?",
]


def tree(spans: list[dict], trace_id: str) -> str:
    mine = [s for s in spans if s["trace_id"] == trace_id]
    kids = {}
    for s in mine:
        kids.setdefault(s["parent_id"], []).append(s)
    out = []

    def walk(pid, depth):
        for s in sorted(kids.get(pid, []), key=lambda x: x["start_ns"]):
            a = s["attributes"]
            ms = (s["end_ns"] - s["start_ns"]) / 1e6
            extra = ""
            if "gen_ai.usage.input_tokens" in a:
                extra = (f"  in={a['gen_ai.usage.input_tokens']} out={a['gen_ai.usage.output_tokens']}"
                         f" ${a.get('shipwatch.cost.usd', 0):.6f}")
            if s["status"] == "ERROR":
                extra += f"  ERROR {a.get('error.type')}"
            out.append(f"{'  ' * depth}{s['name']:<36} {ms:8.1f} ms{extra}")
            walk(s["span_id"], depth + 1)
    walk(None, 0)
    return "\n".join(out)


def main():
    fake = "--fake" in sys.argv
    os.makedirs("runs", exist_ok=True)
    span_file = "runs/demo-spans.jsonl"
    if os.path.exists(span_file):
        os.remove(span_file)
    exporters = [JsonlFileSpanExporter(span_file)]
    if "--console" in sys.argv:
        exporters.append(ConsoleSpanExporter())
    if os.environ.get("OTLP"):
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        exporters.append(OTLPSpanExporter(endpoint=os.environ["OTLP"]))
    configure_logging(stream=open("runs/demo-logs.jsonl", "w"))
    tel = setup_telemetry(service_name="shipwatch", environment="demo",
                          span_exporters=exporters, batch=True)
    llm = FakeLLM() if fake else CachedLLM()
    agent = ShipmentAssistant(llm, tel)
    answers = []
    for i, q in enumerate(QUESTIONS):
        a = agent.ask(q, conversation_id=f"conv_demo_{i:02d}")
        answers.append({"question": q, **a.__dict__})
        print(f"[{i}] {q}\n    -> {a.text[:150]}")
    tel.shutdown()                         # flushes the batch processors
    with open("runs/demo-answers.jsonl", "w") as f:
        for a in answers:
            f.write(json.dumps(a) + "\n")
    spans = load_jsonl(span_file)
    print("\nTrace of question 5:\n" + tree(spans, answers[5]["trace_id"]))
    print("\nSummary:", json.dumps(summarize(spans), indent=1))
    print(f"\nLLM calls made this run: {getattr(llm.usage, 'calls', 0)}, "
          f"spend this run: ${getattr(llm.usage, 'cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
