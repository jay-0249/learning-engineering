"""A small keyword retriever over the help-centre articles (TF-IDF-style scoring)."""
import math
import re
from collections import Counter

from .data import ARTICLES

STOP = set("a an the is are was of to in on for and or my me i it what why how does do with "
           "where when can be has have this that you your our we".split())


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


_DOCS = [Counter(_tokens(a["title"] + " " + a["text"])) for a in ARTICLES]
_DF = Counter(t for d in _DOCS for t in d)
_N = len(ARTICLES)


def search(query: str, top_k: int = 3) -> list[dict]:
    q = _tokens(query)
    scored = []
    for art, tf in zip(ARTICLES, _DOCS):
        s = sum(tf[t] * math.log(1 + _N / _DF[t]) for t in q if t in tf)
        if s > 0:
            scored.append({"id": art["id"], "title": art["title"], "text": art["text"],
                           "score": round(s, 3)})
    scored.sort(key=lambda d: -d["score"])
    return scored[:top_k]
