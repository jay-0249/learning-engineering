import json,sys
D=sys.argv[1]
labs=json.load(open(D+'/../labs.json'))
cards=[]
for i,L in enumerate(labs):
    u=L.get('url')
    link=(f'<p class="sm" style="margin-top:auto;padding-top:12px"><a href="{u}" target="_blank" style="color:inherit;text-decoration:underline;font-weight:600">Open lab →</a></p>' if u else '<p class="sm" style="margin-top:auto;padding-top:12px;font-style:italic">being built</p>')
    cls='y' if u else ''
    cards.append(f'<div class="card {cls} pop" style="--i:{i+1};padding:18px 22px;display:flex;flex-direction:column"><p class="fhead">{L["ch"]}</p><p class="bt">{L["name"]}</p><p class="sm">{L["desc"]}</p>{link}</div>')
done=sum(1 for L in labs if L.get('url'))
s=f'''<section id="labs-all">
<div class="head">
<p class="eyebrow">HANDS-ON LABS · {done} OF {len(labs)} READY</p>
<h2>Eight guided builds, real code you run yourself</h2>
<p class="sm" style="margin-top:6px">Each step: what and why → commands → check it worked → folded expert notes.</p>
</div>
<div class="g4" style="gap:22px">
{chr(10).join(cards)}
</div>
<aside>Every lab ships a tested reference solution as a zip and runs offline, with a cheap real-model mode through a shared adapter (Claude, OpenAI-compatible or local). Suggested order for a beginner: Claude Code first (it is how you will build the rest), then RAG, LangGraph agent, Evals, Observability and Security, then Fine-tuning and Inference for model internals. Each lab records real results and the bugs hit along the way, which make good interview stories.</aside>
</section>
'''
open(D+'/slides/labs-all.html','w').write(s)
