from pathlib import Path

from larkdocs.chunking import fixed_chunks, heading_chunks, n_words
from larkdocs.ingest import load_corpus
from larkdocs.metrics import norm

ROOT = Path(__file__).resolve().parents[1] / "data" / "corpus"
DOCS = {d.doc_id: d for d in load_corpus(ROOT)}


def test_corpus_loads_every_format_with_metadata():
    assert len(DOCS) == 49
    assert {d.source.rsplit(".", 1)[1] for d in DOCS.values()} == {"md", "html", "pdf"}
    assert all(d.meta.get("audience") in {"public", "customer", "internal"} for d in DOCS.values())


def test_html_boilerplate_removed_and_table_kept():
    d = DOCS["roles-permissions"]
    assert "Was this article helpful" not in d.text and "Help Centre ›" not in d.text
    assert "| Approve timesheets | Yes | Yes | Yes | No | No |" in d.text


def test_pdf_table_rows_survive_as_markdown():
    d = DOCS["enterprise-sla"]
    assert d.meta == {"audience": "customer", "area": "support", "updated": "2026-03-01"}
    assert "| Below 99.0% but at least 95.0% | 25% |" in d.text
    assert "## 2. Service credits" in d.text          # bold PDF line -> heading


def test_heading_chunks_keep_tables_whole_and_add_context_header():
    chunks = heading_chunks(DOCS["plans-pricing"])
    table = [c for c in chunks if "| Pro |" in c.text]
    assert len(table) == 1 and "| Starter |" in table[0].text and "| Enterprise |" in table[0].text
    assert all(c.text.startswith("Plans and pricing") for c in chunks)


def test_fixed_chunks_respect_size_and_overlap():
    cs = fixed_chunks(DOCS["api-v2-authentication"], size=50, overlap=10)
    assert all(n_words(c.text) <= 50 for c in cs)
    a, b = cs[0].text.split(), cs[1].text.split()
    assert a[-10:] == b[:10]


def test_norm_makes_tables_and_markdown_matchable():
    assert norm("| Pro | **$8.00** | $7.00 |") == "pro $8.00 $7.00"
