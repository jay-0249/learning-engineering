function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x);}
function arc(p,ox,oy,r,a1,a2,col,sw){const P=a=>(ox+r*Math.cos(a*Math.PI/180))+' '+(oy-r*Math.sin(a*Math.PI/180));return M.el('path',{d:'M'+P(a1)+' A'+r+' '+r+' 0 0 0 '+P(a2),style:'fill:none;stroke:'+cv(col)+';stroke-width:'+(sw||2)},p);}
const CL=[{n:'animals',c:'olive',w:['cat','kitten','dog','puppy']},{n:'vehicles',c:'sky',w:['car','lorry','bus','train']},{n:'food',c:'amber',w:['apple','bread','cheese']},{n:'royalty',c:'clay',w:['king','queen','prince']}];
const DOCS=[['Recover a forgotten login',.96,'[3, 4, 0]'],['Changing your account email',.80,'[5, 0, 0]'],['Delivery times and tracking',.36,'[0, 3, 4]'],['Our company history',0,'[0, 0, 5]']];
const steps=[
{title:'A token ID is only a label',body:'After tokenising, every piece of text is a whole number, its ID. But the number itself means nothing, like a cloakroom ticket: tickets 3796 and 3798 sit either side of “cat” yet have nothing to do with cats, while “kitten” is ticket 42143. The model needs something richer than a ticket number.',
 draw(svg,t){const L=base();heading(L,'IDs say nothing about meaning');
  const P=[{ti:'Neighbours by ID number',r:[['rief',3796],['cat',3797],['esc',3798]],hi:1,ft:'Next-door numbers, unrelated meanings',c:'amber'},{ti:'Neighbours by meaning',r:[['dog',3290],['cat',3797],['kitten',42143]],hi:1,ft:'Related meanings, far-apart numbers',c:'olive'}];
  P.forEach((q,k)=>{const g=G(M.seg(t,k*.4,k*.4+.3));
   if(L.w){const x=40+k*475;box(g,x,76,445,430,'surface','line',16);txt(g,x+222,122,q.ti,19,'t-ink','middle',600);
    q.r.forEach((r,j)=>{const y=154+j*76,h=j===q.hi;chip(g,x+62,y,170,54,r[0],h?'clay-soft':'surface',h?'clay':'mid',20,'t-ink',h?600:500);chip(g,x+248,y,134,54,String(r[1]),h?'clay-soft':'surface',h?'clay':'mid',18,'t-ink',500,true);});
    txt(G(M.seg(t,k*.4+.3,k*.4+.5)),x+222,440,q.ft,17,q.c,'middle',600);txt(g,x+147,470,'token',15,'t-muted');txt(g,x+315,470,'its ID (GPT-2)',15,'t-muted');}
   else{const y=40+k*220;box(g,12,y,336,212,'surface','line',14);txt(g,180,y+26,q.ti,14.5,'t-ink','middle',600);
    q.r.forEach((r,j)=>{const yy=y+40+j*44,h=j===q.hi;chip(g,58,yy,120,36,r[0],h?'clay-soft':'surface',h?'clay':'mid',15,'t-ink',h?600:500);chip(g,188,yy,114,36,String(r[1]),h?'clay-soft':'surface',h?'clay':'mid',14,'t-ink',500,true);});
    txt(G(M.seg(t,k*.4+.3,k*.4+.5)),180,y+194,q.ft,13,q.c,'middle',600);}});}},
{title:'Look up the row: an ID becomes a list of numbers',body:'The model keeps a giant table with <b>one row for every token</b>. The ID simply says which row to copy out. That row, a list of numbers called a <b>vector</b>, is the token’s <b>embedding</b>. In GPT-2 each row has 768 numbers, all learned during training.',
 draw(svg,t){const L=base();heading(L,'The embedding table: one row per token','Embedding table: one row per token');
  const rows=['0','1','⋮','3796','3797','3798','⋮','50256'],vals=['0.2','−1.3','0.8','−0.1','0.6','−0.9'];
  const D=L.w?{tx:330,ty:104,rh:40,cw:52,ch:30,g:6,n:6,fs:15,oy:452}:{tx:76,ty:100,rh:30,cw:42,ch:22,g:5,n:4,fs:12.5,oy:392};
  const lastX=D.tx+D.n*(D.cw+D.g)+(L.w?30:22),sel=4,selY=D.ty+sel*D.rh,pH=M.seg(t,.25,.4),pM=M.seg(t,.45,.8),pN=M.seg(t,.75,.95);
  if(L.w){chip(svg,50,150,130,52,'cat','surface','mid',20,'t-ink',600);arrow(svg,115,208,115,244,'mid',2,M.seg(t,0,.12));chip(G(M.seg(t,.08,.2)),50,250,130,52,'ID 3797','clay-soft','clay',17,'t-ink',600,true);
   arrow(svg,184,276,264,276,'clay',2,M.seg(t,.15,.3));txt(svg,(D.tx+lastX+D.cw)/2,90,'768 numbers in every row',15,'t-muted');
   lines(svg,800,200,['50,257 rows','× 768 columns','= 38.6 million','learned numbers'],18,30,'t-ink','start',500);txt(svg,800,330,'(GPT-2 small)',15,'t-muted','start',400);}
  else{chip(svg,16,44,74,34,'cat','surface','mid',15,'t-ink',600);arrow(svg,96,61,120,61,'mid',2,M.seg(t,0,.12));chip(G(M.seg(t,.08,.2)),126,44,104,34,'ID 3797','clay-soft','clay',14,'t-ink',600,true);
   txt(svg,240,66,'→ picks a row',12.5,'t-muted','start');txt(svg,180,364,'50,257 rows × 768 columns = 38.6 million numbers',12.5,'t-muted');}
  rows.forEach((r,i)=>{const y=D.ty+i*D.rh;if(r==='⋮'){txt(svg,D.tx+(lastX+D.cw-D.tx)/2,y+D.ch/2+6,'⋮',D.fs+3,'t-muted');return;}
   txt(svg,D.tx-10,y+D.ch/2+D.fs*.35,r,D.fs,i===sel&&pH>0?'clay':'t-muted','end',i===sel?600:500,true);
   for(let j=0;j<=D.n;j++){const x=j<D.n?D.tx+j*(D.cw+D.g):lastX;M.el('rect',{x,y,width:D.cw,height:D.ch,rx:5,opacity:.2+.7*rnd(i*9+j),style:'fill:var(--sky)'},svg);}
   txt(svg,lastX-(L.w?15:11),y+D.ch/2+5,'…',D.fs,'t-muted');});
  box(G(pH),D.tx-5,selY-5,lastX+D.cw-D.tx+10,D.ch+10,'none','clay',8,2.5);
  if(pM>0){const y=M.lerp(selY,D.oy,pM),h=M.lerp(D.ch,D.ch+8,pM),g=G(1);
   for(let j=0;j<=D.n;j++){const x=j<D.n?D.tx+j*(D.cw+D.g):lastX;box(g,x,y,D.cw,h,'clay-soft','clay',5);txt(G(pN,g),x+D.cw/2,y+h/2+D.fs*.35,j<D.n?vals[j]:'0.3',D.fs,'t-ink','middle',500,true);}
   txt(g,lastX-(L.w?15:11),y+h/2+5,'…',D.fs,'t-muted');txt(G(pN),D.tx-10,D.oy+(D.ch+8)/2+(L.w?18:14)*.35,'cat =',L.w?18:14,'t-ink','end',600);
   txt(G(pN),L.w?(D.tx+lastX+D.cw)/2:180,D.oy+(L.w?66:60),L.w?'made-up values for illustration; the real row has 768 numbers':'made-up values; the real row has 768 numbers',L.w?15:12.5,'t-muted','middle',400);}}},
{title:'Training turns meaning into position',body:'Think of each vector as a <b>location on a map</b>. At first the locations are random. As the model trains, words used in similar ways get pulled together, so <b>nearby means similar</b>: animals gather in one neighbourhood, vehicles in another.',
 draw(svg,t){const L=base();heading(L,'Similar meanings end up as neighbours');const p=M.seg(t,.05,.65),b=M.seg(t,.6,.9);
  const C=L.w?[[250,180],[750,180],[250,400],[750,400]]:[[95,130],[265,130],[95,335],[265,335]],dx=L.w?78:40,dy=L.w?36:27,rx=L.w?185:80,ry=L.w?92:68,fs=L.w?17:13;
  let idx=0;CL.forEach((cl,k)=>{const [cx,cy]=C[k];M.el('ellipse',{cx,cy:cy+(L.w?6:6),rx,ry,opacity:b,style:'fill:var(--'+cl.c+'-soft);stroke:var(--'+cl.c+');stroke-width:1.5;stroke-dasharray:4 5'},svg);
   txt(G(b),cx,cy-ry-(L.w?4:2),cl.n,L.w?16:13,cl.c,'middle',600);
   const pos=cl.w.length===4?[[-1,-1],[1,-1],[-1,1],[1,1]]:[[-1,-1],[1,-1],[0,1]];
   cl.w.forEach((w,j)=>{idx++;const fx=cx+pos[j][0]*dx,fy=cy+pos[j][1]*dy,sx=(L.w?90:40)+rnd(idx*3)*(L.W-(L.w?180:80)),sy=(L.w?90:60)+rnd(idx*7+1)*(L.H-(L.w?190:130)),x=M.lerp(sx,fx,p),y=M.lerp(sy,fy,p);
    M.el('circle',{cx:x,cy:y-(L.w?10:8),r:L.w?6:4.5,style:'fill:var(--'+(p>.9?cl.c:'mid')+')'},svg);txt(svg,x,y+(L.w?14:11),w,fs,'t-ink','middle',500);});});
  txt(svg,L.W/2,L.H-(L.w?24:14),L.w?'A 2-D sketch. Real embeddings have hundreds or thousands of dimensions.':'A 2-D sketch: real ones have 100s of dimensions.',L.w?15:12.5,'t-muted','middle',400);}},
{title:'Measure similarity by the angle between arrows',body:'Draw each vector as an arrow from the same starting point. Two words are similar when their arrows point the same way. <b>Cosine similarity</b> turns that angle into a score: <b>1</b> for the same direction, <b>0</b> for a right angle (unrelated), <b>−1</b> for opposite.',
 draw(svg,t){const L=base();heading(L,'Same direction = similar meaning');
  const O=L.w?[110,492]:[46,288],len=L.w?[330,300,300]:[232,196,196],ang=[6,75,91],nm=['car','cat','kitten'],col=['amber','clay','olive'];
  const tip=(i,p)=>[O[0]+len[i]*p*Math.cos(ang[i]*Math.PI/180),O[1]-len[i]*p*Math.sin(ang[i]*Math.PI/180)];
  const a1=M.seg(t,.35,.55),a2=M.seg(t,.55,.75);
  arc(G(a1),O[0],O[1],L.w?130:86,75,91,'olive',2.5);txt(G(a1),O[0]-(L.w?14:8),O[1]-(L.w?124:84),'16°',L.w?17:13.5,'olive','end',600);
  arc(G(a2),O[0],O[1],L.w?78:52,6,75,'amber',2.5);txt(G(a2),O[0]+(L.w?78:54),O[1]-(L.w?56:36),'69°',L.w?17:13.5,'amber','start',600);
  [1,2,0].forEach((i,k)=>{const p=M.seg(t,k*.1,k*.1+.3),e=tip(i,p);arrow(svg,O[0],O[1],e[0],e[1],col[i],L.w?4:3,1);
   const f=tip(i,1);txt(G(p),i===2?(L.w?f[0]-14:8):f[0]+(i===1?(L.w?34:22):(L.w?28:22)),f[1]+(i===0?(L.w?-14:-10):(L.w?-10:-8)),nm[i],L.w?18:14.5,'t-ink',i===2&&L.w?'end':'start',600);});
  M.el('circle',{cx:O[0],cy:O[1],r:L.w?6:4.5,style:'fill:var(--ink)'},svg);
  const R=[['cat ↔ kitten','16° apart  →  similarity 0.96','olive',a1],['cat ↔ car','69° apart  →  similarity 0.36','amber',a2]];
  R.forEach((r,k)=>{const g=G(r[3]);if(L.w){const y=96+k*118;box(g,520,y,430,98,r[2]+'-soft',r[2],14);txt(g,544,y+40,r[0],20,'t-ink','start',600);txt(g,544,y+74,r[1],18,'t-ink','start',500);}
   else{const y=306+k*60;box(g,16,y,328,52,r[2]+'-soft',r[2],12);txt(g,30,y+21,r[0],14.5,'t-ink','start',600);txt(g,30,y+41,r[1],13.5,'t-ink','start',500);}});
  const g=G(M.seg(t,.8,1));if(L.w){txt(g,520,366,'The similarity scale',15,'t-muted','start');[['1','same direction: same meaning'],['0','right angle: unrelated'],['−1','opposite directions']].forEach((r,k)=>{txt(g,560,400+k*34,r[0],19,'t-ink','end',600,true);txt(g,580,400+k*34,r[1],17,'t-ink','start',400);});}
  else{txt(g,180,444,'1 = same direction · 0 = unrelated',12.5,'t-muted');txt(g,180,464,'−1 = opposite directions',12.5,'t-muted');}}},
{title:'Work it out by hand',body:'The recipe: multiply the matching numbers of the two vectors and add them up (the <b>dot product</b>), then divide by the two arrow lengths so that only direction counts. With cat = [4, 3, 0]: against kitten the score is <b>0.96</b>; against car it is only <b>0.36</b>.',
 draw(svg,t){const L=base();heading(L,'Cosine similarity, step by step');
  const P=[{n:'kitten',v:'[3, 4, 0]',l:['4×3 + 3×4 + 0×0 = 24','lengths: 5 and 5','24 ÷ (5 × 5)'],r:'0.96',c:'olive',s:.96},{n:'car',v:'[0, 3, 4]',l:['4×0 + 3×3 + 0×4 = 9','lengths: 5 and 5','9 ÷ (5 × 5)'],r:'0.36',c:'amber',s:.36}];
  const lab=['multiply and add','arrow lengths','divide'];
  if(L.w){chip(svg,340,62,320,46,'cat = [4, 3, 0]','clay-soft','clay',19,'t-ink',600,true);txt(svg,500,134,'length of cat = √(4² + 3² + 0²) = √25 = 5',15,'t-muted','middle',400);}
  else{chip(svg,80,40,200,32,'cat = [4, 3, 0]','clay-soft','clay',14.5,'t-ink',600,true);}
  P.forEach((q,k)=>{const o=k*.42,S=(a,b)=>M.seg(t,o+a,o+b);
   if(L.w){const x=40+k*475;box(svg,x,152,445,372,'surface','line',16);txt(svg,x+24,190,'cat vs '+q.n,19,'t-ink','start',600);txt(svg,x+421,190,q.n+' = '+q.v,16,'t-muted','end',500,true);
    q.l.forEach((s,j)=>{const g=G(S(.05+j*.1,.17+j*.1)),y=236+j*56;txt(g,x+24,y,lab[j],15,'t-muted','start',400);txt(g,x+24,y+26,s,18,'t-ink','start',500,true);});
    const g=G(S(.36,.5)),bp=S(.36,.55);box(g,x+24,400,397,14,'line','none',7);box(g,x+24,400,397*q.s*bp,14,q.c,'none',7);txt(g,x+24,468,'similarity = '+q.r,26,q.c,'start',600);txt(g,x+421,468,k?'not very alike':'almost identical',16,'t-muted','end',400);}
   else{const y=84+k*196;box(svg,12,y,336,186,'surface','line',14);txt(svg,26,y+24,'cat vs '+q.n,14.5,'t-ink','start',600);txt(svg,334,y+24,q.n+' = '+q.v,12.5,'t-muted','end',500,true);
    q.l.forEach((s,j)=>{const g=G(S(.05+j*.1,.17+j*.1)),yy=y+50+j*30;txt(g,26,yy,lab[j],12.5,'t-muted','start',400);txt(g,334,yy,s,13,'t-ink','end',500,true);});
    const g=G(S(.36,.5)),bp=S(.36,.55);box(g,26,y+126,308,10,'line','none',5);box(g,26,y+126,308*q.s*bp,10,q.c,'none',5);txt(g,26,y+166,'similarity = '+q.r,17,q.c,'start',600);txt(g,334,y+166,k?'not very alike':'almost identical',12.5,'t-muted','end',400);}});}},
{title:'The same idea powers semantic search',body:'An <b>embedding model</b> turns a whole sentence or document into one vector. To search, embed the question, compare it with every stored document vector, and return the closest. The top hit shares <b>no keywords</b> with the question, only meaning. This is the retrieval step behind most “chat with your documents” systems.',
 draw(svg,t){const L=base();heading(L,'Search by meaning, not by keywords');const pq=M.seg(t,0,.15);
  if(L.w){chip(G(pq),250,62,500,50,'“How do I reset my password?”','clay-soft','clay',19,'t-ink',600);txt(G(pq),770,93,'→ [4, 3, 0]',16,'t-muted','start',500,true);
   txt(svg,60,150,'stored documents (already embedded)',15,'t-muted','start');txt(svg,470,150,'similarity to the question',15,'t-muted','start');
   DOCS.forEach((d,k)=>{const y=168+k*82,p=M.seg(t,.2+k*.1,.55+k*.1),top=k<2&&M.seg(t,.85,1)>0;box(svg,50,y,390,60,top?'olive-soft':'surface',top?'olive':'line',12);txt(svg,70,y+30+17*.35,d[0],17,'t-ink','start',500);
    box(svg,470,y+12,380,36,'line','none',8);box(svg,470,y+12,Math.max(d[1]*380*p,3),36,k<2?'olive':'mid','none',8);txt(svg,864,y+30+19*.35,(d[1]*p).toFixed(2),19,'t-ink','start',600,true);});
   txt(G(M.seg(t,.85,1)),500,522,'The top matches are handed to the language model as context.',17,'olive','middle',600);}
  else{chip(G(pq),16,40,328,36,'“How do I reset my password?”','clay-soft','clay',14.5,'t-ink',600);txt(svg,16,98,'stored documents and their similarity',12.5,'t-muted','start');
   DOCS.forEach((d,k)=>{const y=108+k*82,p=M.seg(t,.2+k*.1,.55+k*.1),top=k<2&&M.seg(t,.85,1)>0;box(svg,16,y,328,72,top?'olive-soft':'surface',top?'olive':'line',12);txt(svg,30,y+26,d[0],14.5,'t-ink','start',500);
    box(svg,30,y+40,240,18,'line','none',6);box(svg,30,y+40,Math.max(d[1]*240*p,3),18,k<2?'olive':'mid','none',6);txt(svg,282,y+49+15*.35,(d[1]*p).toFixed(2),15,'t-ink','start',600,true);});
   txt(G(M.seg(t,.85,1)),180,456,'Top matches go to the model as context.',13.5,'olive','middle',600);}}}
];
