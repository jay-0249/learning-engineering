const K='var(--clay)',OL='var(--olive)',MU='var(--muted)',SK='var(--sky)',AM='var(--amber)';
/* grid of cells standing for a matrix */
function mat(p,x,y,w,h,rows,cols,fill,stroke,o={}){const g=o.gap===undefined?2:o.gap,cw=(w-g*(cols-1))/cols,ch=(h-g*(rows-1))/rows;
 for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)M.el('rect',{x:x+c*(cw+g),y:y+r*(ch+g),width:cw,height:ch,rx:Math.min(3,cw/4),style:`fill:${typeof fill==='function'?fill(r,c):fill}`,opacity:o.cop?o.cop(r,c):1},p);
 M.el('rect',{x:x-4,y:y-4,width:w+8,height:h+8,rx:8,style:`fill:none;stroke:${stroke};stroke-width:2`},p);}
function lock(p,x,y,s,col){M.el('rect',{x:x-7*s,y:y-2*s,width:14*s,height:11*s,rx:2.5*s,style:`fill:${col}`},p);M.el('path',{d:`M${x-4*s} ${y-2*s}v${-3*s}a${4*s} ${4*s} 0 0 1 ${8*s} 0v${3*s}`,style:`fill:none;stroke:${col};stroke-width:${2.2*s}`},p);}
/* layout shared by the W / B / A steps */
function lay(L){return L.w?{wx:90,wy:96,ws:290,n:12,bx:520,bw:44,ax:604,ay:130,ah:44,gap:40}:{wx:20,wy:74,ws:150,n:10,bx:206,bw:22,ax:206,ay:74,ah:22,gap:14};}
function drawW(L,g,o={}){const a=lay(L);const frozen=o.frozen;mat(g,a.wx,a.wy,a.ws,a.ws,a.n,a.n,frozen?'var(--mid)':(o.fill||'var(--clay)'),frozen?'var(--mid)':(o.stroke||K),{cop:o.cop});
 txt(g,a.wx+a.ws/2,a.wy+a.ws+(L.w?30:22),o.label||'W · 4,096 × 4,096',L.f,{w:600});
 if(o.sub)txt(g,a.wx+a.ws/2,a.wy+a.ws+(L.w?56:42),o.sub,L.fs,{c:o.subc||'t-muted'});
 if(frozen){const s=L.w?2.6:1.7;M.el('circle',{cx:a.wx+a.ws/2,cy:a.wy+a.ws/2,r:16*s,style:'fill:var(--surface);stroke:var(--mid);stroke-width:2',opacity:o.lop===undefined?1:o.lop},g);const lg=G(o.lop===undefined?1:o.lop,g);lock(lg,a.wx+a.ws/2,a.wy+a.ws/2-1.5*s,s,'var(--muted)');}}
/* B (tall, d×r) and A (wide, r×d). desktop: side by side to the right of W; phone: to the right, stacked */
function geoBA(L){const a=lay(L);return L.w?{B:{x:560,y:96,w:40,h:290},A:{x:650,y:221,w:290,h:40}}:{B:{x:212,y:74,w:22,h:150},A:{x:212,y:258,w:132,h:22}};}
function drawBA(L,g,o={}){const q=geoBA(L),n=L.w?12:10;mat(g,q.B.x,q.B.y,q.B.w,q.B.h,n,2,o.bfill||'var(--clay)',K);mat(g,q.A.x,q.A.y,q.A.w,q.A.h,2,n,o.afill||'var(--sky)',SK);
 if(L.w){txt(g,q.B.x+q.B.w/2,q.B.y-16,'B',20,{w:600,c:K});txt(g,q.B.x+q.B.w/2,q.B.y+q.B.h+30,'4,096 × 8',L.fs,{c:'t-muted'});
  txt(g,q.A.x+q.A.w/2,q.A.y-16,'A',20,{w:600,c:SK});txt(g,q.A.x+q.A.w/2,q.A.y+q.A.h+30,'8 × 4,096',L.fs,{c:'t-muted'});txt(g,(q.B.x+q.B.w+q.A.x)/2,q.A.y+q.A.h/2+7,'×',22,{w:600});}
 else{txt(g,q.B.x+q.B.w+10,q.B.y+22,'B',16,{w:600,c:K,a:'start'});txt(g,q.B.x+q.B.w+10,q.B.y+42,'4,096 × 8',12.5,{c:'t-muted',a:'start'});txt(g,q.B.x+q.B.w+10,q.B.y+62,'trainable',12.5,{c:K,a:'start'});
  txt(g,q.A.x,q.A.y-12,[['A ',SK,600],[' 8 × 4,096','var(--muted)']],13,{a:'start'});}
 return q;}
function notes(L,lines,t,a=.4,b=1,y0){lines.forEach((s,k)=>{const n=lines.length,op=M.seg(t,a+(b-a)*k/n,a+(b-a)*(k+1)/n);
 if(L.w)txt(svg,500,(y0||500)+k*30,s.t||s,s.size||(k?17:20),{c:s.c,w:s.w,op});else txt(svg,180,(y0||330)+k*26,s.t||s,s.size||14,{c:s.c,w:s.w,op});});}
function bars(L,t,rows,max,y0,fmtv){const x0=L.w?250:16,mw=L.w?600:240,gap=L.w?96:84,h=L.w?40:30;
 rows.forEach((r,k)=>{const y=y0+k*gap,p=M.seg(t,k*.2,k*.2+.5),bw=Math.max(4,mw*(r[1]/max)*p);
  txt(svg,L.w?x0-16:x0,L.w?y+h/2+6:y-9,r[0],L.w?17:13.5,{a:L.w?'end':'start',c:'t-muted'});M.el('rect',{x:x0,y,width:mw,height:h,rx:8,style:'fill:var(--line)'},svg);
  M.el('rect',{x:x0,y,width:bw,height:h,rx:Math.min(8,bw/2),style:`fill:${r[2]}`},svg);txt(svg,x0+bw+10,y+h/2+L.f*.36,fmtv(r[1]*p,r),L.f,{a:'start',w:600});});}
const steps=[
{title:'Full fine-tuning moves every weight',body:'A language model is mostly big grids of numbers called <b>weight matrices</b>. One of them in an 8-billion-parameter model is 4,096 × 4,096: nearly <b>16.8 million</b> numbers. Ordinary fine-tuning (teaching the model a new skill) adjusts every one of them, in every matrix. That needs a lot of memory, and you end up with a full-size copy of the model per task.',
 draw(svg,t){const L=base();heading(L,L.w?'One weight matrix: 16.8 million numbers to adjust':'One matrix: 16.8 million numbers');const a=lay(L);const g=G(1);
  drawW(L,g,{cop:(r,c)=>M.seg(t,(r+c)/(2*a.n)*.6,(r+c)/(2*a.n)*.6+.25)*.75+.25,sub:'every cell is trainable',subc:K});
  if(L.w){txt(svg,470,170,'4,096 × 4,096 =',20,{a:'start',c:'t-muted',op:M.seg(t,.3,.6)});txt(svg,470,220,Math.round(16777216*M.seg(t,.3,.8)).toLocaleString('en-GB'),38,{a:'start',w:600,c:K});
   txt(svg,470,260,'numbers in this one matrix',17,{a:'start',c:'t-muted',op:M.seg(t,.5,.8)});txt(svg,470,320,'A model has hundreds of matrices like it.',17,{a:'start',op:M.seg(t,.6,.9)});txt(svg,470,350,'Full fine-tuning changes them all.',17,{a:'start',op:M.seg(t,.7,1)});notes(L,[{t:'Heavy to train, and every new task leaves you with another full-size copy of the model.',c:'t-muted',size:17}],t,.7,1,500);}
  else{txt(svg,264,120,'4,096 × 4,096',13.5,{c:'t-muted'});txt(svg,264,150,(16777216*M.seg(t,.3,.8)/1e6).toFixed(1)+' M',24,{w:600,c:K});txt(svg,264,172,'numbers',13,{c:'t-muted'});
   notes(L,['A model has hundreds of these.','Full fine-tuning changes them all:',{t:'heavy to train, heavy to store.',c:K,w:600}],t,.5,1,340);}}},
{title:'LoRA step 1: freeze the big matrix',body:'<b>LoRA</b> (low-rank adaptation) starts by <b>freezing</b> the original matrix W: its numbers are locked and never change. Everything the model already knows stays exactly as it was. Think of a printed textbook: rather than reprinting it, we are going to add a small sticky note.',
 draw(svg,t){const L=base();heading(L,L.w?'Freeze W: the original knowledge is locked':'Freeze W: knowledge is locked');const p=M.seg(t,.1,.6);const g0=G(1-p),g1=G(p);drawW(L,g0,{});drawW(L,g1,{frozen:true,lop:M.seg(t,.4,.8),sub:'frozen: never updated'});
  if(L.w){txt(svg,470,190,'W stays exactly as it is.',20,{a:'start',w:600,op:M.seg(t,.4,.7)});txt(svg,470,232,'No gradients are kept for it,',17,{a:'start',c:'t-muted',op:M.seg(t,.5,.8)});txt(svg,470,260,'so training needs far less memory.',17,{a:'start',c:'t-muted',op:M.seg(t,.5,.8)});txt(svg,470,316,'Next: a small trainable add-on.',17,{a:'start',op:M.seg(t,.7,1)});notes(L,[{t:'Like a printed textbook: we will not reprint it, we will add a sticky note.',c:'t-muted',size:17}],t,.7,1,500);}
  else{txt(svg,264,130,'W is locked.',15,{w:600,op:M.seg(t,.4,.7)});txt(svg,264,156,'Nothing in it',13,{c:'t-muted',op:M.seg(t,.5,.8)});txt(svg,264,174,'will change.',13,{c:'t-muted',op:M.seg(t,.5,.8)});
   notes(L,['Like a printed textbook:','we will not reprint it,',{t:'we will add a sticky note.',w:600}],t,.5,1,340);}}},
{title:'LoRA step 2: add two thin matrices',body:'Beside W we add two small matrices: <b>B</b> (tall and thin, 4,096 × 8) and <b>A</b> (short and wide, 8 × 4,096). Multiplying them gives a full-size 4,096 × 4,096 grid of <b>changes</b>, written ΔW (“delta W”). Only B and A are trained. The 8 is the <b>rank</b>, r: how wide the bottleneck is.',
 draw(svg,t){const L=base();heading(L,L.w?'The change to W is built from two thin matrices':'The change = B × A');drawW(L,svg,{frozen:true,sub:L.w?'frozen':'frozen'});const g=G(M.seg(t,.1,.5));const q=drawBA(L,g);
  if(L.w){txt(svg,470,q.A.y+q.A.h/2+8,'+',30,{w:600,op:M.seg(t,.1,.5)});txt(svg,q.A.x+q.A.w/2,q.A.y+q.A.h+62,'trainable',L.fs,{c:K,w:600,op:M.seg(t,.3,.6)});
   notes(L,[[['output = W·x + '],['B·A',K,600],['·x      change to W:  ΔW = '],['B × A',K,600]],{t:'rank r = 8: every change must squeeze through just 8 numbers in the middle',c:'t-muted'}],t,.5,1);}
  else notes(L,[[['output = W·x + '],['B·A',K,600],['·x']],[['change to W:  ΔW = '],['B × A',K,600]],{t:'rank r = 8: the width of the thin side',c:'t-muted'},{t:'Only B and A are trained.',w:600}],t,.5,1,326);}},
{title:'A tiny example: 8 numbers make 16',body:'Shrink it to see the trick. B has 4 numbers, A has 4 numbers. Each cell of the 4 × 4 result is one number from B times one from A: for example 2 × (−1) = <b>−2</b>. So 8 trained numbers fill a 16-cell grid. The catch: the rows are all multiples of each other, so the change is simple (“low rank”), which turns out to be enough for most fine-tuning.',
 draw(svg,t){const L=base();heading(L,L.w?'Rank 1 by hand: a column times a row':'Rank 1: a column times a row');const Bv=[1,0,2,-1],Av=[0.5,0,-1,2];
  const c=L.w?74:44,gp=L.w?8:5,bx=L.w?250:44,by=L.w?170:118,ax=bx+c+(L.w?50:26),ay=by-c-(L.w?30:20),f=L.w?20:14;
  const cell=(x,y,v,fill,stroke,op=1,bold)=>{const g=G(op);box(g,x,y,c,c,fill,stroke,8);txt(g,x+c/2,y+c/2+f*.36,v,f,{w:bold?600:500});};
  const hr=Math.min(3,Math.floor(M.seg(t,.25,.95)*4)),hc=Math.min(3,Math.floor((M.seg(t,.25,.95)*4-hr)*4));const done=t>=.95;
  Bv.forEach((v,r)=>cell(bx,by+r*(c+gp),num(v,0),'var(--clay-soft)',K,1,!done&&r===hr));Av.forEach((v,k)=>cell(ax+k*(c+gp),ay,num(v,Math.abs(v)%1?1:0),'var(--sky-soft)',SK,1,!done&&k===hc));
  txt(svg,bx+c/2,ay+c/2+6,'B × A',L.f,{w:600,c:'t-muted'});
  for(let r=0;r<4;r++)for(let k=0;k<4;k++){const shown=done||r<hr||(r===hr&&k<=hc),cur=!done&&r===hr&&k===hc,v=Bv[r]*Av[k];if(shown)cell(ax+k*(c+gp),by+r*(c+gp),num(v,Math.abs(v)%1?1:0),cur?'var(--clay-soft)':'var(--olive-soft)',cur?K:OL,1,cur);
   else M.el('rect',{x:ax+k*(c+gp),y:by+r*(c+gp),width:c,height:c,rx:8,style:'fill:none;stroke:var(--line);stroke-width:1.5'},svg);}
  if(L.w){const x=ax+4*(c+gp)+30;txt(svg,x,by+40,'B: 4 numbers',18,{a:'start',c:K,w:600});txt(svg,x,by+74,'A: 4 numbers',18,{a:'start',c:SK,w:600});txt(svg,x,by+108,'ΔW: 16 numbers',18,{a:'start',c:OL,w:600});
   txt(svg,x,by+170,'e.g. 2 × (−1) = −2',17,{a:'start'});txt(svg,x,by+204,'Row 3 = 2 × row 1',17,{a:'start',c:'t-muted'});txt(svg,x,by+232,'Row 4 = −1 × row 1',17,{a:'start',c:'t-muted'});}
  else notes(L,[[['8 trained numbers',K,600],[' → '],['16 changes',OL,600]],{t:'Each cell = its B value × its A value',c:'t-muted'},{t:'e.g. row 3, column 3: 2 × (−1) = −2',c:'t-muted'}],t,0,.3,392);}},
{title:'Count the savings',body:'At full size: B has 4,096 × 8 = 32,768 numbers and A has another 32,768. Together <b>65,536</b> trainable numbers stand in for 16,777,216. That is <b>256 times fewer</b>, about 0.39%. Across a whole model the trainable share is often well under 1%, so the add-on file (the <b>adapter</b>) is megabytes, not gigabytes.',
 draw(svg,t){const L=base();heading(L,L.w?'Trainable numbers for one 4,096 × 4,096 matrix':'Trainable numbers per matrix');
  bars(L,t,[['Full fine-tuning',16777216,'var(--mid)'],['LoRA, rank 8',65536,'var(--clay)']],16777216,L.w?130:96,(v)=>Math.round(v).toLocaleString('en-GB'));
  if(L.w){txt(svg,500,360,[['2 × 4,096 × 8 = '],['65,536',K,600],['     ·     16,777,216 ÷ 65,536 = '],['256× fewer',K,600]],21,{op:M.seg(t,.5,.8)});
   txt(svg,500,410,'= 0.39% of the matrix',18,{c:'t-muted',op:M.seg(t,.6,.9)});txt(svg,500,470,'Whole Llama 3 8B, rank 8 on two attention matrices per layer:',17,{c:'t-muted',op:M.seg(t,.7,1)});txt(svg,500,502,[['3,407,872',K,600],[' trainable of 8.03 billion = '],['0.04%',K,600]],20,{op:M.seg(t,.7,1)});}
  else notes(L,[[['2 × 4,096 × 8 = '],['65,536',K,600]],[['256× fewer',K,600],[' · 0.39% of the matrix']],{t:'Whole Llama 3 8B at rank 8:',c:'t-muted'},[['3.4 million',K,600],[' of 8.03 billion = '],['0.04%',K,600]]],t,.5,1,290);}},
{title:'Start from “no change”, then train',body:'At the start A is filled with small random numbers and <b>B with zeros</b>, so B × A is all zeros: the model behaves exactly like the original. Training then nudges only B and A (using the same forward pass, backpropagation and gradient descent as always) while W stays locked.',
 draw(svg,t){const L=base();heading(L,L.w?'B starts at zero, so training begins from the original model':'B starts at zero: no change yet');drawW(L,svg,{frozen:true,sub:'frozen'});const p=M.seg(t,.35,.95);
  const q=drawBA(L,svg,{bfill:(r,c)=>`color-mix(in srgb, var(--clay) ${Math.round(100*p*(.35+.65*((r*7+c*3)%5)/4))}%, var(--line))`});
  if(L.w){txt(svg,470,q.A.y+q.A.h/2+8,'+',30,{w:600});txt(svg,q.A.x+q.A.w/2,q.A.y+q.A.h+62,p<.05?'B = 0  →  B × A = 0':'B and A learning…',L.fs+1,{c:K,w:600});
   notes(L,[[['step 0: B × A = 0, so output = W·x exactly'],['      then gradient descent updates only ',''],['B',K,600],[' and ',''],['A',SK,600]],{t:'optimiser memory is needed only for the small matrices',c:'t-muted'}],t,.2,.8);}
  else notes(L,[[['step 0: '],['B = 0',K,600],[' → B × A = 0']],{t:'so the model starts unchanged',c:'t-muted'},[['then training updates only '],['B',K,600],[' and '],['A',SK,600]],{t:'W never moves',c:'t-muted'}],t,.1,.7,326);}},
{title:'After training: merge, or keep it separate',body:'When training ends you can <b>merge</b>: compute B × A once and add it into W. The result is a normal model with <b>no extra cost</b> at run time. Or keep the adapter as a separate small file and swap different adapters (legal, medical, your brand voice) onto one shared base model.',
 draw(svg,t){const L=base();heading(L,L.w?'Merge: new W = W + B × A':'Merge: new W = W + B × A');const a=lay(L),p=M.seg(t,.15,.65);
  const g=G(1);drawW(L,g,{fill:(r,c)=>`color-mix(in srgb, var(--clay) ${Math.round(p*100*(.15+.45*((r*5+c*3)%7)/6))}%, var(--mid))`,stroke:p>.5?OL:'var(--mid)',label:p>.9?'W + B × A':'W',sub:p>.9?(L.w?'same size and speed as before':'same size as before'):'frozen',subc:p>.9?OL:undefined});
  const q=geoBA(L),gg=G(1-p),dx=(a.wx+a.ws/2-(L.w?700:270))*p;const g2=M.el('g',{transform:`translate(${dx.toFixed(1)},0)`},gg);drawBA(L,g2);
  if(L.w){if(p<.9)txt(svg,470,q.A.y+q.A.h/2+8,'+',30,{w:600,op:1-p});const o=M.seg(t,.6,.9),x=520;const b=G(o);
   txt(b,x,170,'Option 1 · merge',19,{a:'start',w:600,c:OL});txt(b,x,202,'One ordinary model. No extra run-time cost.',16,{a:'start',c:'t-muted'});
   txt(b,x,262,'Option 2 · keep adapters separate',19,{a:'start',w:600,c:K});txt(b,x,294,'One base model, many small adapters,',16,{a:'start',c:'t-muted'});txt(b,x,320,'swapped per customer or task.',16,{a:'start',c:'t-muted'});
   ['legal','medical','brand voice'].forEach((s,k)=>{box(b,x+k*140,346,128,40,'var(--clay-soft)',K,20);txt(b,x+k*140+64,372,s,16,{w:500});});
   notes(L,[{t:'new W = W + B × A   (scaled by a constant, α / r)',size:19}],t,.6,1,510);}
  else{const o=M.seg(t,.6,.9);txt(svg,270,120,'One ordinary',13.5,{op:o});txt(svg,270,140,'model again.',13.5,{op:o});txt(svg,270,172,'No extra cost',13.5,{op:o,c:OL,w:600});txt(svg,270,192,'at run time.',13.5,{op:o,c:OL,w:600});
   notes(L,[{t:'Or keep adapters as small files',w:600},{t:'and swap them on one base model:',c:'t-muted'}],t,.6,.9,318);const b=G(M.seg(t,.75,1));['legal','medical','brand voice'].forEach((s,k)=>{const w=[70,90,112][k],x=[30,110,210][k];box(b,x,378,w,34,'var(--clay-soft)',K,17);txt(b,x+w/2,400,s,13.5);});}}},
{title:'QLoRA: shrink the frozen part too',body:'The frozen W still has to sit in GPU memory. <b>QLoRA</b> stores it in a compressed, lower-precision form: <b>4 bits</b> per number instead of 16 (this compression is called <b>quantisation</b>). The small B and A stay at 16-bit precision and are trained as before. An 8-billion-parameter model’s weights drop from about 16 GB to about 4 GB, so fine-tuning fits on a single ordinary GPU.',
 draw(svg,t){const L=base();heading(L,L.w?'QLoRA: 4-bit frozen base + full-precision adapter':'QLoRA: 4-bit base + LoRA');
  bars(L,t,[['16-bit base weights',16.06,'var(--mid)'],['4-bit base (QLoRA)',4.02,'var(--olive)'],['LoRA adapter, rank 8',0.0068,'var(--clay)']],16.06,L.w?120:92,(v,r)=>r[1]<.1?(M.seg(t,.4,.9)>.99?'≈ 7 MB':''):v.toFixed(1)+' GB');
  if(L.w){txt(svg,500,440,'Llama 3 8B: 8.03 billion weights × 2 bytes ≈ 16 GB  ·  × ½ byte ≈ 4 GB',18,{op:M.seg(t,.5,.8)});txt(svg,500,480,'Frozen base: compressed and read-only. Adapter: tiny, full precision, trainable.',17,{c:'t-muted',op:M.seg(t,.6,.9)});
   txt(svg,500,516,'The QLoRA paper fine-tuned a 65-billion-parameter model on one 48 GB GPU.',17,{c:'t-muted',op:M.seg(t,.7,1)});}
  else notes(L,['Llama 3 8B: 8.03 billion weights',{t:'× 2 bytes ≈ 16 GB · × ½ byte ≈ 4 GB',c:'t-muted'},{t:'Base: compressed, frozen',c:OL,w:600},{t:'Adapter: tiny, trainable',c:K,w:600}],t,.5,1,356);}}
];
M.player({svg,steps,stepMs:3600});M.flips();
