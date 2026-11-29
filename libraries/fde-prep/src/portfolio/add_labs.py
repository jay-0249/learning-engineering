import re
INF='https://claude.ai/artifact/MUGt8khegakcFx22KiUvZt'; FT='https://claude.ai/artifact/SNnpETmCJp2sTG7dXUV7BT'
def a(u,t): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
CARD={
 'p1':[(INF,'Inference serving lab','measuring cost and latency honestly')],
 'p2':[(INF,'Inference serving lab','running a self-hosted model endpoint')],
 'p6':[(INF,'Inference serving lab','serving an in-region or self-hosted model')],
 'p8':[(FT,'Fine-tuning lab','when a small tuned extractor beats an API, and when it does not')],
 'p9':[(INF,'Inference serving lab','reporting accuracy, $ and latency together')],
 'p11':[(INF,'Inference serving lab','running a local model so data stays in-house'),(FT,'Fine-tuning lab','tuning a small model for strict structured output')],
 'p12':[(FT,'Fine-tuning lab','tuning a small model for strict structured output')],
}
def apply(h):
    for sid,items in CARD.items():
        m=re.search(r'<section class="pg"[^>]*id="%s".*?</section>'%sid,h,re.S); s=m.group(0)
        b=s.find('Learn the skills in the library'); e=s.find('</ul>',b)
        add=''.join(f'<li>{a(u,t)} ({why})</li>' for u,t,why in items if u not in s[b:e])
        if b>0 and add: s2=s[:e]+add+s[e:]; h=h[:m.start()]+s2+h[m.end():]
    for sid in ['path','sources']:
        m=re.search(r'<section class="pg"[^>]*id="%s".*?</section>'%sid,h,re.S); s=m.group(0)
        for nb,lab,t in [('NumLYKQ2ytnF1Uc4EXALZh',FT,'Fine-tuning lab'),('L8SSZTjkTCQk5YixZYy5FH',INF,'Inference serving lab')]:
            if lab in s: continue
            mm=re.search(r'<a [^>]*href="https://claude.ai/artifact/%s[^"]*"[^>]*>.*?</a>'%nb,s,re.S)
            if mm:
                sep='; ' if sid=='path' else ', '
                s=s[:mm.end()]+sep+a(lab,t)+s[mm.end():]
        h=h[:m.start()]+s+h[m.end():]
    return h
