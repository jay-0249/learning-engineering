"""Raw generations -> clean, deduplicated, leakage-checked splits -> TRL prompt-completion rows."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .prompts import TUNED_SYSTEM, target

IID_BATCH = 4  # the 5th generation batch (ids 32-39) of each TRAIN persona is held out as test_iid


def shingles(text: str, k: int = 3) -> set:
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))


def build_splits(raw_path: Path, out_dir: Path, near_dup: float = 0.6) -> dict:
    rows = [json.loads(line) for line in raw_path.read_text().splitlines() if line.strip()]
    report = {"raw": len(rows), "failed_checks": 0, "exact_dups": 0, "near_dups": 0}
    kept, seen_exact, sh = [], set(), []
    for r in rows:
        if r["problems"]:
            report["failed_checks"] += 1
            continue
        key = re.sub(r"\W+", "", r["message"].lower())
        if key in seen_exact:
            report["exact_dups"] += 1
            continue
        s = shingles(r["message"])
        if any(jaccard(s, t) >= near_dup for t in sh):
            report["near_dups"] += 1
            continue
        seen_exact.add(key); sh.append(s); kept.append(r)
    splits: dict[str, list] = {"train": [], "val": [], "test_iid": [], "test_ood": []}
    for r in kept:
        split = r["split"]
        if split == "train" and int(r["id"].rsplit("-", 1)[1]) // 8 == IID_BATCH:
            split = "test_iid"
        splits[split].append({k: r[k] for k in ("id", "persona", "message", "gold")})
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rs in splits.items():
        (out_dir / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))
        report[name] = len(rs)
    # leakage audit: the closest train neighbour of every test message
    tr = [shingles(r["message"]) for r in splits["train"]]
    for name in ("test_iid", "test_ood"):
        worst = max((max(jaccard(shingles(r["message"]), t) for t in tr) for r in splits[name]), default=0)
        report[f"max_jaccard_{name}_vs_train"] = round(worst, 3)
    report["intents_train"] = {i: sum(r["gold"]["intent"] == i for r in splits["train"])
                               for i in sorted({r["gold"]["intent"] for r in splits["train"]})}
    return report


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def to_trl(row: dict) -> dict:
    """Conversational prompt-completion format: TRL masks the prompt and trains on the completion."""
    return {"prompt": [{"role": "system", "content": TUNED_SYSTEM},
                       {"role": "user", "content": row["message"]}],
            "completion": [{"role": "assistant", "content": target(row["gold"])}]}
