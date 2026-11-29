"""Score one system on the held-out splits. Predictions are cached in results/preds_<name>.jsonl.

  uv run python scripts/evaluate.py --name base_zero --mode zero
  uv run python scripts/evaluate.py --name lora_r16 --mode tuned --adapter runs/lora_r16
"""
import argparse
import json
from pathlib import Path

from freightparse.dataset import load
from freightparse.metrics import aggregate, bootstrap_ci, score_one
from freightparse.schema import parse

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"


def score_file(pred_path: Path, splits=("test_iid", "test_ood")) -> dict:
    rows = load(pred_path)
    out = {}
    for split in list(splits) + ["all"]:
        rs = [r for r in rows if split == "all" or r["split"] == split]
        parsed = [parse(r["output"]) for r in rs]
        scores = [score_one(r["gold"], p) for r, (p, _) in zip(rs, parsed)]
        sts = [s for _, s in parsed]
        m = aggregate(scores, sts)
        m["micro_f1_ci95"] = bootstrap_ci(scores, sts)
        m["exact_ci95"] = bootstrap_ci(scores, sts, key="exact_match")
        out[split] = m
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--mode", choices=["zero", "few", "tuned"], required=True)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--adapter")
    ap.add_argument("--splits", default="test_iid,test_ood")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    pred_path = Path(f"results/preds_{a.name}.jsonl")
    rows = [r | {"split": s} for s in a.splits.split(",") for r in load(Path(f"data/{s}.jsonl"))]
    rows = rows[: a.limit] if a.limit else rows
    done = {r["id"] for r in load(pred_path)} if pred_path.exists() else set()
    todo = [r for r in rows if r["id"] not in done]
    if todo:  # resumable: predictions are appended batch by batch, so a killed run loses little
        from freightparse.infer import Extractor
        ex = Extractor(a.model, a.adapter)
        timing = {"seconds": 0.0, "n": 0, "new_tokens": 0}
        for i in range(0, len(todo), 8):
            chunk = todo[i:i + 8]
            outs, t = ex.generate([r["message"] for r in chunk], a.mode)
            with pred_path.open("a") as f:
                f.writelines(json.dumps(r | {"output": o}) + "\n" for r, o in zip(chunk, outs))
            timing["seconds"] += t["seconds"]; timing["n"] += len(chunk); timing["new_tokens"] += t["new_tokens"]
            print(f"{timing['n']}/{len(todo)} done, {timing['seconds']:.0f}s", flush=True)
        timing["per_example_s"] = round(timing["seconds"] / timing["n"], 2)
        Path(f"results/timing_{a.name}.json").write_text(json.dumps(timing))
        print("timing", timing)
    m = score_file(pred_path, a.splits.split(","))
    Path(f"results/metrics_{a.name}.json").write_text(json.dumps(m, indent=1))
    for split, v in m.items():
        print(f"{a.name:14s} {split:9s} n={v['n']:3d} F1={v['micro_f1']:.3f} {v['micro_f1_ci95']} "
              f"exact={v['exact_match']:.3f} json_valid={v['json_valid']:.3f}")
    print("per-field F1 (all):", m["all"]["per_field_f1"])


if __name__ == "__main__":
    main()
