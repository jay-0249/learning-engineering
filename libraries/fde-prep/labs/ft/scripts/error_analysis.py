"""Where does a model fail? Parse status, schema violations, hallucinated fields, intent confusions.

  uv run python scripts/error_analysis.py lora_r16
"""
import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from freightparse.dataset import load
from freightparse.schema import Shipment, parse

name = sys.argv[1]
rows = load(Path(f"results/preds_{name}.jsonl"))
status, schema_err, halluc, missed, conf, wrong_dates = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
for r in rows:
    p, s = parse(r["output"])
    status[s] += 1
    if s == "schema" and p:
        try:
            Shipment.model_validate(p)
        except ValidationError as e:
            schema_err.update(str(err["loc"][0]) for err in e.errors())
    p = p or {}
    for k, v in r["gold"].items():
        if v is None and p.get(k) not in (None, ""):
            halluc[k] += 1
        if v is not None and p.get(k) in (None, ""):
            missed[k] += 1
    if p.get("intent") != r["gold"]["intent"]:
        conf[f'{r["gold"]["intent"]} -> {p.get("intent")}'] += 1
    if p.get("pickup_date") and p.get("pickup_date") != r["gold"]["pickup_date"]:
        wrong_dates[p["pickup_date"]] += 1
out = {"status": dict(status), "schema_violations_by_field": dict(schema_err),
       "hallucinated_fields": dict(halluc), "missed_fields": dict(missed),
       "top_intent_confusions": conf.most_common(6), "most_common_wrong_dates": wrong_dates.most_common(3)}
Path(f"results/errors_{name}.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
