#!/usr/bin/env python3
"""Build the GitHub Pages site (docs/) from the library sources.

    python3 tools/build_site.py

- libraries/fde-prep/src/notes/*.html   -> docs/fde-prep/notes/   (hub.html -> docs/fde-prep/index.html)
- libraries/fde-prep/src/concepts/      -> docs/fde-prep/concepts/
- libraries/fde-prep/src/deck/          -> docs/fde-prep/deck/index.html (static slide viewer)
Links to the published claude.ai artifacts are rewritten to relative site paths, so the site
works on its own. Anything not in the map is left untouched.
"""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "libraries", "fde-prep")
SRC = os.path.join(LIB, "src")
OUT = os.path.join(ROOT, "docs")
SITE = os.path.join(OUT, "fde-prep")

# claude.ai artifact id -> path inside docs/fde-prep/
MAP = {
    "T32Y4NdsVLy3E9WVeX4vfs": "index.html",
    "HXQUWBeJZvk8TszcfeirmC": "deck/index.html",
    "WpJKhPEjP1Z9jKAvDf6bJt": "concepts/index.html",
    "7sv68C3KWak4bSxo2QsmLD": "notes/portfolio-deep.html",
    # labs
    "UgaHaP6WrL1Bv2mUMP9CAJ": "notes/cc-lab.html",
    "E4uZMGATrL5bE1UdcZTugh": "notes/agent-lab.html",
    "7g28Fka2asPHs4bnX6GSTF": "notes/obs-lab.html",
    "BtCf5d7cGMHNuSuRkRLoGk": "notes/sec-lab.html",
    "DuGF4qieiQPpVdJMkwncBC": "notes/evals-lab.html",
    "Sb1x2Mt7GYieNmQrScs1WV": "notes/rag-lab.html",
    "MUGt8khegakcFx22KiUvZt": "notes/inf-lab.html",
    "SNnpETmCJp2sTG7dXUV7BT": "notes/ft-lab.html",
    # notebooks
    "RcXdq24q8gcq5zFfy1aSsB": "notes/fde-deep.html",
    "1LpY4bgJTm6xokF93w5PXx": "notes/softskills-deep.html",
    "8LB1ab31D6LRUv2U56NswZ": "notes/ml-deep.html",
    "Ghh5VQVFdTbfKffmQJPU3t": "notes/tf-deep.html",
    "L8SSZTjkTCQk5YixZYy5FH": "notes/inf-deep.html",
    "NumLYKQ2ytnF1Uc4EXALZh": "notes/ft-deep.html",
    "FtR5bJKLDAbH9sLybUFd2j": "notes/st-deep.html",
    "KuhPibXEmVRaP9kF1Ntzz1": "notes/de-deep.html",
    "6Wg3FpjBKNwsFGsufY2mh3": "notes/ux-deep.html",
    "N48bfodwWEZC4GoY9d8mza": "notes/cr-deep.html",
    "XbdD18ch9pfH81wfxxaab2": "notes/cc-deep.html",
    "YNymCgcEuvktntEMUSgBbp": "notes/foundations-deep.html",
    "NfVPu38VeXnrRnYJ9uU2vC": "notes/agents-deep.html",
    "DfoaTbn2N6Q2D8pSCSt7ex": "notes/orchestration-deep.html",
    "TBViyjqt8iqA6L3nWZHKAh": "notes/langgraph-deep.html",
    "C4zPWPFNZCHtUTj13vTWxY": "notes/langchain-deep.html",
    "VwsyVXf79KL3wqNRD5w5CE": "notes/adk-deep.html",
    "YDWFWk4p5fETAWGhN7SLSs": "notes/memrag-concepts.html",
    "KYbeA8rKTRqwbC4DeBckP9": "notes/memrag-flows.html",
    "R5oQ9x1PAxbLHmjwAE25wb": "notes/evals-notebook.html",
    "KRTG5SroE9Dvr3WdXFvGft": "notes/observability-deep.html",
    "RD1snww8LCawQDGBLJFMXp": "notes/reliability-deep.html",
    "7928hMpD6fK26e1yCgXkZV": "notes/security-deep.html",
    "QaY6CKnoxykHY9JGaVEk1Z": "notes/field-guide.html",
    "TLpd6KHarrccYBLx3ht9Nr": "notes/case-curriculum.html",
}
LINK = re.compile(r'https://claude\.ai/artifact/([A-Za-z0-9]{20,24})((?:#[^"\'\s<>)]*)?)')


def rewrite(text, page_dir):
    """page_dir: directory of the page, relative to docs/fde-prep (e.g. 'notes' or 'concepts/c')."""
    def sub(m):
        target = MAP.get(m.group(1))
        if not target:
            return m.group(0)
        rel = os.path.relpath(target, page_dir or ".")
        return rel + (m.group(2) or "")
    return LINK.sub(sub, text)


HEAD = '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'


def write(path, text):
    if path.endswith(".html") and not text.lstrip()[:15].lower().startswith("<!doctype"):
        text = HEAD + text
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


def build_notes():
    src = os.path.join(SRC, "notes")
    n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith(".html"):
            continue
        text = open(os.path.join(src, f)).read()
        if f == "hub.html":
            continue  # the site hub is rendered by tools/hub.py in the landing design
        else:
            write(os.path.join(SITE, "notes", f), rewrite(text, "notes"))
        n += 1
    return n


def build_concepts():
    src = os.path.join(SRC, "concepts")
    dst = os.path.join(SITE, "concepts")
    n = 0
    for root, _, files in os.walk(src):
        for f in files:
            if f.endswith((".py", ".md")):
                continue
            s = os.path.join(root, f)
            rel_dir = os.path.relpath(root, src)
            page_dir = "concepts" if rel_dir == "." else os.path.join("concepts", rel_dir)
            d = os.path.join(dst, os.path.relpath(s, src))
            if f.endswith((".html", ".js")):
                write(d, rewrite(open(s).read(), page_dir))
            else:
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(s, d)
            n += 1
    return n


VIEWER = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FDE prep deck</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&family=Caveat:wght@600;700&family=JetBrains+Mono:wght@400;600&display=swap">
<style>
* {{ margin:0 }} body {{ background:#d9d2c3; font:32px/1.2 Inter,Arial,sans-serif }}
p, li, h1, h2, h3, td, th {{ overflow-wrap:break-word }}
h1 {{ font-size:96px;font-weight:600 }} h2 {{ font-size:64px;font-weight:600 }} h3 {{ font-size:44px;font-weight:600 }}
table {{ width:100%;border-collapse:separate;border-spacing:0;border:solid #0003;border-width:2px 0 0 2px }}
th, td {{ padding:.35em .6em;text-align:left;border:solid #0003;border-width:0 2px 2px 0 }}
aside {{ display:none }}
.bar {{ position:sticky;top:0;z-index:5;background:#1D2740;color:#fff;font:600 15px Inter,Arial,sans-serif;padding:10px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap }}
.bar a {{ color:#F4D35E }} .bar label {{ margin-left:auto;font-weight:500 }}
.slot {{ width:min(100vw - 32px, 1200px);margin:16px auto;aspect-ratio:16/9;position:relative;overflow:hidden;box-shadow:0 2px 10px #0003 }}
.slot > section {{ width:1920px !important;height:1080px !important;position:absolute;left:0;top:0;transform-origin:0 0;overflow:hidden }}
body.notes aside {{ display:block;position:static }}
.note {{ width:min(100vw - 32px,1200px);margin:-8px auto 18px;font:15px/1.5 Inter,Arial,sans-serif;color:#1D2740;background:#fffaf0;padding:10px 14px;border-radius:8px }}
</style>
<style>{css}</style></head><body>
<div class="bar"><a href="../index.html">← FDE prep hub</a><span>{n} slides</span><label><input type="checkbox" id="sn"> speaker notes</label></div>
{slides}
<script>
function fit(){{document.querySelectorAll('.slot').forEach(s=>{{const k=s.clientWidth/1920;s.firstElementChild.style.transform='scale('+k+')';}});}}
addEventListener('resize',fit);fit();
document.getElementById('sn').addEventListener('change',e=>document.querySelectorAll('.note').forEach(n=>n.hidden=!e.target.checked));
</script></body></html>"""


def build_deck():
    src = os.path.join(SRC, "deck")
    deck = json.load(open(os.path.join(src, "deck.json")))
    css = open(os.path.join(src, "deck.css")).read()
    parts = []
    for sid in deck["order"]:
        p = os.path.join(src, "slides", sid + ".html")
        if not os.path.exists(p):
            continue
        html = rewrite(open(p).read(), "deck")
        note = re.search(r"<aside>(.*?)</aside>", html, re.S)
        parts.append('<div class="slot">' + html + "</div>")
        if note:
            parts.append('<div class="note" hidden>' + note.group(1) + "</div>")
    write(os.path.join(SITE, "deck", "index.html"),
          VIEWER.format(css=css, slides="\n".join(parts), n=len(deck["order"])))
    return len(deck["order"])


LANDING = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Learning Engineering</title>
<style>
:root {{ --bg:#faf9f5;--ink:#141413;--muted:#5e5d59;--line:#e8e6dc;--clay:#d97757;--card:#fff }}
@media (prefers-color-scheme:dark) {{ :root {{ --bg:#141413;--ink:#f0eee6;--muted:#b0aea5;--line:#3a3935;--card:#1f1e1c }} }}
body {{ margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,sans-serif }}
main {{ max-width:860px;margin:0 auto;padding:48px 16px }}
h1 {{ font-size:clamp(30px,6vw,44px);margin:0 0 8px }} .lede {{ color:var(--muted);margin:0 0 28px }}
.card {{ display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:12px 0;color:inherit;text-decoration:none }}
.card:hover {{ border-color:var(--clay) }} .card b {{ font-size:19px }} .card span {{ display:block;color:var(--muted);margin-top:4px }}
footer {{ color:var(--muted);font-size:14px;margin-top:36px }} a {{ color:var(--clay) }}
</style></head><body><main>
<h1>Learning Engineering</h1>
<p class="lede">A system for learning any topic deeply, and the libraries it produces. Built for my own learning first; shared in case it helps others.</p>
<a class="card" href="fde-prep/index.html"><b>AI engineering &amp; FDE prep library →</b><span>26 notebooks, 8 guided labs, 23 concept animations with flash revision, a 105-slide deck, and portfolio projects with a growth path.</span></a>
<a class="card" href="fde-prep/concepts/index.html"><b>Concepts in Motion →</b><span>Step-through animations of core AI-engineering concepts, plus flash-card drills.</span></a>
<a class="card" href="fde-prep/deck/index.html"><b>The deck →</b><span>The one-week FDE prep deck as a scrolling slide viewer.</span></a>
<a class="card" href="{repo}/tree/main/engine"><b>The Learning Engine (in progress) →</b><span>Pattern library, rubric and playbook learned from the best explainers.</span></a>
<footer>Source: <a href="{repo}">{repo}</a></footer>
</main></body></html>"""


# ---------- Light / dark switch ----------
THEME_HEAD = (
    '<script>(function(){try{var t=localStorage.getItem("le-theme");'
    'if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);}catch(e){}})();</script>'
)
THEME_UI = """<style id="le-theme-css">
.le-theme{position:fixed;right:max(10px,env(safe-area-inset-right,0px));bottom:max(10px,env(safe-area-inset-bottom,0px));z-index:9999;width:40px;height:40px;border-radius:50%;
border:1px solid rgba(128,128,128,.35);background:rgba(250,249,245,.92);color:#141413;font:18px/1 system-ui,sans-serif;
cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.15);display:grid;place-items:center;backdrop-filter:blur(6px)}
:root[data-theme="dark"] .le-theme{background:rgba(31,30,28,.92);color:#f0eee6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .le-theme{background:rgba(31,30,28,.92);color:#f0eee6}}
.le-theme:focus-visible{outline:2px solid #bd5636;outline-offset:2px}
@media print{.le-theme{display:none}}
</style>
<script>(function(){
var KEY="le-theme",modes=["auto","light","dark"],SV='<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">',icon={auto:SV+'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/></svg>',light:SV+'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',dark:SV+'<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'},
label={auto:"Theme: automatic (follows your system)",light:"Theme: light",dark:"Theme: dark"};
function get(){try{return localStorage.getItem(KEY)||"auto"}catch(e){return "auto"}}
function apply(m){var r=document.documentElement;if(m==="auto")r.removeAttribute("data-theme");else r.setAttribute("data-theme",m);
 try{if(m==="auto")localStorage.removeItem(KEY);else localStorage.setItem(KEY,m)}catch(e){}
 var b=document.getElementById("le-theme");if(b){b.innerHTML=icon[m];b.title=label[m];b.setAttribute("aria-label",label[m]+". Click to change.")}
 try{window.dispatchEvent(new Event("le-theme"))}catch(e){}}
function init(){var b=document.getElementById("le-theme");
 if(!b){b=document.createElement("button");b.id="le-theme";b.className="le-theme";b.type="button";document.body.appendChild(b);}
 b.addEventListener("click",function(){var m=get();apply(modes[(modes.indexOf(m)+1)%3]);});apply(get());}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();</script>"""


def dark_rules(css):
    """For each '@media (prefers-color-scheme: dark){...}' block, emit the same rules under :root[data-theme=dark]."""
    out = []
    for m in re.finditer(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{", css):
        i, d = m.end(), 1
        j = i
        while d and j < len(css):
            d += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        body = css[i:j - 1]
        for sel, decl in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
            sels = []
            for s1 in sel.split(","):
                s1 = s1.strip()
                if ':root:not([data-theme="light"])' in s1:
                    sels.append(s1.replace(':root:not([data-theme="light"])', ':root[data-theme="dark"]'))
                elif s1.startswith(":root"):
                    sels.append(':root[data-theme="dark"]' + s1[5:])
                elif s1.startswith("html"):
                    sels.append('html[data-theme="dark"]' + s1[4:])
                else:
                    sels.append(':root[data-theme="dark"] ' + s1)
            out.append(",".join(sels) + "{" + decl + "}")
    return "\n".join(out)


def add_theme():
    n = 0
    for root, _, fs in os.walk(OUT):
        for f in fs:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, OUT).replace(os.sep, "/")
            if rel.startswith("fde-prep/deck/"):
                continue
            if f.endswith(".css"):
                css = open(full).read()
                extra = dark_rules(css)
                if extra and "/* le-dark */" not in css:
                    open(full, "w").write(css + "\n/* le-dark */\n" + extra + "\n")
                continue
            if not f.endswith(".html"):
                continue
            text = open(full).read()
            if 'id="le-theme-css"' in text:
                continue
            styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S))
            extra = dark_rules(styles)
            links_css = re.findall(r'<link[^>]+href="([^"]+\.css)"', text)
            has_dark = bool(extra) or any(
                "prefers-color-scheme" in open(os.path.normpath(os.path.join(root, h))).read()
                for h in links_css if not h.startswith("http") and os.path.exists(os.path.normpath(os.path.join(root, h))))
            if not has_dark:
                continue
            m = re.search(r"<meta charset=[^>]*>", text, re.I)
            i = m.end() if m else 0
            head = THEME_HEAD + (("<style>/* le-dark */\n" + extra + "</style>") if extra else "")
            text = text[:i] + head + text[i:]
            k = text.rfind("</body>")
            text = (text[:k] + THEME_UI + text[k:]) if k >= 0 else text + THEME_UI
            open(full, "w").write(text)
            n += 1
    return n


# ---------- Progressive Web App ----------
MANIFEST = {
    "name": "Learning Engineering",
    "short_name": "LearnEng",
    "description": "Notebooks, labs, concept animations and flash revision for AI engineering.",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "background_color": "#faf9f5",
    "theme_color": "#d97757",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}

SW = """// Generated by tools/build_site.py. Cache version: {version}
const CACHE = 'le-{version}';
const PRECACHE = {files};
self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
}});
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener('fetch', e => {{
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isPage = req.mode === 'navigate' || req.destination === 'document';
  if (isPage && url.origin === location.origin) {{
    // network first for pages, so updates show up when online; cache when offline
    e.respondWith(fetch(req).then(r => {{ const c = r.clone(); caches.open(CACHE).then(k => k.put(req, c)); return r; }})
      .catch(() => caches.match(req, {{ignoreSearch: true}}).then(r => r || caches.match('index.html'))));
    return;
  }}
  // cache first for everything else (css, js, fonts), filling the cache as we go
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {{
    if (r.ok || r.type === 'opaque') {{ const c = r.clone(); caches.open(CACHE).then(k => k.put(req, c)); }}
    return r;
  }})));
}});
"""


def make_icons(dst):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dst, exist_ok=True)
    def icon(size, pad):
        im = Image.new("RGB", (size, size), "#d97757")
        d = ImageDraw.Draw(im)
        r = int(size * (0.5 - pad))
        c = size // 2
        d.ellipse([c - r, c - r, c + r, c + r], fill="#faf9f5")
        try:
            f = ImageFont.truetype("DejaVuSans-Bold.ttf", int(r * 0.9))
        except OSError:
            f = ImageFont.load_default()
        d.text((c, c), "LE", fill="#141413", font=f, anchor="mm")
        return im
    icon(192, 0.08).save(os.path.join(dst, "icon-192.png"))
    icon(512, 0.08).save(os.path.join(dst, "icon-512.png"))
    icon(512, 0.2).save(os.path.join(dst, "icon-maskable-512.png"))


def add_pwa():
    import hashlib
    make_icons(os.path.join(OUT, "icons"))
    json.dump(MANIFEST, open(os.path.join(OUT, "manifest.webmanifest"), "w"), indent=1)
    files, h = [], hashlib.sha256()
    for root, _, fs in os.walk(OUT):
        for f in sorted(fs):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, OUT).replace(os.sep, "/")
            if rel in ("sw.js", ".nojekyll"):
                continue
            if f.endswith(".html"):
                depth = rel.count("/")
                up = "../" * depth or "./"
                tag = ('<link rel="manifest" href="%smanifest.webmanifest">'
                       '<meta name="theme-color" content="#d97757">'
                       '<link rel="apple-touch-icon" href="%sicons/icon-192.png">'
                       '<script>if("serviceWorker" in navigator)addEventListener("load",function(){navigator.serviceWorker.register("%ssw.js").catch(function(){})})</script>'
                       % (up, up, up))
                text = open(full).read()
                if 'rel="manifest"' not in text:
                    m = re.search(r"<meta charset=[^>]*>", text, re.I)
                    i = m.end() if m else 0
                    text = text[:i] + tag + text[i:]
                    open(full, "w").write(text)
            h.update(open(full, "rb").read())
            files.append(rel)
    version = h.hexdigest()[:12]
    open(os.path.join(OUT, "sw.js"), "w").write(SW.format(version=version, files=json.dumps(["./"] + files)))
    return len(files), version


def fill_curator(text):
    """Fill the landing page's curator card from tools/site.json."""
    import html as _h
    cfg = json.load(open(os.path.join(ROOT, "tools", "site.json"))).get("curator", {})
    name = cfg.get("name", "")
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    photo = cfg.get("photo", "")
    if photo and os.path.exists(os.path.join(ROOT, "tools", photo)):
        os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, "tools", photo), os.path.join(OUT, "assets", os.path.basename(photo)))
        avatar = '<img src="assets/%s" alt="%s">' % (_h.escape(os.path.basename(photo)), _h.escape(name))
    else:
        avatar = "<span>%s</span>" % _h.escape(initials)
    li = cfg.get("linkedin", "")
    link = ('<a href="%s" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>LinkedIn</a>'
            % _h.escape(li)) if li.startswith("https://") else ""
    bt, bl = cfg.get("badge", ""), cfg.get("badge_link", "")
    star = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.2l-6.1 3.4 1.4-6.8L2.2 9.1l6.9-.8z"/></svg>'
    badge = ""
    if bt:
        badge = ('<a class="badge" href="%s" target="_blank" rel="noopener">%s%s</a>' % (_h.escape(bl), star, _h.escape(bt))
                 if bl.startswith("https://") else '<div><span class="badge">%s%s</span></div>' % (star, _h.escape(bt)))
    text = text.replace("%%BADGE%%", badge)
    for k, v in {"%%AVATAR%%": avatar, "%%NAME%%": _h.escape(name), "%%ROLE%%": _h.escape(cfg.get("role", "")),
                 "%%BLURB%%": _h.escape(cfg.get("blurb", "")), "%%LINKEDIN_LINK%%": link}.items():
        text = text.replace(k, v)
    return text


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    repo = os.environ.get("REPO_URL", "https://github.com/jay-0249/learning-engineering")
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import hub
    write(os.path.join(SITE, "index.html"), hub.render(SRC, repo))
    landing = open(os.path.join(ROOT, "tools", "landing.html")).read().replace("%%REPO%%", repo)
    for k, v in {"%%SITE_CSS%%": hub.TOKENS + hub.NAV_CSS, "%%NAV_MENU_BTN%%": hub.NAV_MENU_BTN, "%%NAV_JS%%": hub.NAV_JS}.items():
        landing = landing.replace(k, v)
    landing = fill_curator(landing)
    write(os.path.join(OUT, "index.html"), landing)
    print("notes", build_notes(), "| concepts files", build_concepts(), "| slides", build_deck())
    print("theme switch on pages:", add_theme())
    print("pwa precache files, version:", *add_pwa())


if __name__ == "__main__":
    main()
