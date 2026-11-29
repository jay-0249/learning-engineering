"""The retrieval pipeline: dense, BM25, hybrid (RRF) and optional cross-encoder reranking."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .bm25 import BM25, rrf
from datetime import date

from .chunking import Chunk
from .freshness import prefer_fresh
from .store import NumpyStore, _passes


@dataclass
class Config:
    mode: str = "hybrid"        # dense | bm25 | hybrid
    k: int = 5                  # results returned
    candidates: int = 30        # per-retriever depth before fusion / reranking
    rerank: bool = False
    rrf_k: int = 60
    freshness: bool = False     # push deprecated / >18-month-old pages behind current ones
    today: str = "2026-11-25"


class Retriever:
    def __init__(self, chunks: list[Chunk], embedder, store=None, reranker=None):
        self.chunks = chunks
        self.by_id = {c.chunk_id: c for c in chunks}
        self.embedder = embedder
        self.reranker = reranker
        self.bm25 = BM25([c.text for c in chunks])
        if store is None:
            store = NumpyStore()
            store.add(chunks, embedder.passages([c.text for c in chunks]))
        self.store = store

    def dense(self, q: str, n: int, flt: dict | None = None, qvec: np.ndarray | None = None) -> list[Chunk]:
        qvec = self.embedder.queries([q])[0] if qvec is None else qvec
        return [c for c, _ in self.store.search(qvec, n, flt)]

    def sparse(self, q: str, n: int, flt: dict | None = None) -> list[Chunk]:
        s = self.bm25.scores(q)
        order = np.argsort(-np.array(s), kind="stable")
        out = [self.chunks[i] for i in order if s[i] > 0 and _passes(self.chunks[i].meta, flt)]
        return out[:n]

    def search(self, q: str, cfg: Config = Config(), flt: dict | None = None) -> list[Chunk]:
        n = cfg.candidates
        if cfg.mode == "dense":
            cands = self.dense(q, n, flt)
        elif cfg.mode == "bm25":
            cands = self.sparse(q, n, flt)
        else:
            fused = rrf([[c.chunk_id for c in self.dense(q, n, flt)],
                         [c.chunk_id for c in self.sparse(q, n, flt)]], k=cfg.rrf_k)
            cands = [self.by_id[cid] for cid, _ in fused][:n]
        if cfg.rerank and self.reranker:
            cands = [c for c, _ in self.reranker.rerank(q, cands)]
        if cfg.freshness:
            cands = prefer_fresh(cands, date.fromisoformat(cfg.today))
        return cands[:cfg.k]
