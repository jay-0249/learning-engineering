import json,sys,re
B='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/bas/'
OUT='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/anim/c/'
kit=open(B+'kit.js').read()
T='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(title)s · Concepts in Motion</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="../anim.css">
</head><body>
<div class="wrap">
  <nav class="crumb"><a href="../index.html">← Concepts in Motion</a><span>·</span><span>%(group)s</span></nav>
  <h1 style="margin-top:14px">%(h1)s</h1>
  <p class="lede">%(lede)s</p>

  <div class="stagecard">
    <div class="stage" id="stage"><svg role="img" aria-label="%(aria)s"></svg></div>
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
    <div class="panel remember"><h2>Remember this</h2><ul>
%(remember)s
    </ul></div>
    <div class="panel"><h2>%(p2title)s</h2><ul>
%(p2)s
    </ul></div>
  </div>

  <details class="deeper"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="body"><ul>
%(dz)s
  </ul>
  <div class="iq"><b>Interview question:</b> “%(iqq)s”<br><b>Answer:</b> %(iqa)s</div>
  </div></details>

  <h2 style="margin-top:30px">Flash revision</h2>
  <div class="cards">
%(cards)s
  </div>
  <div class="foot"><span>Deeper: %(deeper)s</span><span>%(src)s</span></div>
</div>
<script src="../anim.js"></script>
<script>
(function(){
/* Drawing units ≈ CSS pixels: desktop viewBox 1000×562 (16:9), phone 360×480 (3:4). */
%(kit)s
%(js)s
M.player({svg,steps,stepMs:%(ms)s});M.flips();
})();
</script>
</body></html>
'''
NB={'rag':('Memory &amp; RAG notes','YDWFWk4p5fETAWGhN7SLSs'),'agents':('Agents notes','NfVPu38VeXnrRnYJ9uU2vC'),'evals':('Evals notes','R5oQ9x1PAxbLHmjwAE25wb'),
'security':('Security notes','7928hMpD6fK26e1yCgXkZV'),'reliability':('Reliability notes','RD1snww8LCawQDGBLJFMXp'),'stats':('Statistics notes','FtR5bJKLDAbH9sLybUFd2j')}
for slug in sys.argv[1:]:
    m=json.load(open(B+slug+'.json'))
    m['kit']=kit;m['js']=open(B+slug+'.js').read();m.setdefault('ms',3400);m.setdefault('group','Building AI systems')
    m['remember']='\n'.join('      <li>%s</li>'%x for x in m['remember'])
    m['p2']='\n'.join('      <li>%s</li>'%x for x in m['p2'])
    m['dz']='\n'.join('    <li>%s</li>'%x for x in m['expert']);m['iqq'],m['iqa']=m['iq']
    m['cards']='\n'.join('    <button class="flip" type="button"><div class="in"><div class="f"><span class="q">%s</span><span class="hint">Tap to flip</span></div><div class="b"><span class="a">%s</span></div></div></button>'%(q,a) for q,a in m['cards'])
    m['deeper']=' · '.join('<a href="https://claude.ai/artifact/%s" target="_blank" rel="noopener">%s</a>'%(NB[k][1],NB[k][0]) for k in m['deeper'])
    open(OUT+slug+'.html','w').write(T%m);print('built',slug)
