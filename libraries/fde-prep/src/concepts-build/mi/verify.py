import math, collections
print("== BPE")
corpus={"hug":10,"pug":5,"pun":12,"bun":4,"hugs":5}
words={w:list(w) for w in corpus}
vocab=sorted(set("".join(corpus)))
print("base",vocab)
for step in range(3):
    pc=collections.Counter()
    for w,s in words.items():
        for a,b in zip(s,s[1:]): pc[(a,b)]+=corpus[w]
    print(step,sorted(pc.items(),key=lambda x:-x[1]))
    (a,b),n=max(pc.items(),key=lambda x:x[1])
    vocab.append(a+b)
    for w,s in words.items():
        o=[];i=0
        while i<len(s):
            if i+1<len(s) and s[i]==a and s[i+1]==b: o.append(a+b);i+=2
            else: o.append(s[i]);i+=1
        words[w]=o
    print(" merge",a,b,n,words)
print("vocab",list(enumerate(vocab)))
print("chars total",sum(len(w)*c for w,c in corpus.items()),"tokens after",sum(len(s)*corpus[w] for w,s in words.items()))
print("== emb")
def cos(a,b): return sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a))/math.sqrt(sum(x*x for x in b))
for n,v in [("kitten",[3,4,0]),("car",[0,3,4]),("d3",[5,0,0]),("d4",[0,0,5])]: print(n,cos([4,3,0],v), math.degrees(math.acos(cos([4,3,0],v))))
print(50257*768, 128256*4096)
print("== attn")
def sm(x): m=max(x);e=[math.exp(v-m) for v in x];s=sum(e);return [v/s for v in e]
q=[2,0,2,0];K=[[1,0,0,1],[2,1,2,0],[1,1,1,1]]
sc=[sum(a*b for a,b in zip(q,k)) for k in K];print(sc,[s/2 for s in sc]);w=sm([s/2 for s in sc]);print(w, sm(sc))
V=[[1,0],[0,2],[1,1]];print([sum(w[i]*V[i][j] for i in range(3)) for j in range(2)])
print(sm([1,2]))
print("== gpt2")
d=768;attn=d*3*d+3*d+d*d+d;mlp=d*4*d+4*d+4*d*d+d;blk=attn+mlp+4*d;print(attn,mlp,blk,mlp/blk,12*blk+50257*d+1024*d+2*d)
print("== sampling")
lg=[4,3,2,1,0]
for T in [0.2,0.5,1,1.5,2]: print(T,[round(p,4) for p in sm([l/T for l in lg])])
p=sm(lg);print([round(x,4) for x in p]);c=0
for x in p: c+=x;print(round(c,4),end=' ')
print();print("topk2",[round(x/sum(p[:2]),4) for x in p[:2]],"top3",[round(x/sum(p[:3]),4) for x in p[:3]], sum(p[:3]))
print("== moe")
d=4096;h=14336;L=32;ex=3*d*h;att=2*d*d+2*d*1024;gate=d*8;emb=32000*d
tot=L*(8*ex+att+gate+2*d)+2*emb+d;act=L*(2*ex+att+gate+2*d)+2*emb+d
print(ex,tot,act,L*8*ex/tot, act/tot)
print(sm([2.1,1.3]), sorted(enumerate([0.2,2.1,-0.5,0.3,1.3,-1.0,0.0,0.6]),key=lambda x:-x[1]))
