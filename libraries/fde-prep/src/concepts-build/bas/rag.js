const Q='“How long do I have to return a laptop?”';
const C=[{id:'C1',d:'Laptops: return within 14 days of delivery.',p:['Laptops: return within','14 days of delivery.'],s:'Laptops: 14 days'},
 {id:'C2',d:'Phones and tablets: return within 30 days.',p:['Phones and tablets:','return within 30 days.'],s:'Phones: 30 days'},
 {id:'C3',d:'Opened software cannot be returned.',p:['Opened software cannot','be returned.'],s:'Software: no returns'},
 {id:'C4',d:'Refunds are paid within 5 working days.',p:['Refunds are paid within','5 working days.'],s:'Refunds: 5 days'}];
const PT=[[.30,.38],[.45,.22],[.76,.70],[.30,.76]], QP=[.42,.31];
const BG=[[.12,.16],[.18,.56],[.64,.18],[.72,.38],[.88,.24],[.9,.54],[.58,.52],[.62,.86],[.85,.88],[.12,.92],[.48,.93],[.08,.38],[.55,.68],[.93,.72]];
function plot(p,x,y,w,h,L,o={}){box(p,x,y,w,h,V('surface'),V('line'),12);const px=q=>[x+w*q[0],y+h*q[1]];
  BG.forEach(q=>{const a=px(q);M.el('circle',{cx:a[0],cy:a[1],r:L.w?5:3.5,style:`fill:${V('line')}`},p);});
  if(o.lines)[1,0,3].forEach((k,j)=>{const a=px(QP),b=px(PT[k]),q=M.seg(o.lines,j*.2,j*.2+.6);M.el('line',{x1:a[0],y1:a[1],x2:M.lerp(a[0],b[0],q),y2:M.lerp(a[1],b[1],q),style:`stroke:${V('clay')};stroke-width:2`},p);});
  PT.forEach((q,k)=>{const a=px(q),al=o.dots?o.dots(k):1;const g=G(al,p);const hit=o.hit&&k!==2;
   M.el('circle',{cx:a[0],cy:a[1],r:L.w?9:6.5,style:`fill:${V(hit?'clay':'olive')}`},g);
   txt(g,a[0]+(k===1?1:-1)*(L.w?16:11),a[1]+(k===1?-6:5),C[k].id,L.fs,'t-ink',k===1?'start':'end',600);});
  return px;}
const steps=[
{title:'The problem: the model has not read your documents',body:'A language model only knows what was in its training data. Ask about <b>your</b> returns policy and it produces a fluent guess. <b>Retrieval-augmented generation (RAG)</b> fixes this the way an open-book exam does: look up the relevant page first, then answer with it in front of you.',
 draw(svg,t){const L=lay();heading(L,'Without retrieval, the model can only guess','Without retrieval: a guess');
  if(L.w){card(G(M.seg(t,0,.15)),40,110,320,96,'sky',['Question','“How long do I have','to return a laptop?”'],16,{bold:1});arrow(svg,366,158,438,158,'mid',M.seg(t,.12,.28));
   card(svg,445,118,120,80,'n',['LLM'],20);arrow(svg,571,158,643,158,'mid',M.seg(t,.28,.44));
   card(G(M.seg(t,.4,.6)),650,110,310,96,'amber',['“Usually 30 days.”','fluent, confident, wrong'],16,{bold:1,sub:'t-muted'});
   card(G(M.seg(t,.6,.82)),230,280,540,130,'olive',['returns-policy.pdf','“Laptops: return within 14 days of delivery.”','The model has never seen this file.'],16,{bold:1,lh:30});
   txt(G(M.seg(t,.8,1)),500,490,'RAG: look it up first, then answer from what you found.',20,'t-ink','middle',600);}
  else{card(G(M.seg(t,0,.15)),16,44,328,64,'sky',['Question',Q],13,{bold:1});arrow(svg,180,112,180,128,'mid',M.seg(t,.12,.28));
   card(svg,120,132,120,36,'n',['LLM'],15);arrow(svg,180,172,180,188,'mid',M.seg(t,.28,.44));
   card(G(M.seg(t,.4,.6)),16,192,328,62,'amber',['“Usually 30 days.”','fluent, confident, wrong'],13.5,{bold:1,sub:'t-muted'});
   card(G(M.seg(t,.6,.82)),16,286,328,96,'olive',['returns-policy.pdf','“Laptops: return within 14 days”','The model has never seen this.'],13,{bold:1,lh:24});
   lines(G(M.seg(t,.8,1)),180,422,['RAG: look it up first, then','answer from what you found.'],14.5,21,'t-ink','middle',600);}}},
{title:'Offline, step 1: split documents into chunks',body:'Before any question arrives, each document is cut into <b>chunks</b>: passages small enough to be about one thing, often a few paragraphs. Think of index cards: a chunk is the card you will later search for and hand to the model.',
 draw(svg,t){const L=lay();heading(L,'Offline: documents are split into chunks','Offline: split into chunks');
  const D=L.w, doc=D?[60,80,300,430]:[16,40,328,78];box(svg,...doc,V('surface'),V('mid'),12);txt(svg,doc[0]+doc[2]/2,doc[1]+(D?32:20),'returns-policy.pdf',D?16:13,'t-ink','middle',600);
  C.forEach((c,k)=>{const s=D?[78,132+k*90,264,74]:[28+k*78,72,70,36], e=D?[470,90+k*108,480,84]:[16,132+k*84,328,72];
   for(let j=0;j<3;j++)M.el('rect',{x:s[0]+(D?12:8),y:s[1]+(D?14:7)+j*(D?18:9),width:(s[2]-(D?24:16))*(j===2?.6:1),height:D?8:4,rx:2,style:`fill:${V('line')}`},svg);
   const p=M.ease(M.seg(t,.08+k*.14,.5+k*.14));if(p<=0)return;const r=s.map((v,i)=>M.lerp(v,e[i],p));
   box(svg,...r,V('surface'),V('clay'),10,1.5);const g=G(M.seg(p,.6,1));
   if(D){txt(g,r[0]+18,r[1]+34,c.id,16,'clay','start',600);txt(g,r[0]+18,r[1]+60,c.d,15,'t-ink','start');}
   else{txt(g,r[0]+14,r[1]+22,c.id,13,'clay','start',600);lines(g,r[0]+14,r[1]+41,c.p,12.5,17,'t-ink','start');}});}},
{title:'Offline, step 2: embed each chunk and store it',body:'An <b>embedding model</b> turns each chunk into a vector: a list of numbers (often about a thousand) that captures its meaning. Chunks about similar things land close together. The vectors go into a <b>vector index</b>: a store built to answer one question quickly: “which points are closest to this one?”',
 draw(svg,t){const L=lay();heading(L,'Offline: each chunk becomes a point in space','Offline: embed and index');let px;
  if(L.w){C.forEach((c,k)=>{card(svg,40,96+k*102,210,72,'n',[c.id,c.s],15,{bold:1});arrow(svg,254,132+k*102,306,262+k*12,'mid',M.seg(t,.05,.3),1.5);});
   card(svg,312,225,170,110,'n',['Embedding','model'],18);arrow(svg,486,280,562,280,'mid',M.seg(t,.3,.5));
   txt(svg,397,372,'[0.12, −0.48, 0.07, …]',15,'t-muted','middle',400,'font-family:var(--mono)');txt(svg,397,398,'one vector per chunk',15,'t-muted');
   px=plot(svg,570,80,390,440,L,{dots:k=>M.seg(t,.45+k*.1,.65+k*.1)});txt(svg,765,106,'Vector index',16,'t-ink','middle',600);txt(svg,765,505,'similar meaning → nearby points',15,'t-muted');}
  else{C.forEach((c,k)=>{card(svg,16+k*84,42,76,34,'n',[c.id],13.5,{bold:1});arrow(svg,54+k*84,79,126+k*36,101,'mid',M.seg(t,.05,.3),1.5);});
   card(svg,90,104,180,36,'n',['Embedding model'],13.5);txt(svg,180,160,'[0.12, −0.48, 0.07, …]',12.5,'t-muted','middle',400,'font-family:var(--mono)');
   px=plot(svg,16,174,328,290,L,{dots:k=>M.seg(t,.45+k*.1,.65+k*.1)});txt(svg,180,194,'Vector index',13.5,'t-ink','middle',600);txt(svg,180,454,'similar meaning → nearby points',12.5,'t-muted');}
  C.forEach((c,k)=>{const p=M.seg(t,.25+k*.1,.6+k*.1);if(p<=0||p>=1)return;const b=px(PT[k]),a=L.w?[486,280]:[180,140];M.el('circle',{cx:M.lerp(a[0],b[0],p),cy:M.lerp(a[1],b[1],p),r:L.w?7:5,style:`fill:${V('clay')}`},svg);});}},
{title:'Online: embed the question, fetch the nearest chunks',body:'When a question arrives it is embedded with the <b>same model</b>, and the index returns the chunks whose vectors point most nearly the same way, scored by <b>cosine similarity</b> (1 = same direction, 0 = unrelated). We keep the best three (“<b>top-k</b> = 3”). Notice the phones chunk scores highest: similar wording is not the same as the right answer.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Online: find the chunks nearest the question','Online: nearest chunks, top-k = 3');
  const rows=[[1,.83],[0,.81],[3,.62],[2,.24]];
  if(D)card(svg,40,62,440,50,'sky',[Q],15.5);else card(svg,16,40,328,36,'sky',[Q],12.5);
  const P=D?[40,130,440,400]:[16,84,328,172];const px=plot(svg,...P,L,{lines:M.seg(t,.3,.65),hit:t>.5});
  const a=px(QP),p0=M.ease(M.seg(t,0,.3)),sy=D?112:76;M.el('circle',{cx:a[0],cy:M.lerp(sy,a[1],p0),r:D?11:7.5,style:`fill:${V('sky')};stroke:${V('ink')};stroke-width:1.5`},svg);
  txt(svg,a[0]+(D?18:12),M.lerp(sy,a[1],p0)+(D?24:17),'Q',D?17:13.5,'t-ink','start',600);
  if(D)txt(svg,750,96,'Cosine similarity to the question',16,'t-ink','middle',600);
  rows.forEach((r,k)=>{const c=C[r[0]],p=M.seg(t,.4+k*.08,.7+k*.08),top=k<3,g=G(M.seg(t,.35+k*.08,.5+k*.08));
   if(D){const y=114+k*100;box(g,540,y,420,82,top?V('clay-soft'):V('surface'),top?V('clay'):V('mid'));txt(g,558,y+32,c.id+' · '+c.s,16,'t-ink','start',600);
    M.el('rect',{x:558,y:y+48,width:300,height:14,rx:7,style:`fill:${V('line')}`},g);M.el('rect',{x:558,y:y+48,width:300*r[1]*p,height:14,rx:7,style:`fill:${V(top?'clay':'mid')}`},g);
    txt(g,944,y+62,(r[1]*p).toFixed(2),21,'t-ink','end',600);if(!top)txt(g,944,y+30,'not retrieved',15,'t-muted','end');}
   else{const y=266+k*52;box(g,16,y,328,44,top?V('clay-soft'):V('surface'),top?V('clay'):V('mid'),9);txt(g,28,y+19,c.id+' · '+c.s+(top?'':' (not retrieved)'),13,'t-ink','start',600);
    M.el('rect',{x:28,y:y+27,width:240,height:8,rx:4,style:`fill:${V('line')}`},g);M.el('rect',{x:28,y:y+27,width:240*r[1]*p,height:8,rx:4,style:`fill:${V(top?'clay':'mid')}`},g);
    txt(g,334,y+36,(r[1]*p).toFixed(2),15,'t-ink','end',600);}});
  if(D)txt(svg,750,538,'top-k = 3: the three closest chunks are retrieved',15,'t-muted');}},
{title:'Optional: rerank the candidates',body:'Vector search is fast but coarse. A <b>reranker</b> is a second, more careful model that reads the question and each candidate <b>together</b> and re-scores them. It is too slow for the whole index, so it only runs on the shortlist. Here it moves the laptops chunk to the top; the best two go forward.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Rerank: a slower, sharper second opinion','Rerank the shortlist');
  const old=[[1,.83],[0,.81],[3,.62]],nw={0:[0,.97],1:[1,.34],3:[2,.12]};const p=M.ease(M.seg(t,.15,.7));
  const S=D?{lx:60,rx:560,w:380,y:118,dy:104,h:84}:{lx:16,rx:194,w:150,y:72,dy:76,h:62};
  if(D){txt(svg,250,96,'Vector search order',17,'t-muted','middle',600);txt(svg,750,96,'After the reranker',17,'t-ink','middle',600);arrow(svg,452,S.y+S.dy+42,548,S.y+S.dy+42,'mid',1);}
  else{txt(svg,91,60,'Vector search',13.5,'t-muted','middle',600);txt(svg,269,60,'Reranked',13.5,'t-ink','middle',600);arrow(svg,170,S.y+S.dy+31,190,S.y+S.dy+31,'mid',1,1.5);}
  old.forEach((r,k)=>{const y=S.y+k*S.dy;box(svg,S.lx,y,S.w,S.h,V('surface'),V('line'),10,1.5,1);box(svg,S.rx,y,S.w,S.h,V('surface'),V('line'),10,1.5,1);
   txt(svg,S.lx+S.w/2,y+S.h/2+5,C[r[0]].id+' · '+r[1].toFixed(2),D?16:13.5,'t-muted');});
  old.forEach((r,k)=>{const n=nw[r[0]],x=M.lerp(S.lx,S.rx,p),y=M.lerp(S.y+k*S.dy,S.y+n[0]*S.dy,p),sc=M.lerp(r[1],n[1],p),drop=n[0]===2;
   const g=G(drop?1-.5*M.seg(t,.75,.95):1),col=n[0]===0?'clay':'n';
   if(D){card(g,x,y,S.w,S.h,col,[],16);txt(g,x+18,y+34,C[r[0]].id+' · '+C[r[0]].s,16,'t-ink','start',600);txt(g,x+18,y+62,drop&&t>.8?'dropped':'score',15,'t-muted','start');txt(g,x+S.w-18,y+52,sc.toFixed(2),24,'t-ink','end',600);}
   else card(g,x,y,S.w,S.h,col,[C[r[0]].id+' · '+sc.toFixed(2),drop&&t>.8?'dropped':C[r[0]].s],13,{bold:1,sub:'t-muted'});});
  const g=G(M.seg(t,.7,1));
  if(D)lines(g,500,468,['The reranker reads the question and each chunk together: slower,','but more accurate, so it only re-scores the few candidates.'],16,26,'t-muted');
  else{lines(g,180,326,['The reranker reads the question and','each chunk together: slower but more','accurate, so it only re-scores the','few candidates.'],13,19,'t-muted');
   card(g,16,406,328,56,'olive',['Top 2 go into the prompt','C1 now leads: the right chunk'],13,{bold:1});}}},
{title:'Stuff the prompt, generate a grounded answer',body:'The chosen chunks are pasted into the prompt as <b>context</b>, with an instruction to answer only from them and to cite. The model now reads the policy before answering, so the answer is <b>grounded</b>, and the citation <b>[1]</b> lets anyone check the source.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Context + question → grounded answer','Context + question → answer');
  const R=D?[[112,80,'n',['Instructions','Answer only from the context. Cite your sources.']],[204,90,'clay',['[1] returns-policy.pdf · chunk C1','Laptops: return within 14 days of delivery.']],
     [306,90,'clay',['[2] returns-policy.pdf · chunk C2','Phones and tablets: return within 30 days.']],[408,100,'sky',['Question',Q]]]
    :[[68,36,'n',['Use only the context. Cite sources.']],[110,52,'clay',['[1] Laptops: return within','14 days of delivery.']],[168,52,'clay',['[2] Phones and tablets:','return within 30 days.']],[226,52,'sky',['Q: “How long do I have','to return a laptop?”']]];
  if(D){box(svg,40,62,540,464,V('surface'),V('mid'),14);txt(svg,62,94,'Prompt sent to the LLM',16,'t-ink','start',600);}
  else{box(svg,16,38,328,250,V('surface'),V('mid'),12);txt(svg,28,58,'Prompt sent to the LLM',13.5,'t-ink','start',600);}
  R.forEach((r,k)=>{const q=M.ease(M.seg(t,k*.1,k*.1+.25)),g=G(q);g.setAttribute('transform',`translate(0,${(q-1)*20})`);
   card(g,D?60:26,r[0],D?500:308,r[1],r[2],r[3],D?15:12.5,{anchor:'start',bold:D||k>0&&k<3?1:0,lh:D?26:17});});
  if(D){arrow(svg,584,125,656,125,'mid',M.seg(t,.45,.6));card(svg,662,90,290,70,'n',['LLM'],20);arrow(svg,807,164,807,214,'mid',M.seg(t,.55,.7));
   card(G(M.seg(t,.65,.85)),640,220,330,180,'olive',['Grounded answer','“You have 14 days from','delivery to return','a laptop [1].”'],17,{bold:1,lh:30});
   lines(G(M.seg(t,.85,1)),805,446,['[1] → chunk C1: anyone','can check the source.'],15,22,'t-muted');}
  else{arrow(svg,180,290,180,302,'mid',M.seg(t,.45,.6),1.5);card(svg,130,306,100,30,'n',['LLM'],13.5);arrow(svg,180,338,180,350,'mid',M.seg(t,.55,.7),1.5);
   card(G(M.seg(t,.65,.85)),16,354,328,84,'olive',['Grounded answer','“You have 14 days from delivery','to return a laptop [1].”'],13.5,{bold:1,lh:21});
   txt(G(M.seg(t,.85,1)),180,462,'[1] → chunk C1: anyone can check it',12.5,'t-muted');}}},
{title:'Where RAG breaks: three failure points',body:'When a RAG answer is wrong, find <b>which stage</b> failed. <b>Bad chunking</b>: the answer was split or buried. <b>Wrong retrieval</b>: the right chunk never reached the prompt. <b>Model ignores context</b>: the chunk was there but the model answered from memory. Check retrieval first; it is the most common culprit.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'When the answer is wrong, find the stage','Three places it can fail');
  const st=['Chunk','Embed','Retrieve','Rerank','Prompt','Answer'],bad={0:0,2:1,5:2};
  const F=D?[['Bad chunking','The answer is cut in half,','or buried in a huge chunk.','Fix: split on headings,','overlap neighbouring chunks.'],['Wrong retrieval','The right chunk is not in','the top-k, so the model','never sees it.','Fix: add keyword search,','rerank, test retrieval alone.'],['Model ignores context','The right chunk is there,','but the model answers','from memory.','Fix: firm instructions,','require and check citations.']]
   :[['1 · Bad chunking','The answer is cut in half or buried.','Fix: split on headings, overlap chunks.'],['2 · Wrong retrieval','The right chunk is not in the top-k.','Fix: add keyword search, rerank.'],['3 · Model ignores context','It answers from memory instead.','Fix: firm instructions, check citations.']];
  st.forEach((s,k)=>{const b=k in bad,hi=b?M.seg(t,.1+bad[k]*.25,.3+bad[k]*.25):0;const x=D?35+k*160:16+(k%3)*112,y=D?80:44+Math.floor(k/3)*38,w=D?130:104,h=D?60:30;
   card(svg,x,y,w,h,'n',[],1);if(hi>0)card(G(hi),x,y,w,h,'amber',[],1,{sw:2.5});txt(svg,x+w/2,y+h/2+(D?6:4.5),(!D&&b?(bad[k]+1)+' · ':'')+s,D?17:13,'t-ink','middle',b?600:500);
   if(D&&k<5)arrow(svg,x+w+3,y+h/2,x+w+27,y+h/2,'mid',1,1.5);});
  F.forEach((f,k)=>{const g=G(M.seg(t,.15+k*.25,.4+k*.25));
   if(D){const x=35+k*320,bx=[100,420,900][k];M.el('line',{x1:bx,y1:142,x2:x+145,y2:218,style:`stroke:${V('amber')};stroke-width:2;stroke-dasharray:5 5`},g);
    box(g,x,220,290,250,V('amber-soft'),V('amber'),12);txt(g,x+145,256,f[0],18,'t-ink','middle',600);const nb=f.length-3;
    lines(g,x+145,292,f.slice(1,1+nb),15,24,'t-ink');lines(g,x+145,292+nb*24+26,f.slice(1+nb),15,24,'olive','middle',600);}
   else{const y=126+k*116;box(g,16,y,328,104,V('amber-soft'),V('amber'),10);txt(g,30,y+28,f[0],14.5,'t-ink','start',600);txt(g,30,y+54,f[1],12.5,'t-ink','start');txt(g,30,y+80,f[2],12.5,'olive','start',600);}});
  if(D)txt(G(M.seg(t,.85,1)),500,530,'Debug in pipeline order: was the right chunk retrieved at all?',16,'t-muted');}}
];
