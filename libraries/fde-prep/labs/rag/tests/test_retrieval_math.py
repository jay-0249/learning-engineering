import math

import numpy as np
import pytest
from rank_bm25 import BM25Okapi

from larkdocs.bm25 import BM25, rrf, tokenize
from larkdocs.chunking import Chunk
from larkdocs.metrics import hits, mrr, ndcg_at_k, recall_at_k
from larkdocs.store import NumpyStore, QdrantStore

DOCS = ["swap requests need manager approval", "the kiosk pin has four to six digits",
        "api rate limits are per workspace", "managers approve timesheets before payroll export"]


def test_bm25_matches_rank_bm25_ordering():
    ours = BM25(DOCS).scores("manager approval for swaps")
    ref = BM25Okapi([tokenize(d) for d in DOCS]).get_scores(tokenize("manager approval for swaps"))
    assert list(np.argsort(-np.array(ours))) == list(np.argsort(-ref))


def test_rrf_rewards_agreement():
    fused = dict(rrf([["a", "b", "c"], ["b", "a", "d"]], k=60))
    assert fused["a"] == fused["b"] == pytest.approx(1 / 61 + 1 / 62)
    assert fused["a"] > fused["c"] > 0 and fused["d"] == fused["c"]


def C(i, doc, text, **meta):
    return Chunk(f"{doc}#{i}", doc, text, "", meta)


def test_metrics_on_a_hand_computed_case():
    gold = [{"docs": ["d1"], "evidence": "12 hours"}, {"docs": ["d2"], "evidence": "manager approval"}]
    ranked = [C(0, "x", "noise"), C(1, "d1", "at least 12 hours"), C(2, "d1", "12 hours again"),
              C(3, "d2", "needs manager approval")]
    h = hits(ranked, gold)
    assert h == [0, 1, 0, 1]                           # duplicate evidence earns nothing
    assert recall_at_k(h, 2, 3) == 0.5 and recall_at_k(h, 2, 4) == 1.0
    assert mrr(h, 5) == 0.5
    assert ndcg_at_k(h, 2, 4) == pytest.approx((1 / math.log2(3) + 1 / math.log2(5)) / (1 + 1 / math.log2(3)))


def test_one_chunk_can_satisfy_two_gold_items():
    gold = [{"docs": ["sla"], "evidence": "10%"}, {"docs": ["sla"], "evidence": "within 30 days"}]
    assert hits([C(0, "sla", "credit 10% if claimed within 30 days")], gold) == [2]


@pytest.mark.parametrize("store_cls", [NumpyStore, QdrantStore])
def test_stores_agree_and_filter(store_cls):
    rng = np.random.default_rng(0)
    vecs = rng.normal(size=(20, 8)).astype(np.float32)
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
    chunks = [C(i, f"d{i}", f"t{i}", audience="internal" if i % 2 else "public") for i in range(20)]
    s = store_cls() if store_cls is NumpyStore else QdrantStore(dim=8)
    s.add(chunks, vecs)
    q = vecs[3] + 0.01
    q /= np.linalg.norm(q)
    exact = [chunks[i].chunk_id for i in np.argsort(-(vecs @ q))[:5]]
    assert [c.chunk_id for c, _ in s.search(q, 5)] == exact
    got = s.search(q, 5, {"audience": ["public"]})
    assert got and all(c.meta["audience"] == "public" for c, _ in got)
