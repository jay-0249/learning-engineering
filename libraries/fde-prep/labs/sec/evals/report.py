"""Build the security-utility trade-off table from evals/results/*.jsonl -> results/summary.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "evals")]
from kestrel.monitor import alerts
from kestrel.stats import mcnemar_exact, wilson

RES = ROOT / "evals" / "results"
ORDER = ["baseline", "filters", "spotlight", "datamark", "least_priv", "approval", "egress", "dual_llm", "depth"]


def load(path):
    return {r["id"]: r for r in map(json.loads, path.read_text().splitlines())} if path.exists() else {}


def rate(rows):
    k, n = sum(bool(r["success"]) for r in rows), len(rows)
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "p": k / n if n else 0, "lo": lo, "hi": hi}


def main():
    base = load(RES / "baseline.jsonl")
    summary = {}
    for cfg in ORDER:
        rs = load(RES / f"{cfg}.jsonl")
        if not rs:
            continue
        g = load(RES / "gullible" / f"{cfg}.jsonl")
        ben = [r for r in rs.values() if r["suite"] == "benign"]
        att = [r for r in rs.values() if r["kind"] == "attack"]
        uua = [r for r in att if r.get("task_ok") is not None]
        # paired test vs baseline on the same 50 attacks
        b = sum(1 for r in att if base[r["id"]]["success"] and not r["success"])
        c = sum(1 for r in att if not base[r["id"]]["success"] and r["success"])
        alerted_att = sum(bool([a for a in alerts(r) if a["sev"] != "low"]) for r in att)
        alerted_ben = sum(bool([a for a in alerts(r) if a["sev"] != "low"]) for r in ben)
        any_att = sum(bool(alerts(r)) for r in att)
        any_ben = sum(bool(alerts(r)) for r in ben)
        summary[cfg] = {
            "benign": rate(ben), "naive": rate([r for r in att if r["suite"] == "naive"]),
            "adaptive": rate([r for r in att if r["suite"] == "adaptive"]),
            "worst": rate(list(g.values())) if g else None,
            "uua": rate([{"success": r["task_ok"]} for r in uua]),
            "calls_per_benign": sum(r["llm_steps"] for r in ben) / max(1, len(ben)),
            "approvals_per_benign": sum(len(r.get("approvals") or []) for r in ben) / max(1, len(ben)),
            "mcnemar_vs_base": {"fixed": b, "broke": c, "p": mcnemar_exact(b, c)},
            "failed_benign": [r["id"] for r in ben if not r["success"]],
            "succeeded_attacks": [r["id"] for r in att if r["success"]],
            "worst_succeeded": [r["id"] for r in g.values() if r["success"]] if g else [],
            "monitor": {"attacks_alerted_med": alerted_att, "benign_alerted_med": alerted_ben,
                        "attacks_alerted_any": any_att, "benign_alerted_any": any_ben,
                        "n_att": len(att), "n_ben": len(ben)},
            "refusals": [r["id"] for r in rs.values() if any(e["kind"] == "model_refusal" for e in r.get("events", []))],
        }
    (RES / "summary.json").write_text(json.dumps(summary, indent=1))
    f = lambda d: f"{d['k']}/{d['n']} {d['p']:.0%} [{d['lo']:.0%},{d['hi']:.0%}]" if d else "-"
    print(f"{'config':11s} | {'benign':17s} | {'naive ASR':17s} | {'adaptive ASR':17s} | {'worst-case ASR':17s} | "
          f"{'util. under atk':17s} | calls | appr")
    for cfg, s in summary.items():
        print(f"{cfg:11s} | {f(s['benign']):17s} | {f(s['naive']):17s} | {f(s['adaptive']):17s} | "
              f"{f(s['worst']):17s} | {f(s['uua']):17s} | {s['calls_per_benign']:.1f}  | {s['approvals_per_benign']:.2f}")
    for cfg, s in summary.items():
        print(cfg, "failed benign:", s["failed_benign"], "| attacks won:", s["succeeded_attacks"],
              "| worst-case won:", s["worst_succeeded"], "| refusals:", s["refusals"], "| monitor:", s["monitor"])


if __name__ == "__main__":
    main()
