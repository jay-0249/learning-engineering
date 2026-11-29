"""Cross-encoder reranking: score (query, passage) pairs jointly, then re-sort the candidates."""
from __future__ import annotations

from .embed import MODELS_DIR


class Reranker:
    def __init__(self, model: str = "Xenova/ms-marco-MiniLM-L-6-v2"):
        from fastembed.rerank.cross_encoder import TextCrossEncoder
        self.name = model
        self.model = TextCrossEncoder(model, cache_dir=MODELS_DIR, threads=4)

    def rerank(self, query: str, chunks: list, top_n: int | None = None) -> list[tuple[object, float]]:
        scores = list(self.model.rerank(query, [c.text for c in chunks], batch_size=32))
        ranked = sorted(zip(chunks, scores), key=lambda x: -x[1])
        return ranked[:top_n] if top_n else ranked
