"""Repeated runs: pass@k (any of k passes) vs pass^k (all k pass).

  uv run python scripts/01_run_system.py v2 5    # 5 samples per item on data/passk_ids.json
  uv run python scripts/07_pass_k.py v2 5
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.cache import CachedLLM  # noqa: E402
from inbox_assist.evaluate import golden, outputs  # noqa: E402
from inbox_assist.graders import grade, passed  # noqa: E402
from inbox_assist.judge import run_judge  # noqa: E402
from inbox_assist.stats import pass_at_k, pass_hat_k  # noqa: E402


def main():
    version, n = sys.argv[1], int(sys.argv[2])
    items = {g["id"]: g for g in golden()}
    recs = outputs(version, k=n)
    llm = CachedLLM("judge")
    verdicts = llm.map(lambda r: run_judge(llm, "v3", items[r["id"]]["text"], r["output"]["reply"])
                       if r["output"] else {"verdict": "fail"}, recs)
    wins: dict[str, int] = {}
    urg: dict[str, set] = {}
    for r, v in zip(recs, verdicts):
        g = grade(items[r["id"]], r)
        ok = passed({k: x for k, x in g.items() if k != "strict_json"}) and v["verdict"] == "pass"
        wins[r["id"]] = wins.get(r["id"], 0) + ok
        urg.setdefault(r["id"], set()).add(r["output"]["urgency"] if r["output"] else None)
    ids = sorted(wins)
    print(f"{version}: {len(ids)} items x {n} samples")
    print("per-item passes:", " ".join(f"{i}:{wins[i]}" for i in ids))
    print("items whose urgency label changed between samples:",
          [i for i in ids if len(urg[i]) > 1])
    print(f"{'k':>2} {'pass@k':>7} {'pass^k':>7}")
    for k in range(1, n + 1):
        pa = sum(pass_at_k(n, wins[i], k) for i in ids) / len(ids)
        ph = sum(pass_hat_k(n, wins[i], k) for i in ids) / len(ids)
        print(f"{k:>2} {pa:7.0%} {ph:7.0%}")
    print(llm.report())


if __name__ == "__main__":
    main()
