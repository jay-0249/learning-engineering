import sys,os,html
D=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(D,'..','anim','c')
NB={'Transformers':('Transformers notes','https://claude.ai/artifact/Ghh5VQVFdTbfKffmQJPU3t'),'Inference':('LLM inference notes','https://claude.ai/artifact/L8SSZTjkTCQk5YixZYy5FH'),
'ML':('ML → AI notes','https://claude.ai/artifact/8LB1ab31D6LRUv2U56NswZ'),'RAG':('Memory & RAG notes','https://claude.ai/artifact/YDWFWk4p5fETAWGhN7SLSs'),
'Stats':('Statistics notes','https://claude.ai/artifact/FtR5bJKLDAbH9sLybUFd2j'),'Hub':('Learning hub','https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs'),'FT':('Fine-tuning notes','https://claude.ai/artifact/NumLYKQ2ytnF1Uc4EXALZh')}
def build(slug):
    ns={};exec(open(os.path.join(D,slug+'.meta.py')).read(),ns);m=ns['META']
    li=lambda xs:''.join('\n      <li>%s</li>'%x for x in xs)
    cards=''.join('\n    <button class="flip" type="button"><div class="in"><div class="f"><span class="q">%s</span><span class="hint">Tap to flip</span></div><div class="b"><span class="a">%s</span></div></div></button>'%c for c in m['cards'])
    deeper='<details class="deeper"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="body"><ul>'+''.join('\n    <li>%s</li>'%x for x in m['deeper'])+'\n  </ul>\n  <div class="iq"><b>Interview question:</b> %s<br><b>Answer:</b> %s</div>\n  </div></details>'%m['iq']
    links=' · '.join('<a href="%s" target="_blank" rel="noopener">%s</a>'%(NB[k][1],NB[k][0]) for k in m['links'])
    js=open(os.path.join(D,'prelude.js')).read()+open(os.path.join(D,slug+'.js')).read()
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{m['title']} · Concepts in Motion</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="../anim.css">
</head><body>
<div class="wrap">
  <nav class="crumb"><a href="../index.html">← Concepts in Motion</a><span>·</span><span>Model internals</span></nav>
  <h1 style="margin-top:14px">{m['h1']}</h1>
  <p class="lede">{m['lede']}</p>

  <div class="stagecard">
    <div class="stage" id="stage"><svg role="img" aria-label="{m['aria']}"></svg></div>
    <div class="caption" aria-live="polite"><span class="stepn" data-stepn></span><span class="ct" data-ct></span><span class="cb" data-cb></span></div>
    <div class="controls">
      <button class="btn" data-prev type="button">← Back</button>
      <button class="btn primary" data-play type="button">Play</button>
      <button class="btn" data-next type="button">Next →</button>
      <input class="scrub" data-scrub type="range" min="0" value="0" step="1" aria-label="Jump to step">
      <label class="speed">Speed <select data-speed aria-label="Animation speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="1.5">1.5×</option><option value="2">2×</option></select></label>
      <span class="kbd">Space · ← →</span>
    </div>
  </div>

  <div class="grid2">
    <div class="panel remember"><h2>Remember this</h2><ul>{li(m['remember'])}
    </ul></div>
    <div class="panel"><h2>{m.get('p2title','Numbers that matter')}</h2><ul>{li(m['p2'])}
    </ul></div>
  </div>

  {deeper}

  <h2 style="margin-top:30px">Flash revision</h2>
  <div class="cards">{cards}
  </div>
  <div class="foot"><span>Deeper: {links}</span><span>{m['source']}</span></div>
</div>
<script src="../anim.js"></script>
<script>
(function(){{
{js}
M.player({{svg,steps,stepMs:{m.get('stepMs',3200)}}});M.flips();
}})();
</script>
</body></html>
'''
    open(os.path.join(OUT,slug+'.html'),'w').write(doc);print('built',slug,len(doc))
for s in sys.argv[1:]: build(s)
