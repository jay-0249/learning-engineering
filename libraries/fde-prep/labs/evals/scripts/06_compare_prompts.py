"""Is prompt v2 really better than v1? Paired comparison on the same golden items.

Usage: uv run python scripts/06_compare_prompts.py [split]   (default: test)
Pass = every applicable code grader passes AND the validated judge (rubric v3) says PASS.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.cache import CachedLLM  # noqa: E402
from inbox_assist.evaluate import golden, grade_run, outputs  # noqa: E402
from inbox_assist.judge import run_judge  # noqa: E402
from inbox_assist.stats import (bootstrap_ci, corrected_pass_rate, mcnemar_exact,  # noqa: E402
                                n_for_margin, n_for_mcnemar, paired_bootstrap_diff, wilson)

JUDGE_RUBRIC = "v3"


def judge_all(version, items, llm):
    recs = {r["id"]: r for r in outputs(version)}
    res = llm.map(lambda it: run_judge(llm, JUDGE_RUBRIC, it["text"], recs[it["id"]]["output"]["reply"]), items)
    return {it["id"]: (r["verdict"] or "fail") == "pass" for it, r in zip(items, res)}


def main():
    split = sys.argv[1] if len(sys.argv) > 1 else "test"
    items = golden(None if split == "all" else split)
    llm = CachedLLM("judge")
    per = {}
    for v in ("v1", "v2"):
        code = {r["id"]: r["all_code_pass"] for r in grade_run(v, None if split == "all" else split)}
        jud = judge_all(v, items, llm)
        per[v] = {"code": code, "judge": jud, "overall": {i: code[i] and jud[i] for i in code}}
        (ROOT / f"data/judge_scope_{v}.json").write_text(json.dumps(jud, indent=0))
    ids = [it["id"] for it in items]
    print(f"split={split}  n={len(ids)} paired items\n")
    print(f"{'metric':8} {'v1':>16} {'v2':>16}   b(v1 only) c(v2 only)  McNemar p   paired diff 95% CI")
    for m in ("code", "judge", "overall"):
        a = [per["v1"][m][i] for i in ids]
        b = [per["v2"][m][i] for i in ids]
        cells = []
        for xs in (a, b):
            k = sum(xs)
            lo, hi = wilson(k, len(xs))
            cells.append(f"{k / len(xs):4.0%} [{lo:.0%},{hi:.0%}]")
        only_a = sum(x and not y for x, y in zip(a, b))
        only_b = sum(y and not x for x, y in zip(a, b))
        p = mcnemar_exact(only_a, only_b)
        dlo, dhi = paired_bootstrap_diff([int(x) for x in a], [int(y) for y in b])
        print(f"{m:8} {cells[0]:>16} {cells[1]:>16}   {only_a:10} {only_b:10}  {p:9.2g}   [{dlo:+.0%}, {dhi:+.0%}]")
    # bootstrap CI as a cross-check of Wilson for the headline number
    ov2 = [int(per["v2"]["overall"][i]) for i in ids]
    print(f"\nv2 overall bootstrap 95% CI: [{bootstrap_ci(ov2)[0]:.0%}, {bootstrap_ci(ov2)[1]:.0%}]")
    # judge-bias correction using holdout TPR/TNR of rubric v3
    hold = json.loads((ROOT / "data/labels/judge_v3_holdout.json").read_text())["metrics"]
    for v in ("v1", "v2"):
        obs = sum(per[v]["judge"][i] for i in ids) / len(ids)
        print(f"{v} judge pass rate {obs:.0%} -> corrected for judge error "
              f"(TPR {hold['tpr']:.0%}, TNR {hold['tnr']:.0%}): {corrected_pass_rate(obs, hold['tpr'], hold['tnr']):.0%}")
    # sample size reasoning
    p2 = sum(ov2) / len(ov2)
    print(f"\nitems for a +/-5 pt CI at p={p2:.2f}: {n_for_margin(p2, 0.05)}; at +/-3 pt: {n_for_margin(p2, 0.03)}")
    print("paired items for 80% power to detect a 5-pt regression with 6% discordance (p01=.055, p10=.005):",
          n_for_mcnemar(0.055, 0.005))
    print("... and a 10-pt one (p01=.11, p10=.01):", n_for_mcnemar(0.11, 0.01))
    print(llm.report())


if __name__ == "__main__":
    main()
