import sys
from PIL import Image
slug=sys.argv[1];ns=sys.argv[2:]
ims=[]
for n in ns:
    d=Image.open(f'/tmp/{slug}-{n}-desk.png').crop((60,0,1220,900));p=Image.open(f'/tmp/{slug}-{n}-phone.png')
    p=p.resize((int(p.width*900/p.height),900)) if p.height!=900 else p
    row=Image.new('RGB',(d.width+p.width+10,900),'white');row.paste(d,(0,0));row.paste(p,(d.width+10,0));ims.append(row)
W=max(i.width for i in ims);out=Image.new('RGB',(W,sum(i.height for i in ims)+10*len(ims)),'red');y=0
for i in ims: out.paste(i,(0,y));y+=i.height+10
out.save(f'/tmp/{slug}-m{"".join(ns)}.png');print(out.size)
