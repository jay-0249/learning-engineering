"""Scoring written BEFORE any model: field-level P/R/F1, exact match, JSON validity, bootstrap CIs.

Field-level scoring treats every non-null field as a fact to extract:
  gold non-null, pred equal      -> TP
  gold non-null, pred wrong/null -> FN (and FP if pred was a wrong non-null value)
  gold null,     pred non-null   -> FP (hallucinated field)
Micro-F1 pools all facts; per-field F1 shows WHERE a model fails.
"""
from __future__ import annotations

import random
import re

from .schema import FIELDS


def norm(field: str, v):
    """Light normalisation so '1,200' vs 1200 or 'm1 2ab' vs 'M1 2AB' are not counted as errors."""
    if v is None or v == "":
        return None
    if field in ("origin_postcode", "destination_postcode", "reference") and isinstance(v, str):
        return re.sub(r"\s+", "", v).upper()
    if field in ("weight_kg", "pieces"):
        try:
            return round(float(str(v).replace(",", "")), 1)
        except ValueError:
            return str(v)
    if field == "hazardous":
        return v if isinstance(v, bool) else str(v).lower() == "true"
    return v


def score_one(gold: dict, pred: dict | None) -> dict:
    pred = pred or {}
    out = {"tp": 0, "fp": 0, "fn": 0, "fields": {}}
    for f in FIELDS:
        g, p = norm(f, gold.get(f)), norm(f, pred.get(f))
        tp = int(g is not None and p == g)
        fn = int(g is not None and p != g)
        fp = int(p is not None and p != g)
        out["fields"][f] = (tp, fp, fn)
        out["tp"] += tp; out["fp"] += fp; out["fn"] += fn
    out["exact"] = int(out["fp"] == 0 and out["fn"] == 0)
    return out


def f1(tp: int, fp: int, fn: int) -> float:
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def aggregate(scores: list[dict], statuses: list[str]) -> dict:
    tp = sum(s["tp"] for s in scores); fp = sum(s["fp"] for s in scores); fn = sum(s["fn"] for s in scores)
    per_field = {}
    for f in FIELDS:
        a = [sum(s["fields"][f][i] for s in scores) for i in range(3)]
        per_field[f] = round(f1(*a), 3)
    n = len(scores)
    return {"n": n, "micro_f1": round(f1(tp, fp, fn), 4),
            "exact_match": round(sum(s["exact"] for s in scores) / n, 4),
            "json_valid": round(sum(st == "ok" for st in statuses) / n, 4),
            "per_field_f1": per_field}


def bootstrap_ci(scores: list[dict], statuses: list[str], key: str = "micro_f1",
                 iters: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% percentile bootstrap over EXAMPLES (not fields: fields in one message are correlated)."""
    rng = random.Random(seed)
    n = len(scores)
    vals = []
    for _ in range(iters):
        idx = [rng.randrange(n) for _ in range(n)]
        vals.append(aggregate([scores[i] for i in idx], [statuses[i] for i in idx])[key])
    vals.sort()
    return round(vals[int(0.025 * iters)], 4), round(vals[int(0.975 * iters) - 1], 4)


def paired_bootstrap(a: list[dict], b: list[dict], sa: list[str], sb: list[str],
                     iters: int = 2000, seed: int = 0) -> dict:
    """Is model B better than model A on the SAME examples? Resample examples, keep pairs."""
    rng = random.Random(seed)
    n = len(a)
    diffs = []
    for _ in range(iters):
        idx = [rng.randrange(n) for _ in range(n)]
        fa = aggregate([a[i] for i in idx], [sa[i] for i in idx])["micro_f1"]
        fb = aggregate([b[i] for i in idx], [sb[i] for i in idx])["micro_f1"]
        diffs.append(fb - fa)
    diffs.sort()
    return {"mean_diff": round(sum(diffs) / iters, 4),
            "ci95": (round(diffs[int(0.025 * iters)], 4), round(diffs[int(0.975 * iters) - 1], 4)),
            "p_b_not_better": round(sum(d <= 0 for d in diffs) / iters, 4)}
