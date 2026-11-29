"""Write promptfoo/tests.yaml from the golden TEST split (run after scripts/03_build_golden.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = [json.loads(x) for x in (ROOT / "data/golden.jsonl").read_text().splitlines()]
lines = []
for r in rows:
    if r["split"] == "test":
        lines += [f"- description: {json.dumps(r['id'] + ' ' + ','.join(r['tags']))}",
                  f"  vars: {{id: {json.dumps(r['id'])}}}"]
(ROOT / "promptfoo/tests.yaml").write_text("\n".join(lines) + "\n")
print(f"wrote {len(lines) // 2} tests")
