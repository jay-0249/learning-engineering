"""Two chunking strategies so you can measure the difference.

fixed_chunks    : slide a window of N words with M words of overlap. Ignores structure.
heading_chunks  : split on Markdown headings, keep tables and lists whole, recurse on
                  paragraphs -> lines -> sentences only when a section is too big, and
                  prefix each chunk with "Title > Section" so it can stand alone.
Sizes are in words. Measured in Lab 3: 1 word = about 1.5 bge tokens here (tables, URLs, numbers).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .ingest import Document


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    text: str                    # what gets embedded and shown to the LLM
    heading: str = ""            # "Title > Section > Subsection"
    meta: dict = field(default_factory=dict)


def n_words(s: str) -> int:
    return len(s.split())


def _make(doc: Document, pieces: list[tuple[str, str]]) -> list[Chunk]:
    return [Chunk(f"{doc.doc_id}#{i:02d}", doc.doc_id, text, heading, dict(doc.meta, title=doc.title))
            for i, (heading, text) in enumerate(pieces)]


# ---------------- fixed ----------------
def fixed_chunks(doc: Document, size: int = 200, overlap: int = 40) -> list[Chunk]:
    assert 0 <= overlap < size
    words = doc.text.split()
    step = size - overlap
    pieces = []
    for start in range(0, max(len(words) - overlap, 1), step):
        pieces.append(("", " ".join(words[start:start + size])))
    return _make(doc, pieces)


# ---------------- heading-aware recursive ----------------
HEADING = re.compile(r"^(#{1,3})\s+(.*)$")
SEPARATORS = ["\n\n", "\n", ". ", " "]


def sections(doc: Document) -> list[tuple[list[str], str]]:
    """Split into (heading_path, body) using #, ##, ### lines."""
    path: list[str] = [doc.title]
    out: list[tuple[list[str], list[str]]] = [([doc.title], [])]
    for line in doc.text.splitlines():
        m = HEADING.match(line)
        if m:
            level = len(m.group(1))
            if level == 1:                       # the H1 repeats the title
                continue
            path = path[:level - 1] + [m.group(2).strip()]
            out.append((list(path), []))
        else:
            out[-1][1].append(line)
    return [(p, "\n".join(b).strip()) for p, b in out if "\n".join(b).strip()]


def split_recursive(text: str, max_words: int, overlap: int, seps=SEPARATORS) -> list[str]:
    """LangChain-style recursive splitter, but tables/lists (lines starting | - 1.) stay together."""
    if n_words(text) <= max_words:
        return [text]
    sep, rest = seps[0], seps[1:]
    if sep == "\n\n":
        parts = [p for p in text.split(sep) if p.strip()]
    elif sep == "\n" and text.lstrip().startswith("|"):
        rows = text.split("\n")                  # big table: split by rows, repeat the header
        header, body = rows[:2], rows[2:]
        parts, cur = [], []
        for r in body:
            if cur and n_words("\n".join(header + cur + [r])) > max_words:
                parts.append("\n".join(header + cur))
                cur = []
            cur.append(r)
        parts.append("\n".join(header + cur))
        return parts
    else:
        parts = [p for p in text.split(sep) if p.strip()]
    # merge small parts greedily up to max_words; recurse into parts that are still too big
    out: list[str] = []
    cur: list[str] = []
    for p in parts:
        if n_words(p) > max_words:
            if cur:
                out.append(sep.join(cur))
                cur = []
            out += split_recursive(p, max_words, overlap, rest or [" "])
            continue
        if cur and n_words(sep.join(cur + [p])) > max_words:
            out.append(sep.join(cur))
            tail = " ".join(" ".join(cur).split()[-overlap:]) if overlap else ""
            cur = [tail] if tail and sep != "\n\n" else []
        cur.append(p)
    if cur:
        out.append(sep.join(cur))
    return out


def heading_chunks(doc: Document, max_words: int = 200, overlap: int = 30,
                   min_words: int = 40, add_header: bool = True) -> list[Chunk]:
    pieces: list[tuple[str, str]] = []
    pending_head, pending = "", ""
    for path, body in sections(doc):
        head = " > ".join(path)
        # Merge tiny sections into the next one so a lone "## Requirements" + one line isn't a chunk.
        if pending:
            sub = path[-1] if len(path) > 1 else ""
            body = pending + "\n\n" + (f"{sub}:\n" if sub else "") + body
            head = pending_head
            pending = ""
        if n_words(body) < min_words:
            pending_head, pending = head, body
            continue
        for part in split_recursive(body, max_words, overlap):
            pieces.append((head, part))
    if pending:
        pieces.append((pending_head, pending))
    if add_header:
        pieces = [(h, f"{h}\n\n{t}") for h, t in pieces]
    return _make(doc, pieces)


STRATEGIES = {"fixed": fixed_chunks, "heading": heading_chunks}


def chunk_corpus(docs: list[Document], strategy: str = "heading", **kw) -> list[Chunk]:
    return [c for d in docs for c in STRATEGIES[strategy](d, **kw)]
