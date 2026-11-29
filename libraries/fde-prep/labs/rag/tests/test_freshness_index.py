from datetime import date

import numpy as np

from larkdocs.chunking import Chunk
from larkdocs.freshness import canonical_docs, is_stale, near_duplicates, prefer_fresh
from larkdocs.index import IncrementalIndex
from larkdocs.ingest import Document


class FakeEmbedder:
    """Deterministic offline vectors so indexing logic can be tested without a model."""
    dim = 8
    calls = 0

    def passages(self, texts):
        FakeEmbedder.calls += len(texts)
        rng = [np.random.default_rng(abs(hash(t)) % 2**32).normal(size=8) for t in texts]
        v = np.array(rng, dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)


def doc(i, text, **meta):
    return Document(i, i.title(), text, f"{i}.md", {"audience": "public", **meta})


TEXT = "Swaps and drops must be requested at least 12 hours before the shift starts. " * 3


def test_near_duplicate_found_and_newest_markdown_kept():
    a = doc("swaps", TEXT, updated="2026-07-21")
    b = Document("kb-swaps", "Swaps", TEXT + " Related articles.", "kb/swaps.html", {"updated": "2026-07-21"})
    c = doc("other", "Kiosk PIN of 4 to 6 digits. " * 5, updated="2026-01-01")
    assert [(x, y) for x, y, _ in near_duplicates([a, b, c])] == [("swaps", "kb-swaps")]
    keep, drop = canonical_docs([a, b, c])
    assert drop == ["kb-swaps"] and {d.doc_id for d in keep} == {"swaps", "other"}


def test_stale_rules_and_stable_reorder():
    today = date(2026, 11, 25)
    assert is_stale({"status": "deprecated", "updated": "2026-11-01"}, today)
    assert is_stale({"updated": "2024-05-20"}, today) and not is_stale({"updated": "2026-09-01"}, today)
    cs = [Chunk("old#0", "old", "", "", {"updated": "2024-05-20"}),
          Chunk("new#0", "new", "", "", {"updated": "2026-09-01"}),
          Chunk("new#1", "new", "", "", {"updated": "2026-09-01"})]
    assert [c.chunk_id for c in prefer_fresh(cs, today)] == ["new#0", "new#1", "old#0"]


def test_incremental_sync_only_reembeds_changes(tmp_path):
    emb = FakeEmbedder()
    docs = [doc("a", "# A\n\n" + "alpha " * 60), doc("b", "# B\n\n" + "beta " * 60)]
    idx = IncrementalIndex(tmp_path, emb)
    s1 = idx.sync(docs)
    assert s1["added"] == 2 and s1["points"] == s1["chunks_embedded"]
    idx.close()
    idx = IncrementalIndex(tmp_path, emb)                 # manifest survives a restart
    assert idx.sync(docs)["chunks_embedded"] == 0
    docs[0].text += "\n\nNew paragraph about gamma."
    s3 = idx.sync(docs[:1])                                # a edited, b removed
    assert (s3["updated"], s3["deleted"], s3["unchanged"]) == (1, 1, 0)
    assert all(c.doc_id == "a" for c, _ in idx.store.search(emb.passages(["x"])[0], 10))
    idx.close()
