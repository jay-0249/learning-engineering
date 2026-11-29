"""Freshness, dedup and incremental re-indexing, measured.

    uv run python evals/run_freshness.py
1. Retrieval with/without dedup and the freshness rule (stale-above-gold, recall, distinct docs in top 5).
2. Incremental sync into a persistent Qdrant index: first build, no-op resync, one edited page.
"""
from __future__ import annotations

import copy
import json
import shutil
import time
from pathlib import Path

from larkdocs.embed import Embedder
from larkdocs.freshness import canonical_docs
from larkdocs.index import IncrementalIndex
from larkdocs.ingest import load_corpus
from larkdocs.chunking import chunk_corpus
from larkdocs.metrics import hits, load_questions, score
from larkdocs.rerank import Reranker
from larkdocs.retriever import Config, Retriever

QS = load_questions()
DOCS = load_corpus("data/corpus")
EMB = Embedder()
RR = Reranker()


def evaluate(name, docs, cfg):
    r = Retriever(chunk_corpus(docs, "heading", max_words=200), EMB, reranker=RR)
    res = {q["id"]: r.search(q["question"], cfg) for q in QS if q["gold"]}
    s = score(res, QS)
    traps = [q for q in QS if q["trap_doc"] and q["gold"]]
    stale = 0
    for q in traps:
        ids = [c.doc_id for c in res[q["id"]]]
        first = next((i for i, x in enumerate(hits(res[q["id"]], q["gold"])) if x), 99)
        stale += q["trap_doc"] in ids[:first]
    distinct = sum(len({c.doc_id for c in v}) for v in res.values()) / len(res)
    swaps = [c.doc_id for c in res["q15"]]
    row = {"name": name, "R@1": s["recall@1"], "R@5": s["recall@5"], "MRR": s["mrr@5"],
           "stale_above_gold": f"{stale}/{len(traps)}", "distinct_docs_top5": round(distinct, 2),
           "q15_top5_docs": swaps, "misses": s["misses"]}
    print(json.dumps(row), flush=True)
    return row


def main(skip_retrieval: bool = False):
    prev = Path("results/freshness.json")
    out = json.loads(prev.read_text()) if skip_retrieval and prev.exists() else {"retrieval": []}
    base = Config(mode="hybrid", k=5, rerank=True)
    fresh = Config(mode="hybrid", k=5, rerank=True, freshness=True)
    deduped, dropped = canonical_docs(DOCS)
    print("dedup dropped:", dropped)
    out["dropped"] = dropped
    if not skip_retrieval:
        out["retrieval"].append(evaluate("hybrid+rerank", DOCS, base))
        out["retrieval"].append(evaluate("+ dedup", deduped, base))
        out["retrieval"].append(evaluate("+ dedup + freshness", deduped, fresh))

    # ---- incremental indexing ----
    path = Path(".cache/index_demo")
    shutil.rmtree(path, ignore_errors=True)
    steps = []
    idx = IncrementalIndex(path, EMB)
    t = time.time(); st = idx.sync(deduped); st["seconds"] = round(time.time() - t, 2); steps.append(("first build", st))
    idx.close()                                    # bug we hit: local Qdrant locks its folder
    idx = IncrementalIndex(path, EMB)              # reopen from disk, like a nightly job would
    t = time.time(); st = idx.sync(deduped); st["seconds"] = round(time.time() - t, 2); steps.append(("re-sync, nothing changed", st))
    edited = copy.deepcopy(deduped)
    page = next(d for d in edited if d.doc_id == "plans-pricing")
    page.text = page.text.replace("| Pro | $8.00 | $7.00 |", "| Pro | $8.50 | $7.50 |")
    page.meta["updated"] = "2026-11-25"
    edited = [d for d in edited if d.doc_id != "plans-pricing-2024"]   # retire the stale page
    t = time.time(); st = idx.sync(edited); st["seconds"] = round(time.time() - t, 2); steps.append(("price edit + stale page retired", st))
    qv = EMB.queries(["What does the Pro plan cost per user if we pay annually?"])[0]
    top = idx.store.search(qv, 1)[0][0]
    steps.append(("top hit after edit", {"chunk": top.chunk_id, "has_new_price": "$7.50" in top.text}))
    idx.close()
    for name, st in steps:
        print(name, st)
    out["incremental"] = steps
    Path("results/freshness.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    import sys
    main(skip_retrieval="--index-only" in sys.argv)
