"""How stable is the judge? Re-ask it about the same holdout items 3 times (samples 0, 1, 2).

Usage: uv run python scripts/05b_judge_consistency.py v3
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.cache import CachedLLM  # noqa: E402
from inbox_assist.evaluate import golden, load_jsonl, outputs  # noqa: E402
from inbox_assist.judge import run_judge  # noqa: E402
from inbox_assist.stats import cohen_kappa  # noqa: E402


def main():
    rubric = sys.argv[1] if len(sys.argv) > 1 else "v3"
    labels = load_jsonl(ROOT / "data/labels/human_labels_holdout.jsonl")
    msgs = {g["id"]: g for g in golden()}
    recs = {v: {r["id"]: r for r in outputs(v)} for v in ("v1", "v2")}
    llm = CachedLLM("judge")
    runs = []
    for s in range(3):
        res = llm.map(lambda lab: run_judge(llm, rubric, msgs[lab["id"]]["text"],
                                            recs[lab["version"]][lab["id"]]["output"]["reply"], sample=s), labels)
        runs.append([r["verdict"] or "fail" for r in res])
    unanimous = sum(len({r[i] for r in runs}) == 1 for i in range(len(labels)))
    print(f"rubric {rubric}: {len(labels)} items x 3 judge runs; unanimous on {unanimous} "
          f"({unanimous / len(labels):.0%}); kappa run0 vs run1 = {cohen_kappa(runs[0], runs[1]):.2f}")
    flips = [lab["id"] for i, lab in enumerate(labels) if len({r[i] for r in runs}) > 1]
    print("items whose verdict flipped:", flips)
    maj = ["fail" if sum(r[i] == "fail" for r in runs) >= 2 else "pass" for i in range(len(labels))]
    human = [lab["label"] for lab in labels]
    for name, j in (("run0", runs[0]), ("majority-of-3", maj)):
        tp = sum(h == "fail" and x == "fail" for h, x in zip(human, j))
        tn = sum(h == "pass" and x == "pass" for h, x in zip(human, j))
        print(f"  {name:14} TPR {tp / human.count('fail'):.0%}  TNR {tn / human.count('pass'):.0%}  "
              f"kappa {cohen_kappa(human, j):.2f}")
    print(llm.report())


if __name__ == "__main__":
    main()
