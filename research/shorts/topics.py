import json,re,statistics as st
rows=json.load(open('titles.json'))
T=[
('career/behavioral/vlog',r'(?i)feedback|retrospective|stuck at senior|behavioral|people manager|toxic|don.t have experience|mid-level|swe job|embarrassing|average day|study for|kelsey|devmaxx|november 8|running out of time|back of the envelope|copy\. great'),
('coding problem (DSA)',r'(?i)\| |subsequence|parenthes|histogram|temperatures|jump game|paint house|word search explained|maximal square|partition equal|job scheduling|dynamic programming|binary trees|intervals'),
('benchmark/experiment (I measured it)',r'(?i)\$12|faster\b|challenged|blind tast|how many users|cpu cores|tech stack does ai|fortran|replaced my backend'),
('news/incident/hot take',r'(?i)dying|killing|artex|hacked|microsoft down|real case|8,000 errors|billion dollar|php bug|alpine|claude |fable|artifacts|why docker made|gta|riemann|anthropic|http query|utcp|code mode|agent substrate|claude duet'),
('AI engineering concept',r'(?i)\bAI\b|mcp|agent|vector|keyword search|prompt|quantization|cuda|guardrail|chatgpt|computer use'),
('system design: product/scenario',r'(?i)system design:|how (youtube|slack|instagram|google maps|cloudflare|companies|multiplayer)|design chatgpt|youtube upload|goes viral|ad goes viral|upload server|typing bubble|deleting posts|account sharing|offline system|intern goes oncall|otps'),
('X vs Y / choice',r'(?i)\bvs\b| or .*\?|just use postgres'),
('pattern / building block',r'.*'),
]
def topic(t):
    for n,p in T:
        if re.search(p,t): return n
for r in rows: r['topic']=topic(r['title'])
chs=['arjay_the_dev','KodeKloud','hello_interview']
print('| topic class | '+' | '.join(c+' (n, median, share of views)' for c in chs)+' |\n|---|---|---|---|')
for n,_ in T:
    cells=[]
    for c in chs:
        v=[r['views'] for r in rows if r['ch']==c and r['topic']==n]; tot=sum(r['views'] for r in rows if r['ch']==c)
        cells.append(f"{len(v)}, {int(st.median(v)):,}, {sum(v)/tot:.0%}" if v else '0')
    print(f'| {n} | '+' | '.join(cells)+' |')
for c in chs:
    print('\n',c)
    for n,_ in T:
        x=[f"{r['title']} ({r['views']//1000}k)" for r in rows if r['ch']==c and r['topic']==n]
        if x: print(' -',n,':',' ; '.join(x))
