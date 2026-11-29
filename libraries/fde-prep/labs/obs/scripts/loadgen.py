"""Simulate three days of production traffic through the real, instrumented agent.

    uv run python scripts/loadgen.py            # -> runs/load-spans.jsonl.gz, runs/load-summary.json

The agent code, spans and metrics are the real ones; only the LLM (FakeLLM), the clock
(SimClock) and the latencies are simulated, so 72 hours run in under a minute and
every number in the lab can be regenerated exactly (seeded).

Incidents planted in the timeline (all times UTC, simulation starts Sun 22 Nov 2026):
  A  Sun 18:00-21:00  provider slow: LLM latency x2.5, errors normal
  B  Mon 06:00-12:00  slow burn: 2.5% of LLM calls fail
  C  Tue 14:00-14:40  outage: 30% of LLM calls fail, latency x3
"""
import json
import logging
import os
import random
import time
from datetime import datetime, timezone

from opentelemetry.sdk.metrics.export import InMemoryMetricReader

from shipwatch import semconv as sc
from shipwatch.agent import ShipmentAssistant
from shipwatch.clock import SimClock
from shipwatch.data import PORTS, SHIPMENTS
from shipwatch.llms import FakeLLM
from shipwatch.logging_setup import configure_logging
from shipwatch.spanstats import histogram_quantile, load_jsonl, summarize
from shipwatch.telemetry import JsonlFileSpanExporter, setup_telemetry

START = int(datetime(2026, 11, 22, tzinfo=timezone.utc).timestamp() * 1e9)
H = 3600 * 10**9
HOURS = 72
MEAN_GAP_S = 15.0
INCIDENTS = [  # (name, start_h, end_h, llm_error_rate, latency_multiplier)
    ("A provider slow", 18, 21, 0.002, 2.5),
    ("B slow burn", 30, 36, 0.025, 1.0),
    ("C outage", 62, 62 + 40 / 60, 0.30, 3.0),
]


def fault(t_ns: int):
    h = (t_ns - START) / H
    for _, a, b, err, slow in INCIDENTS:
        if a <= h < b:
            return err, slow
    return 0.002, 1.0


def question(rng: random.Random) -> str:
    ids = list(SHIPMENTS)
    tid = rng.choice(ids) if rng.random() > 0.03 else f"KF{rng.randint(30000000, 39999999)}"
    port = rng.choice(list(PORTS))
    return rng.choices([
        f"Where is {tid}?",
        f"When will {tid} arrive?",
        f"Is {port} congested at the moment?",
        f"My shipment {tid} arrived damaged, please open a ticket",
        f"Any news on {tid}, and is {port} busy?",
        "How long does a customs hold take?",
    ], weights=[35, 20, 10, 5, 20, 10])[0]


def main():
    os.makedirs("runs", exist_ok=True)
    path = "runs/load-spans.jsonl.gz"
    if os.path.exists(path):
        os.remove(path)
    # without this, Python's last-resort handler prints every warning to stderr
    configure_logging(level=logging.WARNING, stream=open("runs/load-logs.jsonl", "w"))
    clock = SimClock(START)
    reader = InMemoryMetricReader()
    tel = setup_telemetry(environment="loadtest", span_exporters=[JsonlFileSpanExporter(path)],
                          metric_readers=[reader], clock=clock)
    agent = ShipmentAssistant(FakeLLM(clock=clock, seed=42, fault=fault), tel, seed=43)
    rng = random.Random(44)
    t, n, wall = START, 0, time.time()
    while t < START + HOURS * H:
        clock.set(t)
        agent.ask(question(rng), conversation_id=f"conv_{n:06d}")
        n += 1
        t += int(rng.expovariate(1 / MEAN_GAP_S) * 1e9)
    # the agent-duration histogram as a metrics backend would see it
    hist = None
    for rm in reader.get_metrics_data().resource_metrics:
        for m in rm.scope_metrics[0].metrics:
            if m.name == sc.M_AGENT_DURATION:
                pts = m.data.data_points
                bounds = list(pts[0].explicit_bounds)
                counts = [sum(p.bucket_counts[i] for p in pts) for i in range(len(bounds) + 1)]
                hist = {"bounds": bounds, "counts": counts,
                        "p50": histogram_quantile(bounds, counts, 50),
                        "p95": histogram_quantile(bounds, counts, 95),
                        "p99": histogram_quantile(bounds, counts, 99)}
    tel.shutdown()
    spans = load_jsonl(path)
    summary = summarize(spans)
    summary.update({"spans": len(spans), "hours": HOURS, "wall_seconds": round(time.time() - wall, 1),
                    "agent_duration_histogram": hist, "file_bytes": os.path.getsize(path)})
    json.dump(summary, open("runs/load-summary.json", "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
