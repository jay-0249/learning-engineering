import sys,re,subprocess
pfx,deep=sys.argv[1],sys.argv[2]
body=open(f'{pfx}-body.html').read()
if 'id="primer"' in body: print('already has primer'); sys.exit(0)
pr=open(f'{pfx}-primer.html').read().strip(); ex=open(f'{pfx}-ex.html').read().strip()
# insert primer after bird section
i=body.index('<section class="pg" id="bird">'); j=body.index('</section>',i)+len('</section>')
body=body[:j]+'\n\n'+pr+'\n'+body[j:]
k=body.index('<section class="pg" id="indep">')
body=body[:k]+ex+'\n\n'+body[k:]
# toc
body=re.sub(r'(<a href="#bird">[^<]*</a>)',r'\1<a href="#primer">◎ Start here</a>',body,count=1)
body=body.replace('<a href="#indep">','<a href="#exercises">✎ Exercises</a><a href="#indep">',1)
open(f'{pfx}-body.html','w').write(body)
d=open(deep).read()
head=d[:d.index('<div class="wrap">')]
open(deep,'w').write(head+body)
print('ok',pfx,len(body))
