import re,sys
NB={'hub':'T32Y4NdsVLy3E9WVeX4vfs','deck':'HXQUWBeJZvk8TszcfeirmC','cim':'WpJKhPEjP1Z9jKAvDf6bJt',
'cclab':'UgaHaP6WrL1Bv2mUMP9CAJ','lglab':'E4uZMGATrL5bE1UdcZTugh','obslab':'7g28Fka2asPHs4bnX6GSTF','seclab':'BtCf5d7cGMHNuSuRkRLoGk','evlab':'DuGF4qieiQPpVdJMkwncBC','raglab':'Sb1x2Mt7GYieNmQrScs1WV',
'fde':'RcXdq24q8gcq5zFfy1aSsB','soft':'1LpY4bgJTm6xokF93w5PXx','ml':'8LB1ab31D6LRUv2U56NswZ','tf':'Ghh5VQVFdTbfKffmQJPU3t','inf':'L8SSZTjkTCQk5YixZYy5FH','ft':'NumLYKQ2ytnF1Uc4EXALZh','st':'FtR5bJKLDAbH9sLybUFd2j','de':'KuhPibXEmVRaP9kF1Ntzz1','ux':'6Wg3FpjBKNwsFGsufY2mh3','cr':'N48bfodwWEZC4GoY9d8mza','cc':'XbdD18ch9pfH81wfxxaab2','found':'YNymCgcEuvktntEMUSgBbp','agents':'NfVPu38VeXnrRnYJ9uU2vC','orch':'DfoaTbn2N6Q2D8pSCSt7ex','lg':'TBViyjqt8iqA6L3nWZHKAh','lc':'C4zPWPFNZCHtUTj13vTWxY','adk':'VwsyVXf79KL3wqNRD5w5CE','memc':'YDWFWk4p5fETAWGhN7SLSs','memf':'KYbeA8rKTRqwbC4DeBckP9','evals':'R5oQ9x1PAxbLHmjwAE25wb','obs':'KRTG5SroE9Dvr3WdXFvGft','rel':'RD1snww8LCawQDGBLJFMXp','sec':'7928hMpD6fK26e1yCgXkZV','fg':'QaY6CKnoxykHY9JGaVEk1Z','cases':'TLpd6KHarrccYBLx3ht9Nr'}
A='target="_blank" rel="noopener"'
s=''.join(open(f'src/c{i}.html').read() for i in range(1,5))
def rep(m):
    kind,ref,text=m.groups()
    if kind=='x': url=ref
    elif kind=='cim': url=f'https://claude.ai/artifact/{NB["cim"]}#c={ref}'
    else:
        key,_,frag=ref.partition('#')
        url=f'https://claude.ai/artifact/{NB[key]}'+(f'#{frag}' if frag else '')
    return f'<a href="{url}" {A}>{text}</a>'
s=re.sub(r'\{(nb|cim|x):([^|{}]+)\|([^{}]+)\}',rep,s)
left=re.findall(r'\{(?:nb|cim|x):[^}]*\}',s)
assert not left,left
open('coach-body.html','w').write(s)
print(len(s))
