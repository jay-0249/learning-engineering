"""One object that wires the whole assistant: load -> chunk -> index -> retrieve -> rerank -> answer."""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .acl import acl_filter
from .chunking import chunk_corpus
from .embed import Embedder
from .freshness import canonical_docs
from .generate import ABSTAIN, Answer, answer
from .ingest import load_corpus
from .rerank import Reranker
from .retriever import Config, Retriever


@dataclass
class Settings:
    corpus: str = "data/corpus"
    chunking: dict = field(default_factory=lambda: {"strategy": "heading", "max_words": 200})
    embed_model: str = "BAAI/bge-small-en-v1.5"
    retrieval: Config = field(default_factory=lambda: Config(mode="hybrid", k=5, rerank=True))
    enforce_acl: bool = True
    dedup: bool = False                       # drop near-duplicate pages before indexing
    min_rerank_score: float | None = None     # abstain without calling the LLM below this


class Assistant:
    def __init__(self, s: Settings = Settings(), llm=None, docs=None):
        self.s = s
        self.docs = docs if docs is not None else load_corpus(s.corpus)
        self.dropped: list[str] = []
        if s.dedup:
            self.docs, self.dropped = canonical_docs(self.docs)
        kw = dict(s.chunking)
        self.chunks = chunk_corpus(self.docs, kw.pop("strategy"), **kw)
        self.reranker = Reranker() if s.retrieval.rerank or s.min_rerank_score is not None else None
        self.retriever = Retriever(self.chunks, Embedder(s.embed_model), reranker=self.reranker)
        self.llm = llm
        self.timings: list[dict] = []

    def retrieve(self, question: str, role: str = "public") -> list:
        flt = acl_filter(role) if self.s.enforce_acl else None
        return self.retriever.search(question, self.s.retrieval, flt)

    def ask(self, question: str, role: str = "public") -> Answer:
        t0 = time.perf_counter()
        chunks = self.retrieve(question, role)
        t1 = time.perf_counter()
        if self.s.min_rerank_score is not None and chunks:
            top = self.reranker.rerank(question, chunks[:1])[0][1]
            if top < self.s.min_rerank_score:
                self.timings.append({"retrieve_s": t1 - t0, "llm_s": 0.0})
                return Answer(ABSTAIN, [], True, chunks)
        a = answer(question, chunks, self.llm)
        self.timings.append({"retrieve_s": t1 - t0, "llm_s": time.perf_counter() - t1})
        return a
