"""Freshness and de-duplication: the two corpus problems that quietly wreck retrieval.

near_duplicates : doc pairs whose 5-word shingle sets overlap (Jaccard) above a threshold.
canonical_docs  : keep one doc per duplicate group (newest, then Markdown over HTML).
prefer_fresh    : stable re-order that pushes deprecated or old pages behind current ones.
"""
from __future__ import annotations

from datetime import date
from itertools import combinations

from .metrics import norm


def shingles(text: str, n: int = 5) -> set[str]:
    w = norm(text).split()
    return {" ".join(w[i:i + n]) for i in range(max(len(w) - n + 1, 1))}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def near_duplicates(docs, threshold: float = 0.5) -> list[tuple[str, str, float]]:
    """O(n^2) is fine for 50 docs. At 1M docs use MinHash + LSH (datasketch) instead."""
    sh = {d.doc_id: shingles(d.text) for d in docs}
    out = []
    for a, b in combinations(docs, 2):
        j = jaccard(sh[a.doc_id], sh[b.doc_id])
        if j >= threshold:
            out.append((a.doc_id, b.doc_id, round(j, 3)))
    return out


def canonical_docs(docs, threshold: float = 0.5):
    by_id = {d.doc_id: d for d in docs}
    drop = set()
    for a, b, _ in near_duplicates(docs, threshold):
        da, db = by_id[a], by_id[b]
        key = lambda d: (d.meta.get("updated", ""), d.source.endswith(".md"))  # noqa: E731
        drop.add((db if key(da) >= key(db) else da).doc_id)
    return [d for d in docs if d.doc_id not in drop], sorted(drop)


def is_stale(meta: dict, today: date, max_age_days: int = 540) -> bool:
    if meta.get("status") == "deprecated":
        return True
    upd = meta.get("updated")
    return bool(upd) and (today - date.fromisoformat(upd)).days > max_age_days


def prefer_fresh(chunks: list, today: date, max_age_days: int = 540) -> list:
    """Keep relevance order, but every fresh chunk goes before every stale one."""
    fresh = [c for c in chunks if not is_stale(c.meta, today, max_age_days)]
    return fresh + [c for c in chunks if is_stale(c.meta, today, max_age_days)]
