"""Validate the question set against the corpus: every evidence phrase must occur in a listed doc."""
from larkdocs.ingest import load_corpus
from larkdocs.metrics import load_questions, norm

docs = {d.doc_id: norm(d.text) for d in load_corpus("data/corpus")}
bad = 0
for q in load_questions():
    for g in q["gold"]:
        for d in g["docs"]:
            if d not in docs:
                print(q["id"], "unknown doc", d); bad += 1
        if not any(norm(g["evidence"]) in docs.get(d, "") for d in g["docs"]):
            print(q["id"], "evidence not found:", g["evidence"], g["docs"]); bad += 1
    if q["trap_doc"] and q["trap_doc"] not in docs:
        print(q["id"], "unknown trap doc"); bad += 1
qs = load_questions()
from collections import Counter
print(len(qs), "questions", dict(Counter(q["type"] for q in qs)), dict(Counter(q["role"] for q in qs)))
print("label problems:", bad)
