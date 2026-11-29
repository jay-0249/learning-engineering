"""What did the evals cost? Usage: uv run python scripts/10_cost_report.py

Reads every cached call (each stores what it cost the first time) and projects running costs.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cache = json.loads((ROOT / "data/cache/llm_cache.json").read_text())
by = defaultdict(lambda: [0, 0.0, 0.0])
for v in cache.values():
    b = by[v["stage"]]
    b[0] += 1
    b[1] += v["cost_usd"]
    b[2] += v["seconds"]
print(f"{'stage':12} {'calls':>6} {'cost $':>8} {'$/call':>8} {'s/call':>7}")
for stage, (n, c, s) in sorted(by.items()):
    print(f"{stage:12} {n:6} {c:8.4f} {c / n:8.5f} {s / n:7.1f}")
tot_n = sum(b[0] for b in by.values())
tot_c = sum(b[1] for b in by.values())
print(f"{'TOTAL':12} {tot_n:6} {tot_c:8.4f}")
repaid = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
if repaid:
    print(f"+ re-paid calls lost to the cache-overwrite bug: ~${repaid:.4f} -> true spend ~${tot_c + repaid:.4f}")
sysc = by["system-v2"][1] / by["system-v2"][0]
jc = by["judge"][1] / by["judge"][0]
n = 122
print("\nprojections (Haiku via claude -p, list price):")
print(f"  one full eval of a new prompt: {n} system + {n} judge calls = ${n * (sysc + jc):.3f}")
print("  every PR (offline gate, cache only)               = $0.000")
print(f"  monitoring 1,000 live messages, judge on ~40% stratified sample = ${400 * jc:.3f}")
print(f"  pass^k with k=5 on 20 items (system + judge)      = ${100 * (sysc + jc):.3f}")
print("  human labelling (the real cost): 130 labels with rationale; at ~1.5 min each ~3.3 h of an expert")
