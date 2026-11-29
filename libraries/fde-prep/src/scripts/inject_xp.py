"""Insert expert panels into notebooks. Usage: python3 inject_xp.py notes/<name>.html  (reads notes/xp/<name>.json)
JSON: {"section_id": "<inner html: <ul>..</ul><div class=\"iq\">..</div>>", ...}. Idempotent: replaces previous xp panels."""
import json, re, sys, os
CSS = """<style id="xp-css">
details.xp{margin:22px 0 6px;background:var(--card,#fff);border:2px dashed var(--pen,#2E64B0);border-radius:14px;padding:0;min-width:0}
details.xp>summary{cursor:pointer;list-style:none;padding:12px 18px;font-family:var(--hand,inherit);font-weight:700;font-size:1.05em;color:var(--ink,inherit);display:flex;align-items:center;gap:10px}
details.xp>summary::-webkit-details-marker{display:none}
details.xp>summary::before{content:"+";display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--hl3,#CFE0F6);font-weight:700;flex:none}
details.xp[open]>summary::before{content:"\\2212"}
details.xp>summary .lvl{margin-left:auto;font-family:var(--mono,monospace);font-size:.72em;font-weight:400;opacity:.75;letter-spacing:.05em;text-transform:uppercase}
details.xp .xpb{padding:0 18px 16px;min-width:0;overflow-wrap:anywhere}
details.xp ul{margin:0;padding-left:1.15em} details.xp li{margin:6px 0}
details.xp .iq{margin-top:12px;background:var(--hl3,#CFE0F6);border-radius:10px;padding:10px 14px}
</style>"""
path = sys.argv[1]; name = os.path.basename(path)[:-5]
jp = os.path.join(os.path.dirname(path), 'xp', name + '.json')
panels = json.load(open(jp))
h = open(path).read()
h = re.sub(r'\n?<details class="xp"[\s\S]*?</details><!--/xp-->', '', h)
if 'id="xp-css"' not in h:
    i = h.find('</head>')
    if i < 0:
        j = h.find('<style'); i = j if j >= 0 else 0
    h = h[:i] + CSS + '\n' + h[i:]
def sec_end(h, sid):
    m = re.search(r'<section[^>]*\bid="%s"[^>]*>' % re.escape(sid), h)
    if not m: raise SystemExit('missing section ' + sid)
    i, depth = m.end(), 1
    for t in re.finditer(r'<section\b|</section>', h[i:]):
        depth += 1 if t.group(0) == '<section' else -1
        if depth == 0: return i + t.start()
    raise SystemExit('unclosed ' + sid)
n = 0
for sid, inner in panels.items():
    e = sec_end(h, sid)
    blk = ('\n<details class="xp"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary>'
           '<div class="xpb">' + inner + '</div></details><!--/xp-->\n')
    h = h[:e] + blk + h[e:]; n += 1
open(path, 'w').write(h); print(name, 'panels:', n)
