"""Run the drafter over every message. Usage: uv run python scripts/01_run_system.py v1 [samples]

Writes data/outputs_<version>.jsonl (sample 0) or data/outputs_<version>_k<samples>.jsonl.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.assistant import run  # noqa: E402
from inbox_assist.cache import CachedLLM  # noqa: E402


def load(name):
    return [json.loads(x) for x in (ROOT / "data" / name).read_text().splitlines() if x.strip()]


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    msgs = load("messages.jsonl")
    if samples > 1:  # repeated runs only on the pass^k subset
        ids = set(json.loads((ROOT / "data/passk_ids.json").read_text()))
        msgs = [m for m in msgs if m["id"] in ids]
    llm = CachedLLM(f"system-{version}")
    jobs = [(m, s) for m in msgs for s in range(samples)]
    recs = llm.map(lambda j: run(j[0], llm, version, sample=j[1]), jobs)
    name = f"outputs_{version}.jsonl" if samples == 1 else f"outputs_{version}_k{samples}.jsonl"
    with open(ROOT / "data" / name, "w") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    bad = sum(r["output"] is None for r in recs)
    strict = sum(r["strict_json"] for r in recs)
    print(f"{version}: {len(recs)} outputs, strict JSON {strict}/{len(recs)}, unparseable {bad}")
    print(llm.report())


if __name__ == "__main__":
    main()
