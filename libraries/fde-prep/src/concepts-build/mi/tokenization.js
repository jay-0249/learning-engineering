const SENT=[['Token',3404],['isation',8082],['·is',374],['·how',1268],['·models',4211],['·read',1373],['·text',1495],['.',13]];
function rowLayout(ws,gap,xc){const tot=ws.reduce((a,b)=>a+b,0)+gap*(ws.length-1);let x=xc-tot/2;return ws.map(w=>{const r={x,w};x+=w+gap;return r;});}
const CNT=[10,5,12,4,5];
const S0=[['h','u','g'],['p','u','g'],['p','u','n'],['b','u','n'],['h','u','g','s']];
const S1=[['h','ug'],['p','ug'],['p','u','n'],['b','u','n'],['h','ug','s']];
const S2=[['h','ug'],['p','ug'],['p','un'],['b','un'],['h','ug','s']];
const S3=[['hug'],['p','ug'],['p','un'],['b','un'],['hug','s']];
const BASEV=['b','g','h','n','p','s','u'],MERGED=['ug','un','hug'],RULES=[['u','g','ug',20],['u','n','un',16],['h','ug','hug',15]],LEN=[113,93,77,62];
const VOC=BASEV.concat(MERGED);
function cdim(L){return L.w?{x0:150,y0:108,rh:76,h:48,cw:40,ex:20,gap:8,fs:19,cx:136}:{x0:58,y0:58,rh:38,h:30,cw:27,ex:13,gap:5,fs:14.5,cx:50};}
function corpus(p,L,S,mg){const d=cdim(L);txt(p,L.w?60:16,d.y0-(L.w?18:10),L.w?'Training text (count × word)':'Training text',L.fs,'t-muted','start');
 S.forEach((row,r)=>{const y=d.y0+r*d.rh;txt(p,d.cx,y+d.h/2+L.fs*.35,CNT[r]+' ×',L.fs,'t-muted','end',500,true);let x=d.x0;
  row.forEach(tok=>{const w=d.cw+(tok.length-1)*d.ex;
   if(mg&&tok===mg.a+mg.b){const wa=d.cw+(mg.a.length-1)*d.ex,wb=d.cw+(mg.b.length-1)*d.ex;
    if(mg.p<.5){const gp=d.gap*(1-mg.p*2);chip(p,x,y,wa,d.h,mg.a,'clay-soft','clay',d.fs);chip(p,x+wa+gp,y,wb,d.h,mg.b,'clay-soft','clay',d.fs);x+=wa+wb+gp+d.gap;}
    else{const ww=M.lerp(wa+wb,w,(mg.p-.5)*2);chip(p,x,y,ww,d.h,tok,'clay-soft','clay',d.fs,'t-ink',600);x+=ww+d.gap;}}
   else{const m=tok.length>1;chip(p,x,y,w,d.h,tok,m?'sky-soft':'surface',m?'sky':'mid',d.fs);x+=w+d.gap;}});});}
/* right-hand panel: vocabulary, merge rules, length counter. nm = merges done, pn = progress of newest one */
function side(p,L,nm,pn,len){const newest=k=>k===nm-1;
 if(L.w){const x=470;txt(p,x,90,'Vocabulary: '+(7+nm)+' tokens',15,'t-muted','start');
  BASEV.forEach((c,k)=>chip(p,x+k*62,104,52,46,c,'surface','mid',19));
  if(nm===0){box(p,x,164,424,46,'none','mid',10,1.5,'5 5');txt(p,x+212,193,'merged tokens will be added here',15,'t-muted','middle',400);}
  for(let k=0;k<nm;k++)chip(G(newest(k)?pn:1,p),x+k*100,164,k===2?90:76,46,MERGED[k],newest(k)?'clay-soft':'sky-soft',newest(k)?'clay':'sky',19,'t-ink',600);
  txt(p,x,262,'Merge rules, in order',15,'t-muted','start');
  if(nm===0)txt(p,x,294,'none yet',17,'t-muted','start',400);
  for(let k=0;k<nm;k++){const r=RULES[k];txt(G(newest(k)?pn:1,p),x,294+k*32,(k+1)+'.  '+r[0]+' + '+r[1]+' → '+r[2]+'    (seen '+r[3]+'×)',17,newest(k)?'clay':'t-ink','start',500,true);}
  txt(p,x,424,'Tokens needed to write the training text',15,'t-muted','start');
  box(p,x,438,424,40,'line','none',8);box(p,x,438,424*len/113,40,'clay-soft','clay',8);txt(p,x+14,438+20+18*.35,Math.round(len)+' tokens',18,'t-ink','start',600);}
 else{const x=204;txt(p,x,62,'Merge rules',12.5,'t-muted','start');
  if(nm===0)txt(p,x,88,'none yet',13,'t-muted','start',400);
  for(let k=0;k<nm;k++){const r=RULES[k];txt(G(newest(k)?pn:1,p),x,88+k*28,(k+1)+'. '+r[0]+'+'+r[1]+' → '+r[2],13.5,newest(k)?'clay':'t-ink','start',500,true);}
  txt(p,19,274,'Vocabulary: '+(7+nm)+' tokens',12.5,'t-muted','start');
  BASEV.forEach((c,k)=>chip(p,19+k*47,284,40,36,c,'surface','mid',15));
  if(nm===0){box(p,19,332,322,36,'none','mid',8,1.5,'5 5');txt(p,180,355,'merged tokens will appear here',12.5,'t-muted','middle',400);}
  for(let k=0;k<nm;k++)chip(G(newest(k)?pn:1,p),19+k*72,332,k===2?72:62,36,MERGED[k],newest(k)?'clay-soft':'sky-soft',newest(k)?'clay':'sky',15,'t-ink',600);
  txt(p,19,404,'Tokens needed to write the training text',12.5,'t-muted','start');
  box(p,19,416,322,34,'line','none',8);box(p,19,416,322*len/113,34,'clay-soft','clay',8);txt(p,31,416+17+15*.35,Math.round(len)+' tokens',15,'t-ink','start',600);}}
function encRow(L,o,t,y,word,note,chars,merged,ids){const P=(a,b)=>M.seg(t,o+a,o+b);
 if(L.w){txt(svg,60,y+25+22*.35,'“'+word+'”',22,'t-ink','start',600);txt(svg,60,y+72,note,15,'t-muted','start',400);
  let x=212;const g1=G(P(0,.1));chars.forEach(c=>{chip(g1,x,y,40,50,c,'surface','mid',19);x+=48;});
  arrow(svg,410,y+25,468,y+25,'mid',2,P(.1,.2));
  const mw=merged.map(m=>40+(m.length-1)*20),ml=rowLayout(mw,8,560),g2=G(P(.18,.3));merged.forEach((m,k)=>chip(g2,ml[k].x,y,ml[k].w,50,m,m.length>1?'sky-soft':'surface',m.length>1?'sky':'mid',19));
  arrow(svg,660,y+25,718,y+25,'mid',2,P(.3,.4));
  const il=rowLayout(ids.map(()=>52),8,820),g3=G(P(.38,.5));ids.forEach((d,k)=>chip(g3,il[k].x,y+3,52,44,String(d),'clay-soft','clay',19,'t-ink',600,true));}
 else{txt(svg,16,y,'“'+word+'” · '+note,14.5,'t-ink','start',600);const cy=y+12;
  let x=16;const g1=G(P(0,.1));chars.forEach(c=>{chip(g1,x,cy,28,32,c,'surface','mid',15);x+=33;});
  arrow(svg,150,cy+16,172,cy+16,'mid',2,P(.1,.2));
  let mx=180;const g2=G(P(.18,.3)),g3=G(P(.38,.5));txt(g3,172,cy+42+14+4,'IDs',12.5,'t-muted','end');
  merged.forEach((m,k)=>{const w=28+(m.length-1)*13;chip(g2,mx,cy,w,32,m,m.length>1?'sky-soft':'surface',m.length>1?'sky':'mid',15);chip(g3,mx,cy+42,w,28,String(ids[k]),'clay-soft','clay',14,'t-ink',600,true);mx+=w+5;});}}
const steps=[
{title:'Models read numbers, not letters',body:'A language model cannot read text. First a <b>tokeniser</b> chops the text into pieces called <b>tokens</b>, and each token is swapped for a whole number, its <b>token ID</b>. Here a real tokeniser turns 6 words into 8 tokens.',
 draw(svg,t){const L=base();heading(L,'Text in, numbers out');const names=SENT.map(s=>s[0]);
  if(L.w){txt(G(M.seg(t,0,.15)),520,116,'“Tokenisation is how models read text.”',26);
   [['text',116],['tokens',218],['token IDs',328]].forEach(r=>txt(svg,36,r[1],r[0],15,'t-muted','start'));
   arrow(svg,520,136,520,172,'mid',2,M.seg(t,.1,.25));arrow(svg,520,250,520,288,'mid',2,M.seg(t,.5,.6));
   const lay=rowLayout(names.map(s=>24+s.length*13),10,520);
   SENT.forEach((s,k)=>{chip(G(M.seg(t,.15+k*.05,.3+k*.05)),lay[k].x,184,lay[k].w,54,s[0],k%2?'sky-soft':'olive-soft',k%2?'sky':'olive',19);
    chip(G(M.seg(t,.55+k*.04,.7+k*.04)),lay[k].x,300,lay[k].w,44,String(s[1]),'surface','mid',15,'t-ink',500,true);});
   const g=G(M.seg(t,.85,1));txt(g,520,424,'6 words  →  8 tokens  →  8 numbers',22,'t-ink','middle',600);
   txt(g,520,462,'A dot (·) marks a space: the space belongs to the token that follows it.',16,'t-muted','middle',400);
   txt(g,520,492,'Real split from cl100k_base, the tokeniser used by GPT-4.',16,'t-muted','middle',400);}
  else{txt(G(M.seg(t,0,.15)),180,66,'“Tokenisation is how models read text.”',14.5);
   [0,1].forEach(r=>{const it=SENT.slice(r*4,r*4+4),lay=rowLayout(it.map(s=>20+s[0].length*10.5),8,180),y=96+r*112;
    it.forEach((s,j)=>{const k=r*4+j;chip(G(M.seg(t,.15+k*.05,.3+k*.05)),lay[j].x,y,lay[j].w,40,s[0],k%2?'sky-soft':'olive-soft',k%2?'sky':'olive',15);
     chip(G(M.seg(t,.55+k*.04,.7+k*.04)),lay[j].x,y+48,lay[j].w,30,String(s[1]),'surface','mid',13,'t-ink',500,true);});});
   const g=G(M.seg(t,.85,1));txt(g,180,352,'6 words → 8 tokens → 8 numbers',16,'t-ink','middle',600);
   txt(g,180,386,'A dot (·) marks a space inside a token.',12.5,'t-muted','middle',400);txt(g,180,408,'Real split: cl100k_base (GPT-4’s tokeniser).',12.5,'t-muted','middle',400);}}},
{title:'Training starts from single characters',body:'How does a tokeniser decide where to cut? The most common method, <b>byte-pair encoding (BPE)</b>, learns it from text. Take a tiny training text of five words with their counts, split every word into characters, and start with a vocabulary of just those <b>7 characters</b>.',
 draw(svg,t){const L=base();heading(L,'BPE training: begin with characters','BPE: begin with characters');corpus(G(M.seg(t,0,.4)),L,S0);side(G(M.seg(t,.4,.9)),L,0,1,113);}},
{title:'Count every pair of neighbours',body:'Look at every pair of tokens sitting side by side and count how often each pair appears. “u g” occurs in hug (10), pug (5) and hugs (5): <b>20 times</b>, more than any other pair.',
 draw(svg,t){const L=base();heading(L,'Which neighbours appear together most?','Count neighbouring pairs');const win=M.seg(t,.7,.9);corpus(svg,L,win>0?S1:S0,win>0?{a:'u',b:'g',p:0}:null);
  const pairs=[['u','g',20],['p','u',17],['u','n',16],['h','u',15],['g','s',5],['b','u',4]];
  if(L.w){const x=470;txt(svg,x,90,'How often each neighbouring pair appears',15,'t-muted','start');
   pairs.forEach((r,k)=>{const y=106+k*60,p=M.seg(t,k*.08,k*.08+.4),hi=k===0&&win>0;chip(svg,x,y,36,40,r[0],hi?'clay-soft':'surface',hi?'clay':'mid',18);chip(svg,x+40,y,36,40,r[1],hi?'clay-soft':'surface',hi?'clay':'mid',18);
    box(svg,x+92,y+3,310*r[2]/20*p,34,hi?'clay':'mid','none',6);txt(svg,x+92+310*r[2]/20*p+10,y+20+18*.35,String(Math.round(r[2]*p)),18,'t-ink','start',600);});
   txt(G(win),x,494,'Most frequent pair: u + g, seen 20 times',17,'clay','start',600);}
  else{const g=G(win);txt(g,204,66,'Most frequent pair',12.5,'t-muted','start');chip(g,204,78,30,32,'u','clay-soft','clay',15);chip(g,238,78,30,32,'g','clay-soft','clay',15);txt(g,204,134,'seen 20 times',13.5,'clay','start',600);
   txt(svg,16,268,'Pair counts',12.5,'t-muted','start');
   pairs.forEach((r,k)=>{const y=278+k*32,p=M.seg(t,k*.08,k*.08+.4),hi=k===0&&win>0;txt(svg,16,y+12+13.5*.35,r[0]+' '+r[1],13.5,hi?'clay':'t-ink','start',600,true);
    box(svg,52,y,240*r[2]/20*p,24,hi?'clay':'mid','none',5);txt(svg,52+240*r[2]/20*p+8,y+12+14.5*.35,String(Math.round(r[2]*p)),14.5,'t-ink','start',600);});}}},
{title:'Merge the winner into one new token',body:'Glue the winning pair together everywhere it appears: <b>u + g → ug</b>. The new token joins the vocabulary and the rule is written down. The same text now needs <b>93 tokens instead of 113</b>.',
 draw(svg,t){const L=base();heading(L,'Merge 1:  u + g  →  ug');corpus(svg,L,S1,{a:'u',b:'g',p:M.seg(t,.05,.6)});side(svg,L,1,M.seg(t,.55,.8),M.lerp(113,93,M.seg(t,.55,.95)));}},
{title:'Repeat: count, merge, count, merge',body:'Count again on the new tokens and merge the next winner: <b>u + n → un</b> (16), then <b>h + ug → hug</b> (15). A whole common word is now a single token. Real tokenisers simply repeat this tens of thousands of times.',
 draw(svg,t){const L=base();const p1=M.seg(t,.02,.42),p2=M.seg(t,.52,.92),second=t>.5;heading(L,second?'Merge 3:  h + ug  →  hug':'Merge 2:  u + n  →  un');
  if(second)corpus(svg,L,S3,{a:'h',b:'ug',p:p2});else corpus(svg,L,S2,{a:'u',b:'n',p:p1});
  if(second)side(svg,L,3,M.seg(t,.75,.92),M.lerp(77,62,M.seg(t,.75,.98)));else side(svg,L,2,M.seg(t,.25,.42),M.lerp(93,77,M.seg(t,.25,.48)));}},
{title:'Using it: encode a word never seen before',body:'To tokenise new text, split it into characters and replay the merge rules in order. “bugs” was never in the training text, yet it becomes <b>b · ug · s</b>, then the IDs <b>0, 7, 5</b>. Any word can be built from pieces, so nothing is ever “unknown”.',
 draw(svg,t){const L=base();heading(L,'Encoding: replay the merges, then look up IDs','Encode: merge, then look up IDs');const used=M.seg(t,.4,.5)>0?[0,7,5]:[];
  if(L.w){txt(svg,60,84,'Final vocabulary (token and its ID)',15,'t-muted','start');
   VOC.forEach((v,k)=>{const x=56+k*90,u=used.includes(k);chip(svg,x,96,78,44,v,u?'clay-soft':(k>=7?'sky-soft':'surface'),u?'clay':(k>=7?'sky':'mid'),19);txt(svg,x+39,162,String(k),16,u?'clay':'t-muted','middle',600,true);});
   [['characters',304],['replay the 3 merges',560],['look up IDs',820]].forEach(c=>txt(svg,c[1],214,c[0],15,'t-muted'));
   encRow(L,0,t,232,'bugs','new word',['b','u','g','s'],['b','ug','s'],[0,7,5]);encRow(L,.42,t,350,'hugs','seen in training',['h','u','g','s'],['hug','s'],[9,5]);
   txt(G(M.seg(t,.92,1)),500,490,'The model never sees letters, only the IDs:  [0, 7, 5]  and  [9, 5]',18,'t-ink','middle',600);}
  else{VOC.forEach((v,k)=>{const x=19+(k%5)*66,y=42+Math.floor(k/5)*56,u=used.includes(k);chip(svg,x,y,58,30,v,u?'clay-soft':(k>=7?'sky-soft':'surface'),u?'clay':(k>=7?'sky':'mid'),14.5);txt(svg,x+29,y+45,String(k),12.5,u?'clay':'t-muted','middle',600,true);});
   encRow(L,0,t,186,'bugs','a new word',['b','u','g','s'],['b','ug','s'],[0,7,5]);encRow(L,.42,t,306,'hugs','seen in training',['h','u','g','s'],['hug','s'],[9,5]);
   const g=G(M.seg(t,.92,1));txt(g,180,430,'The model never sees letters,',14.5,'t-ink','middle',600);txt(g,180,452,'only IDs: [0, 7, 5] and [9, 5]',14.5,'t-ink','middle',600);}}},
{title:'Tokens are not words, and everything is counted in them',body:'Common words become one token; rare words become several. For English, a handy rule of thumb is <b>1 token ≈ ¾ of a word</b> (about 4 characters). It matters because <b>context limits, prices and speed</b> are all measured in tokens, not words.',
 draw(svg,t){const L=base();heading(L,'Tokens are the unit of everything');const p1=M.seg(t,0,.3),p2=M.seg(t,.15,.5);
  const cards=L.w?[['Context window',['The most a model can read','at once. A 200,000-token','window ≈ 150,000 words.']],['Price',['AI services charge per million','tokens, with input and','output priced separately.']],['Speed',['Generation is measured in','tokens per second: one','token is produced at a time.']]]
   :[['Context window',['The most a model can read at once:','200,000 tokens ≈ 150,000 words.']],['Price',['Services charge per million tokens,','input and output priced separately.']],['Speed',['Generation is measured in tokens per','second, one token at a time.']]];
  if(L.w){const x=120,w=760;txt(svg,x,88,'1,000 tokens',17,'t-ink','start',600);box(svg,x,98,w*p1,36,'clay','none',8);
   txt(svg,x,168,'≈ '+Math.round(750*p2)+' English words',17,'t-ink','start',600);box(svg,x,178,w*.75*p2,36,'olive','none',8);
   txt(G(M.seg(t,.4,.55)),500,254,'Rule of thumb: 1 token ≈ ¾ of a word ≈ 4 characters of English',17,'t-muted','middle',400);
   cards.forEach((c,k)=>{const g=G(M.seg(t,.5+k*.12,.7+k*.12)),cx=40+k*315;box(g,cx,290,290,180,'surface','line',14);box(g,cx,290,290,6,k===0?'sky':k===1?'clay':'olive','none',3);
    txt(g,cx+22,334,c[0],19,'t-ink','start',600);lines(g,cx+22,370,c[1],15.5,26,'t-muted','start',400);});}
  else{const x=20,w=320;txt(svg,x,60,'1,000 tokens',14.5,'t-ink','start',600);box(svg,x,68,w*p1,24,'clay','none',6);
   txt(svg,x,116,'≈ '+Math.round(750*p2)+' English words',14.5,'t-ink','start',600);box(svg,x,124,w*.75*p2,24,'olive','none',6);
   txt(G(M.seg(t,.4,.55)),180,174,'1 token ≈ ¾ of a word ≈ 4 characters',13,'t-muted','middle',400);
   cards.forEach((c,k)=>{const g=G(M.seg(t,.5+k*.12,.7+k*.12)),y=196+k*92;box(g,16,y,328,80,'surface','line',12);box(g,16,y,5,80,k===0?'sky':k===1?'clay':'olive','none',2);
    txt(g,34,y+25,c[0],14.5,'t-ink','start',600);lines(g,34,y+46,c[1],12.5,19,'t-muted','start',400);});}}},
{title:'Odd failures that tokens explain',body:'Because the model sees token IDs, not letters or digits, some “easy” tasks are strangely hard. <b>strawberry</b> arrives as three chunks, so counting its r’s means recalling the spelling hidden inside each one. Long numbers are cut into arbitrary chunks, which makes exact arithmetic fragile.',
 draw(svg,t){const L=base();heading(L,'Why tokens trip models up');
  const P=[{ti:'Counting letters',w:'strawberry',c:['str','aw','berry'],id:[496,675,15717],tx:L.w?['“How many r’s?” The model sees','3 numbers, not 10 letters. The r’s','are hidden inside the tokens.']:['“How many r’s?” The model sees 3','numbers, not 10 letters: the r’s are','hidden inside the tokens.']},
   {ti:'Long numbers',w:'1234567',c:['123','456','7'],id:[4513,10961,22],tx:L.w?['Digits are cut into arbitrary chunks,','not units, tens and hundreds, so','exact arithmetic is error-prone.']:['Digits are cut into arbitrary chunks,','not units, tens and hundreds, so','exact arithmetic is error-prone.']}];
  P.forEach((q,k)=>{const o=k*.4,S=(a,b)=>M.seg(t,o+a,o+b);
   if(L.w){const x=40+k*475,cx=x+222;box(svg,x,68,445,450,'surface','line',16);txt(svg,x+24,104,q.ti,15,'t-muted','start');txt(G(S(0,.12)),cx,160,q.w,30,'t-ink','middle',600);
    arrow(svg,cx,178,cx,208,'mid',2,S(.1,.2));const lay=rowLayout(q.c.map(s=>34+s.length*14),10,cx);
    q.c.forEach((s,j)=>{chip(G(S(.18+j*.04,.3+j*.04)),lay[j].x,220,lay[j].w,52,s,j%2?'sky-soft':'olive-soft',j%2?'sky':'olive',20);chip(G(S(.3+j*.04,.42+j*.04)),lay[j].x,284,lay[j].w,40,String(q.id[j]),'surface','mid',15,'t-ink',500,true);});
    lines(G(S(.42,.55)),cx,388,q.tx,16.5,28,'t-ink','middle',400);}
   else{const y=40+k*220;box(svg,12,y,336,212,'surface','line',14);txt(svg,26,y+22,q.ti,12.5,'t-muted','start');txt(G(S(0,.12)),180,y+50,q.w,20,'t-ink','middle',600);
    const lay=rowLayout(q.c.map(s=>24+s.length*10.5),8,180);
    q.c.forEach((s,j)=>{chip(G(S(.18+j*.04,.3+j*.04)),lay[j].x,y+62,lay[j].w,34,s,j%2?'sky-soft':'olive-soft',j%2?'sky':'olive',15);chip(G(S(.3+j*.04,.42+j*.04)),lay[j].x,y+102,lay[j].w,28,String(q.id[j]),'surface','mid',13,'t-ink',500,true);});
    lines(G(S(.42,.55)),180,y+156,q.tx,12.5,19,'t-ink','middle',400);}});}}
];
