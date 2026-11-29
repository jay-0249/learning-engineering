"""Load the Larkspur help centre (Markdown, HTML, PDF) into one clean Document shape.

Every format ends up as Markdown-ish text with '#' headings and '|' tables, plus metadata,
so chunking, indexing and filtering never need to know where a page came from.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber
from bs4 import BeautifulSoup


@dataclass
class Document:
    doc_id: str
    title: str
    text: str                      # normalised Markdown: headings, paragraphs, tables
    source: str                    # path relative to the corpus root
    meta: dict = field(default_factory=dict)  # area, audience, updated, version, status


# ---------- Markdown ----------
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def parse_front_matter(raw: str) -> tuple[dict, str]:
    """Tiny 'key: value' front-matter parser (enough for our corpus; use PyYAML for real YAML)."""
    m = FRONT.match(raw)
    if not m:
        return {}, raw
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, raw[m.end():]


def load_markdown(path: Path, root: Path) -> Document:
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
    return Document(meta.pop("doc_id"), meta.pop("title"), body.strip(), str(path.relative_to(root)), meta)


# ---------- HTML ----------
def table_to_markdown(rows: list[list[str]]) -> str:
    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in rows if any(r)]
    if not rows:
        return ""
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def load_html(path: Path, root: Path) -> Document:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    meta = {m["name"]: m["content"] for m in soup.find_all("meta") if m.get("name")}
    # Boilerplate (navigation, footers, "related articles") is the #1 source of junk chunks.
    for tag in soup.find_all(["nav", "footer", "aside", "script", "style"]):
        tag.decompose()
    body = soup.find("article") or soup.body
    parts: list[str] = []
    for el in body.find_all(["h1", "h2", "h3", "p", "li", "table"]):
        if el.find_parent("table") is not None:
            continue
        if el.name == "table":
            rows = [[c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                    for tr in el.find_all("tr")]
            parts.append(table_to_markdown(rows))
        elif el.name in ("h1", "h2", "h3"):
            parts.append("#" * int(el.name[1]) + " " + el.get_text(" ", strip=True))
        elif el.name == "li":
            prefix = f"{len(el.find_previous_siblings('li')) + 1}." if el.parent.name == "ol" else "-"
            parts.append(f"{prefix} {el.get_text(' ', strip=True)}")
        else:
            parts.append(el.get_text(" ", strip=True))
    title = meta.pop("title", None) or soup.title.get_text().split("|")[0].strip()
    return Document(meta.pop("doc_id"), title, "\n\n".join(p for p in parts if p),
                    str(path.relative_to(root)), meta)


# ---------- PDF ----------
def load_pdf(path: Path, root: Path) -> Document:
    """pdfplumber: tables become Markdown tables, bold lines become headings, reading order by y."""
    with pdfplumber.open(path) as pdf:
        info = pdf.metadata
        blocks: list[str] = []
        for page in pdf.pages:
            tables = page.find_tables()
            boxes = [t.bbox for t in tables]
            items: list[tuple[float, str]] = [(t.bbox[1], table_to_markdown(t.extract())) for t in tables]

            def outside(obj, boxes=boxes):
                x = (obj["x0"] + obj["x1"]) / 2
                y = (obj["top"] + obj["bottom"]) / 2
                return not any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes)

            text_page = page.filter(lambda o: o.get("object_type") != "char" or outside(o))
            for line in text_page.extract_text_lines():
                fonts = {c["fontname"] for c in line["chars"]}
                is_heading = all("Bold" in f for f in fonts)
                items.append((line["top"], ("## " if is_heading else "") + line["text"]))
            items.sort(key=lambda t: t[0])
            blocks += [t for _, t in items]
    # Re-join wrapped lines into paragraphs: a line that doesn't start a heading/table continues the last one.
    paras: list[str] = []
    for b in blocks:
        if paras and not b.startswith(("#", "|")) and not paras[-1].startswith(("#", "|")):
            paras[-1] += " " + b
        else:
            paras.append(b)
    if paras and paras[0].startswith("## "):
        paras[0] = "# " + paras[0][3:]          # first bold line is the document title
    meta = dict(kv.strip().split("=", 1) for kv in (info.get("Keywords") or "").split(";") if "=" in kv)
    return Document(info["Subject"], info["Title"], "\n\n".join(paras), str(path.relative_to(root)), meta)


LOADERS = {".md": load_markdown, ".html": load_html, ".pdf": load_pdf}


def load_corpus(root: str | Path) -> list[Document]:
    root = Path(root)
    docs = [LOADERS[p.suffix](p, root) for p in sorted(root.rglob("*")) if p.suffix in LOADERS]
    ids = [d.doc_id for d in docs]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate doc_id(s): {sorted(dupes)}")
    return docs
