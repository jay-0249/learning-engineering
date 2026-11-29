import glob,os
c=open('common.js').read();h=open('tpl_head.txt').read();k=open('tpl_ctrl.txt').read()
for f in glob.glob('p/*.html'):
    s=open(f).read();assert '/*COMMON*/' in s
    s=s.replace('/*COMMON*/',c).replace('<!--HEAD-->',h).replace('<!--CTRL-->\n',k)
    assert '<!--' not in s,f
    open('../anim/c/'+os.path.basename(f),'w').write(s)
