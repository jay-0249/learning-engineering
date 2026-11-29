"""Step 1 of the dataset: write messages for sampled labels (LLM calls are cached)."""
import json
import sys
from pathlib import Path

from freightparse.datagen import generate

n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
stats = generate(Path("data/raw.jsonl"), n_per_persona=n)
print(json.dumps(stats))
