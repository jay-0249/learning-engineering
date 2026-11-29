"""Latency and cost, stage by stage, on this machine (4 CPUs, no GPU, shared with other jobs).

    uv run python evals/run_cost.py
Embedding caches are bypassed here so the numbers are real compute, not disk reads.
"""
from __future__ import annotations

import json
import os
import statistics as st
import time
from pathlib import Path

import numpy as np

from larkdocs.bm25 import BM25, rrf
from larkdocs.chunking import chunk_corpus
from larkdocs.embed import Embedder
from larkdocs.generate import SYSTEM, build_prompt
from larkdocs.ingest import load_corpus
from larkdocs.llm_adapter import get_llm
from larkdocs.llm_cache import CachedLLM
from larkdocs.metrics import load_questions
from larkdocs.rerank import Reranker
from larkdocs.retriever import Config, Retriever
from larkdocs.store import NumpyStore, QdrantStore


def ms(xs):
    xs = sorted(xs)
    return {"p50_ms": round(1000 * st.median(xs), 1), "p95_ms": round(1000 * xs[int(0.95 * (len(xs) - 1))], 1)}


def du(p: Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def main():
    out = {"loadavg_at_start": [round(x, 1) for x in os.getloadavg()], "cpus": os.cpu_count()}
    t = time.perf_counter(); docs = load_corpus("data/corpus"); out["load_corpus_s"] = round(time.perf_counter() - t, 2)
    chunks = chunk_corpus(docs, "heading", max_words=200)
    t = time.perf_counter(); emb = Embedder(); out["load_embedder_s"] = round(time.perf_counter() - t, 2)
    t = time.perf_counter(); rr = Reranker(); out["load_reranker_s"] = round(time.perf_counter() - t, 2)
    texts = [c.text for c in chunks]
    t = time.perf_counter()
    vecs = np.array(list(emb.model.embed(texts, batch_size=32)), dtype=np.float32)
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
    dt = time.perf_counter() - t
    out["embed_corpus"] = {"chunks": len(chunks), "seconds": round(dt, 2), "chunks_per_s": round(len(chunks) / dt, 1)}

    npz = Path(".cache/cost_np"); ns = NumpyStore(); ns.add(chunks, vecs); ns.save(npz)
    qpath = Path(".cache/cost_qdrant")
    import shutil; shutil.rmtree(qpath, ignore_errors=True)
    t = time.perf_counter(); qs_ = QdrantStore(path=str(qpath), dim=emb.dim); qs_.add(chunks, vecs)
    out["qdrant_upsert_s"] = round(time.perf_counter() - t, 2)
    out["disk_bytes"] = {"numpy_npz+json": du(Path(".cache")) and (npz.with_suffix(".npz").stat().st_size
                                                                    + npz.with_suffix(".json").stat().st_size),
                         "qdrant_local": du(qpath)}

    qs = [q for q in load_questions() if q["gold"]]
    bm = BM25(texts)
    stages = {k: [] for k in ["embed_query", "numpy_search", "qdrant_search", "bm25", "rrf", "rerank_30", "rerank_10"]}
    for q in qs:
        t = time.perf_counter(); qv = np.array(list(emb.model.embed([emb.prefix + q["question"]])))[0]
        qv /= np.linalg.norm(qv); stages["embed_query"].append(time.perf_counter() - t)
        t = time.perf_counter(); d = ns.search(qv, 30); stages["numpy_search"].append(time.perf_counter() - t)
        t = time.perf_counter(); qs_.search(qv, 30); stages["qdrant_search"].append(time.perf_counter() - t)
        t = time.perf_counter(); s = bm.scores(q["question"]); b = list(np.argsort(-np.array(s))[:30])
        stages["bm25"].append(time.perf_counter() - t)
        t = time.perf_counter(); fused = rrf([[c.chunk_id for c, _ in d], [chunks[i].chunk_id for i in b]])[:30]
        stages["rrf"].append(time.perf_counter() - t)
        by = {c.chunk_id: c for c in chunks}
        t = time.perf_counter(); rr.rerank(q["question"], [by[c] for c, _ in fused]); stages["rerank_30"].append(time.perf_counter() - t)
        t = time.perf_counter(); rr.rerank(q["question"], [by[c] for c, _ in fused[:10]]); stages["rerank_10"].append(time.perf_counter() - t)
    out["per_query"] = {k: ms(v) for k, v in stages.items()}

    # LLM: 8 fresh (uncached) generation calls, to measure real latency and $ per answer
    r = Retriever(chunks, emb, store=ns, reranker=rr)
    llm = get_llm()
    lat, words = [], []
    for q in qs[:8]:
        ctx = r.search(q["question"], Config(mode="hybrid", k=5, rerank=True))
        p = build_prompt(q["question"], ctx)
        words.append(len((SYSTEM + p).split()))
        t = time.perf_counter(); llm.complete(p + "\n\n(latency probe)", system=SYSTEM); lat.append(time.perf_counter() - t)
    out["llm"] = {"model": llm.model, "calls": len(lat), **ms(lat), "prompt_words_avg": round(st.mean(words)),
                  "usd_per_answer": round(llm.usage.cost_usd / len(lat), 5),
                  "usd_per_1000_answers": round(1000 * llm.usage.cost_usd / len(lat), 2)}
    c = CachedLLM(llm); c.misses = len(lat); c.record_run("cost probe (8 uncached calls)")
    out["loadavg_at_end"] = [round(x, 1) for x in os.getloadavg()]
    print(json.dumps(out, indent=1))
    Path("results/cost.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
