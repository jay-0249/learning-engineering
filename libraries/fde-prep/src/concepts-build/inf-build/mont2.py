import sys,glob
from PIL import Image
slug=sys.argv[1];N=len(glob.glob(f'/tmp/s2-{slug}-desk-[0-9].png'))
rows=[]
for s in range(N):
    d=Image.open(f'/tmp/s2-{slug}-desk-{s}.png');p=Image.open(f'/tmp/s2-{slug}-phone-{s}.png')
    d=d.resize((880,int(d.height*880/d.width)));p=p.resize((int(p.width*d.height/p.height),d.height))
    row=Image.new('RGB',(d.width+p.width+8,d.height),'red');row.paste(d,(0,0));row.paste(p,(d.width+8,0));rows.append(row)
for i in range(0,N,3):
    part=rows[i:i+3];out=Image.new('RGB',(part[0].width,sum(r.height+8 for r in part)),'red');y=0
    for r in part: out.paste(r,(0,y));y+=r.height+8
    out.save(f'/tmp/m2-{slug}-{i//3}.png');print(f'/tmp/m2-{slug}-{i//3}.png',out.size)
