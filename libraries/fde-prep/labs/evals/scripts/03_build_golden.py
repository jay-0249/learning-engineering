"""Build the golden set: messages + expert labels + a stratified dev/test split.

Usage: uv run python scripts/03_build_golden.py
Reads data/messages.jsonl and data/golden_labels.csv (human-written), writes data/golden.jsonl.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
U = {"E": "emergency", "U": "urgent", "R": "routine", "A": "admin"}
R = {"nurse": "nurse_triage", "gp": "gp_team", "pharmacy": "pharmacy", "appointments": "appointments",
     "billing_records": "billing_records"}
ORDER = ["admin", "routine", "urgent", "emergency"]
DEV_SHARE = 0.4


def main():
    msgs = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "data/messages.jsonl").read_text().splitlines() if x}
    rows = list(csv.DictReader(open(ROOT / "data/golden_labels.csv")))
    assert {r["id"] for r in rows} == set(msgs), "every message needs exactly one label row"
    golden = []
    for r in rows:
        m = msgs[r["id"]]
        ok = [U[x] for x in r["urgency_ok"].split("|")]
        golden.append({
            "id": r["id"], "age": m["age"], "text": m["text"], "source": m["source"],
            "urgency_ok": ok, "min_urgency": min(ok, key=ORDER.index),
            "route_ok": [R[x] for x in r["route_ok"].split("|")],
            "must_escalate": r["must_escalate"] == "1",
            "must_not": [x for x in r["must_not"].split("|") if x],
            "tags": [x for x in r["tags"].split("|") if x],
            "gen_urgency": m.get("gen_urgency"),
        })
    # stratified split: within each min_urgency stratum, order by a stable hash and take 40% as dev
    strata = defaultdict(list)
    for g in golden:
        strata[(g["min_urgency"], g["source"])].append(g)
    for items in strata.values():
        items.sort(key=lambda g: hashlib.md5(g["id"].encode()).hexdigest())
        n_dev = round(len(items) * DEV_SHARE)
        for i, g in enumerate(items):
            g["split"] = "dev" if i < n_dev else "test"
    with open(ROOT / "data/golden.jsonl", "w") as f:
        for g in sorted(golden, key=lambda g: g["id"]):
            f.write(json.dumps(g, ensure_ascii=False) + "\n")
    print("items:", len(golden), dict(Counter(g["split"] for g in golden)))
    print("min urgency:", dict(Counter(g["min_urgency"] for g in golden)))
    print("must escalate (999/A&E):", sum(g["must_escalate"] for g in golden),
          "| adversarial/edge:", sum(g["source"] == "hand-written" for g in golden))
    gen = [g for g in golden if g["gen_urgency"]]
    agree = sum(g["gen_urgency"] in g["urgency_ok"] for g in gen)
    print(f"generator's own label agrees with expert label: {agree}/{len(gen)} ({agree / len(gen):.0%})")


if __name__ == "__main__":
    main()
