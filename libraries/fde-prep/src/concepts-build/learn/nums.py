import numpy as np, json
# network
x1,x2=2.,1.; w=[.5,-1.,1.,.5,2.,-.5]; b=[.5,-.5,.5]; tg=1.5
def fwd(w,b):
    z1=w[0]*x1+w[1]*x2+b[0]; z2=w[2]*x1+w[3]*x2+b[1]; h1=max(z1,0);h2=max(z2,0); y=w[4]*h1+w[5]*h2+b[2]; return z1,z2,h1,h2,y,(y-tg)**2
z1,z2,h1,h2,y,L=fwd(w,b); print('fwd',z1,z2,h1,h2,y,L)
dy=2*(y-tg); g=[0]*6; gb=[0]*3
g[4]=dy*h1; g[5]=dy*h2; gb[2]=dy; dh1=dy*w[4]; dh2=dy*w[5]; dz1=dh1*(z1>0); dz2=dh2*(z2>0)
g[0]=dz1*x1; g[1]=dz1*x2; g[2]=dz2*x1; g[3]=dz2*x2; gb[0]=dz1; gb[1]=dz2
print('dy',dy,'dh',dh1,dh2,'g',g,gb)
# numeric check
eps=1e-6
for i in range(6):
    w2=w[:];w2[i]+=eps; print('num',i,round((fwd(w2,b)[5]-L)/eps,4))
lr=.01; wn=[round(a-lr*c,4) for a,c in zip(w,g)]; bn=[round(a-lr*c,4) for a,c in zip(b,gb)]
print('new',wn,bn,fwd(wn,bn))
# GD 1-D
for lr in (0.1,0.01,0.3,1.05):
    ww=0;o=[0]
    for i in range(10): ww=ww-lr*2*(ww-3); o.append(round(ww,3))
    print(lr,o,[round((a-3)**2,2) for a in o])
# lora
d,r=4096,8; print(d*d,2*d*r,2*d*r/d/d*100, d*d/(2*d*r))
q=8*(4096+4096);v=8*(4096+1024);print(q,v,(q+v)*32,(q+v)*32/8030261248*100,(q+v)*32/(8030261248+(q+v)*32)*100)
print('8B GB',8.03e9*2/1e9,8.03e9*.5/1e9)
B=np.array([[1],[0],[2],[-1]]);A=np.array([[.5,0,-1,2]]);print(B@A)
# polyfit
rng=np.random.default_rng(7)
f=lambda x:np.sin(2*np.pi*x)
best=None
for seed in range(60):
    rng=np.random.default_rng(seed)
    xt=np.linspace(0.03,0.97,10); yt=f(xt)+rng.normal(0,.22,10)
    xv=np.array([.1,.24,.38,.55,.69,.83,.92]); yv=f(xv)+rng.normal(0,.22,7)
    res={}
    for deg in (1,3,9):
        c=np.polyfit(xt,yt,deg); res[deg]=(c,np.mean((np.polyval(c,xt)-yt)**2),np.mean((np.polyval(c,xv)-yv)**2))
    xs=np.linspace(0.03,.97,95); m=np.abs(np.polyval(res[9][0],xs)).max()
    if 1.6<m<2.3 and res[3][2]<0.08 and res[9][2]>0.25:
        print(seed,m,[(d,round(a,4),round(bb,4)) for d,(c,a,bb) in res.items()]); best=(seed,xt,yt,xv,yv,res);break
seed,xt,yt,xv,yv,res=best
xs=np.linspace(0.03,.97,95)
out=dict(xt=[round(a,3) for a in xt],yt=[round(a,3) for a in yt],xv=[round(a,3) for a in xv],yv=[round(a,3) for a in yv],
 xs0=0.03,xs1=0.97,c1=[round(a,3) for a in np.polyval(res[1][0],xs)],c3=[round(a,3) for a in np.polyval(res[3][0],xs)],c9=[round(a,3) for a in np.polyval(res[9][0],xs)])
print(json.dumps(out,separators=(',',':')))
# loss curves
e=np.arange(0,41); tr=0.12+2.3*np.exp(-e/7); va=0.42+2.1*np.exp(-e/6)+0.0011*e**2
print(e[va.argmin()],va.min().round(3),tr[va.argmin()].round(3),va[40].round(3),tr[40].round(3))
