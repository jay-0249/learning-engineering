"""Why does a run score ~0? Separate 'no JSON' from 'JSON in the wrong shape' from 'right shape, wrong values'.

  uv run python scripts/format_ladder.py lr2e-5 lora_r4 lora_r16 lora_r16_e5
"""
import json
import sys
from pathlib import Path

from freightparse.dataset import load
from freightparse.schema import FIELDS, extract_json, parse

out = {}
for name in sys.argv[1:]:
    rows = load(Path(f"results/preds_{name}.jsonl"))
    n = len(rows)
    starts = sum(r["output"].lstrip().startswith(("{", "JSON", "```")) for r in rows)
    decodable, our_keys, keysets = 0, 0, []
    for r in rows:
        blob = extract_json(r["output"])
        try:
            obj = json.loads(blob) if blob else None
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict):
            decodable += 1
            keysets.append(len(set(obj) & set(FIELDS)))
            our_keys += set(obj) == set(FIELDS)
    out[name] = {"n": n, "starts_like_json": starts, "decodes_as_json_object": decodable,
                 "has_exactly_our_9_keys": our_keys,
                 "mean_schema_keys_present": round(sum(keysets) / max(1, len(keysets)), 1),
                 "schema_valid": sum(parse(r["output"])[1] == "ok" for r in rows),
                 "mean_output_chars": round(sum(len(r["output"]) for r in rows) / n)}
    print(name, out[name])
Path("results/format_ladder.json").write_text(json.dumps(out, indent=1))
