import json, re, sys, html
P='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad'
BASE='https://claude.ai/artifact/WpJKhPEjP1Z9jKAvDf6bJt'
titles={k:v['title'] for k,v in json.loads(re.search(r'window\.CONCEPTS=(\{.*?\});',open(P+'/anim/cards.js').read(),re.S).group(1)).items()}
MAP={
 'tf-deep':{'tok':['tokenization'],'block':['transformer-block','self-attention'],'moe':['moe'],'pre':['training-pipeline'],'post':['training-pipeline','lora']},
 'inf-deep':{'phases':['llm-inference'],'sampling':['sampling'],'kv':['kv-cache'],'batch':['batching'],'spec':['speculative-decoding'],'quant':['quantization']},
 'ml-deep':{'opt':['gradient-descent'],'backprop':['forward-pass','backprop'],'gen':['overfitting'],'transformer':['self-attention','transformer-block'],'genai':['training-pipeline']},
 'ft-deep':{'when':['training-pipeline'],'methods':['lora'],'memory':['lora','quantization']},
 'foundations-deep':{'tokens':['tokenization'],'sampling':['sampling'],'pricing':['prompt-caching'],'finops':['prompt-caching','kv-cache']},
 'memrag-concepts':{'vectors':['embeddings'],'pipeline':['rag']},
 'memrag-flows':{'rag-ingest':['embeddings','rag'],'rag-query':['rag'],'eval-judge':['llm-judge'],'sec-flow':['prompt-injection']},
 'agents-deep':{'anatomy':['agent-loop'],'evals':['pass-k']},
 'orchestration-deep':{'loop':['agent-loop']},
 'evals-notebook':{'birdseye':['pass-k','llm-judge']},
 'st-deep':{'llm':['llm-judge','pass-k']},
 'security-deep':{'fund':['prompt-injection']},
 'reliability-deep':{'agents':['agent-loop','pass-k']},
 'cc-deep':{'cost':['prompt-caching']},
 'observability-deep':{'agents':['agent-loop']},
}
CSS='''<style id="anim-css">.animlink{margin:6px 0 14px;font-family:var(--hand,inherit);font-size:.98em}.animlink a{color:var(--pen,#2E64B0);font-weight:700}.animlink .pl{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--peach,#F8DCC8);margin-right:6px;font-size:.75em}</style>'''
for nb,secs in MAP.items():
    p=f'{P}/notes/{nb}.html'; h=open(p).read()
    h=re.sub(r'<p class="animlink">.*?</p><!--/anim-->\n?','',h)
    if 'id="anim-css"' not in h:
        i=h.find('</head>'); i=i if i>=0 else max(h.find('<style'),0); h=h[:i]+CSS+'\n'+h[i:]
    n=0
    for sid,slugs in secs.items():
        m=re.search(r'<section[^>]*\bid="%s"[^>]*>'%re.escape(sid),h)
        if not m: print('MISSING',nb,sid); continue
        e=h.find('</h2>',m.end())
        if e<0 or (h.find('</section>',m.end())<e): print('NOH2',nb,sid); continue
        e+=5
        links=' · '.join(f'<a href="{BASE}#c={s}" target="_blank" rel="noopener">{html.escape(titles[s])}</a>' for s in slugs)
        h=h[:e]+f'\n<p class="animlink"><span class="pl">▶</span>Watch it move: {links}</p><!--/anim-->\n'+h[e:]; n+=1
    open(p,'w').write(h); print(nb,n)
