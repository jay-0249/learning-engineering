"""Paired bootstrap: is system B better than system A on the same held-out messages?

  uv run python scripts/compare.py base_few lora_r16
"""
import json
import sys
from pathlib import Path

from freightparse.dataset import load
from freightparse.metrics import paired_bootstrap, score_one
from freightparse.schema import parse

a_name, b_name = sys.argv[1], sys.argv[2]
A = {r["id"]: r for r in load(Path(f"results/preds_{a_name}.jsonl"))}
B = {r["id"]: r for r in load(Path(f"results/preds_{b_name}.jsonl"))}
out = {}
for split in ("test_iid", "test_ood", "all"):
    ids = [i for i in A if i in B and (split == "all" or A[i]["split"] == split)]
    pa = [parse(A[i]["output"]) for i in ids]
    pb = [parse(B[i]["output"]) for i in ids]
    sa = [score_one(A[i]["gold"], p) for i, (p, _) in zip(ids, pa)]
    sb = [score_one(B[i]["gold"], p) for i, (p, _) in zip(ids, pb)]
    out[split] = paired_bootstrap(sa, sb, [s for _, s in pa], [s for _, s in pb])
    print(f"{b_name} - {a_name} [{split}] n={len(ids)}: {out[split]}")
Path(f"results/compare_{a_name}_vs_{b_name}.json").write_text(json.dumps(out, indent=1))
