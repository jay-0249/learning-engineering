/* 10 tasks × 3 tries; 21 of 30 ticks (p = 0.7); every row has 7 ticks */
const GR=[[1,0,1,1,1,1,0,1,1,0],[1,1,0,1,1,0,1,1,1,0],[1,1,1,1,0,1,0,1,0,1]];
function grid(L,rows,t,mode){const D=L.w,x0=D?150:60,dx=D?76:30,y0=D?120:74,dy=D?72:34,r=D?26:11;
  for(let k=0;k<10;k++)txt(svg,x0+k*dx,y0-r-(D?12:8),String(k+1),L.fs,'t-muted','middle',400);
  txt(svg,x0-r-(D?16:8),y0-r-(D?12:8),'task',L.fs,'t-muted','end',400);
  for(let j=0;j<rows;j++){txt(svg,x0-r-(D?16:8),y0+j*dy+5,'try '+(j+1),L.fs,'t-muted','end');
   for(let k=0;k<10;k++){const a=M.seg(t,(j*10+k)*.012,(j*10+k)*.012+.15),ok=GR[j][k],g=G(a);
    M.el('circle',{cx:x0+k*dx,cy:y0+j*dy,r,style:`fill:${V(ok?'olive-soft':'surface')};stroke:${V(ok?'olive':'mid')};stroke-width:1.5`},g);tick(g,x0+k*dx,y0+j*dy,r,ok);}}
  if(!mode)return;const yv=y0+rows*dy+(D?8:6),g=G(M.seg(t,.5,.75));let n=0;
  M.el('line',{x1:x0-r,y1:yv-dy/2-(D?4:3),x2:x0+9*dx+r,y2:yv-dy/2-(D?4:3),style:`stroke:${V('line')};stroke-width:1.5`},g);
  txt(g,x0-r-(D?16:8),yv+5,mode==='any'?(D?'any ✓ ?':'any?'):(D?'all ✓ ?':'all?'),L.fs,'t-ink','end',600);
  for(let k=0;k<10;k++){const s=GR[0][k]+GR[1][k]+GR[2][k],ok=mode==='any'?s>0:s===3,c=mode==='any'?'sky':'clay';n+=ok;
   box(g,x0+k*dx-r,yv-r,2*r,2*r,ok?V(c+'-soft'):V('surface'),ok?V(c):V('mid'),D?8:4,ok?2.5:1.5);tick(g,x0+k*dx,yv,r,ok,ok?c:'mid');}
  txt(g,D?964:348,D?yv+8:yv+r+18,n+' of 10',D?20:13.5,'t-ink','end',600);}
function chart(L,t){const D=L.w,x0=D?100:44,x1=D?690:338,y0=D?470:262,y1=D?110:74,pad=D?50:34,X=k=>x0+pad+(x1-x0-pad)*(k-1)/7,Y=v=>y0-(y0-y1)*v,p=.7,N=1+7*t;
  [0,.25,.5,.75,1].forEach(v=>{M.el('line',{x1:x0,y1:Y(v),x2:x1,y2:Y(v),style:`stroke:${V('line')};stroke-width:1`},svg);txt(svg,x0-(D?14:8),Y(v)+5,(v*100)+'%',L.fs,'t-muted','end',400);});
  for(let k=1;k<=8;k++)txt(svg,X(k),y0+(D?24:18),String(k),L.fs,'t-muted','middle',400);txt(svg,(x0+x1)/2,y0+(D?50:36),'k = number of tries',L.fs,'t-muted');
  [[k=>1-Math.pow(1-p,k),'sky',-1],[k=>Math.pow(p,k),'clay',1]].forEach(s=>{let pts=[];for(let k=1;k<=N+1e-9;k+=.1)pts.push(X(k).toFixed(1)+','+Y(s[0](k)).toFixed(1));
   M.el('polyline',{points:pts.join(' '),style:`fill:none;stroke:${V(s[1])};stroke-width:${D?3.5:2.5};stroke-linecap:round;stroke-linejoin:round`},svg);
   for(let k=1;k<=Math.floor(N+1e-9);k++){const v=s[0](k);M.el('circle',{cx:X(k),cy:Y(v),r:D?5.5:3.5,style:`fill:${V(s[1])}`},svg);
    if(k===1){if(s[2]<0)txt(svg,X(1)-(D?10:6),Y(v)+5,'70%',L.fs,'t-ink','end',600);continue;}
    if(s[2]<0&&!(k===2||k===3||k===8))continue;if(!D&&s[2]>0&&k%2===1&&k>3)continue;
    const lab=s[2]<0?(k===8?'99.99%':k===3?'97.3%':'91%'):(v*100<10?(v*100).toFixed(1):Math.round(v*100))+'%';
    txt(svg,X(k)+(k===8?(D?0:2):0),Y(v)+(s[2]<0||k===8?(D?-14:-9):(D?28:20)),lab,L.fs,s[1],k===8?'end':'middle',600);}});}
function trio(L,t,o){const D=L.w,g1=G(M.seg(t,0,.15));
  if(D){card(g1,40,225,200,100,'sky',o.src,16,{bold:1,sub:'t-muted',lh:26});
   o.items.forEach((it,k)=>{const y=100+k*125;arrow(svg,244,275,324,y+45,'mid',M.seg(t,.1+k*.1,.3+k*.1));card(G(M.seg(t,.25+k*.1,.45+k*.1)),330,y,280,90,it[2],[it[0],it[1]],16,{bold:1,sub:'t-muted',lh:26});
    if(o.arr(k))arrow(svg,614,y+45,694,275,it[2]==='n'?'mid':it[2],M.seg(t,.55,.75));});
   card(G(M.seg(t,.7,.9)),700,205,265,140,o.col,o.res,16,{bold:1,lh:27});txt(G(M.seg(t,.8,1)),500,510,o.foot,17,'t-ink','middle',600);}
  else{card(g1,16,40,328,44,'sky',[o.src.join(' ')],13,{bold:1});
   o.items.forEach((it,k)=>{const x=16+k*112;arrow(svg,x+52,88,x+52,104,'mid',M.seg(t,.1+k*.1,.3+k*.1),1.5);card(G(M.seg(t,.25+k*.1,.45+k*.1)),x,108,104,76,it[2],it[3],12.5,{bold:1,sub:'t-muted',lh:19});
    if(o.arr(k))arrow(svg,x+52,188,x+52,212,it[2]==='n'?'mid':it[2],M.seg(t,.55,.75),1.5);});
   card(G(M.seg(t,.7,.9)),16,216,328,100,o.col,o.res,14,{bold:1,lh:25});lines(G(M.seg(t,.8,1)),180,362,o.footP,14.5,22,'t-ink','middle',600);}}
const steps=[
{title:'One try: it works 7 times out of 10',body:'Give an AI system the same kind of task ten times. Suppose it gets seven right. Its success rate on a single try is <b>p = 0.7</b>. So far, so simple. The interesting question is what happens when it gets <b>several tries</b>, which we will call <b>k</b> tries.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'One try per task: 7 of 10 succeed','One try each: 7 of 10 succeed');grid(L,1,t);const g=G(M.seg(t,.5,.9));
  if(D){txt(g,500,280,'p = 7 ÷ 10 = 0.7',34,'t-ink','middle',600);txt(g,500,330,'the chance that a single try succeeds',17,'t-muted');
   card(g,150,390,330,100,'sky',['Lenient view: pass@k','“did at least one of k tries work?”'],16,{bold:1,lh:28});card(g,520,390,330,100,'clay',['Strict view: pass^k','“did every one of k tries work?”'],16,{bold:1,lh:28});}
  else{txt(g,180,150,'p = 7 ÷ 10 = 0.7',24,'t-ink','middle',600);txt(g,180,178,'chance that a single try succeeds',12.5,'t-muted');
   card(g,16,220,328,90,'sky',['Lenient view: pass@k','“did at least one of k tries work?”'],13.5,{bold:1,lh:26});card(g,16,330,328,90,'clay',['Strict view: pass^k','“did every one of k tries work?”'],13.5,{bold:1,lh:26});}}},
{title:'pass@k: at least one try works',body:'Now give every task <b>three tries</b>. <b>pass@k</b> (“pass at k”) counts a task as solved if <b>any</b> try succeeds, like a student allowed three attempts. The only way to fail is for all three to fail: 0.3 × 0.3 × 0.3 = 0.027. So pass@3 = 1 − 0.027 = <b>97.3%</b>. More tries can only help.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'pass@3: is there at least one ✓ in the column?','pass@3: any ✓ in the column?');grid(L,3,t,'any');const g=G(M.seg(t,.7,1));
  if(D){rich(g,500,462,['pass@3 = 1 − (1 − 0.7)',{sup:'3'},' = 1 − 0.027 = 0.973'],24,'t-ink','middle',600);txt(g,500,502,'It fails only if all three tries fail: 0.3 × 0.3 × 0.3 = 0.027',16,'t-muted');}
  else{txt(g,180,268,'pass@3',15,'sky','middle',600);rich(g,180,300,['1 − (1 − 0.7)',{sup:'3'},' = 0.973'],20,'t-ink','middle',600);lines(g,180,340,['It fails only if all three tries fail:','0.3 × 0.3 × 0.3 = 0.027'],13,20,'t-muted');
   card(g,16,392,328,62,'sky',['General rule','pass@k = 1 − (1 − p)ᵏ'],14,{bold:1,lh:24});}}},
{title:'pass^k: every try works',body:'Same grid, stricter question. <b>pass^k</b> (“pass to the power k”) counts a task as solved only if <b>all</b> k tries succeed, like a lift that must work every single time you step in. All three must go right: 0.7 × 0.7 × 0.7 = <b>34.3%</b>. More tries can only hurt.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'pass^3: is every try in the column a ✓?','pass^3: all ✓ in the column?');grid(L,3,t,'all');const g=G(M.seg(t,.7,1));
  if(D){rich(g,500,462,['pass^3 = 0.7',{sup:'3'},' = 0.7 × 0.7 × 0.7 = 0.343'],24,'t-ink','middle',600);txt(g,500,502,'The very same results: 10 of 10 by the lenient count, 3 of 10 by the strict one',16,'t-muted');}
  else{txt(g,180,268,'pass^3',15,'clay','middle',600);rich(g,180,300,['0.7',{sup:'3'},' = 0.343'],20,'t-ink','middle',600);lines(g,180,340,['Same results: 10 of 10 by the lenient','count, 3 of 10 by the strict one'],13,20,'t-muted');
   card(g,16,392,328,62,'clay',['General rule','pass^k = pᵏ'],14,{bold:1,lh:24});}}},
{title:'The two curves pull apart',body:'Plot both for k = 1 to 8 with p = 0.7. They start together at 70%, then <b>diverge</b>. By eight tries, pass@8 is <b>99.99%</b> while pass^8 is <b>5.8%</b>. The same system looks nearly perfect or nearly useless depending on which question you ask.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Same system (p = 0.7), two very different stories','p = 0.7: two different stories');chart(L,M.seg(t,0,.75));const g=G(M.seg(t,.7,1));
  if(D){card(g,725,120,245,150,'sky',['pass@8','99.99%','at least one of 8 works'],16,{bold:1,lh:32});card(g,725,300,245,150,'clay',['pass^8','5.8%','all 8 work'],16,{bold:1,lh:32});}
  else{card(g,16,318,158,120,'sky',['pass@8','99.99%','one of 8 works'],13.5,{bold:1,lh:28});card(g,186,318,158,120,'clay',['pass^8','5.8%','all 8 work'],13.5,{bold:1,lh:28});}}},
{title:'Code with tests: pass@k is the fair measure',body:'When you can <b>check</b> each attempt automatically, retries are cheap and safe. Ask a model for three versions of a function, run the tests on each, and keep one that passes. Nobody ever sees the failures, so the chance that <b>at least one</b> works, pass@k, is what matters.',
 draw(svg,t){const L=lay();heading(L,'Best of k: you only need one winner','Best of k: one winner is enough');
  trio(L,t,{src:['Coding task','+ automatic tests'],items:[['Attempt 1','tests fail','n',['Attempt 1','tests fail']],['Attempt 2','tests pass','olive',['Attempt 2','tests pass']],['Attempt 3','tests pass','olive',['Attempt 3','tests pass']]],arr:k=>k===1,col:'olive',
   res:['Keep attempt 2','failures are thrown away','pass@3 = 97.3%'],foot:'A checker makes retries free → judge by pass@k',footP:['A checker makes retries free','→ judge by pass@k']});}},
{title:'Customer-facing agent: pass^k is what counts',body:'A support agent handling refunds gets <b>one go per customer</b>, and nothing checks its work before the customer sees it. Three customers with the same request are three separate chances to get it wrong. What matters is <b>consistency</b>: the chance that every one is handled correctly, pass^k.',
 draw(svg,t){const L=lay();heading(L,'Every customer counts: all must go right','Every customer must go right');
  trio(L,t,{src:['Same request','from 3 customers'],items:[['Customer 1','refund correct','olive',['Customer 1','refund','correct']],['Customer 2','refund correct','olive',['Customer 2','refund','correct']],['Customer 3','wrong amount refunded','amber',['Customer 3','wrong','amount']]],arr:k=>true,col:'clay',
   res:['All three right?','only 34.3% of the time','pass^3 = 0.343'],foot:'No checker, no second chance → judge by pass^k',footP:['No checker, no second chance','→ judge by pass^k']});}},
{title:'Consistency demands a very high p',body:'To be right <b>every</b> time across eight customers, a 70% system manages it under 6% of the time. Even a 90% system does it only <b>43%</b> of the time. You need about <b>99%</b> per try to reach 92%. Reliable products are built on very high single-try success, plus checks that catch the slips.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'pass^8: chance that all 8 tries succeed','pass^8: all 8 tries succeed');const R=[['p = 0.70',5.8,'mid'],['p = 0.90',43.0,'amber'],['p = 0.99',92.3,'olive'],['p = 0.999',99.2,'olive']];
  const x0=D?170:16,mw=D?640:250,y0=D?112:74,gap=D?94:84,h=D?40:30;
  R.forEach((r,k)=>{const y=y0+k*gap,p=M.seg(t,k*.15,k*.15+.5),bw=Math.max(6,mw*r[1]/100*p);
   if(D)txt(svg,x0-16,y+h/2+6,r[0],17,'t-ink','end',600);else txt(svg,x0,y-9,r[0]+' per try',13,'t-muted','start',500);
   M.el('rect',{x:x0,y,width:mw,height:h,rx:8,style:`fill:${V('line')}`},svg);M.el('rect',{x:x0,y,width:bw,height:h,rx:8,style:`fill:${V(r[2])}`},svg);
   txt(svg,D?x0+mw+16:x0+mw+10,y+h/2+6,(r[1]*p).toFixed(1)+'%',D?19:15,'t-ink','start',600);});
  if(D)txt(G(M.seg(t,.8,1)),500,515,'Going from 90% to 99% per try more than doubles how often all eight go right.',16,'t-muted');
  else lines(G(M.seg(t,.8,1)),180,416,['From 90% to 99% per try more than','doubles how often all eight go right.'],13.5,20,'t-muted');}}
];
