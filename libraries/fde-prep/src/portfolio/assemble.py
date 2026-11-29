import re,html
P='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad'
src=open(f'{P}/notes/cc-deep.html').read()
head=src[:src.index('<div class="wrap">')]
head=re.sub(r'<title>.*?</title>','<title>Portfolio Projects &amp; Growth Path</title>',head,count=1,flags=re.S)
coach=open(f'{P}/portfolio/coach-body.html').read(); proj=open(f'{P}/portfolio/projects-body.html').read()
def secs(h):
    out={}
    for m in re.finditer(r'<section class="pg"[^>]*\bid="([^"]+)"',h):
        s=m.start(); d=1; i=m.end()
        for t in re.finditer(r'<section\b|</section>',h[i:]):
            d+= 1 if t.group(0)=='<section' else -1
            if d==0: e=i+t.end(); break
        out[m.group(1)]=h[s:e]
    return out
C=secs(coach); Pj=secs(proj)
import os
if os.path.exists(f'{P}/portfolio/levels-research.html'): Pj.update(secs(open(f'{P}/portfolio/levels-research.html').read()))
order=['bird','primer','hire','choose']+[f'p{i}' for i in range(1,14)]+['also','coach','story','path','levels','matrix','self','diagnose','exercises','gloss','sources']
missing=[o for o in order if o not in C and o not in Pj]; print('missing',missing)
body=[]; toc=[]
for o in order:
    s=C.get(o) or Pj.get(o)
    if not s: continue
    body.append(s)
    m=re.search(r'<h2>(.*?)</h2>',s,re.S); lab=re.sub(r'<[^>]+>',' ',m.group(1)) if m else o
    lab=re.sub(r'\s+',' ',html.unescape(lab)).strip()
    lab=lab.split(':')[0].strip()
    lab=lab[:30]+('…' if len(lab)>30 else '')
    toc.append(f'<a href="#{o}">{html.escape(lab)}</a>')
hdr='''<div class="wrap">
<header class="top">
  <div>
    <h1>Portfolio projects &amp; growth path <span class="pen">coach's notes</span></h1>
    <p class="lede">Thirteen agent projects on real problems with real data, chosen because an agent is genuinely warranted, each with a build ladder, proof pack, resume bullets and interview pack. Plus how to choose, how a coach runs the programme, and the growth path from novice to top 0.01%. Starts from zero; ends with exercises.</p>
  </div>
  <p class="meta"><a href="https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs" target="_blank" style="color:inherit;text-decoration:underline;text-underline-offset:3px">← FDE Prep Library</a><br>Deep-dive library · Careers<br>as of 26 Nov 2026</p>
</header>
<nav class="toc" aria-label="Sections">
  '''+''.join(toc)+'''
</nav>
'''
out=head+hdr+'\n\n'.join(body)+'\n</div>\n'
import sys; sys.path.insert(0,f'{P}/portfolio'); import add_labs; out=add_labs.apply(out)
open(f'{P}/notes/portfolio-deep.html','w').write(out); print(len(out), len(body))
