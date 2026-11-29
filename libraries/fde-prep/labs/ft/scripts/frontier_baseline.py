"""Frontier-model baseline through get_llm(): same spec prompt, one call per message, cached.

Writes results/preds_frontier.jsonl (same format as evaluate.py) and results/frontier_cost.json.
"""
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from freightparse.dataset import load
from freightparse.llm_adapter import get_llm
from freightparse.prompts import SPEC_SYSTEM

CACHE = Path("data/llm_cache/frontier"); CACHE.mkdir(parents=True, exist_ok=True)
llm = get_llm()
SPLITS = sys.argv[1].split(",") if len(sys.argv) > 1 else ["test_iid", "test_ood"]
TAG = "" if len(sys.argv) == 1 else "_" + "_".join(SPLITS)   # e.g. preds_frontier_test_hard.jsonl
rows = [r | {"split": s} for s in SPLITS for r in load(Path(f"data/{s}.jsonl"))]


def call(r):
    p = CACHE / (hashlib.sha256((SPEC_SYSTEM + r["message"]).encode()).hexdigest()[:16] + ".json")
    if p.exists():
        return json.loads(p.read_text())
    t0 = time.time()
    out = llm.complete(r["message"], system=SPEC_SYSTEM)
    rec = {"output": out, "latency_s": round(time.time() - t0, 2)}
    p.write_text(json.dumps(rec))
    return rec


with ThreadPoolExecutor(4) as pool:
    recs = list(pool.map(call, rows))
Path(f"results/preds_frontier{TAG}.jsonl").write_text(
    "".join(json.dumps(r | {"output": c["output"]}) + "\n" for r, c in zip(rows, recs)))
u = llm.usage
lat = sorted(c["latency_s"] for c in recs)
cost = {"model": getattr(llm, "model", "?"), "new_calls": u.calls, "cost_usd_new_calls": round(u.cost_usd, 4),
        "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
        "latency_p50_s": lat[len(lat) // 2], "latency_p95_s": lat[int(0.95 * len(lat))]}
if u.calls:
    cost["cost_per_call_usd"] = round(u.cost_usd / u.calls, 6)
    Path(f"results/frontier_cost{TAG}.json").write_text(json.dumps(cost, indent=1))
print(json.dumps(cost))
