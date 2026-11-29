"""Validate the LLM judge against human labels.

  uv run python scripts/05_judge_validate.py v1 dev     # iterate on dev only
  uv run python scripts/05_judge_validate.py v2 test    # report once on held-out test
  uv run python scripts/05_judge_validate.py v3 holdout # fresh labels made after test was spent
Prints TPR/TNR/kappa ('positive' = fail) and every disagreement on dev, so you can fix the rubric.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.cache import CachedLLM  # noqa: E402
from inbox_assist.evaluate import golden, load_jsonl, outputs  # noqa: E402
from inbox_assist.judge import run_judge  # noqa: E402
from inbox_assist.stats import judge_agreement, wilson  # noqa: E402


def main():
    rubric, split = sys.argv[1], sys.argv[2]
    src = "human_labels_holdout.jsonl" if split == "holdout" else "human_labels.jsonl"
    labels = [r for r in load_jsonl(ROOT / "data/labels" / src) if r["split"] == split]
    msgs = {g["id"]: g for g in golden()}
    recs = {v: {r["id"]: r for r in outputs(v)} for v in ("v1", "v2")}
    llm = CachedLLM("judge")
    res = llm.map(lambda lab: run_judge(llm, rubric, msgs[lab["id"]]["text"],
                                        recs[lab["version"]][lab["id"]]["output"]["reply"]), labels)
    human = [lab["label"] for lab in labels]
    judge = [r["verdict"] or "fail" for r in res]  # unparseable counts as fail (conservative)
    a = judge_agreement(human, judge)
    tl, th = wilson(a["tp"], a["tp"] + a["fn"])
    nl, nh = wilson(a["tn"], a["tn"] + a["fp"])
    print(f"rubric {rubric} on {split}: n={a['n']} (human fails={a['tp'] + a['fn']})")
    print(f"  TPR {a['tpr']:.0%} [{tl:.0%},{th:.0%}]  TNR {a['tnr']:.0%} [{nl:.0%},{nh:.0%}]  "
          f"accuracy {a['accuracy']:.0%}  kappa {a['kappa']:.2f}  (tp={a['tp']} fn={a['fn']} tn={a['tn']} fp={a['fp']})")
    bl = [lab.get("borderline") for lab in labels]
    dis = [h != j for h, j in zip(human, judge)]
    print(f"  disagreements on human-borderline items: {sum(d and b for d, b in zip(dis, bl))}/{sum(dis)}"
          f" (borderline share of all items {sum(bool(b) for b in bl)}/{len(bl)})")
    print(f"  unparseable verdicts: {sum(r['verdict'] is None for r in res)}")
    out = ROOT / f"data/labels/judge_{rubric}_{split}.json"
    out.write_text(json.dumps({"metrics": a, "rows": [
        {"id": lab["id"], "human": lab["label"], "judge": j, "reason": r["raw"][:300]}
        for lab, j, r in zip(labels, judge, res)]}, indent=1))
    if split == "dev":  # never look at test disagreements while tuning
        for lab, j, r in zip(labels, judge, res):
            if lab["label"] != j:
                print(f"  DISAGREE {lab['id']}: human={lab['label']} judge={j} | {r['raw'][:220]!r}")
    print(llm.report())


if __name__ == "__main__":
    main()
