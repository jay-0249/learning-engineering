import sys,os,json
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(D,'..','anim','c')
NB=dict(tr='Ghh5VQVFdTbfKffmQJPU3t',inf='L8SSZTjkTCQk5YixZYy5FH',ml='8LB1ab31D6LRUv2U56NswZ',ft='NumLYKQ2ytnF1Uc4EXALZh',st='FtR5bJKLDAbH9sLybUFd2j',ev='R5oQ9x1PAxbLHmjwAE25wb',hub='T32Y4NdsVLy3E9WVeX4vfs')
def link(k,t): return f'<a href="https://claude.ai/artifact/{NB[k]}" target="_blank" rel="noopener">{t}</a>'
T='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(title)s · Concepts in Motion</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="../anim.css">
</head><body>
<div class="wrap">
  <nav class="crumb"><a href="../index.html">← Concepts in Motion</a><span>·</span><span>%(cat)s</span></nav>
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
%(rem)s
    </ul></div>
    <div class="panel"><h2>%(p2t)s</h2><ul>
%(p2)s
    </ul></div>
  </div>

  <details class="deeper"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="body"><ul>
%(deep)s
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
%(js)s
})();
</script>
</body></html>
'''
def rd(f): return open(os.path.join(D,f),encoding='utf8').read().rstrip()
def page(slug,js,**k):
    k['rem']='\n'.join('      <li>%s</li>'%s for s in k['rem']); k['p2']='\n'.join('      <li>%s</li>'%s for s in k['p2'])
    k['deep']='\n'.join('    <li>%s</li>'%x for x in k['deep']); k['iqq'],k['iqa']=k.pop('iq')
    k['cards']='\n'.join('    <button class="flip" type="button"><div class="in"><div class="f"><span class="q">%s</span><span class="hint">Tap to flip</span></div><div class="b"><span class="a">%s</span></div></div></button>'%c for c in k['cards'])
    k['js']='\n'.join(rd(f) for f in js); k.setdefault('p2t','Numbers that matter')
    open(os.path.join(OUT,slug+'.html'),'w',encoding='utf8').write(T%k); print('wrote',slug)
N=lambda s:'<span class="num">%s</span>'%s
P={}
exec(rd('pages.py'))
for s in (sys.argv[1:] or P): page(s,**P[s])
