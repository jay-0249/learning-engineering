"""Retrieval eval: compare chunking, embedding models and retrieval modes on the labelled set.

    uv run python evals/run_retrieval.py            # writes results/retrieval.json and prints a table
Embeddings are cached in .cache/emb, so reruns take seconds.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from larkdocs.chunking import chunk_corpus
from larkdocs.embed import Embedder
from larkdocs.ingest import load_corpus
from larkdocs.metrics import hits, load_questions, score
from larkdocs.rerank import Reranker
from larkdocs.retriever import Config, Retriever

K = 5
QS = load_questions()
DOCS = load_corpus("data/corpus")
_emb: dict = {}


def emb(model: str, prefix: bool = True) -> Embedder:
    if (model, prefix) not in _emb:
        _emb[(model, prefix)] = Embedder(model, use_prefix=prefix)
    return _emb[(model, prefix)]


def run(name, chunks, embedder, cfg, reranker=None, k=K):
    t0 = time.time()
    r = Retriever(chunks, embedder, reranker=reranker)
    t_index = time.time() - t0
    t0 = time.time()
    res = {q["id"]: r.search(q["question"], cfg) for q in QS if q["gold"]}
    per_q = (time.time() - t0) / len(res) * 1000
    s = score(res, QS)
    # stale/versioned trap: did a trap doc outrank the first gold hit?
    traps = [q for q in QS if q["trap_doc"] and q["gold"]]
    stale = 0
    for q in traps:
        ids = [c.doc_id for c in res[q["id"]]]
        h = hits(res[q["id"]], q["gold"])
        first_gold = next((i for i, x in enumerate(h) if x), 99)
        stale += q["trap_doc"] in ids[:first_gold]
    s.update(name=name, chunks=len(chunks), stale_above_gold=f"{stale}/{len(traps)}",
             ms_per_query=round(per_q, 1), index_s=round(t_index, 1))
    print(f"{name:44s} R@1={s['recall@1']:.3f} R@3={s['recall@3']:.3f} R@5={s['recall@5']:.3f} "
          f"MRR={s['mrr@5']:.3f} nDCG={s['ndcg@5']:.3f} chunks={len(chunks)} "
          f"stale>gold={s['stale_above_gold']} misses={s['misses']}", flush=True)
    return s


def main(which: str = "all"):
    out = []
    bge = "BAAI/bge-small-en-v1.5"
    dense = Config(mode="dense", k=K)
    if which in ("all", "chunking"):
        for strat, kw in [("fixed", dict(size=200, overlap=0)), ("fixed", dict(size=200, overlap=40)),
                          ("fixed", dict(size=100, overlap=20)), ("heading", dict(max_words=200, add_header=False)),
                          ("heading", dict(max_words=200)), ("heading", dict(max_words=100, overlap=20, min_words=25))]:
            out.append(run(f"chunk {strat} {kw}", chunk_corpus(DOCS, strat, **kw), emb(bge), dense))
    chunks = chunk_corpus(DOCS, "heading", max_words=200)
    if which in ("all", "embeddings"):
        for model, prefix in [(bge, True), (bge, False), ("snowflake/snowflake-arctic-embed-xs", True),
                              ("snowflake/snowflake-arctic-embed-xs", False),
                              ("sentence-transformers/all-MiniLM-L6-v2", False)]:
            out.append(run(f"embed {model.split('/')[-1]} prefix={prefix}", chunks, emb(model, prefix), dense))
    if which in ("all", "modes"):
        rr = Reranker()
        for mode in ["dense", "bm25", "hybrid"]:
            out.append(run(f"mode {mode}", chunks, emb(bge), Config(mode=mode, k=K)))
        for mode in ["dense", "bm25", "hybrid"]:
            out.append(run(f"mode {mode} + rerank(30)", chunks, emb(bge), Config(mode=mode, k=K, rerank=True), rr))
    Path("results").mkdir(exist_ok=True)
    Path(f"results/retrieval_{which}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
