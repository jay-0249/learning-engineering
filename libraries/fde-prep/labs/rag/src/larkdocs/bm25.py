"""BM25 (Okapi) keyword search, written out so you can see every term of the formula.

score(q, d) = sum over query terms t of
    idf(t) * tf(t,d) * (k1 + 1) / (tf(t,d) + k1 * (1 - b + b * len(d) / avg_len))
idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))          (Lucene's non-negative variant)
"""
from __future__ import annotations

import math
import re
from collections import Counter

STOP = set("a an and are as at be by can do does for from has have how i if in is it of on or our "
           "the their there this to was we what when where which who why will with you your".split())


def tokenize(text: str) -> list[str]:
    toks = re.findall(r"[a-z0-9]+(?:[._-][a-z0-9]+)*", text.lower())
    return [t for t in toks if t not in STOP]


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.2, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg = sum(self.lens) / max(len(self.lens), 1)
        df = Counter(t for tf in self.tfs for t in tf)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        q = tokenize(query)
        out = []
        for tf, dl in zip(self.tfs, self.lens):
            s = 0.0
            for t in q:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg))
            out.append(s)
        return out


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal Rank Fusion (Cormack et al., 2009): score = sum 1/(k + rank). Ranks start at 1."""
    s: dict[str, float] = {}
    for ranking in rankings:
        for r, cid in enumerate(ranking, start=1):
            s[cid] = s.get(cid, 0.0) + 1.0 / (k + r)
    return sorted(s.items(), key=lambda x: -x[1])
