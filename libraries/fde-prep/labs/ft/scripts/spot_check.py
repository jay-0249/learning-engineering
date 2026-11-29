"""Print a random sample for a HUMAN to read: does each message really say what its label says?"""
import json
import random
import sys
from pathlib import Path

from freightparse.dataset import load

rows = [r for s in ("train", "val", "test_iid", "test_ood") for r in load(Path(f"data/{s}.jsonl"))]
for r in random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 0).sample(rows, 24):
    g = {k: v for k, v in r["gold"].items() if v not in (None, False, "standard")}
    print(f"--- {r['id']}\n{r['message']}\nLABEL: {json.dumps(g)}\n")
