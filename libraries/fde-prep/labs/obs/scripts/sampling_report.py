"""Head vs tail sampling, replayed over the load run's traces.

    uv run python scripts/sampling_report.py
"""
import json
from collections import defaultdict

from shipwatch import semconv as sc
from shipwatch.sampling import TailPolicy, head_keep
from shipwatch.spanstats import duration_s, load_jsonl


def main():
    spans = load_jsonl("runs/load-spans.jsonl.gz")
    traces = defaultdict(list)
    for s in spans:
        traces[s["trace_id"]].append(s)
    root = {t: next(s for s in v if s["parent_id"] is None) for t, v in traces.items()}
    failed = {t for t, r in root.items() if r["status"] == "ERROR"}
    tool_err = {t for t, v in traces.items() if t not in failed and any(s["status"] == "ERROR" for s in v)}
    slow = {t for t, r in root.items() if duration_s(r) >= 8.0}
    true_rate = len(failed) / len(traces)
    policy = TailPolicy(slow_s=8.0, baseline_rate=0.05)
    strategies = {
        "keep everything": lambda t: True,
        "head 10%": lambda t: head_keep(t, 0.10),
        "head 1%": lambda t: head_keep(t, 0.01),
        "tail: errors + slow>=8s + 5% baseline": lambda t: policy.decide(traces[t]) != "drop",
    }
    rows = {}
    for name, keep in strategies.items():
        kept = {t for t in traces if keep(t)}
        n_spans = sum(len(traces[t]) for t in kept)
        est = len(kept & failed) / len(kept) if kept else 0
        rows[name] = {
            "traces_kept": len(kept), "spans_kept": n_spans,
            "storage_vs_all": f"{n_spans / len(spans):.1%}",
            "failed_requests_kept": f"{len(kept & failed)}/{len(failed)}",
            "tool_error_traces_kept": f"{len(kept & tool_err)}/{len(tool_err)}",
            "slow_traces_kept": f"{len(kept & slow)}/{len(slow)}",
            "error_rate_if_computed_from_kept": f"{est:.2%} (true {true_rate:.2%})",
        }
    print(json.dumps(rows, indent=1))
    json.dump(rows, open("runs/sampling-report.json", "w"), indent=1)


if __name__ == "__main__":
    main()
