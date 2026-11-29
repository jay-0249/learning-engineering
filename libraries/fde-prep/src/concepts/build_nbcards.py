import re, json, hashlib, html
N='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/notes'
NB={'fde-deep':'RcXdq24q8gcq5zFfy1aSsB','softskills-deep':'1LpY4bgJTm6xokF93w5PXx','ml-deep':'8LB1ab31D6LRUv2U56NswZ','tf-deep':'Ghh5VQVFdTbfKffmQJPU3t','inf-deep':'L8SSZTjkTCQk5YixZYy5FH','ft-deep':'NumLYKQ2ytnF1Uc4EXALZh','st-deep':'FtR5bJKLDAbH9sLybUFd2j','de-deep':'KuhPibXEmVRaP9kF1Ntzz1','ux-deep':'6Wg3FpjBKNwsFGsufY2mh3','cr-deep':'N48bfodwWEZC4GoY9d8mza','cc-deep':'XbdD18ch9pfH81wfxxaab2','foundations-deep':'YNymCgcEuvktntEMUSgBbp','agents-deep':'NfVPu38VeXnrRnYJ9uU2vC','orchestration-deep':'DfoaTbn2N6Q2D8pSCSt7ex','langgraph-deep':'TBViyjqt8iqA6L3nWZHKAh','langchain-deep':'C4zPWPFNZCHtUTj13vTWxY','adk-deep':'VwsyVXf79KL3wqNRD5w5CE','memrag-concepts':'YDWFWk4p5fETAWGhN7SLSs','memrag-flows':'KYbeA8rKTRqwbC4DeBckP9','evals-notebook':'R5oQ9x1PAxbLHmjwAE25wb','observability-deep':'KRTG5SroE9Dvr3WdXFvGft','reliability-deep':'RD1snww8LCawQDGBLJFMXp','security-deep':'7928hMpD6fK26e1yCgXkZV','field-guide':'QaY6CKnoxykHY9JGaVEk1Z','case-curriculum':'TLpd6KHarrccYBLx3ht9Nr','portfolio-deep':'7sv68C3KWak4bSxo2QsmLD'}
SECTIONS=[('AI foundations',['ml-deep','tf-deep','inf-deep','ft-deep','foundations-deep','st-deep']),
 ('Agents & frameworks',['agents-deep','orchestration-deep','langgraph-deep','langchain-deep','adk-deep']),
 ('Data, RAG & evals',['memrag-concepts','memrag-flows','de-deep','evals-notebook']),
 ('Production & tools',['observability-deep','reliability-deep','security-deep','cc-deep','cr-deep']),
 ('FDE & product',['fde-deep','softskills-deep','ux-deep','field-guide','case-curriculum','portfolio-deep'])]
def clean(s):
    s=re.sub(r'<(/?)(?!(?:b|i|em|strong|code|br|sub|sup|ul|ol|li|p|span)\b)[a-z][^>]*>','',s.strip())
    s=re.sub(r'\s+',' ',s); return s.strip()
def plain(s): return html.unescape(re.sub(r'<[^>]+>','',s))
cards=[];concepts={}
for slug,aid in NB.items():
    h=open(f'{N}/{slug}.html').read()
    t=re.search(r'<title>([^<]*)',h); title=html.unescape(t.group(1)).strip() if t else slug
    title=re.sub(r'\s+(Deep\s+)?Notes?$','',title)
    url=f'https://claude.ai/artifact/{aid}'
    secs=[(m.start(),m.group(1)) for m in re.finditer(r'<section[^>]*\bid="([^"]+)"',h)]
    def sec_at(i):
        s=None
        for st,sid in secs:
            if st<=i: s=sid
        return s
    n0=len(cards)
    def add(kind,front,back,pos):
        front,back=clean(front),clean(back)
        if not front or not back: return
        sid=sec_at(pos); cid=slug+'-'+hashlib.md5((kind+plain(front)).encode()).hexdigest()[:8]
        cards.append({'id':cid,'concept':title,'slug':slug,'kind':kind,'front':front,'back':back,'url':url+('#'+sid if sid else '')})
    for g in re.finditer(r'<div class="gloss">(.*?)</div>',h,re.S):
        for m in re.finditer(r'<p><b>(.*?)</b>\s*(.*?)</p>',g.group(1),re.S):
            add('Term',f'What is <b>{m.group(1).strip()}</b>?',m.group(2),g.start())
    for m in re.finditer(r'<details class="xp">.*?<div class="iq">(.*?)</div>',h,re.S):
        iq=m.group(1); mm=re.match(r'\s*<b>Interview question:</b>\s*(.*?)<br>\s*<b>Answer:</b>\s*(.*)',iq,re.S)
        if mm: add('Interview',mm.group(1),mm.group(2),m.start())
    for q in re.finditer(r'class="qa">(.*?)</div>',h,re.S):
        for d in re.finditer(r'<details[^>]*><summary>(.*?)</summary>(.*?)</details>',q.group(1),re.S):
            back=d.group(2); kind='Q&A'
            a=re.search(r'<p><b>Answer:</b>',back)
            if a:
                kind='Exercise'; back=back[a.start():]+'<p><i>The full “how to think” trail is in the notebook.</i></p>'
            add(kind,d.group(1),back,q.start())
    concepts[slug]={'title':title,'cards':len(cards)-n0,'url':url}
seen=set();out=[]
for c in cards:
    if c['id'] in seen: continue
    seen.add(c['id']); out.append(c)
js='window.CARDS='+json.dumps(out,ensure_ascii=False)+';\nwindow.CONCEPTS='+json.dumps(concepts,ensure_ascii=False)+';\nwindow.SECTIONS='+json.dumps([{'name':a,'slugs':b} for a,b in SECTIONS],ensure_ascii=False)+';\n'
open('/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/anim/nbcards.js','w').write(js)
from collections import Counter
print(len(out),'cards', Counter(c['kind'] for c in out)); 
for s,v in concepts.items(): print(f"{s:20s} {v['title'][:40]:40s} {v['cards']}")
print(max(len(plain(c['back'])) for c in out))
