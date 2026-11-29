import sys,re
stem=sys.argv[1]; f=f'notes/{stem}.html'
d=open(f).read()
if 'id="primer"' in d: print('already',stem); sys.exit(0)
pr=open(f'notes/{stem}-primer.html').read().strip(); ex=open(f'notes/{stem}-ex.html').read().strip()
w=d.index('<div class="wrap">'); n=d.index('</nav>',w)+len('</nav>')
d=d[:n]+'\n\n'+pr+'\n'+d[n:]
k=d.index('<section class="pg" id="indep">') if '<section class="pg" id="indep">' in d else d.index('id="indep"')
k=d.rfind('<section',0,k+1) if not d.startswith('<section',k) else k
d=d[:k]+ex+'\n\n'+d[k:]
# toc
nav_s=d.index('<nav',w); nav_e=d.index('</nav>',nav_s)
nav=d[nav_s:nav_e]
m=re.search(r'(<nav[^>]*>)',nav)
nav=nav.replace(m.group(1),m.group(1)+'<a href="#primer">◎ Start here</a>',1)
if 'href="#indep"' in nav: nav=nav.replace('<a href="#indep"','<a href="#exercises">✎ Exercises</a><a href="#indep"',1)
else: nav=nav+'<a href="#exercises">✎ Exercises</a>'
d=d[:nav_s]+nav+d[nav_e:]
if len(sys.argv)>2:  # inject css
    css=open(sys.argv[2]).read()
    i=d.index('</style>'); d=d[:i]+css+d[i:]
open(f,'w').write(d); print('ok',stem,len(d))
