"""Retrieval metrics over evidence-span labels.

A ranked list of chunks is scored against gold items. A chunk satisfies a gold item when its
doc_id is one of the item's docs and its normalised text contains the item's evidence phrase.
Each gold item is counted once (a duplicate page hitting the same item earns nothing extra).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path


def norm(s: str) -> str:
    s = s.lower().replace("**", "")
    s = re.sub(r"[^a-z0-9$%.,_]+", " ", s)      # drop | * ` – : etc.
    return re.sub(r"\s+", " ", s).strip()


def hits(ranked: list, gold: list[dict]) -> list[int]:
    """For each rank, how many not-yet-satisfied gold items this chunk satisfies (0 = not relevant).

    One chunk may satisfy several items (two facts in one table). An early version credited at most
    one item per chunk, which made q48 look like a permanent miss; see Lab 4's "bugs we hit".
    """
    done: set[int] = set()
    out: list[int] = []
    for c in ranked:
        t = norm(c.text)
        new = {gi for gi, g in enumerate(gold)
               if gi not in done and c.doc_id in g["docs"] and norm(g["evidence"]) in t}
        done |= new
        out.append(len(new))
    return out


def recall_at_k(h: list[int], n_gold: int, k: int) -> float:
    return sum(h[:k]) / n_gold


def mrr(h: list[int], k: int) -> float:
    for i, x in enumerate(h[:k]):
        if x:
            return 1 / (i + 1)
    return 0.0


def ndcg_at_k(h: list[int], n_gold: int, k: int) -> float:
    """Gain = new gold items at that rank. Ideal = one item per rank. Capped at 1.0."""
    dcg = sum(x / math.log2(i + 2) for i, x in enumerate(h[:k]))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(n_gold, k)))
    return min(dcg / idcg, 1.0)


def load_questions(path: str | Path = "evals/questions.jsonl") -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def score(results: dict[str, list], questions: list[dict], ks=(1, 3, 5)) -> dict:
    """results: qid -> ranked chunks. Scores questions that have gold labels (skips unanswerable/acl)."""
    qs = [q for q in questions if q["gold"] and q["type"] != "acl"]
    hs = {q["id"]: hits(results[q["id"]], q["gold"]) for q in qs}
    avg = lambda xs: round(sum(xs) / len(xs), 3)  # noqa: E731
    out = {"n": len(qs)}
    for k in ks:
        out[f"recall@{k}"] = avg([recall_at_k(hs[q["id"]], len(q["gold"]), k) for q in qs])
    kmax = max(ks)
    out[f"mrr@{kmax}"] = avg([mrr(hs[q["id"]], kmax) for q in qs])
    out[f"ndcg@{kmax}"] = avg([ndcg_at_k(hs[q["id"]], len(q["gold"]), kmax) for q in qs])
    out["misses"] = [q["id"] for q in qs if recall_at_k(hs[q["id"]], len(q["gold"]), kmax) < 1]
    return out
