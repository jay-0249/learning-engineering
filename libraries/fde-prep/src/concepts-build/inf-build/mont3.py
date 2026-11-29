import sys
from PIL import Image
pairs=[a.split(':') for a in sys.argv[2:]];rows=[]
for slug,s in pairs:
    d=Image.open(f'/tmp/s2-{slug}-desk-{s}.png');p=Image.open(f'/tmp/s2-{slug}-phone-{s}.png')
    d=d.resize((880,int(d.height*880/d.width)));p=p.resize((int(p.width*d.height/p.height),d.height))
    row=Image.new('RGB',(d.width+p.width+8,d.height),'red');row.paste(d,(0,0));row.paste(p,(d.width+8,0));rows.append(row)
out=Image.new('RGB',(rows[0].width,sum(r.height+8 for r in rows)),'red');y=0
for r in rows: out.paste(r,(0,y));y+=r.height+8
out.save(sys.argv[1])
