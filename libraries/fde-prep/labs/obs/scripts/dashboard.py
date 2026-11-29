"""A terminal version of the on-call dashboard, built from the load run.

    uv run python scripts/dashboard.py           # prints tiles + a 3-hourly table

The panels mirror dashboards/shipwatch.json (the queries a Grafana/Prometheus setup
would run); here they are computed straight from the spans so you can check them.
"""
import json
from collections import defaultdict
from datetime import datetime, timezone

from shipwatch import semconv as sc
from shipwatch.spanstats import duration_s, load_jsonl, percentile

START = int(datetime(2026, 11, 22, tzinfo=timezone.utc).timestamp() * 1e9)
BUCKET_H = 3
BARS = " ▁▂▃▄▅▆▇█"


def spark(xs):
    hi = max(xs) or 1
    return "".join(BARS[min(8, int(x / hi * 8))] for x in xs)


def main():
    spans = load_jsonl("runs/load-spans.jsonl.gz")
    rows = defaultdict(lambda: {"req": 0, "err": 0, "lat": [], "tok": 0, "cost": 0.0,
                                "tool": 0, "tool_err": 0})
    for s in spans:
        b = int((s["start_ns"] - START) / 3.6e12 // BUCKET_H)
        a, r = s["attributes"], rows[b]
        o = a.get(sc.OPERATION)
        if o == sc.OP_INVOKE_AGENT:
            r["req"] += 1
            r["err"] += s["status"] == "ERROR"
            r["lat"].append(duration_s(s))
        elif o in sc.INFERENCE_OPS:
            r["tok"] += a.get(sc.INPUT_TOKENS, 0) + a.get(sc.OUTPUT_TOKENS, 0)
            r["cost"] += a.get(sc.COST_USD, 0.0)
        elif o == sc.OP_EXECUTE_TOOL:
            r["tool"] += 1
            r["tool_err"] += s["status"] == "ERROR"
    keys = sorted(rows)
    err = [rows[k]["err"] / rows[k]["req"] * 100 for k in keys]
    p95 = [percentile(rows[k]["lat"], 95) for k in keys]
    cost = [rows[k]["cost"] for k in keys]
    total_req = sum(rows[k]["req"] for k in keys)
    print("TILES  requests %d | error rate %.2f%% | p95 %.2fs | cost/request $%.6f | cost 72h $%.2f"
          % (total_req, sum(rows[k]["err"] for k in keys) / total_req * 100,
             percentile([x for k in keys for x in rows[k]["lat"]], 95),
             sum(cost) / total_req, sum(cost)))
    print("error %  ", spark(err))
    print("p95 s    ", spark(p95))
    print("cost $   ", spark(cost))
    print(f"\n{'window (UTC)':<16}{'req':>6}{'err%':>7}{'p50 s':>7}{'p95 s':>7}{'p99 s':>7}"
          f"{'tokens':>9}{'cost $':>8}{'tool err%':>10}")
    for k, e in zip(keys, err):
        r = rows[k]
        h = k * BUCKET_H
        print(f"day {h // 24 + 1} {h % 24:02d}-{h % 24 + BUCKET_H:02d}h  {r['req']:>6}{e:>7.2f}"
              f"{percentile(r['lat'], 50):>7.2f}{percentile(r['lat'], 95):>7.2f}"
              f"{percentile(r['lat'], 99):>7.2f}{r['tok']:>9}{r['cost']:>8.4f}"
              f"{r['tool_err'] / max(1, r['tool']) * 100:>10.2f}")
    json.dump({"panels": len(json.load(open("dashboards/shipwatch.json"))["panels"])},
              open("runs/dashboard-check.json", "w"))


if __name__ == "__main__":
    main()
