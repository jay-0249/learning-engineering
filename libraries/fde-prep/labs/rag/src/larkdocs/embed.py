"""Local CPU embeddings with fastembed (ONNX Runtime, no PyTorch), cached on disk by content hash."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np

# Model cards say these models want an instruction prefix on QUERIES only (not passages).
# fastembed's query_embed() does NOT add it for these models (checked in fastembed 0.9.1 source).
QUERY_PREFIX = {
    "BAAI/bge-small-en-v1.5": "Represent this sentence for searching relevant passages: ",
    "snowflake/snowflake-arctic-embed-xs": "Represent this sentence for searching relevant passages: ",
    "sentence-transformers/all-MiniLM-L6-v2": "",
}
MODELS_DIR = os.environ.get("FASTEMBED_CACHE_PATH", str(Path(__file__).resolve().parents[2] / ".models"))
CACHE_DIR = Path(__file__).resolve().parents[2] / ".cache" / "emb"


class Embedder:
    def __init__(self, model: str = "BAAI/bge-small-en-v1.5", use_prefix: bool = True):
        from fastembed import TextEmbedding
        self.name = model
        self.prefix = QUERY_PREFIX.get(model, "") if use_prefix else ""
        self.model = TextEmbedding(model, cache_dir=MODELS_DIR, threads=4)
        self.dim = self.model.embedding_size

    def _cached(self, texts: list[str], kind: str) -> np.ndarray:
        key = hashlib.sha256(("\x1f".join([self.name, kind, self.prefix] + texts)).encode()).hexdigest()[:16]
        f = CACHE_DIR / f"{key}.npy"
        if f.exists():
            return np.load(f)
        if kind == "q":
            vecs = np.array(list(self.model.embed([self.prefix + t for t in texts])), dtype=np.float32)
        else:
            vecs = np.array(list(self.model.embed(texts, batch_size=32)), dtype=np.float32)
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)    # unit length: dot product == cosine
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        np.save(f, vecs)
        return vecs

    def passages(self, texts: list[str]) -> np.ndarray:
        return self._cached(list(texts), "p")

    def queries(self, texts: list[str]) -> np.ndarray:
        return self._cached(list(texts), "q")
