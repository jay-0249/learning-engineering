#!/usr/bin/env python3
"""Scrape every c/*.html concept page and write cards.js for index.html and flash.html.

Emits:
  window.CARDS    = [{id, concept, slug, front, back}, ...]   one per .flip card (.f / .b inner HTML)
  window.CONCEPTS = {slug: {title, steps, cards}}             title from the h1, step count from the script
  window.SECTIONS = [{name, slugs}]                           the collection's four groups

Run from anywhere:  python3 build_cards.py
"""
import glob, hashlib, html, json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
SECTIONS = [
    ("Model internals", ["tokenization", "embeddings", "self-attention", "transformer-block", "sampling", "moe"]),
    ("How models learn", ["forward-pass", "backprop", "gradient-descent", "overfitting", "lora", "training-pipeline"]),
    ("Inference & serving", ["llm-inference", "kv-cache", "batching", "speculative-decoding", "quantization", "prompt-caching"]),
    ("Building AI systems", ["rag", "agent-loop", "pass-k", "llm-judge", "prompt-injection"]),
]
VOID = {"br", "img", "hr", "input", "meta", "link", "wbr", "source", "col", "area", "base", "embed", "track"}


class Page(HTMLParser):
    """Collects the h1 text and, for each .flip element, the inner HTML of its .f and .b children."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []          # [(tag, role)]
        self.h1 = None           # first h1 text
        self._h1 = None
        self.cards = []          # [{'f': html, 'b': html}]
        self.cur = None          # card being collected
        self.face = None         # 'f' | 'b' while inside a face
        self.skip = 0            # depth inside a .hint (dropped from the front)

    def _emit(self, s):
        if self._h1 is not None:
            self._h1.append(s)
        if self.face and not self.skip:
            self.cur[self.face].append(s)

    def handle_starttag(self, tag, attrs):
        cls = (dict(attrs).get("class") or "").split()
        role = None
        if tag == "h1" and self.h1 is None and self._h1 is None:
            self._h1 = []
            role = "h1"
        elif self.cur is None and "flip" in cls:
            self.cur = {"f": [], "b": []}
            role = "flip"
        elif self.cur is not None and self.face is None and ("f" in cls or "b" in cls):
            self.face = "f" if "f" in cls else "b"
            role = "face"
        elif self.face:
            if self.skip or "hint" in cls:
                if tag not in VOID:
                    self.skip += 1
                    role = "skip"
            else:
                self.cur[self.face].append(self.get_starttag_text())
        if tag not in VOID:
            self.stack.append((tag, role))

    def handle_startendtag(self, tag, attrs):
        if self.face and not self.skip:
            self.cur[self.face].append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            t, role = self.stack.pop()
            if role == "h1":
                self.h1 = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", "".join(self._h1)))).strip()
                self._h1 = None
            elif role == "flip":
                self.cards.append(self.cur)
                self.cur = None
                self.face = None
            elif role == "face":
                self.face = None
            elif role == "skip":
                self.skip -= 1
            elif self.face and not self.skip:
                self.cur[self.face].append("</%s>" % t)
            if t == tag:
                break

    def handle_data(self, d):
        self._emit(d)

    def handle_entityref(self, n):
        self._emit("&%s;" % n)

    def handle_charref(self, n):
        self._emit("&#%s;" % n)


def unwrap(s, cls):
    """If the face is a single <span class="q|a">…</span>, return just its contents."""
    s = re.sub(r"\s+", " ", s).strip()
    m = re.fullmatch(r'<(span|div|p) class="%s">(.*)</\1>' % cls, s, re.S)
    if m and not re.search(r'class="%s"' % cls, m.group(2)):
        return m.group(2).strip()
    return s


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def main():
    order = [s for _, slugs in SECTIONS for s in slugs]
    files = sorted(glob.glob(os.path.join(HERE, "c", "*.html")),
                   key=lambda f: (order.index(os.path.basename(f)[:-5]) if os.path.basename(f)[:-5] in order else 999, f))
    cards, concepts, seen = [], {}, set()
    for path in files:
        slug = os.path.basename(path)[:-5]
        src = open(path, encoding="utf-8").read()
        p = Page()
        p.feed(src)
        p.close()
        title = p.h1 or slug.replace("-", " ").capitalize()
        # steps: objects in the page script that carry both a title and a draw function
        steps = len(re.findall(r"\{\s*title\s*:", src))
        n = 0
        for c in p.cards:
            front, back = unwrap("".join(c["f"]), "q"), unwrap("".join(c["b"]), "a")
            if not plain(front) or not plain(back):
                print("  ! %s: skipped a card with an empty face" % slug, file=sys.stderr)
                continue
            # id is stable when cards are reordered: slug + hash of the question text
            cid = "%s-%s" % (slug, hashlib.sha1(plain(front).encode()).hexdigest()[:8])
            while cid in seen:
                cid += "x"
            seen.add(cid)
            cards.append({"id": cid, "concept": title, "slug": slug, "front": front, "back": back})
            n += 1
        concepts[slug] = {"title": title, "steps": steps, "cards": n}
        note = "" if slug in order else "  (not in any section: shown under 'More')"
        print("%-22s %-34s %2d steps %2d cards%s" % (slug, title, steps, n, note))
    missing = [s for s in order if s not in concepts]
    if missing:
        print("not built yet: " + ", ".join(missing))
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = ("/* Generated by build_cards.py — do not edit by hand. */\n"
           "window.CARDS=%s;\nwindow.CONCEPTS=%s;\nwindow.SECTIONS=%s;\n"
           % (dump(cards), dump(concepts), dump([{"name": n, "slugs": s} for n, s in SECTIONS])))
    with open(os.path.join(HERE, "cards.js"), "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote cards.js: %d cards from %d concept pages" % (len(cards), len(concepts)))


if __name__ == "__main__":
    main()
