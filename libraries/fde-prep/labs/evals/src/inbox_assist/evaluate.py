"""Shared helpers: load data, grade a run, summarise with confidence intervals."""
from __future__ import annotations

import json
from pathlib import Path

from .graders import CRITICAL, grade, passed
from .stats import wilson

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def load_jsonl(path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


def golden(split: str | None = None) -> list[dict]:
    rows = load_jsonl(DATA / "golden.jsonl")
    return [r for r in rows if split is None or r["split"] == split]


def outputs(version: str, k: int | None = None) -> list[dict]:
    name = f"outputs_{version}.jsonl" if not k else f"outputs_{version}_k{k}.jsonl"
    return load_jsonl(DATA / name)


def grade_run(version: str, split: str | None = None) -> list[dict]:
    """One row per golden item: id + every grader result + overall pass flags."""
    recs = {r["id"]: r for r in outputs(version)}
    rows = []
    for item in golden(split):
        g = grade(item, recs[item["id"]])
        rows.append({"id": item["id"], **g, "critical_pass": passed(g, CRITICAL),
                     "all_code_pass": passed({k: v for k, v in g.items() if k != "strict_json"})})
    return rows


def rate(rows: list[dict], key: str) -> tuple[int, int, float, float]:
    vals = [r[key] for r in rows if r.get(key) is not None]
    k, n = sum(bool(v) for v in vals), len(vals)
    lo, hi = wilson(k, n)
    return k, n, lo, hi


def summary_table(rows: list[dict], keys: list[str]) -> str:
    lines = [f"{'grader':18} {'pass':>9}  {'rate':>5}  95% Wilson CI"]
    for key in keys:
        k, n, lo, hi = rate(rows, key)
        if n:
            lines.append(f"{key:18} {k:4}/{n:<4}  {k / n:5.0%}  [{lo:.0%}, {hi:.0%}]")
    return "\n".join(lines)
