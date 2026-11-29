const SCORE=[0.2,2.1,-0.5,0.3,1.3,-1.0,0.0,0.6],CH=[1,4],GW=[.69,.31];
const sgn=v=>(v<0?'−':'')+Math.abs(v).toFixed(1);
function ex(L){const w=L.w?96:38,g=L.w?14:4,x0=L.w?67:14;return {w,g,x0,tw:8*w+7*g,cx:k=>x0+k*(w+g)+w/2,x:k=>x0+k*(w+g),ry:L.w?130:92,rh:L.w?46:32,by:L.w?250:180,sc:L.w?22:15,ey:L.w?296:226,eh:L.w?64:44,mx:L.w?500:180,my:L.w?452:338};}
/* o: sp = score bars progress, cp = choose progress (dims the rest), mp = mix progress */
function scene(L,o){const e=ex(L),sp=o.sp||0,cp=o.cp||0,mp=o.mp||0;
 if(L.w){chip(svg,440,62,120,40,'cat','surface','mid',19,'t-ink',600);arrow(svg,500,104,500,128,'mid',2);}else{chip(svg,140,44,80,32,'cat','surface','mid',15,'t-ink',600);arrow(svg,180,78,180,90,'mid',2);}
 box(svg,e.x0,e.ry,e.tw,e.rh,'sky-soft','sky',12,2);txt(svg,L.W/2,e.ry+e.rh/2+(L.w?17:13.5)*.35,L.w?'Router: gives every expert a score for this token':'Router: scores every expert',L.w?17:13.5,'t-ink','middle',600);
 if(sp>0)ln(svg,e.x0,e.by,e.x0+e.tw,e.by,'mid',1.5,sp);else for(let k=0;k<8;k++)arrow(svg,e.cx(k),e.ry+e.rh+4,e.cx(k),e.ey-4,'mid',1.5,1,.6);
 for(let k=0;k<8;k++){const c=CH.includes(k),dim=c?1:1-cp*.68,g=G(dim),s=SCORE[k];
  if(sp>0){const p=M.seg(sp,k*.07,k*.07+.5),h=Math.max(2,Math.abs(s)*e.sc*p),bw=L.w?40:20;box(g,e.cx(k)-bw/2,s>=0?e.by-h:e.by,bw,h,c&&cp>0?'clay':'mid','none',4);
   txt(G(p*dim),e.cx(k),(s>=0?e.by-h:e.by)-(L.w?7:5),sgn(s),L.w?16:12.5,c&&cp>0?'clay':'t-ink','middle',600,true);}
  chip(g,e.x(k),e.ey,e.w,e.eh,(L.w?'Expert ':'E')+(k+1),c&&cp>0?'clay-soft':'olive-soft',c&&cp>0?'clay':'olive',L.w?15.5:13,'t-ink',c&&cp>0?600:500);}
 if(cp>0)CH.forEach((k,j)=>txt(G(M.seg(cp,.5,1)),e.cx(k),e.ey+e.eh+(L.w?26:18),'× '+GW[j].toFixed(2),L.w?17:12.5,'clay','middle',600,true));
 if(mp>0){CH.forEach((k,j)=>arrow(svg,e.cx(k),e.ey+e.eh+(L.w?36:24),e.mx-(j?-1:1)*(L.w?14:10),e.my-(L.w?10:7),'clay',(L.w?2:1.5)+GW[j]*(L.w?6:4),M.seg(mp,0,.6)));
  const g=G(M.seg(mp,.5,.8));M.el('circle',{cx:e.mx,cy:e.my,r:L.w?16:11,style:'fill:var(--surface);stroke:var(--ink);stroke-width:2'},g);txt(g,e.mx,e.my+(L.w?7:5.5),'+',L.w?22:16,'t-ink','middle',600);
  const g2=G(M.seg(mp,.7,1));if(L.w){arrow(g2,500,470,500,486,'mid',2);chip(g2,380,490,240,44,'new vector for “cat”','clay-soft','clay',17,'t-ink',600);}else{arrow(g2,180,350,180,362,'mid',2);chip(g2,90,364,180,32,'new vector for “cat”','clay-soft','clay',13.5,'t-ink',600);}}
 return e;}
function side(L,p,dl,pl){const g=G(p);if(L.w)lines(g,650,418,dl,16.5,27,'t-ink','start',400);else lines(g,180,426,pl,12.5,19,'t-ink','middle',400);}
function mid(L,p,dl,pl){const g=G(p);if(L.w)lines(g,500,436,dl,18,30,'t-ink','middle',500);else lines(g,180,330,pl,13.5,22,'t-ink','middle',500);}
const steps=[
{title:'The usual way: one big network for every token',body:'In an ordinary transformer block, every token passes through the same large <b>MLP</b> (the “thinking” network that follows attention). All of its numbers are used for every single token. To make the model more capable you make that network bigger, and then every token pays the full price.',
 draw(svg,t){const L=base();heading(L,'A dense model: every token uses everything','Dense: every token uses it all');const e=ex(L),T=['The','cat','sat'];
  const by=L.w?186:130,bh=L.w?150:140;let lit=0;T.forEach((s,k)=>{const p=M.seg(t,k*.28,k*.28+.28),a=Math.sin(Math.PI*p);lit=Math.max(lit,a);const x=L.w?330+k*120:30+k*105,w=L.w?100:90,y=L.w?66:46,h=L.w?42:34;
   chip(svg,x,y,w,h,s,a>.1?'clay-soft':'surface',a>.1?'clay':'mid',L.w?19:15,'t-ink',600);arrow(svg,x+w/2,y+h+4,x+w/2,by-4,a>.1?'clay':'mid',2);});
  box(svg,e.x0,by,e.tw,bh,'olive-soft','olive',14,2);M.el('rect',{x:e.x0,y:by,width:e.tw,height:bh,rx:14,opacity:lit*.55,style:'fill:var(--clay)'},svg);
  for(let k=1;k<8;k++)ln(svg,e.x(k)-e.g/2,by+10,e.x(k)-e.g/2,by+bh-10,'olive',1,.35,'4 5');
  txt(svg,L.W/2,by+bh/2-(L.w?4:4),'One big MLP',L.w?24:17,'t-ink','middle',600);txt(svg,L.W/2,by+bh/2+(L.w?28:20),L.w?'all of its numbers work on every token':'all of it works on every token',L.w?16:12.5,'t-muted','middle',400);
  if(L.w){arrow(svg,500,340,500,372,'mid',2);chip(svg,390,376,220,44,'updated vectors','surface','mid',17);const g=G(M.seg(t,.85,1));txt(g,500,474,'Simple and effective, but a bigger network means more work for every token.',18,'t-ink','middle',500);txt(g,500,506,'Used: 100% of the MLP, 100% of the time.',16,'t-muted','middle',400);}
  else{arrow(svg,180,274,180,296,'mid',2);chip(svg,95,300,170,34,'updated vectors','surface','mid',14);lines(G(M.seg(t,.85,1)),180,384,['Simple and effective, but a bigger','network means more work per token.','Used: 100% of the MLP, every time.'],13,21,'t-ink','middle',500);}}},
{title:'Mixture of experts: many smaller networks and a router',body:'A <b>mixture of experts (MoE)</b> replaces the one big MLP with several separate ones, called <b>experts</b> (eight here), plus a tiny <b>router</b>. Think of a hospital reception desk: rather than every patient seeing every doctor, reception sends each one to the two most suitable specialists.',
 draw(svg,t){const L=base();heading(L,'Swap the one MLP for 8 experts and a router','8 experts and a router');const g0=G(M.seg(t,0,.5));scene(L,{});
  mid(L,M.seg(t,.5,.9),['Each expert is a full MLP with its own learned numbers.','The router is tiny: one small layer that decides who works.'],['Each expert is a full MLP with its own','learned numbers. The router is one tiny','layer that decides which of them work.']);}},
{title:'The router scores every expert for this token',body:'The token’s vector goes into the router, which gives each expert a score: how well suited is this expert to this particular token? Computing eight scores is very cheap compared with running an expert.',
 draw(svg,t){const L=base();heading(L,'Eight scores for the token “cat”');scene(L,{sp:M.seg(t,.05,.85)});
  mid(L,M.seg(t,.75,1),['A higher score means “this expert suits this token better”.','Scores are illustrative; the router learns them in training.'],['A higher score means “this expert suits','this token better”. Scores here are','illustrative; the router learns them.']);}},
{title:'Only the top two experts do any work',body:'Keep the two highest scores and ignore the rest: here Expert 2 and Expert 5. Their two scores are turned into shares that add up to 100% using softmax (the recipe that boosts bigger scores): <b>0.69 and 0.31</b>. The other six experts are not run at all for this token, which is where the saving comes from.',
 draw(svg,t){const L=base();heading(L,'Top 2 of 8: the rest stay switched off','Top 2 of 8: the rest stay off');scene(L,{sp:1,cp:M.seg(t,.1,.7)});
  if(L.w)lines(G(M.seg(t,.6,.9)),500,444,['Softmax of the two winning scores, 2.1 and 1.3, gives weights 0.69 and 0.31.','Six of the eight experts cost nothing for this token.'],18,30,'t-ink','middle',500);
  else lines(G(M.seg(t,.6,.9)),180,336,['Softmax of the two winning scores,','2.1 and 1.3, gives weights 0.69 and 0.31.','Six of the eight experts cost nothing.'],13.5,22,'t-ink','middle',500);}},
{title:'Blend the two answers by their weights',body:'Each chosen expert processes the token and produces its own answer. The answers are mixed using the router’s weights: 69% of Expert 2’s answer plus 31% of Expert 5’s. That blend is added back to the token’s vector, exactly where the single MLP’s output would have gone.',
 draw(svg,t){const L=base();heading(L,'Output = 0.69 × Expert 2 + 0.31 × Expert 5','0.69 × Expert 2 + 0.31 × Expert 5');scene(L,{sp:1,cp:1,mp:M.seg(t,.05,.85)});
  side(L,M.seg(t,.75,1),['The blend takes the place of','the single MLP’s output and','is added back to the token’s','running vector.'],['The blend replaces the single MLP’s output','and is added back to the token’s vector.']);}},
{title:'Every token gets its own pair, in every layer',body:'Routing is decided afresh for each token, and separately in every layer of the model. Different tokens light up different experts. Nobody assigns the experts their specialities: they emerge during training, and in practice they are often fuzzier than “the grammar expert” or “the maths expert”.',
 draw(svg,t){const L=base();heading(L,'Different tokens, different experts');const T=[['The',[0,5],[.55,.45]],['cat',[1,4],[.69,.31]],['sat',[4,7],[.62,.38]]];
  const D=L.w?{tx:40,tw:120,x0:190,cw:84,cg:12,hy:78,hh:44,ry:150,rh:76,ch:56,f:17}:{tx:12,tw:52,x0:70,cw:31,cg:4,hy:52,hh:32,ry:104,rh:62,ch:44,f:12.5};
  for(let k=0;k<8;k++)chip(svg,D.x0+k*(D.cw+D.cg),D.hy,D.cw,D.hh,(L.w?'Expert ':'E')+(k+1),'olive-soft','olive',L.w?14.5:12.5);
  T.forEach((r,i)=>{const p=M.seg(t,i*.25,i*.25+.3),y=D.ry+i*D.rh;chip(svg,D.tx,y,D.tw,D.ch,r[0],'surface','mid',L.w?19:14.5,'t-ink',600);
   for(let k=0;k<8;k++){const j=r[1].indexOf(k),x=D.x0+k*(D.cw+D.cg);if(j<0)box(svg,x,y,D.cw,D.ch,'none','line',8,1.5);else{box(svg,x,y,D.cw,D.ch,'none','line',8,1.5);const g=G(p);box(g,x,y,D.cw,D.ch,'clay-soft','clay',8,2);txt(g,x+D.cw/2,y+D.ch/2+D.f*.35,L.w?r[2][j].toFixed(2):r[2][j].toFixed(2).slice(1),D.f,'t-ink','middle',600,true);}}});
  const g=G(M.seg(t,.8,1));if(L.w){txt(g,500,424,'Each row: one token, 2 of 8 experts running, weights adding up to 1.',18,'t-ink','middle',500);txt(g,500,458,'The same choice is made again, independently, in every layer.',16.5,'t-muted','middle',400);txt(g,500,488,'Weights for “The” and “sat” are illustrative.',15,'t-muted','middle',400);}
  else lines(g,180,318,['Each row: one token, 2 of 8 experts','running, weights adding up to 1.','The choice is made again, independently,','in every layer. (Illustrative weights.)'],13,21,'t-ink','middle',500);}},
{title:'Big to store, small to run',body:'Here is the pay-off, using a real model. <b>Mixtral 8x7B</b> stores about <b>46.7 billion</b> numbers (parameters), but any one token only uses about <b>12.9 billion</b>: everything shared, plus 2 of the 8 experts in each layer. You need memory for the whole model, but each token costs roughly what a 13-billion model would.',
 draw(svg,t){const L=base();heading(L,'Mixtral 8x7B: total versus active parameters','Mixtral 8x7B: total vs active');const p1=M.seg(t,.05,.4),p2=M.seg(t,.35,.7),tot=46.7,sh=1.6;
  const D=L.w?{x:100,w:800,y1:108,y2:214,h:46,f:18}:{x:20,w:320,y1:72,y2:150,h:30,f:14};const u=D.w/tot;
  txt(svg,D.x,D.y1-10,'Stored in memory: '+(46.7*p1).toFixed(1)+' billion',D.f,'t-ink','start',600);box(svg,D.x,D.y1,D.w,D.h,'line','none',8);box(svg,D.x,D.y1,sh*u*p1,D.h,'sky','none',4);box(svg,D.x+sh*u+3,D.y1,(45.1*u-3)*p1,D.h,'olive','none',6);
  txt(svg,D.x,D.y2-10,'Used for each token: '+(12.9*p2).toFixed(1)+' billion',D.f,'t-ink','start',600);box(svg,D.x,D.y2,D.w,D.h,'line','none',8);box(svg,D.x,D.y2,sh*u*p2,D.h,'sky','none',4);box(svg,D.x+sh*u+3,D.y2,(11.3*u-3)*p2,D.h,'clay','none',6);
  const g=G(M.seg(t,.6,.8));
  if(L.w){[['sky','shared by every token (attention, routers, word tables): 1.6 billion'],['olive','all 8 experts in all 32 layers: 45.1 billion'],['clay','the 2 experts actually run in each layer: 11.3 billion']].forEach((r,k)=>{box(g,100,292+k*30,16,16,r[0],'none',4);txt(g,126,306+k*30,r[1],16,'t-ink','start',400);});
   const g2=G(M.seg(t,.8,1));[['Memory follows the total','All 46.7 billion must be loaded, whichever experts a token uses.','olive'],['Speed follows the active part','Work per token is close to a 12.9-billion dense model: 28% of the total.','clay']].forEach((c,k)=>{const x=40+k*475;box(g2,x,396,445,120,c[2]+'-soft',c[2],14);txt(g2,x+22,434,c[0],18,'t-ink','start',600);
    const w=c[1].split(' '),l1=w.slice(0,Math.ceil(w.length/2)).join(' '),l2=w.slice(Math.ceil(w.length/2)).join(' ');txt(g2,x+22,466,l1,15.5,'t-ink','start',400);txt(g2,x+22,490,l2,15.5,'t-ink','start',400);});}
  else{[['sky','shared by every token: 1.6 billion'],['olive','all 8 experts × 32 layers: 45.1 billion'],['clay','the 2 experts run per layer: 11.3 billion']].forEach((r,k)=>{box(g,20,200+k*24,12,12,r[0],'none',3);txt(g,40,211+k*24,r[1],12.5,'t-ink','start',400);});
   const g2=G(M.seg(t,.8,1));[['Memory follows the total',['All 46.7 billion must be loaded,','whichever experts a token uses.'],'olive'],['Speed follows the active part',['Work per token is close to a 12.9-billion','dense model: 28% of the total.'],'clay']].forEach((c,k)=>{const y=284+k*96;box(g2,12,y,336,86,c[2]+'-soft',c[2],12);txt(g2,26,y+26,c[0],14.5,'t-ink','start',600);lines(g2,26,y+48,c[1],12.5,19,'t-ink','start',400);});}}},
{title:'Keeping the experts evenly busy',body:'Left alone, a router tends to play favourites: a few experts get most of the tokens, improve fastest, and so get chosen even more, while the rest are wasted. Training therefore adds a <b>load-balancing</b> penalty that nudges the router to spread tokens evenly. With 2 of 8 chosen, a fair share is 25% of tokens per expert.',
 draw(svg,t){const L=base();heading(L,'Load balancing: no favourites, no idle experts','Load balancing: share the work');const A=[70,60,25,15,12,8,6,4],B=[25,25,25,25,25,25,25,25];
  [['Router left alone','amber',A,'two experts overloaded, four barely trained'],['With a balancing penalty','olive',B,'every expert handles its fair share']].forEach((c,i)=>{const p=M.seg(t,i*.4,i*.4+.4);
   const R=L.w?{x:40+i*475,y:70,w:445,h:400,bx:70,bw:36,bg:10,base:400,sc:3.6,f:15}:{x:12,y:40+i*220,w:336,h:212,bx:36,bw:28,bg:8,base:160,sc:1.5,f:12.5};
   box(svg,R.x,R.y,R.w,R.h,'surface','line',14);txt(svg,R.x+(L.w?22:14),R.y+(L.w?36:22),c[0],L.w?18:14.5,'t-ink','start',600);
   const by=R.y+R.base-(L.w?70:0),fy=by-25*R.sc;
   c[2].forEach((v,k)=>{const x=R.x+R.bx+k*(R.bw+R.bg),h=Math.max(2,v*R.sc*p);box(svg,x,by-h,R.bw,h,c[1],'none',4);txt(svg,x+R.bw/2,by+(L.w?20:16),'E'+(k+1),R.f,'t-muted','middle',500);
    if(!i&&k<2)txt(G(p),x+R.bw/2,by-h-6,v+'%',R.f,'t-ink','middle',600,true);});
   ln(svg,R.x+(L.w?40:16),fy,R.x+R.w-(L.w?24:12),fy,'ink',1.5,.7,'5 5');txt(svg,R.x+R.w-(L.w?24:14),fy-7,'fair share 25%',R.f,'t-ink','end',500);
   txt(G(M.seg(p,.7,1)),R.x+R.w/2,R.y+R.h-(L.w?24:-0)+(L.w?0:-12),c[3],L.w?15.5:12.5,c[1],'middle',600);});
  if(L.w)txt(G(M.seg(t,.85,1)),500,512,'Bars show the share of tokens each expert handles (left-hand numbers are illustrative).',15.5,'t-muted','middle',400);}}
];
