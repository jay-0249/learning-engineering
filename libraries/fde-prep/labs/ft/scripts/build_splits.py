"""Step 2 of the dataset: filter, dedup, split by persona (template), audit leakage."""
import json
from pathlib import Path

from freightparse.dataset import build_splits

report = build_splits(Path("data/raw.jsonl"), Path("data"))
Path("results/splits.json").write_text(json.dumps(report, indent=1))
print(json.dumps(report, indent=1))
