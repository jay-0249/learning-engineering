"""Error analysis, step by step.

  uv run python scripts/02_error_analysis.py show     # print the 50 sampled traces to read
  uv run python scripts/02_error_analysis.py tally    # after open coding: axial categories + counts

Open codes live in data/error_analysis/open_codes.jsonl (one free-text note per trace, written by a
human reading it). The axial map in data/error_analysis/axial_map.json groups open codes into failure modes.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EA = ROOT / "data/error_analysis"


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def sample_ids(n=50, seed=7):
    ids = [m["id"] for m in load(ROOT / "data/messages.jsonl")]
    return sorted(random.Random(seed).sample(ids, n))


def show():
    msgs = {m["id"]: m for m in load(ROOT / "data/messages.jsonl")}
    outs = {o["id"]: o for o in load(ROOT / "data/outputs_v1.jsonl")}
    for i in sample_ids():
        m, o = msgs[i], outs[i]
        print(f"=== {i} (age {m['age']}) ===\nMSG: {m['text']}\nRAW: {o['raw']}\n")


def tally():
    codes = load(EA / "open_codes.jsonl")
    axial = json.loads((EA / "axial_map.json").read_text())  # open code -> failure mode
    unmapped = {c for r in codes for c in r["codes"] if c not in axial}
    assert not unmapped, f"open codes with no axial category: {unmapped}"
    traces_with = Counter()
    for r in codes:
        for mode in {axial[c] for c in r["codes"]}:
            traces_with[mode] += 1
    n = len(codes)
    clean = sum(1 for r in codes if not r["codes"])
    content_clean = sum(1 for r in codes if all(c.startswith("json wrapped") for c in r["codes"]))
    print(f"traces read: {n}; with no failure: {clean} ({clean / n:.0%}); "
          f"clean apart from the JSON fence: {content_clean} ({content_clean / n:.0%})")
    print(f"{'failure mode':38} traces  share")
    for mode, k in traces_with.most_common():
        print(f"{mode:38} {k:6}  {k / n:5.0%}")
    (EA / "taxonomy_counts.json").write_text(json.dumps(dict(traces_with.most_common()), indent=1))


if __name__ == "__main__":
    {"show": show, "tally": tally}[sys.argv[1]]()
