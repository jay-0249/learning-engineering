"""Incremental (re-)indexing into a persistent Qdrant collection.

A manifest maps doc_id -> content hash. On sync, only new or changed documents are re-chunked
and re-embedded; removed documents are deleted. Re-embedding 49 docs is cheap; re-embedding
2 million every night is not, and this is the pattern that avoids it.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .chunking import chunk_corpus
from .store import QdrantStore


def doc_hash(d) -> str:
    return hashlib.sha256(json.dumps([d.title, d.text, d.meta], sort_keys=True).encode()).hexdigest()[:16]


class IncrementalIndex:
    def __init__(self, path: str | Path, embedder, chunking: dict | None = None):
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.embedder = embedder
        self.chunking = chunking or {"strategy": "heading", "max_words": 200}
        self.store = QdrantStore(path=str(self.path / "qdrant"), dim=embedder.dim)
        self.manifest_file = self.path / "manifest.json"
        self.manifest = json.loads(self.manifest_file.read_text()) if self.manifest_file.exists() else {}

    def sync(self, docs) -> dict:
        kw = dict(self.chunking)
        strategy = kw.pop("strategy")
        stats = {"added": 0, "updated": 0, "deleted": 0, "unchanged": 0, "chunks_embedded": 0}
        current = {d.doc_id: d for d in docs}
        for doc_id in set(self.manifest) - set(current):
            self.store.delete_doc(doc_id)
            del self.manifest[doc_id]
            stats["deleted"] += 1
        for doc_id, d in current.items():
            h = doc_hash(d)
            if self.manifest.get(doc_id) == h:
                stats["unchanged"] += 1
                continue
            stats["updated" if doc_id in self.manifest else "added"] += 1
            self.store.delete_doc(doc_id)            # chunk count may change: delete, then insert
            chunks = chunk_corpus([d], strategy, **kw)
            self.store.add(chunks, self.embedder.passages([c.text for c in chunks]))
            stats["chunks_embedded"] += len(chunks)
            self.manifest[doc_id] = h
        self.manifest_file.write_text(json.dumps(self.manifest, indent=1))
        stats["points"] = self.store.count()
        return stats

    def close(self) -> None:
        self.store.close()
