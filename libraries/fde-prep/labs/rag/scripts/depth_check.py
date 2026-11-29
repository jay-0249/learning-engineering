"""First-stage recall at depth 10 vs 30 (what reranking can work with) and prompt token sizes."""
from larkdocs.chunking import chunk_corpus
from larkdocs.embed import Embedder
from larkdocs.generate import SYSTEM
from larkdocs.ingest import load_corpus
from larkdocs.metrics import load_questions, score
from larkdocs.retriever import Config, Retriever

emb = Embedder()
r = Retriever(chunk_corpus(load_corpus("data/corpus"), "heading", max_words=200), emb)
qs = load_questions()
for depth in (5, 10, 30):
    res = {q["id"]: r.search(q["question"], Config(mode="hybrid", k=depth, candidates=30)) for q in qs if q["gold"]}
    s = score(res, qs, ks=(depth,))
    print(f"hybrid first stage R@{depth}={s[f'recall@{depth}']} misses={s['misses']}")
tok = emb.model.model.tokenizer
tok.no_truncation()
print("system prompt tokens (bge tokenizer):", len(tok.encode(SYSTEM).ids))
