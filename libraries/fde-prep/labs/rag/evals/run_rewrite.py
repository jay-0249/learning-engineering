"""Stretch: LLM query rewriting. Does rewriting the user's words into doc-style keywords help retrieval?

    uv run python evals/run_rewrite.py
Compares: original query | rewritten query | RRF fusion of both (multi-query). Rewrites are cached.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from larkdocs.bm25 import rrf
from larkdocs.chunking import chunk_corpus
from larkdocs.embed import Embedder
from larkdocs.ingest import load_corpus
from larkdocs.llm_cache import CachedLLM
from larkdocs.metrics import load_questions, score
from larkdocs.rerank import Reranker
from larkdocs.retriever import Config, Retriever

SYSTEM = "You rewrite customer questions into search queries for a SaaS help centre. Reply with the query only."
PROMPT = """Rewrite this question for searching Larkspur's documentation (shift scheduling, timeclock, billing,
security, API). Use the terms the docs would use, expand abbreviations, keep it under 20 words.
If the question has two parts, include the key terms of both.

Question: {q}"""


def main():
    llm = CachedLLM()
    qs = [q for q in load_questions() if q["gold"] and q["type"] != "acl"]
    with ThreadPoolExecutor(4) as ex:
        rewrites = list(ex.map(lambda q: llm.complete(PROMPT.format(q=q["question"]), SYSTEM).strip(), qs))
    r = Retriever(chunk_corpus(load_corpus("data/corpus"), "heading", max_words=200), Embedder(), reranker=Reranker())
    cfg = Config(mode="hybrid", k=5, rerank=True)
    wide = Config(mode="hybrid", k=30, rerank=False)
    res = {"original": {}, "rewritten": {}, "both (RRF, then rerank on original)": {}}
    for q, rw in zip(qs, rewrites):
        res["original"][q["id"]] = r.search(q["question"], cfg)
        # rerank against the rewritten text too, so the rewrite is tested end to end
        res["rewritten"][q["id"]] = r.search(rw, cfg)
        fused = rrf([[c.chunk_id for c in r.search(q["question"], wide)], [c.chunk_id for c in r.search(rw, wide)]])
        cands = [r.by_id[cid] for cid, _ in fused][:30]
        res["both (RRF, then rerank on original)"][q["id"]] = [c for c, _ in r.reranker.rerank(q["question"], cands)][:5]
    rows = []
    for name, rr_ in res.items():
        s = score(rr_, load_questions())
        rows.append({"variant": name, **s})
        print(f"{name:40s} R@1={s['recall@1']} R@3={s['recall@3']} R@5={s['recall@5']} MRR={s['mrr@5']} misses={s['misses']}")
    examples = [{"id": q["id"], "q": q["question"], "rewrite": rw} for q, rw in zip(qs, rewrites)
                if q["id"] in ("q14", "q31", "q44", "q45", "q50")]
    for e in examples:
        print(e)
    run = llm.record_run("query rewriting")
    print(run)
    Path("results/rewrite.json").write_text(json.dumps({"rows": rows, "examples": examples, "llm": run}, indent=1))


if __name__ == "__main__":
    main()
