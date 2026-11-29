"""Render a guided-lab notebook body in the library's house style.

Usage in a build script:
    import sys; sys.path.insert(0, ".../labs/shared"); from labkit import *
    html = page(title=..., pen=..., lede=..., meta=..., overview=..., primer=..., labs=[lab(...), ...],
                ledger_rows=[...], exercises=[ex(...), ...], sources=[...])
    open(".../notes/<name>-lab-body.html", "w").write(html)
All text arguments are HTML snippets (escape & < > yourself, or use code()/B()).
"""
import html as _h
import os

HUB = "https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs"


def esc(s: str) -> str:
    return _h.escape(s)


def code(s: str) -> str:
    """Inline code."""
    return f"<code>{_h.escape(s)}</code>"


def B(src: str, title: str | None = None) -> str:
    """Code block. Pass file contents exactly as tested."""
    t = f'<p class="muted" style="margin:6px 0 0"><code>{_h.escape(title)}</code></p>' if title else ""
    return t + ('<pre class="mono" style="white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px;'
                'line-height:1.45;margin:6px 0 10px">' + _h.escape(src.strip()) + "</pre>")


def F(root: str, rel: str, title: str | None = None) -> str:
    """Code block from a real file in the lab project."""
    return B(open(os.path.join(root, rel)).read(), title or rel)


def lab(id, num, title, goal, do, verify, why, alt, fail, stretch):
    return f'''<section class="pg" id="{id}" style="overflow-wrap:anywhere">
  <h2><span class="num">{num}</span> {title}</h2>
  <p class="sub">{goal}</p>
  <div class="box" style="min-width:0"><h3>Do</h3>{do}</div>
  <div class="grid g2">
    <div class="box y" style="min-width:0"><h3>Verify: prove it works</h3>{verify}</div>
    <div class="box b" style="min-width:0"><h3>Why it works</h3>{why}</div>
  </div>
  <div class="grid g3">
    <div class="box" style="min-width:0"><h3>Other options</h3>{alt}</div>
    <div class="box p" style="min-width:0"><h3>If it fails</h3>{fail}</div>
    <div class="box" style="min-width:0"><h3>Stretch</h3>{stretch}</div>
  </div>
</section>'''


def ex(tag, question, steps, answer, trap):
    s = "".join(f"<li>{x}</li>" for x in steps)
    return (f'<details><summary>[{tag}] {question}</summary><p><b>How to think:</b></p><ol>{s}</ol>'
            f'<p><b>Answer:</b> {answer}</p><p><b>Common trap:</b> {trap}</p></details>')


def table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl" style="min-width:0;max-width:100%"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def page(title, pen, lede, meta, overview, primer, labs, ledger_rows, exercises, sources,
         ledger_note=""):
    toc = ['<a href="#bird">0 · Overview</a>', '<a href="#primer">◎ Start here</a>']
    import re
    for l in labs:
        m = re.search(r'id="([^"]+)".*?<span class="num">([^<]*)</span>\s*([^<]{0,40})', l, re.S)
        if m:
            toc.append(f'<a href="#{m.group(1)}">{m.group(2)} {m.group(3).split(":")[0].strip()[:22]}</a>')
    toc += ['<a href="#ledger">✓ Ledger</a>', '<a href="#exercises">✎ Exercises</a>']
    ledger = table(["Check", "How", "Result"], ledger_rows)
    return f'''<div class="wrap">
<header class="top">
  <div><h1>{title} <span class="pen">{pen}</span></h1><p class="lede">{lede}</p></div>
  <p class="meta"><a href="{HUB}" target="_blank" style="color:inherit;text-decoration:underline;text-underline-offset:3px">← FDE Prep Library</a><br>{meta}</p>
</header>
<nav class="toc" aria-label="Labs">{"".join(toc)}</nav>
<section class="pg" id="bird"><h2><span class="num">0</span> What you’ll build and learn</h2>{overview}</section>
<section class="pg" id="primer"><h2><span class="num">◎</span> Start here: the pieces in plain English</h2>{primer}</section>
{"".join(labs)}
<section class="pg" id="ledger"><h2><span class="num">✓</span> Verification ledger</h2>{ledger}<p class="muted">{ledger_note}</p></section>
<section class="pg" id="exercises"><h2><span class="num">✎</span> Exercises: think it through</h2>
<p class="sub">Try first; answers show the reasoning.</p><div class="qa">{"".join(exercises)}</div></section>
<footer><h3 style="font-size:26px;color:var(--ink)">Sources</h3><ul>{"".join(f"<li>{s}</li>" for s in sources)}</ul></footer>
</div>'''
