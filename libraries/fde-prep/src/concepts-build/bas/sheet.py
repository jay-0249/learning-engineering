import sys,glob
from PIL import Image
B='/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/bas/shots/'
slug=sys.argv[1]
for kind,cols,tw in (('desk',2,800),('phone',4,400)):
    fs=sorted(glob.glob(B+f'{slug}-{kind}-[0-9].png'))
    ims=[Image.open(f).convert('RGB') for f in fs]
    ims=[i.resize((tw,int(i.height*tw/i.width))) for i in ims]
    per=cols*2 if kind=='desk' else cols
    for s in range(0,len(ims),per):
        ch=ims[s:s+per];rows=(len(ch)+cols-1)//cols;h=ch[0].height
        S=Image.new('RGB',(cols*tw+(cols-1)*6,rows*h+(rows-1)*6),(255,0,255))
        for k,i in enumerate(ch):S.paste(i,((k%cols)*(tw+6),(k//cols)*(h+6)))
        S.save(B+f'{slug}-{kind}-sheet{s//per}.png')
