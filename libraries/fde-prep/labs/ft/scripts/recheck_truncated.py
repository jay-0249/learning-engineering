"""Did max_new_tokens=120 unfairly cut off the zero-shot baseline? Re-run only the outputs that
started a JSON object but never closed it, with a 300-token budget, and score them."""
import json
from pathlib import Path

from freightparse.dataset import load
from freightparse.infer import Extractor
from freightparse.metrics import aggregate, score_one
from freightparse.schema import extract_json, parse

rows = [r for r in load(Path("results/preds_base_zero.jsonl"))
        if "{" in r["output"] and extract_json(r["output"]) is None]
outs, _ = Extractor("HuggingFaceTB/SmolLM2-135M-Instruct").generate(
    [r["message"] for r in rows], "zero", max_new_tokens=300)
ps = [parse(o) for o in outs]
res = aggregate([score_one(r["gold"], p) for r, (p, _) in zip(rows, ps)], [s for _, s in ps])
res["example"] = outs[0][:400]
Path("results/recheck_truncated.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
