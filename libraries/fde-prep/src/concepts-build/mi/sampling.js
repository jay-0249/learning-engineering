const WD=['mat','sofa','floor','roof','moon'],LG=[4,3,2,1,0],EXV=['54.60','20.09','7.39','2.72','1.00'],COL=['clay','sky','olive','amber','mid'];
const P1=[.636,.234,.086,.032,.012],P02=[.993,.007,0,0,0],P15=[.505,.259,.133,.068,.035];
const pc=v=>(v*100).toFixed(1)+'%';
function prompt(L){if(L.w){txt(svg,470,96,'The cat sat on the',24,'t-ink','end',500);box(svg,484,66,110,44,'none','clay',10,2,'6 5');txt(svg,539,97,'?',24,'clay','middle',600);}
 else{txt(svg,206,64,'The cat sat on the',16,'t-ink','end',500);box(svg,216,44,64,30,'none','clay',8,2,'5 4');txt(svg,248,65,'?',16,'clay','middle',600);}}
function bd(L){return L.w?{lx:300,x:320,mw:480,y:140,rh:64,h:40,f:19}:{lx:70,x:80,mw:200,y:96,rh:54,h:30,f:14.5};}
/* horizontal bars: fr = fraction of max width, lab = text after bar, op = row opacity, col = token colour name */
function bars(L,d,fr,lab,op,col){WD.forEach((w,k)=>{const y=d.y+k*d.rh,g=G(op?op[k]:1);txt(g,d.lx,y+d.h/2+d.f*.35,w,d.f,'t-ink','end',600);
  box(g,d.x,y,Math.max(3,fr[k]*d.mw),d.h,col?col[k]:COL[k],'none',7);txt(g,d.x+Math.max(3,fr[k]*d.mw)+10,y+d.h/2+d.f*.35,lab[k],d.f,'t-ink','start',600,true);});}
function foot(L,p,a,b){const g=G(p);if(L.w){txt(g,500,496,a,17,'t-ink','middle',500);if(b)txt(g,500,526,b,15.5,'t-muted','middle',400);}else{lines(g,180,L.fy||410,a,13,20,'t-ink','middle',500);}}
function cutStep(L,t,keep,NP,cutLab,cum){const d=bd(L);if(!L.w){d.y=64;d.rh=50;}else{d.y=84;d.rh=62;}const a=M.seg(t,.15,.35),b=M.seg(t,.4,.6),c=M.seg(t,.62,.92);
 const fr=P1.map((p,k)=>k<keep?M.lerp(p,NP[k],c):p),lab=P1.map((p,k)=>k<keep?pc(M.lerp(p,NP[k],c)):(b>.5?'0%':pc(p))),op=P1.map((p,k)=>k<keep?1:1-b*.7);
 bars(L,d,fr,lab,op,P1.map((p,k)=>k<keep?COL[k]:'mid'));
 const ly=d.y+keep*d.rh-(d.rh-d.h)/2,g=G(a);ln(g,L.w?200:16,ly,L.w?(cum?960:800):344,ly,'amber',2.5,1,'7 6');txt(g,L.w?(cum?860:800):(cum?290:344),ly+(L.w?22:17),L.w?cutLab[0]:cutLab[1],L.w?15:12.5,'amber','end',600);
 if(cum){const g2=G(M.seg(t,0,.2));txt(g2,L.w?950:344,d.y-(L.w?12:8),'running total',L.w?15:12.5,'t-muted','end');const CUM=[.636,.870,.957,.988,1];P1.forEach((p,k)=>{const s=CUM[k];const sh=M.seg(t,k*.05,k*.05+.15);
   txt(G(sh*(k<keep?1:1-b*.7)),L.w?950:344,d.y+k*d.rh+d.h/2+d.f*.35,pc(Math.min(s,1)),d.f,k===keep-1?'amber':'t-muted','end',600,true);});}}
const steps=[
{title:'The model hands over a score for every word',body:'After reading “The cat sat on the”, the model does not name one word. It gives every token in its vocabulary a raw score, called a <b>logit</b>: higher means “fits better”. To keep things small, pretend the vocabulary has only five words.',
 draw(svg,t){const L=base();heading(L,'One raw score per possible next word','A raw score for each word');prompt(L);const d=bd(L);bars(L,d,LG.map((v,k)=>v/4*M.seg(t,k*.1,k*.1+.4)),LG.map((v,k)=>(v*M.seg(t,k*.1,k*.1+.4)).toFixed(1)));
  if(L.w)foot(L,M.seg(t,.8,1),'These scores are not percentages: they can be any size, even negative.','Illustrative scores; a real model produces one for each of roughly 50,000 to 200,000 tokens.');
  else{L.fy=392;foot(L,M.seg(t,.8,1),['These scores are not percentages:','they can be any size, even negative.','A real model scores 50,000+ tokens.']);}}},
{title:'Softmax turns scores into probabilities',body:'To choose fairly we need shares that add up to 100%. The <b>softmax</b> recipe: raise e (about 2.718) to the power of each score, then divide each result by the total. Big scores are boosted far more than small ones: “mat” leads by only 1 point yet gets 64% of the probability.',
 draw(svg,t){const L=base();heading(L,'Softmax: scores become probabilities','Softmax: scores → probabilities');prompt(L);const d=bd(L),m=M.seg(t,.45,.85),e=M.seg(t,.1,.4);
  bars(L,d,LG.map((v,k)=>M.lerp(v/4,P1[k],m)),LG.map((v,k)=>m<.5?v.toFixed(1):pc(P1[k]*M.seg(m,.5,1))));
  const g=G(e);txt(g,L.w?960:344,d.y-(L.w?14:8),L.w?'e to the power of the score':'e^score',L.w?15:12.5,'t-muted','end');
  WD.forEach((w,k)=>txt(g,L.w?960:344,d.y+k*d.rh+d.h/2+d.f*.35,(L.w?'e^'+LG[k]+' = ':'')+EXV[k],L.w?17:13,'t-muted','end',500,true));
  if(L.w)foot(L,M.seg(t,.85,1),'Total = 85.79. Each probability = its number ÷ 85.79, so they add up to 100%.');
  else{L.fy=392;foot(L,M.seg(t,.85,1),['Total = 85.79. Each probability is','its number ÷ 85.79: they sum to 100%.']);}}},
{title:'Greedy: always take the favourite',body:'The simplest rule is to pick the most likely word every single time. This is called <b>greedy decoding</b>. It is predictable, which is good for tasks like extracting data, but for writing it tends to be flat and can get stuck repeating itself.',
 draw(svg,t){const L=base();heading(L,'Greedy decoding: the top word, every time','Greedy: the top word, every time');const d=bd(L);if(!L.w){d.y=56;d.rh=50;}else{d.y=84;d.rh=62;}
  bars(L,d,P1,P1.map(pc),P1.map((p,k)=>k?1-.6*M.seg(t,.1,.3):1),P1.map((p,k)=>k?'mid':'clay'));
  if(L.w){txt(svg,860,96,'Five runs',15,'t-muted');for(let k=0;k<5;k++)chip(G(M.seg(t,.3+k*.1,.4+k*.1)),795,110+k*56,130,42,'mat','clay-soft','clay',18,'t-ink',600);
   foot(L,M.seg(t,.85,1),'Same prompt in, same word out. Reliable, but never surprising.');}
  else{txt(svg,180,332,'Five runs, the same answer each time',12.5,'t-muted');for(let k=0;k<5;k++)chip(G(M.seg(t,.3+k*.1,.4+k*.1)),23+k*64,344,58,34,'mat','clay-soft','clay',14.5,'t-ink',600);
   L.fy=420;foot(L,M.seg(t,.85,1),['Same prompt in, same word out.','Reliable, but never surprising.']);}}},
{title:'Sampling: roll a weighted dice',body:'The alternative is to pick at random, with each word’s chance equal to its probability, like a dartboard where “mat” covers 64% of the board. Run it ten times and you mostly get “mat”, sometimes “sofa”, now and then “floor”. That variety is why the same prompt can give different answers.',
 draw(svg,t){const L=base();heading(L,'Sampling: pick in proportion to probability','Sampling: a weighted lucky dip');
  const U=[.31,.71,.12,.55,.90,.44,.68,.05,.83,.27],pick=u=>u<.636?0:u<.87?1:u<.957?2:u<.988?3:4,f=M.seg(t,.02,.9)*10,n=Math.min(10,Math.floor(f)),fr=f-Math.floor(f);
  const S=L.w?{x:100,w:800,y:104,h:60}:{x:20,w:320,y:72,h:44};let acc=0;
  P1.forEach((p,k)=>{box(svg,S.x+acc*S.w,S.y,p*S.w,S.h,COL[k],'none',k===0||k===4?8:0);if(L.w&&k<3)txt(svg,k?S.x+(acc+p/2)*S.w:S.x+16,S.y+S.h/2+6,WD[k]+(k<2?' '+pc(p):''),k<2?18:15,'t-ink',k?'middle':'start',600);if(!L.w&&k<2)txt(svg,k?S.x+(acc+p/2)*S.w:S.x+10,S.y+S.h/2+5,WD[k],14.5,'t-ink',k?'middle':'start',600);acc+=p;});
  if(L.w){txt(svg,870,S.y+S.h+24,'roof 3.2%',15,'t-muted','end');txt(svg,884,S.y+S.h+24,'moon 1.2%',15,'t-muted','start');}
  else{let lx=20;WD.forEach((w,k)=>{box(svg,lx,128,12,12,COL[k],'none',3);txt(svg,lx+16,139,w,12.5,'t-muted','start');lx+=k===2?70:62;});}
  const cur=n<10?M.lerp(n?U[n-1]:.5,U[n],M.ease(Math.min(1,fr*1.6))):U[9],px=S.x+cur*S.w;M.el('polygon',{points:(px-9)+','+(S.y-16)+' '+(px+9)+','+(S.y-16)+' '+px+','+(S.y-2),style:'fill:var(--ink)'},svg);ln(svg,px,S.y,px,S.y+S.h,'ink',2);
  const cnt=[0,0,0,0,0];for(let k=0;k<n;k++){const w=pick(U[k]);cnt[w]++;if(L.w)chip(svg,94+k*82,236,74,42,WD[w],COL[w]+'-soft',COL[w],17,'t-ink',600);else chip(svg,23+(k%5)*64,176+Math.floor(k/5)*42,58,34,WD[w],COL[w]+'-soft',COL[w],14,'t-ink',600);}
  txt(svg,L.w?94:23,L.w?224:168,'draws so far: '+n+' of 10',L.w?15:12.5,'t-muted','start');
  const tally=WD.map((w,k)=>cnt[k]?w+' × '+cnt[k]:'').filter(Boolean).join('   ·   ');txt(svg,L.W/2,L.w?350:296,tally,L.w?22:15,'t-ink','middle',600);
  if(L.w){const g=G(M.seg(t,.9,1));txt(g,500,420,'About 6 in 10 are “mat”, as the 63.6% predicts. The rest is variety.',17,'t-ink','middle',500);txt(g,500,452,'A different run would give a different ten draws.',15.5,'t-muted','middle',400);}
  else{L.fy=350;foot(L,M.seg(t,.9,1),['About 6 in 10 are “mat”, as the 63.6%','predicts. The rest is variety.','Another run would give different draws.']);}}},
{title:'Temperature: how adventurous to be',body:'<b>Temperature (T)</b> is one dial that reshapes the dice. Every score is divided by T before the softmax. A low T stretches the gaps, so the favourite wins almost always; a high T shrinks them, giving long shots a real chance. T = 1 leaves the model’s own probabilities untouched.',
 draw(svg,t){const L=base();heading(L,'Same scores, three temperatures');const m=M.seg(t,.15,.8);
  [['T = 0.2','sharper: nearly greedy',P02],['T = 1','the model’s own odds',P1],['T = 1.5','flatter: more surprises',P15]].forEach((q,k)=>{const P=q[2].map((p,j)=>M.lerp(P1[j],p,m));
   if(L.w){const x=40+k*315;box(svg,x,66,290,392,'surface',k===1?'mid':'line',16);txt(svg,x+22,104,q[0],21,'t-ink','start',600,true);txt(svg,x+22,130,q[1],15,'t-muted','start',400);
    WD.forEach((w,j)=>{const y=152+j*58;txt(svg,x+74,y+17+16*.35,w,16,'t-ink','end',600);box(svg,x+84,y,Math.max(3,P[j]*128),34,COL[j],'none',6);txt(svg,x+84+Math.max(3,P[j]*128)+8,y+17+15*.35,pc(P[j]),15,'t-ink','start',600,true);});}
   else{const y=40+k*146;box(svg,12,y,336,138,'surface',k===1?'mid':'line',12);txt(svg,24,y+22,q[0],14.5,'t-ink','start',600,true);txt(svg,336,y+22,q[1],12.5,'t-muted','end',400);
    WD.forEach((w,j)=>{const yy=y+32+j*20;txt(svg,66,yy+12,w,12.5,'t-ink','end',600);box(svg,74,yy,Math.max(3,P[j]*200),15,COL[j],'none',4);txt(svg,74+Math.max(3,P[j]*200)+7,yy+12,pc(P[j]),12.5,'t-ink','start',600,true);});}});
  if(L.w)foot(L,M.seg(t,.8,1),'“mat”: 99.3% at T = 0.2, 63.6% at T = 1, 50.5% at T = 1.5.   “moon”: 0.0%, 1.2%, 3.5%.');}},
{title:'Top-k: only the k best may play',body:'Sampling has a risk: now and then the dice land on a silly word from the long tail. <b>Top-k</b> removes that risk bluntly: keep the k highest-scoring words, throw the rest away, and rescale what is left to 100%. With k = 2 only “mat” and “sofa” remain.',
 draw(svg,t){const L=base();heading(L,'Top-k with k = 2: keep the two best');cutStep(L,t,2,[.731,.269],['cut-off: everything below is removed','cut-off: the rest is removed']);
  if(L.w)foot(L,M.seg(t,.9,1),'Survivors are rescaled: 63.6% and 23.4% become 73.1% and 26.9%.','Weakness: k is the same whether the model is very sure or completely unsure.');
  else{L.fy=350;foot(L,M.seg(t,.9,1),['Survivors are rescaled to 100%:','73.1% and 26.9%.','Weakness: k stays the same whether the','model is very sure or quite unsure.']);}}},
{title:'Top-p: keep just enough to cover p',body:'<b>Top-p</b> (also called nucleus sampling) adapts to the situation. Go down the list adding up probabilities and stop as soon as the running total reaches p. With p = 0.9 we need three words here (95.7%). If the model were 95% sure of one word, that single word would be the whole list.',
 draw(svg,t){const L=base();heading(L,'Top-p with p = 0.9: stop once 90% is covered','Top-p, p = 0.9: cover 90%');cutStep(L,t,3,[.665,.245,.090],['running total passed 90%: stop here','passed 90%: stop here'],true);
  if(L.w)foot(L,M.seg(t,.9,1),'63.6% → 87.0% → 95.7%: three words are needed. Rescaled: 66.5%, 24.5%, 9.0%.','The list is short when the model is confident and long when it is not.');
  else{L.fy=350;foot(L,M.seg(t,.9,1),['63.6% → 87.0% → 95.7%: three words.','Rescaled: 66.5%, 24.5%, 9.0%.','Short list when the model is confident,','long list when it is not.']);}}},
{title:'Why T = 0 still is not perfectly repeatable',body:'Setting temperature to 0 means “always take the top word”, so you might expect identical answers every time. In practice computers round decimals, and adding the same numbers in a different order gives a microscopically different result. When two words are nearly tied, that is enough to flip the winner, and one different word changes everything after it.',
 draw(svg,t){const L=base();heading(L,'T = 0 is nearly, not exactly, repeatable','T = 0: nearly repeatable');
  const C=[['Adding left to right','(0.1 + 0.2) + 0.3 = 0.6000000000000001'],['Adding right to left','0.1 + (0.2 + 0.3) = 0.6']],R=[['Run 1','7.31250','7.31249','mat'],['Run 2','7.31249','7.31250','sofa']];
  const causes=L.w?['The chip adds thousands of numbers in parallel, in no fixed order','Your request is batched with different neighbours each time','Different hardware or software versions round differently']:['Parallel chips add in no fixed order','Requests are batched with different neighbours','Hardware and software versions differ'];
  if(L.w){C.forEach((c,k)=>{const g=G(M.seg(t,k*.12,k*.12+.2)),x=40+k*475;box(g,x,66,445,92,'surface','line',14);txt(g,x+22,98,c[0],15,'t-muted','start');txt(g,x+22,134,c[1],16.5,'t-ink','start',600,true);});
   txt(G(M.seg(t,.3,.4)),40,196,'Two nearly tied words (illustrative scores)',15,'t-muted','start');
   R.forEach((r,k)=>{const g=G(M.seg(t,.35+k*.15,.5+k*.15)),y=210+k*64;txt(g,60,y+33,r[0],17,'t-ink','start',600);chip(g,170,y,240,50,'mat  '+r[1],k?'surface':'clay-soft',k?'mid':'clay',17,'t-ink',500,true);chip(g,426,y,240,50,'sofa  '+r[2],k?'sky-soft':'surface',k?'sky':'mid',17,'t-ink',500,true);
    arrow(g,676,y+25,726,y+25,'mid',2);chip(g,736,y,200,50,'picks “'+r[3]+'”',k?'sky-soft':'clay-soft',k?'sky':'clay',17,'t-ink',600);});
   const g=G(M.seg(t,.7,.9));txt(g,40,376,'Where the tiny differences come from',15,'t-muted','start');causes.forEach((c,k)=>{M.el('circle',{cx:50,cy:402+k*30,r:5,style:'fill:var(--amber)'},g);txt(g,66,408+k*30,c,16.5,'t-ink','start',400);});
   txt(G(M.seg(t,.9,1)),500,522,'Low temperature makes answers more repeatable, never guaranteed identical.',17,'t-ink','middle',600);}
  else{C.forEach((c,k)=>{const g=G(M.seg(t,k*.12,k*.12+.2)),y=40+k*64;box(g,12,y,336,56,'surface','line',12);txt(g,24,y+20,c[0],12.5,'t-muted','start');txt(g,24,y+42,c[1],12.5,'t-ink','start',600,true);});
   txt(G(M.seg(t,.3,.4)),16,186,'Two nearly tied words (illustrative)',12.5,'t-muted','start');
   R.forEach((r,k)=>{const g=G(M.seg(t,.35+k*.15,.5+k*.15)),y=196+k*46;chip(g,16,y,112,36,'mat '+r[1],k?'surface':'clay-soft',k?'mid':'clay',12.5,'t-ink',500,true);chip(g,134,y,112,36,'sofa '+r[2],k?'sky-soft':'surface',k?'sky':'mid',12.5,'t-ink',500,true);
    chip(g,254,y,90,36,'→ '+r[3],k?'sky-soft':'clay-soft',k?'sky':'clay',14,'t-ink',600);});
   const g=G(M.seg(t,.7,.9));txt(g,16,312,'Where the tiny differences come from',12.5,'t-muted','start');causes.forEach((c,k)=>{M.el('circle',{cx:22,cy:332+k*24,r:4,style:'fill:var(--amber)'},g);txt(g,34,336+k*24,c,12.5,'t-ink','start',400);});
   lines(G(M.seg(t,.9,1)),180,426,['Low temperature: more repeatable,','never guaranteed identical.'],13.5,20,'t-ink','middle',600);}}}
];
