/* The shared tiny network: 2 inputs → 2 hidden (ReLU) → 1 output. Verified in python. */
const NAMES=['w₁','w₂','w₃','w₄','w₅','w₆'];
function geo(L){return L.w?{r:36,inn:[[105,165],[105,365]],hid:[[400,165],[400,365]],out:[680,265],fr:.3,fo:.42,eq:[482,524],lw:92,lh:26}
 :{r:25,inn:[[36,96],[36,236]],hid:[[168,96],[168,236]],out:[296,166],fr:.38,fo:.64,eq:[322,352,382,412,442,470],lw:50,lh:20};}
function edges(g){return [[g.inn[0],g.hid[0]],[g.inn[1],g.hid[0]],[g.inn[0],g.hid[1]],[g.inn[1],g.hid[1]],[g.hid[0],g.out],[g.hid[1],g.out]];}
/* o: vals{x1,x2,h1,h2,y}, hi:[edge idx], el(i)->rich text, bias:[rich,rich,rich], badge:{h1,h2,y}, nodeHi:[names], eop: edge opacity */
function net(L,o={}){const g=geo(L),E=edges(g),hi=o.hi||[],v=o.vals||{},p=o.parent||svg;
 E.forEach((e,i)=>{const on=hi.includes(i);line(p,e[0][0],e[0][1],e[1][0],e[1][1],on?'var(--clay)':'var(--mid)',on?3:1.6);});
 E.forEach((e,i)=>{const f=i<4?(o.fr||g.fr):g.fo,x=M.lerp(e[0][0],e[1][0],f),y=M.lerp(e[0][1],e[1][1],f);const lab=o.el?o.el(i):[[NAMES[i]+' ','var(--muted)'],[num(W0[i]),null,600]];
  const w=o.lw||g.lw;M.el('rect',{x:x-w/2,y:y-g.lh/2,width:w,height:g.lh,rx:6,style:'fill:var(--surface)'},p);txt(p,x,y+L.fs*.36,lab,L.fs);});
 const nodes=[['x1','x₁',g.inn[0],'sky'],['x2','x₂',g.inn[1],'sky'],['h1','h₁',g.hid[0],'amber'],['h2','h₂',g.hid[1],'amber'],['y','ŷ',g.out,'olive']];
 nodes.forEach(n=>{const [k,nm,c,col]=n,on=(o.nodeHi||[]).includes(k);
  M.el('circle',{cx:c[0],cy:c[1],r:g.r,style:`fill:var(--${col}-soft);stroke:var(--${on?'clay':col});stroke-width:${on?3.5:2}`},p);
  txt(p,c[0],c[1]-g.r-(L.w?10:7),nm,L.fs,{c:'t-muted'});
  const val=v[k];txt(p,c[0],c[1]+(L.f+2)*.36,val===undefined?'?':val,L.f+2,{w:600,c:val===undefined?'t-muted':'t-ink'});});
 const bl=o.bias||[[['b₁ ','var(--muted)'],[sg(B0[0]),null,600]],[['b₂ ','var(--muted)'],[sg(B0[1]),null,600]],[['b₃ ','var(--muted)'],[sg(B0[2]),null,600]]];
 [g.hid[0],g.hid[1],g.out].forEach((c,i)=>txt(p,c[0]+(i===2&&!L.w?14:0),c[1]+g.r+(L.w?22:17),bl[i],L.fs));
 if(o.badge)for(const k in o.badge){const n=nodes.find(q=>q[0]===k),c=n[2],b=o.badge[k],bw=L.w?64:38,bh=L.w?28:22,bx=c[0]+g.r*.55,by=c[1]-g.r-bh*.55;
  const gg=G(b.op===undefined?1:b.op,p);box(gg,bx,by,bw,bh,'var(--clay)','var(--clay)',bh/2);txt(gg,bx+bw/2,by+bh/2+L.fs*.36,b.t,L.fs,{c:'var(--surface)',w:600});}
 return g;}
function dots(L,idx,pr,rev,col='var(--clay)'){const g=geo(L),E=edges(g);if(pr<=0||pr>=1)return;idx.forEach(i=>{const e=E[i],a=rev?e[1]:e[0],b=rev?e[0]:e[1];
 M.el('circle',{cx:M.lerp(a[0],b[0],pr),cy:M.lerp(a[1],b[1],pr),r:L.w?8:6,style:`fill:${col}`},svg);});}
function eqs(L,lines,t,from=0,to=1){const g=geo(L);lines.forEach((s,k)=>{const n=lines.length,op=M.seg(t,from+(to-from)*k/n,from+(to-from)*(k+1)/n);
 txt(svg,L.W/2,g.eq[k],s.t||s,s.size||(L.w?(k?19:21):(14)),{op,w:s.w||500,c:s.c});});}

function side(L,title,lines,op=1){if(!L.w)return;const x=795,w=185,y=120,h=58+lines.length*32,g=G(op);box(g,x,y,w,h,'var(--bg)','var(--line)');txt(g,x+16,y+30,title,L.fs,{a:'start',c:'t-muted',w:600});
 lines.forEach((s,k)=>{const yy=y+62+k*32;if(s.dot){M.el('circle',{cx:x+24,cy:yy-5,r:8,style:`fill:var(--${s.dot}-soft);stroke:var(--${s.dot});stroke-width:2`},g);txt(g,x+42,yy,s.t,L.fs+1,{a:'start'});}else txt(g,x+16,yy,s.t||s,L.fs+1,{a:'start',c:s.c});});}
