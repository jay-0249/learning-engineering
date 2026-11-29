const TK=['The','cat','sat'];
function geo(L){return L.w?{P:[100,520,915],tap:[210,650],plus:[390,830],norm:[[160,228,100,34],[600,228,100,34]],bx:[[150,70,290,120],[590,70,290,120]]}
 :{P:[75,258,442],tap:[120,304],plus:[214,398],norm:[[112,104,60,32],[112,288,60,32]],bx:[[186,60,162,136],[186,236,162,136]]};}
function curve(p,x1,y1,cx,cy,x2,y2,col,sw,prog){if(prog<=0)return;M.el('path',{d:'M'+x1+' '+y1+' Q'+cx+' '+cy+' '+x2+' '+y2,pathLength:1,style:'fill:none;stroke:'+cv(col)+';stroke-width:'+sw+';stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:'+(1-prog)},p);}
function parcel(L,pos,a1,a2,p){p=p||svg;TK.forEach((s,k)=>{const x=L.w?pos-36:34,y=L.w?311+k*27:pos-27+k*19,w=L.w?72:52,h=L.w?24:16;box(p,x,y,w,h,'surface','mid',5);
  if(a1>0)M.el('rect',{x:x+w-(L.w?20:14),y:y+3,width:L.w?7:5,height:h-6,rx:2,opacity:a1,style:'fill:var(--clay)'},p);if(a2>0)M.el('rect',{x:x+w-(L.w?11:8),y:y+3,width:L.w?7:5,height:h-6,rx:2,opacity:a2,style:'fill:var(--olive)'},p);
  txt(p,x+(w-(L.w?20:14))/2+2,y+h/2+(L.w?15:12.5)*.35,s,L.w?15:12.5,'t-ink','middle',500);});}
function along(pts,p){let tot=0;const ls=[];for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);ls.push(l);tot+=l;}let d=p*tot;for(let i=0;i<ls.length;i++){if(d<=ls[i]||i===ls.length-1){const f=Math.min(1,d/ls[i]);return [M.lerp(pts[i][0],pts[i+1][0],f),M.lerp(pts[i][1],pts[i+1][1],f)];}d-=ls[i];}}
function dot(L,pts,p,col){if(p<=0||p>=1)return;const q=along(pts,p);M.el('circle',{cx:q[0],cy:q[1],r:L.w?8:6,style:'fill:'+cv(col)+';stroke:var(--surface);stroke-width:2'},svg);}
/* the block: belt + two stations. oa/om = opacity of the attention / MLP station, pa/pm = activity inside them */
function scene(L,oa,om,pa,pm){const g=geo(L);
 if(L.w){box(svg,40,304,920,92,'line','none',14);for(let x=70;x<950;x+=44)txt(svg,x,403+8,'›',15,'t-muted');txt(svg,44,296,'residual stream',15,'t-muted','start');}
 else{box(svg,28,46,64,428,'line','none',12);}
 [0,1].forEach(i=>{const G1=G(i?om:oa),b=g.bx[i],n=g.norm[i],col=i?'olive':'sky',tp=g.tap[i],pl=g.plus[i],act=i?pm:pa;
  if(L.w){arrow(G1,tp,304,tp,n[1]+n[3]+3,'mid',2);arrow(G1,tp,n[1],tp,b[1]+b[3]+3,'mid',2);arrow(G1,pl,b[1]+b[3],pl,334,'mid',2);}
  else{arrow(G1,92,tp,n[0]-2,tp,'mid',2);arrow(G1,n[0]+n[2],tp,b[0]-2,tp,'mid',2);ln(G1,220,b[1]+b[3],220,pl,'mid',2);arrow(G1,220,pl,74,pl,'mid',2);}
  chip(G1,n[0],n[1],n[2],n[3],'Norm','surface','mid',L.w?15:12.5);box(G1,b[0],b[1],b[2],b[3],col+'-soft',col,14,2);
  txt(G1,b[0]+(L.w?16:12),b[1]+(L.w?28:22),i?'MLP':'Attention',L.w?18:14.5,'t-ink','start',600);
  if(L.w)txt(G1,b[0]+b[2]-16,b[1]+28,i?'each token thinks alone':'tokens talk',15,'t-muted','end',400);else txt(G1,b[0]+12,b[1]+40,i?'each token alone':'tokens talk',12.5,'t-muted','start',400);
  const cx=L.w?[b[0]+55,b[0]+145,b[0]+235]:[b[0]+30,b[0]+81,b[0]+132],ny=L.w?b[1]+80:b[1]+(i?70:98);
  if(!i){TK.forEach((s,k)=>chip(G1,cx[k]-(L.w?35:22),ny,L.w?70:44,L.w?28:24,s,'surface','sky',L.w?15:12.5));
   const cy=ny-(L.w?50:44);curve(G1,cx[2],ny-2,(cx[2]+cx[1])/2,cy+(L.w?22:16),cx[1],ny-2,'clay',L.w?5:4,M.seg(act,0,.5));curve(G1,cx[1],ny-2,(cx[1]+cx[0])/2,cy+(L.w?22:16),cx[0],ny-2,'clay',L.w?3:2.5,M.seg(act,.2,.7));curve(G1,cx[2],ny-2,cx[1],cy-(L.w?4:6),cx[0],ny-2,'clay',2,M.seg(act,.4,.9));}
  else{const hw=L.w?32:20,a=L.w?6:5,bb=L.w?22:17,cy=ny-(L.w?8:0)+(L.w?0:6);TK.forEach((s,k)=>{const P=[[cx[k]-hw,cy-a],[cx[k],cy-bb],[cx[k]+hw,cy-a],[cx[k]+hw,cy+a],[cx[k],cy+bb],[cx[k]-hw,cy+a]].map(q=>q.join(',')).join(' ');
    M.el('polygon',{points:P,style:'fill:var(--surface);stroke:var(--olive);stroke-width:1.5'},G1);M.el('polygon',{points:P,opacity:M.seg(act,k*.2,k*.2+.4)*.8,style:'fill:var(--olive)'},G1);
    txt(G1,cx[k],cy+bb+(L.w?17:16),s,L.w?15:12.5,'t-ink','middle',500);});}
  const px=L.w?pl:60,py=L.w?350:pl,r=L.w?15:11;M.el('circle',{cx:px,cy:py,r,style:'fill:var(--surface);stroke:var(--ink);stroke-width:2'},G1);txt(G1,px,py+(L.w?7:5.5),'+',L.w?22:16,'t-ink','middle',600);});
 return g;}
function note(L,p,a,b){const g=G(p);if(L.w){txt(g,500,462,a,20,'t-ink','middle',600);if(b)txt(g,500,500,b,16,'t-muted','middle',400);}}
const steps=[
{title:'The residual stream: a conveyor belt of vectors',body:'Picture a conveyor belt running through the whole model. Each token rides it as a parcel: a list of numbers (768 of them in GPT-2 small) that holds everything the model knows about that token so far. Engineers call this belt the <b>residual stream</b>. Each block reads from it and adds to it.',
 draw(svg,t){const L=base();heading(L,'Every token rides a conveyor belt','Each token rides a conveyor belt');const g=scene(L,.3,.3,0,0);parcel(L,M.lerp(L.w?-40:20,g.P[0],M.seg(t,0,.6)),0,0);
  if(L.w){const n=G(M.seg(t,.6,.9));txt(n,500,462,'One parcel per token, 768 numbers each, carried through every block',20,'t-ink','middle',600);txt(n,500,500,'Two work stations sit beside the belt: attention, then a small network called an MLP.',16,'t-muted','middle',400);}
  else{lines(G(M.seg(t,.6,.9)),108,424,['One parcel per token, 768 numbers','each. Two stations sit beside the','belt: attention, then an MLP.'],12.5,18,'t-muted','start',400);}}},
{title:'Station 1: tidy up, then let tokens talk',body:'A copy of every parcel is taken off the belt. First a <b>norm</b> step rescales the numbers to a steady size, like setting a sensible volume. Then <b>attention</b> lets the tokens exchange information: “sat” can pull in what it needs from “cat”.',
 draw(svg,t){const L=base();heading(L,'Norm → attention: tokens share information','Norm → attention: tokens talk');const g=scene(L,1,.3,M.seg(t,.45,1),0);parcel(L,g.P[0],0,0);
  dot(L,L.w?[[210,304],[210,190]]:[[92,120],[186,120]],M.seg(t,0,.45),'sky');
  if(L.w)note(L,M.seg(t,.6,.9),'A copy leaves the belt; the original stays where it is','Attention is the only place in the block where tokens see one another.');
  else lines(G(M.seg(t,.6,.9)),108,424,['A copy leaves the belt; the original','stays. Attention is the only place','where tokens see one another.'],12.5,18,'t-muted','start',400);}},
{title:'Add the result back onto the belt',body:'Attention’s output is <b>added</b> to the parcel rather than replacing it, like writing a note in the margin instead of rewriting the page. Nothing already known is lost, and this add-don’t-replace design is what lets very deep models train at all.',
 draw(svg,t){const L=base();heading(L,'Add, don’t replace');const g=scene(L,1,.3,1,0),pp=M.seg(t,.3,.85);parcel(L,M.lerp(g.P[0],g.P[1],pp),M.seg(t,.4,.6),0);
  dot(L,L.w?[[390,190],[390,336]]:[[220,196],[220,214],[74,214]],M.seg(t,0,.4),'clay');
  if(L.w)note(L,M.seg(t,.6,.9),'x  ←  x + Attention(Norm(x))','The clay stripe is what attention wrote. The original vector is still underneath.');
  else{const n=G(M.seg(t,.6,.9));txt(n,108,424,'x ← x + Attention(Norm(x))',13,'t-ink','start',600,true);lines(n,108,444,['The clay stripe is what attention','added. The original is still there.'],12.5,18,'t-muted','start',400);}}},
{title:'Station 2: each token thinks on its own',body:'Next comes the <b>MLP</b> (multi-layer perceptron), a small ordinary neural network. It handles each token separately: no talking this time. It stretches the vector to 4 times its width, applies a simple bend to the numbers, and squeezes it back. This is where much of the model’s stored knowledge is used.',
 draw(svg,t){const L=base();heading(L,'Norm → MLP: every token processed alone','Norm → MLP: tokens think alone');const g=scene(L,.3,1,1,M.seg(t,.45,1));parcel(L,g.P[1],1,0);
  dot(L,L.w?[[650,304],[650,190]]:[[92,304],[186,304]],M.seg(t,0,.45),'olive');
  if(L.w)note(L,M.seg(t,.6,.9),'768 numbers  →  3,072  →  768','Widen, bend, narrow: the same small network is applied to every token independently.');
  else{const n=G(M.seg(t,.6,.9));txt(n,108,424,'768 → 3,072 → 768',13.5,'t-ink','start',600,true);lines(n,108,444,['Widen, bend, narrow: the same small','network runs on every token.'],12.5,18,'t-muted','start',400);}}},
{title:'Add again: one block complete',body:'The MLP’s output is added to the belt too. That is one whole <b>transformer block</b>: tidy, talk, add; tidy, think, add. The parcel leaves carrying its original contents plus two rounds of notes.',
 draw(svg,t){const L=base();heading(L,'One block = talk, add, think, add');const g=scene(L,1,1,1,1),pp=M.seg(t,.3,.85);parcel(L,M.lerp(g.P[1],g.P[2],pp),1,M.seg(t,.4,.6));
  dot(L,L.w?[[830,190],[830,336]]:[[220,372],[220,398],[74,398]],M.seg(t,0,.4),'olive');
  if(L.w)note(L,M.seg(t,.6,.9),'x  ←  x + MLP(Norm(x))','Attention moves information between tokens; the MLP works on each token where it stands.');
  else{const n=G(M.seg(t,.6,.9));txt(n,108,424,'x ← x + MLP(Norm(x))',13,'t-ink','start',600,true);lines(n,108,444,['Attention moves information; the','MLP works on each token in place.'],12.5,18,'t-muted','start',400);}}},
{title:'Stack the same block many times',body:'A model is this block repeated: 12 times in GPT-2 small, 32 times in Llama 3 8B. Each copy has its own learned numbers. Early blocks tend to sort out grammar and nearby words; later ones handle meaning and the prediction itself. In each block the MLP holds about <b>two thirds</b> of the numbers.',
 draw(svg,t){const L=base();heading(L,'A model is the same block, stacked');const p=M.seg(t,0,.7),n=Math.min(12,Math.floor(p*12)+1),bp=M.seg(t,.6,.9);
  if(L.w){ln(svg,40,150,960,150,'mid',3);for(let k=0;k<12;k++){const x=58+k*74,on=p*12>=k+.5||p>=1;box(svg,x,100,62,50,on?'sky-soft':'surface',on?'sky':'mid',6);box(svg,x,150,62,50,on?'olive-soft':'surface',on?'olive':'mid',6);txt(svg,x+31,131,'A',16,'t-ink','middle',600);txt(svg,x+31,181,'M',16,'t-ink','middle',600);txt(svg,x+31,224,String(k+1),15,'t-muted','middle',500,true);}
   M.el('circle',{cx:40+p*920,cy:150,r:9,style:'fill:var(--clay);stroke:var(--surface);stroke-width:2'},svg);txt(svg,500,270,'Block '+n+' of 12   ·   A = attention, M = MLP',18,'t-ink','middle',600);
   const g=G(M.seg(t,.55,.7));txt(g,120,318,'Learned numbers inside one GPT-2 small block: 7.09 million',15,'t-muted','start');box(g,120,330,760/3*bp,44,'sky','none',8);box(g,120+760/3+4,330,(760*2/3-4)*bp,44,'olive','none',8);
   txt(g,120,402,'Attention 2.36M (one third)',16,'sky','start',600);txt(g,880,402,'MLP 4.72M (two thirds)',16,'olive','end',600);
   const g2=G(M.seg(t,.85,1));txt(g2,500,462,'GPT-2 small: 12 blocks hold 85 million of its 124 million numbers.',17,'t-ink','middle',500);txt(g2,500,496,'Llama 3 8B: 32 blocks. Bigger models are mostly more, and wider, blocks.',17,'t-muted','middle',400);}
  else{for(let k=0;k<12;k++){const x=20+(k%4)*82,y=46+Math.floor(k/4)*64,on=p*12>=k+.5||p>=1;box(svg,x,y,37,50,on?'sky-soft':'surface',on?'sky':'mid',6);box(svg,x+37,y,37,50,on?'olive-soft':'surface',on?'olive':'mid',6);txt(svg,x+18.5,y+30,'A',13.5,'t-ink','middle',600);txt(svg,x+55.5,y+30,'M',13.5,'t-ink','middle',600);}
   txt(svg,180,258,'Block '+n+' of 12 · A = attention, M = MLP',13.5,'t-ink','middle',600);
   const g=G(M.seg(t,.55,.7));txt(g,20,292,'Numbers in one GPT-2 small block: 7.09 million',12.5,'t-muted','start');box(g,20,302,320/3*bp,28,'sky','none',6);box(g,20+320/3+3,302,(320*2/3-3)*bp,28,'olive','none',6);
   txt(g,20,350,'Attention 2.36M',13,'sky','start',600);txt(g,340,350,'MLP 4.72M (two thirds)',13,'olive','end',600);
   const g2=G(M.seg(t,.85,1));lines(g2,180,396,['GPT-2 small: 12 blocks hold 85 million','of its 124 million numbers.'],13,20,'t-ink','middle',500);txt(g2,180,452,'Llama 3 8B: 32 blocks.',12.5,'t-muted','middle',400);}}},
{title:'The exit: turn the final vector into scores',body:'After the last block, the vector at the <b>final position</b> holds the model’s best guess about what comes next. One more norm, then the <b>unembedding</b> compares it with every token in the vocabulary and gives each a raw score, called a <b>logit</b>: 50,257 scores in GPT-2. Choosing from them is the next topic.',
 draw(svg,t){const L=base();heading(L,'From the final vector to a score for every token','Final vector → a score per token');
  const C=[['on',6.1],['down',4.9],['there',3.2],['up',2.5],['by',1.8]],a1=M.seg(t,.1,.2),a2=M.seg(t,.25,.35),a3=M.seg(t,.4,.5);
  if(L.w){txt(svg,95,162,'after the last block',15,'t-muted');TK.forEach((s,k)=>chip(svg,50,176+k*40,90,34,s,k===2?'clay-soft':'surface',k===2?'clay':'mid',16,'t-ink',k===2?600:500));
   lines(svg,50,326,['the last position','predicts what','comes next'],15,22,'t-muted','start',400);arrow(svg,144,273,186,273,'clay',2,a1);chip(G(a1),190,250,80,46,'Norm','surface','mid',16);arrow(svg,274,273,310,273,'mid',2,a2);
   const g=G(a2);box(g,314,196,220,154,'sky-soft','sky',14,2);txt(g,424,236,'Unembedding',18,'t-ink','middle',600);lines(g,424,268,['compares the vector','with every token in','the vocabulary'],15,22,'t-muted','middle',400);
   arrow(svg,538,273,584,273,'mid',2,a3);txt(G(a3),600,78,'logits: one raw score per token',15,'t-muted','start');
   C.forEach((c,k)=>{const y=92+k*58,p=M.seg(t,.45+k*.06,.7+k*.06);txt(G(a3),660,y+17+17*.35,c[0],17,'t-ink','end',600);box(svg,674,y,c[1]*30*p,34,k===0?'clay':'mid','none',7);txt(G(p),674+c[1]*30*p+10,y+17+17*.35,(c[1]*p).toFixed(1),17,'t-ink','start',600,true);});
   txt(G(M.seg(t,.8,.9)),674,406,'⋮  and 50,252 more',16,'t-muted','start',400);
   const g2=G(M.seg(t,.88,1));txt(g2,500,472,'Logits are raw scores, not probabilities yet. Turning them into one chosen word comes next.',17,'t-ink','middle',500);txt(g2,500,504,'Scores shown are illustrative.',15,'t-muted','middle',400);}
  else{chip(svg,60,42,240,34,'final vector for “sat”','clay-soft','clay',14,'t-ink',600);arrow(svg,180,78,180,92,'mid',2,a1);chip(G(a1),130,94,100,30,'Norm','surface','mid',13.5);arrow(svg,180,126,180,140,'mid',2,a2);
   chip(G(a2),40,142,280,36,'Unembedding: score every token','sky-soft','sky',13.5,'t-ink',600);arrow(svg,180,180,180,196,'mid',2,a3);
   C.forEach((c,k)=>{const y=204+k*36,p=M.seg(t,.45+k*.06,.7+k*.06);txt(G(a3),92,y+12+14.5*.35,c[0],14.5,'t-ink','end',600);box(svg,100,y,c[1]*30*p,24,k===0?'clay':'mid','none',5);txt(G(p),100+c[1]*30*p+8,y+12+14*.35,(c[1]*p).toFixed(1),14,'t-ink','start',600,true);});
   txt(G(M.seg(t,.8,.9)),100,400,'⋮  and 50,252 more tokens',12.5,'t-muted','start',400);
   const g2=G(M.seg(t,.88,1));txt(g2,180,436,'Logits are raw scores, not probabilities yet.',12.5,'t-ink','middle',500);txt(g2,180,458,'Scores shown are illustrative.',12.5,'t-muted','middle',400);}}}
];
