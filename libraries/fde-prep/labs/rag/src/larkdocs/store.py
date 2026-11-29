"""Two vector stores behind one tiny interface: add(chunks, vecs) / search(qvec, k, flt).

NumpyStore  : brute-force cosine in memory, saved as .npz + .json. Exact, zero dependencies, fine
              to ~100k chunks on a laptop.
QdrantStore : qdrant-client in local mode (no server). Same API as a Qdrant server, payload
              filters, persistence. Swap path= for url= when you outgrow one machine.
A filter is a dict like {"audience": ["public"], "status__ne": "deprecated"}.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import numpy as np

from .chunking import Chunk


def _passes(meta: dict, flt: dict | None) -> bool:
    for key, want in (flt or {}).items():
        if key.endswith("__ne"):
            if meta.get(key[:-4]) == want:
                return False
        elif meta.get(key) not in want:
            return False
    return True


class NumpyStore:
    def __init__(self):
        self.chunks: list[Chunk] = []
        self.vecs = np.zeros((0, 0), dtype=np.float32)

    def add(self, chunks: list[Chunk], vecs: np.ndarray) -> None:
        self.chunks += chunks
        self.vecs = vecs if self.vecs.size == 0 else np.vstack([self.vecs, vecs])

    def search(self, qvec: np.ndarray, k: int = 10, flt: dict | None = None) -> list[tuple[Chunk, float]]:
        scores = self.vecs @ qvec                    # cosine, because every vector is unit length
        order = np.argsort(-scores)
        out = [(self.chunks[i], float(scores[i])) for i in order if _passes(self.chunks[i].meta, flt)]
        return out[:k]

    def save(self, path: str | Path) -> None:
        path = Path(path)
        np.savez_compressed(path.with_suffix(".npz"), vecs=self.vecs)
        path.with_suffix(".json").write_text(json.dumps([c.__dict__ for c in self.chunks]))

    @classmethod
    def load(cls, path: str | Path) -> "NumpyStore":
        path = Path(path)
        s = cls()
        s.vecs = np.load(path.with_suffix(".npz"))["vecs"]
        s.chunks = [Chunk(**d) for d in json.loads(path.with_suffix(".json").read_text())]
        return s


class QdrantStore:
    def __init__(self, path: str | None = None, collection: str = "larkspur", dim: int = 384):
        from qdrant_client import QdrantClient, models
        self.m = models
        self.client = QdrantClient(path=path) if path else QdrantClient(":memory:")
        self.collection = collection
        if not self.client.collection_exists(collection):
            self.client.create_collection(
                collection, vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE))

    @staticmethod
    def point_id(chunk_id: str) -> str:
        # Qdrant ids must be ints or UUIDs; derive a stable UUID so re-indexing overwrites, not duplicates.
        return str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id))

    def add(self, chunks: list[Chunk], vecs: np.ndarray) -> None:
        pts = [self.m.PointStruct(id=self.point_id(c.chunk_id), vector=v.tolist(),
                                  payload={**c.meta, "chunk_id": c.chunk_id, "doc_id": c.doc_id,
                                           "text": c.text, "heading": c.heading})
               for c, v in zip(chunks, vecs)]
        self.client.upsert(self.collection, points=pts)

    def delete_doc(self, doc_id: str) -> None:
        self.client.delete(self.collection, points_selector=self.m.FilterSelector(filter=self.m.Filter(
            must=[self.m.FieldCondition(key="doc_id", match=self.m.MatchValue(value=doc_id))])))

    def _filter(self, flt: dict | None):
        if not flt:
            return None
        must, must_not = [], []
        for key, want in flt.items():
            if key.endswith("__ne"):
                must_not.append(self.m.FieldCondition(key=key[:-4], match=self.m.MatchValue(value=want)))
            else:
                must.append(self.m.FieldCondition(key=key, match=self.m.MatchAny(any=list(want))))
        return self.m.Filter(must=must, must_not=must_not)

    def search(self, qvec: np.ndarray, k: int = 10, flt: dict | None = None) -> list[tuple[Chunk, float]]:
        res = self.client.query_points(self.collection, query=qvec.tolist(), limit=k,
                                       query_filter=self._filter(flt), with_payload=True)
        out = []
        for p in res.points:
            pl = dict(p.payload)
            c = Chunk(pl.pop("chunk_id"), pl.pop("doc_id"), pl.pop("text"), pl.pop("heading"), pl)
            out.append((c, p.score))
        return out

    def close(self) -> None:
        # Local mode holds an exclusive file lock on the folder until closed (one process at a time).
        self.client.close()

    def count(self) -> int:
        return self.client.count(self.collection).count
