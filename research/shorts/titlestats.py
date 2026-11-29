import re,statistics as st,json
chs=['arjay_the_dev','KodeKloud','hello_interview']
rows=[]
for c in chs:
    for i,l in enumerate(open(f'{c}-list.txt',encoding='utf-8')):
        l=l.rstrip('\n')
        if not l: continue
        vid,v,t=l.split('|',2); rows.append(dict(ch=c,id=vid,views=int(v),title=t,rank=i))
F={
 'question (ends ? or starts How/Why/What/Is/Should)':lambda t:bool(re.search(r'\?',t) or re.match(r'(?i)(interview: |system design: )?(how|why|what|is|should|are|do)\b',t)),
 'ends with ?':lambda t:'?' in t,
 'starts How':lambda t:bool(re.match(r'(?i)(interview: |system design: )?how\b',t)),
 'starts Why':lambda t:bool(re.match(r'(?i)(interview: |system design: )?why\b',t)),
 'starts What':lambda t:bool(re.match(r'(?i)(interview: |system design: )?what\b',t)),
 'X vs Y':lambda t:bool(re.search(r'(?i)\bvs\.?\b| or .*\?',t)),
 'contains a number':lambda t:bool(re.search(r'\d',t)),
 'list count (N ways/Top N/N step)':lambda t:bool(re.search(r'(?i)\b\d+ (ways|step)|top \d|part \d',t)),
 '$12 server / benchmark':lambda t:bool(re.search(r'(?i)\$12|faster|challenged|blind tast|how many users|cpu cores',t)),
 'POV':lambda t:t.startswith('POV'),
 '"Interview" in title':lambda t:bool(re.search(r'(?i)interview',t)),
 'prefix "Interview:"':lambda t:t.startswith('Interview:'),
 '"System Design" in title':lambda t:bool(re.search(r'(?i)system design',t)),
 'named product/company':lambda t:bool(re.search(r'(?i)github|microsoft|openai|railway|youtube|slack|zoom|google|cloudflare|anthropic|instagram|gta|chatgpt|claude|artex|docker|kubernetes|postgres|kafka|mit\b',t)),
 'AI topic':lambda t:bool(re.search(r'(?i)\bAI\b|claude|mcp|agent|vector|prompt|llm|quantization|cuda|guardrail|chatgpt|computer use',t)),
 'in 60s / under 60 seconds / N mins':lambda t:bool(re.search(r'(?i)60 ?s|60 seconds|\d mins',t)),
 'social-proof gap (Most engineers/53%/every SWE/you need/wrong/tricky)':lambda t:bool(re.search(r'(?i)most engineers|% of developers|every (swe|engineer)|you need|wrong|tricky|should know',t)),
 'alarm/death/hack':lambda t:bool(re.search(r'(?i)dying|killing|destroy|hacked|dangerous|dead|broke|never|errors|down\b|attack|always fail',t)),
 'first person (I/my)':lambda t:bool(re.search(r'\b(I|my|My)\b',t)),
 'second person (you/your)':lambda t:bool(re.search(r'(?i)\byou(r)?\b',t)),
 'explained / for beginners':lambda t:bool(re.search(r'(?i)explained|beginners',t)),
 'LeetCode problem name':lambda t:bool(re.search(r'(?i)\| |subsequence|parenthes|histogram|temperatures|jump game|paint house|word search|maximal square|partition equal|job scheduling',t)),
 'behavioral/career':lambda t:bool(re.search(r'(?i)feedback|retrospective|stuck at senior|behavioral|people manager|toxic|experience|mid-level|finding a swe job|embarrassing|average day|study for',t)),
 'emoji':lambda t:bool(re.search('[\U0001F000-\U0001FFFF☀-⟿⬀-⯿]',t)),
 'short title (<=4 words)':lambda t:len(t.split())<=4,
 'long title (>=9 words)':lambda t:len(t.split())>=9,
}
def med(x): return int(st.median(x)) if x else 0
out=[]
out.append('## Channel baselines\n\n| channel | n | median views | mean | min | max | top-10% share of views |\n|---|---|---|---|---|---|---|')
for c in chs:
    v=sorted([r['views'] for r in rows if r['ch']==c],reverse=True)
    out.append(f"| {c} | {len(v)} | {med(v):,} | {int(st.mean(v)):,} | {min(v):,} | {max(v):,} | {sum(v[:6])/sum(v):.0%} |")
out.append('\n## Feature vs views (median of titles WITH feature / median of titles WITHOUT; lift = ratio). n<5 = anecdote.\n')
out.append('| feature | '+' | '.join(f'{c}: n, med with, lift' for c in chs)+' |\n|---|---|---|---|')
for name,f in F.items():
    cells=[]
    for c in chs:
        a=[r['views'] for r in rows if r['ch']==c and f(r['title'])]
        b=[r['views'] for r in rows if r['ch']==c and not f(r['title'])]
        if not a: cells.append('0'); continue
        lift=med(a)/med(b) if b else float('nan')
        cells.append(f"{len(a)}, {med(a):,}, {lift:.2f}x")
    out.append(f'| {name} | '+' | '.join(cells)+' |')
out.append('\n## Recency check (list order = newest first; Spearman of position vs views; positive = older videos have more views)\n')
def spear(x,y):
    def rk(a):
        s=sorted(range(len(a)),key=lambda i:a[i]); r=[0]*len(a)
        for i,j in enumerate(s): r[j]=i
        return r
    rx,ry=rk(x),rk(y); n=len(x); mx=(n-1)/2
    return sum((a-mx)*(b-mx) for a,b in zip(rx,ry))/sum((a-mx)**2 for a in rx)
for c in chs:
    r=[x for x in rows if x['ch']==c]
    out.append(f"- {c}: rho = {spear([x['rank'] for x in r],[x['views'] for x in r]):.2f}; median newest 20 = {med([x['views'] for x in r[:20]]):,}, middle 20 = {med([x['views'] for x in r[20:40]]):,}, oldest 20 = {med([x['views'] for x in r[40:]]):,}")
out.append('\n## Top 8 and bottom 5 per channel\n')
for c in chs:
    r=sorted([x for x in rows if x['ch']==c],key=lambda x:-x['views'])
    out.append(f'**{c}** top: '+'; '.join(f"{x['title']} ({x['views']//1000}k)" for x in r[:8]))
    out.append(f'bottom: '+'; '.join(f"{x['title']} ({x['views']/1000:.1f}k)" for x in r[-5:])+'\n')
open('title_stats.md','w').write('\n'.join(out)); print('\n'.join(out))
json.dump(rows,open('titles.json','w'))
