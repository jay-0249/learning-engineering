"""Metrics computed from spans: latency percentiles, error rate, tokens and cost.

Works on span dicts (see telemetry.span_to_dict) from a JSONL(.gz) file or from an
in-memory exporter, so the same code runs in tests and on a load run.
"""
from __future__ import annotations

import gzip
import json
from collections import defaultdict

from . import semconv as sc


def load_jsonl(path: str) -> list[dict]:
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def duration_s(span: dict) -> float:
    return (span["end_ns"] - span["start_ns"]) / 1e9


def op(span: dict) -> str | None:
    return span["attributes"].get(sc.OPERATION)


def percentile(values: list[float], q: float) -> float:
    """Linear interpolation between closest ranks (numpy's default method)."""
    if not values:
        return float("nan")
    xs = sorted(values)
    pos = (len(xs) - 1) * q / 100
    lo, hi = int(pos), min(int(pos) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def histogram_quantile(bounds: list[float], counts: list[int], q: float) -> float:
    """Estimate a quantile from bucket counts the way Prometheus does: find the bucket,
    interpolate linearly inside it. counts has len(bounds)+1 entries (last = overflow)."""
    total = sum(counts)
    rank, seen = q / 100 * total, 0
    for i, c in enumerate(counts):
        if seen + c >= rank and c:
            lo = bounds[i - 1] if i > 0 else 0.0
            if i == len(bounds):            # overflow bucket: best we can say is "> last bound"
                return bounds[-1]
            return lo + (bounds[i] - lo) * (rank - seen) / c
        seen += c
    return bounds[-1]


def bucket_counts(values: list[float], bounds: list[float]) -> list[int]:
    counts = [0] * (len(bounds) + 1)
    for v in values:
        counts[next((i for i, b in enumerate(bounds) if v <= b), len(bounds))] += 1
    return counts


def summarize(spans: list[dict]) -> dict:
    roots = [s for s in spans if op(s) == sc.OP_INVOKE_AGENT]
    llm = [s for s in spans if op(s) in sc.INFERENCE_OPS]
    lat = [duration_s(s) for s in roots]
    errors = sum(1 for s in roots if s["status"] == "ERROR")
    tokens_in = sum(s["attributes"].get(sc.INPUT_TOKENS, 0) for s in llm)
    tokens_out = sum(s["attributes"].get(sc.OUTPUT_TOKENS, 0) for s in llm)
    cost = sum(s["attributes"].get(sc.COST_USD, 0.0) for s in llm)
    naive_in = sum(s["attributes"].get(sc.INPUT_TOKENS, 0) for s in spans)  # the classic bug
    tools = defaultdict(list)
    for s in spans:
        if op(s) == sc.OP_EXECUTE_TOOL:
            tools[s["attributes"][sc.TOOL_NAME]].append(s)
    err_types = defaultdict(int)
    for s in roots:
        if s["status"] == "ERROR":
            err_types[s["attributes"].get(sc.ERROR_TYPE, "_OTHER")] += 1
    n = len(roots) or 1
    return {
        "requests": len(roots), "errors": errors, "error_rate": errors / n,
        "error_types": dict(err_types),
        "latency_s": {f"p{q}": round(percentile(lat, q), 3) for q in (50, 95, 99)},
        "llm_calls": len(llm),
        "llm_latency_s": {f"p{q}": round(percentile([duration_s(s) for s in llm], q), 3)
                          for q in (50, 95, 99)},
        "tokens_in": tokens_in, "tokens_out": tokens_out,
        "tokens_in_naive_sum_all_spans": naive_in,
        "cost_usd": round(cost, 6), "cost_per_request_usd": round(cost / n, 8),
        "tools": {name: {"calls": len(v),
                         "error_rate": round(sum(x["status"] == "ERROR" for x in v) / len(v), 4),
                         "p95_s": round(percentile([duration_s(x) for x in v], 95), 3)}
                  for name, v in sorted(tools.items())},
    }
