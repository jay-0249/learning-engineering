const K='var(--clay)',OL='var(--olive)',MU='var(--muted)',SK='var(--sky)',AM='var(--amber)';
const f=w=>(w-3)*(w-3), df=w=>2*(w-3);
function traj(lr,n,w=0){const o=[w];for(let i=0;i<n;i++){w=w-lr*df(w);o.push(w);}return o;}
/* 1-D plot: returns mappers. b = box {x,y,w,h}, wr=[w0,w1], lmax */
function plot1(b,wr,lmax,o={}){const X=w=>b.x+(w-wr[0])/(wr[1]-wr[0])*b.w,Y=l=>b.y+b.h-l/lmax*b.h;
 line(svg,b.x,b.y+b.h,b.x+b.w,b.y+b.h,'var(--mid)',1.5);
 const pts=[];const pr=o.pr===undefined?1:o.pr;for(let i=0;i<=80*pr;i++){const w=wr[0]+(wr[1]-wr[0])*i/80;if(f(w)<=lmax*1.02)pts.push([X(w),Y(f(w))]);}
 if(pts.length>1)path(svg,pts,'var(--ink)',o.sw||3);
 return {X,Y};}
function ball(m,w,r,col=K){M.el('circle',{cx:m.X(w),cy:m.Y(f(w)),r,style:`fill:${col};stroke:var(--surface);stroke-width:2`},svg);}
function readout(L,rows,op=1){const g=G(op);if(L.w){const x=690,w=280,y=120;box(g,x,y,w,56+rows.length*46,'var(--bg)','var(--line)');
  rows.forEach((r,k)=>{const yy=y+50+k*46;txt(g,x+20,yy,r[0],L.fs+1,{a:'start',c:'t-muted'});txt(g,x+w-20,yy,r[1],r[3]||20,{a:'end',w:600,c:r[2]});});}
 else{const n=rows.length,cw=(360-24)/n;rows.forEach((r,k)=>{const x=12+k*cw;box(g,x+3,318,cw-6,58,'var(--bg)','var(--line)',8);txt(g,x+cw/2,338,r[0],12.5,{c:'t-muted'});txt(g,x+cw/2,362,r[1],16,{w:600,c:r[2]});});}}
function frame1(L){return L.w?{x:70,y:90,w:570,h:330}:{x:24,y:56,w:312,h:220};}
function axes1(L,b,m){txt(svg,b.x+b.w,b.y+b.h+(L.w?26:20),'weight w →',L.fs,{a:'end',c:'t-muted'});txt(svg,b.x,b.y-(L.w?8:6),'loss ↑',L.fs,{a:'start',c:'t-muted'});
 [0,3].forEach(w=>{line(svg,m.X(w),b.y+b.h,m.X(w),b.y+b.h+6,'var(--mid)',1.5);txt(svg,m.X(w),b.y+b.h+(L.w?26:20),String(w),L.fs,{c:'t-muted'});});}
function note(L,lines,t,a=.4,b=1){if(L.w)lines.forEach((s,k)=>txt(svg,500,486+k*30,s.t||s,s.size||(k?17:20),{c:s.c,w:s.w,op:M.seg(t,a+(b-a)*k/lines.length,a+(b-a)*(k+1)/lines.length)}));
 else lines.forEach((s,k)=>txt(svg,180,404+k*24,s.t||s,s.size||14,{c:s.c,w:s.w,op:M.seg(t,a+(b-a)*k/lines.length,a+(b-a)*(k+1)/lines.length)}));}
/* 2-D bowl L = a² + 4b² */
const f2=(a,b)=>a*a+4*b*b;
function geo2(L){return L.w?{cx:368,cy:300,s:57}:{cx:180,cy:168,s:28};}
function contours(L,op=1){const g=geo2(L),gg=G(op);[36,25,16,9,4,1].forEach((c,i)=>{const r=Math.sqrt(c);M.el('ellipse',{cx:g.cx,cy:g.cy,rx:r*g.s,ry:r*g.s/2,style:`fill:var(--sky-soft);fill-opacity:${.25+i*.1};stroke:var(--sky);stroke-width:1.3`},gg);});
 M.el('circle',{cx:g.cx,cy:g.cy,r:L.w?6:4.5,style:'fill:var(--olive)'},gg);
 txt(gg,g.cx+6*g.s,g.cy+3*g.s+(L.w?22:16),'weight 1 →',L.fs,{a:'end',c:'t-muted'});txt(gg,g.cx-6*g.s,g.cy-3*g.s-(L.w?10:6),'weight 2 ↑',L.fs,{a:'start',c:'t-muted'});return g;}
function drawPath(L,pts,pr,col,sw=2.5,dotR){const g=geo2(L),n=(pts.length-1)*pr,k=Math.floor(n),fr=n-k;const P=q=>[g.cx+q[0]*g.s,g.cy-q[1]*g.s];
 const out=pts.slice(0,k+1).map(P);let head=out[out.length-1];if(k<pts.length-1&&fr>0){const a=pts[k],b=pts[k+1];head=P([M.lerp(a[0],b[0],fr),M.lerp(a[1],b[1],fr)]);out.push(head);}
 if(out.length>1)path(svg,out,col,sw);if(dotR!==0){pts.slice(0,k+1).forEach(q=>{const c=P(q);M.el('circle',{cx:c[0],cy:c[1],r:L.w?3.5:2.5,style:`fill:${col}`},svg);});
  M.el('circle',{cx:head[0],cy:head[1],r:L.w?9:6.5,style:`fill:${col};stroke:var(--surface);stroke-width:2`},svg);}}
const START=[-4.5,2];
function gd2(lr,n){let a=START[0],b=START[1];const o=[[a,b]];for(let i=0;i<n;i++){a-=lr*2*a;b-=lr*8*b;o.push([a,b]);}return o;}
function sgd2(lr,n,sig){let a=START[0],b=START[1],s=12345;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;},nz=()=>(rnd()+rnd()+rnd()+rnd()-2)*1.73; // ≈ unit normal
 const o=[[a,b]];for(let i=0;i<n;i++){a-=lr*(2*a+sig*nz());b-=lr*(8*b+sig*nz());o.push([a,b]);}return o;}
function adam2(lr,n){let a=START[0],b=START[1],m=[0,0],v=[0,0];const b1=.9,b2=.999,o=[[a,b]];for(let i=1;i<=n;i++){const g=[2*a,8*b];for(let j=0;j<2;j++){m[j]=b1*m[j]+(1-b1)*g[j];v[j]=b2*v[j]+(1-b2)*g[j]*g[j];}
  const st=j=>lr*(m[j]/(1-Math.pow(b1,i)))/(Math.sqrt(v[j]/(1-Math.pow(b2,i)))+1e-8);a-=st(0);b-=st(1);o.push([a,b]);}return o;}
function panel2(L,title,lines,t,a=.3){if(L.w){const x=735;txt(svg,x,150,title,19,{a:'start',w:600,op:M.seg(t,a,a+.2)});lines.forEach((s,k)=>txt(svg,x,196+k*34,s.t||s,s.size||16,{a:'start',c:s.c||'t-muted',w:s.w,op:M.seg(t,a+.1+k*.08,a+.3+k*.08)}));}
 else{txt(svg,180,326,title,15,{w:600,op:M.seg(t,a,a+.2)});lines.forEach((s,k)=>txt(svg,180,356+k*27,s.t||s,13.5,{c:s.c||'t-muted',w:s.w,op:M.seg(t,a+.1+k*.08,a+.3+k*.08)}));}}
const T10=traj(.1,10);
const steps=[
{title:'The loss is a landscape',body:'Take one weight and try every value: each gives a different <b>loss</b> (how wrong the model is). Plot them and you get a curve. Training starts at a random spot, here <b>w = 0</b> with loss 9, and must find the bottom of the valley at w = 3 without being able to see the whole curve.',
 draw(svg,t){const L=base();heading(L,L.w?'Loss for every value of one weight':'Loss for each value of a weight');const b=frame1(L),m=plot1(b,[-1.2,7.2],17,{pr:M.seg(t,0,.6)});axes1(L,b,m);
  const g=G(M.seg(t,.5,.8));M.el('circle',{cx:m.X(3),cy:m.Y(0),r:L.w?6:4.5,style:'fill:var(--olive)'},g);txt(g,m.X(3),m.Y(L.w?2.2:3.2),'lowest loss',L.fs,{c:OL,w:600});
  if(t>.55){ball(m,0,L.w?13:10);txt(svg,m.X(0)+(L.w?22:16),m.Y(9)+5,'we start here',L.fs,{a:'start',w:600,c:K,op:M.seg(t,.6,.9)});}
  readout(L,[['weight w','0.00'],['loss','9.00',K]],M.seg(t,.6,.9));
  note(L,L.w?['The model cannot see the curve. It only knows the loss where it stands.',{t:'Example curve: loss = (w − 3)²',c:'t-muted'}]:['It cannot see the whole curve,','only the loss where it stands.',{t:'Example: loss = (w − 3)²',c:'t-muted'}],t,.6,1);}},
{title:'The slope says which way is down',body:'The model can measure one thing where it stands: the <b>gradient</b>, which is simply the slope of the curve under the ball (computed by backpropagation). At w = 0 the slope is 2 × (0 − 3) = <b>−6</b>: the curve falls steeply to the right. So the rule is simple: move <b>against</b> the slope. Negative slope → increase w.',
 draw(svg,t){const L=base();heading(L,L.w?'Gradient = slope under the ball':'Gradient = slope under the ball');const b=frame1(L),m=plot1(b,[-1.2,7.2],17);axes1(L,b,m);
  const p=M.seg(t,0,.4),d=.9*p;line(svg,m.X(-d),m.Y(9+6*d),m.X(d),m.Y(9-6*d),AM,L.w?4:3);ball(m,0,L.w?13:10);
  const q=M.seg(t,.4,.75);if(q>0)arrow(svg,m.X(.45),m.Y(11.5),m.X(.45+1.8*q),m.Y(11.5),OL,L.w?4:3);txt(svg,m.X(1.4),m.Y(11.5)-(L.w?14:10),'downhill',L.fs,{c:OL,w:600,op:q});
  readout(L,[['weight w','0.00'],['loss','9.00'],['slope',num(-6*M.seg(t,.1,.5),0),AM]]);
  note(L,L.w?[[['slope = 2 × (w − 3) = 2 × (0 − 3) = '],['−6',AM,600]],{t:'negative slope → loss falls as w grows → move w up',c:'t-muted'}]:[[['slope = 2 × (0 − 3) = '],['−6',AM,600]],{t:'negative → loss falls as w grows',c:'t-muted'},{t:'so move w up',w:600}],t,.4,1);}},
{title:'Step, re-measure, repeat',body:'<b>Gradient descent</b>: new w = w − <b>learning rate</b> × slope. With a learning rate of 0.1 the first step is 0 − 0.1 × (−6) = <b>0.6</b>. Then measure the slope again and step again. Steps shrink by themselves as the curve flattens: after 10 steps w = 2.68 and the loss has fallen from 9 to <b>0.10</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'new w = w − learning rate × slope':'w ← w − rate × slope');const b=frame1(L),m=plot1(b,[-1.2,7.2],17);axes1(L,b,m);
  const n=10*M.seg(t,.05,.95),k=Math.floor(n),fr=n-k,w=k>=10?T10[10]:M.lerp(T10[k],T10[k+1],M.ease(fr));
  for(let i=0;i<=Math.min(k,10);i++)M.el('circle',{cx:m.X(T10[i]),cy:m.Y(f(T10[i])),r:L.w?5:4,style:'fill:var(--clay);opacity:.45'},svg);
  M.el('circle',{cx:m.X(3),cy:m.Y(0),r:L.w?6:4.5,style:'fill:var(--olive)'},svg);ball(m,w,L.w?13:10);
  readout(L,[['step',String(Math.min(k,10))],['weight w',num(w,2)],['loss',num(f(w),2),K],['slope',num(df(w),2),AM]]);
  note(L,L.w?[[['learning rate 0.1 · first step: 0 − 0.1 × '],['(−6)',AM,600],[' = '],['0.6',K,600]],{t:'flatter slope → smaller step: the ball slows down as it nears the bottom',c:'t-muted'}]:[[['first step: 0 − 0.1 × '],['(−6)',AM,600],[' = '],['0.6',K,600]],{t:'flatter slope → smaller step',c:'t-muted'}],t,0,.4);}},
{title:'The learning rate: too small, right, too big',body:'Same curve, same start, 8 steps each. <b>Too small</b> (0.01): barely moves, loss still 6.5. <b>About right</b> (0.3): at the bottom in a handful of steps. <b>Too big</b> (1.05): every step overshoots the valley and lands higher on the other side; the loss <b>grows</b> from 9 to 41. This is “divergence”.',
 draw(svg,t){const L=base();heading(L,L.w?'Same start, 8 steps, three learning rates':'8 steps, three learning rates');
  const cfg=[[.01,'too small','0.01',MU],[.3,'about right','0.3',OL],[1.05,'too big','1.05',K]];
  cfg.forEach((c,i)=>{const b=L.w?{x:40+i*320,y:130,w:280,h:290}:{x:118,y:50+i*142,w:226,h:112};const m=plot1(b,[-4.2,10.2],50,{sw:2.2});
   const tr=traj(c[0],8),n=8*M.seg(t,.05,.9),k=Math.floor(n),fr=n-k;const pts=tr.slice(0,k+1).map(w=>[m.X(w),m.Y(f(w))]);const w=k>=8?tr[8]:M.lerp(tr[k],tr[k+1],fr);pts.push([m.X(w),m.Y(f(w))]);
   path(svg,pts,c[3]===MU?'var(--mid)':c[3],2);tr.slice(0,k+1).forEach(w=>M.el('circle',{cx:m.X(w),cy:m.Y(f(w)),r:L.w?4:3,style:`fill:${c[3]===MU?'var(--mid)':c[3]}`},svg));
   M.el('circle',{cx:m.X(w),cy:m.Y(f(w)),r:L.w?10:7,style:`fill:${c[3]===MU?'var(--mid)':c[3]};stroke:var(--surface);stroke-width:2`},svg);
   const lo=num(f(tr[Math.min(k,8)]),f(tr[Math.min(k,8)])<10?2:1);
   if(L.w){txt(svg,b.x+b.w/2,b.y-22,[[c[1]+' · ',c[3]===MU?'':c[3],600],['rate '+c[2]]],18);txt(svg,b.x+b.w/2,b.y+b.h+34,[['loss after '+Math.min(k,8)+' steps: ',MU],[lo,c[3]===MU?'':c[3],600]],17);}
   else{txt(svg,14,b.y+30,c[1],14,{a:'start',w:600,c:c[3]===MU?'t-ink':c[3]});txt(svg,14,b.y+52,'rate '+c[2],13,{a:'start',c:'t-muted'});txt(svg,14,b.y+82,'loss',12.5,{a:'start',c:'t-muted'});txt(svg,14,b.y+102,lo,16,{a:'start',w:600,c:c[3]===MU?'t-ink':c[3]});}});
  if(L.w)txt(svg,500,524,'Step size = learning rate × slope. The learning rate is the single most important training setting.',17,{c:'t-muted',op:M.seg(t,.6,1)});}},
{title:'Many weights: a landscape with valleys',body:'A real model has millions of weights, so the “curve” is a surface in millions of dimensions. With two weights we can draw it as a map: each ring joins points of <b>equal loss</b>, like height lines. The gradient points straight uphill, so each step goes straight downhill, and in a narrow valley the path <b>zigzags</b> from wall to wall.',
 draw(svg,t){const L=base();heading(L,L.w?'Two weights: loss drawn as a contour map':'Two weights: a contour map');contours(L,M.seg(t,0,.3));drawPath(L,gd2(.2,12),M.seg(t,.3,.95),K);
  panel2(L,'Seen from above',L.w?['Rings = equal loss','Olive dot = lowest loss','Each step goes straight','downhill from where it is.',{t:'Steep direction: it overshoots',c:K},{t:'and zigzags across the valley.',c:K}]:['Rings = equal loss, like height lines','Olive dot = lowest loss',{t:'Steep direction: overshoots, zigzags',c:K},'Gentle direction: slow, steady progress'],t);}},
{title:'Mini-batches: noisy but cheap steps (SGD)',body:'Computing the exact gradient needs the whole dataset. Instead, each step uses a small random handful of examples, a <b>mini-batch</b> (say 32). The gradient is only an estimate, so the path <b>wobbles</b>, but each step is thousands of times cheaper and the wobbles average out. This is <b>stochastic gradient descent</b> (SGD). One pass over all the data is an <b>epoch</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'SGD: estimate the slope from a small random batch':'SGD: slope from a small batch');contours(L);drawPath(L,gd2(.06,40),1,'var(--mid)',2,0);drawPath(L,sgd2(.06,40,5),M.seg(t,.1,.95),K,2.2);
  panel2(L,'Full data vs mini-batch',L.w?[{t:'— grey: exact gradient',c:'t-muted'},{t:'— clay: mini-batch gradient',c:K},'Each step sees ~32 examples,','not millions.','Noisy, but it gets to the','same valley far sooner.']:[{t:'grey: exact gradient (all the data)',c:'t-muted'},{t:'clay: mini-batch of ~32 examples',c:K},'Noisy, but far cheaper per step','and it reaches the same valley'],t,.1);}},
{title:'Smarter steps: momentum and Adam',body:'Modern optimisers fix the zigzag. <b>Momentum</b> keeps a running average of recent gradients, so side-to-side wobbles cancel while steady progress builds up. <b>Adam</b> adds a separate step size for every weight, scaled by how large its gradients have been. Adam (as AdamW) is the default for training LLMs.',
 draw(svg,t){const L=base();heading(L,L.w?'Adam: momentum + a step size per weight':'Adam: momentum + per-weight steps');contours(L);drawPath(L,gd2(.2,12),1,'var(--mid)',2,0);drawPath(L,adam2(.45,30),M.seg(t,.1,.95),OL,2.5);
  panel2(L,'Plain descent vs Adam',L.w?[{t:'— grey: plain gradient descent',c:'t-muted'},{t:'— olive: Adam',c:OL},'Adam averages recent','gradients (momentum) and','gives each weight its own','step size.']:[{t:'grey: plain gradient descent',c:'t-muted'},{t:'olive: Adam, same start',c:OL},'Averages recent gradients (momentum)','and gives each weight its own step size'],t,.1);}}
];
M.player({svg,steps,stepMs:3800});M.flips();
