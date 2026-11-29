const TR=[['Goal: fix the failing test','sky'],['1 → run_tests()','clay'],['  ← 1 failed: test_total','olive'],['2 → read_file("cart.py")','clay'],['  ← total = price  # no tax','olive'],
 ['3 → edit_file("cart.py")','clay'],['  ← saved','olive'],['4 → run_tests()','clay'],['  ← 5 passed','olive'],['Done: “Fixed: tax is now added.”','sky']];
function geo(L){return L.w?{m:[180,95,200,70],a:[320,305,200,70],o:[40,305,200,70],c:[280,235]}:{m:[105,44,150,42],a:[196,150,148,42],o:[16,150,148,42],c:[180,112]};}
function edges(g,L){const D=L.w;return D?[[350,169,420,301],[316,340,244,340],[140,301,210,169]]:[[230,90,270,146],[192,171,168,171],[90,146,130,90]];}
function loop(L,hi,ep=[1,1,1],centre){const D=L.w,g=geo(L),N=[['m','Model thinks','picks the next action'],['a','Tool runs','your code runs the call'],['o','Observation','result comes back']];
  edges(g,L).forEach((e,k)=>arrow(svg,...e,hi===k||hi===3?'clay':'mid',ep[k],D?2.5:2));
  N.forEach((n,k)=>{const r=g[n[0]];card(svg,...r,hi===k?'clay':'n',D?[n[1],n[2]]:[n[1]],D?16:13.5,{bold:1,sub:'t-muted',sw:hi===k?2.5:1.5});});
  if(centre)lines(svg,g.c[0],g.c[1]-(centre.length-1)*(D?11:8),centre,D?17:13.5,D?24:18,'t-muted','middle',600);}
function transcript(L,n){const D=L.w,x=D?560:16,y=D?70:210,w=D?400:328,h=D?462:258;box(svg,x,y,w,h,V('surface'),V('mid'),12);
  txt(svg,x+(D?20:12),y+(D?32:21),'Context: what the model sees',D?16:13,'t-ink','start',600);
  TR.forEach((r,k)=>{const a=M.clamp(n-k);if(a<=0)return;const yy=y+(D?70:42)+k*(D?39:22.5);
   const ind=r[0].startsWith('  ')?(D?27:22):0;txt(G(a),x+(D?20:12)+ind,yy,r[0].trim(),D?15:12.5,r[1]==='sky'?'t-ink':r[1],'start',r[1]==='sky'?600:500,'font-family:var(--mono)');});}
function note(L,g,arr){if(L.w)lines(g,280,452,arr,16,25,'t-muted');}
function dot(L,k,p){if(p<=0||p>=1)return;const e=edges(geo(L),L)[k];M.el('circle',{cx:M.lerp(e[0],e[2],p),cy:M.lerp(e[1],e[3],p),r:L.w?9:6,style:`fill:${V('clay')}`},svg);}
function curve(L,t){const D=L.w,x0=D?110:46,x1=D?640:336,y0=D?480:262,y1=D?100:70,X=n=>x0+(x1-x0)*n/10,Y=v=>y0-(y0-y1)*v;
  [0,.25,.5,.75,1].forEach(v=>{M.el('line',{x1:x0,y1:Y(v),x2:x1,y2:Y(v),style:`stroke:${V('line')};stroke-width:1`},svg);txt(svg,x0-8,Y(v)+5,(v*100)+'%',L.fs,'t-muted','end',400);});
  for(let n=0;n<=10;n+=2)txt(svg,X(n),y0+(D?24:18),String(n),L.fs,'t-muted','middle',400);txt(svg,(x0+x1)/2,y0+(D?50:36),'steps in the task',L.fs,'t-muted');
  txt(svg,x0,y1-(D?16:12),'chance the whole task succeeds',L.fs,'t-muted','start');
  const N=t*10;[[.99,'olive'],[.95,'clay']].forEach(s=>{let pts=[];for(let n=0;n<=N+1e-9;n+=.25)pts.push(X(n).toFixed(1)+','+Y(Math.pow(s[0],n)).toFixed(1));
   M.el('polyline',{points:pts.join(' '),style:`fill:none;stroke:${V(s[1])};stroke-width:${D?3.5:2.5};stroke-linecap:round`},svg);
   for(let n=0;n<=Math.floor(N+1e-9);n++)M.el('circle',{cx:X(n),cy:Y(Math.pow(s[0],n)),r:D?5:3.5,style:`fill:${V(s[1])}`},svg);
   txt(svg,X(N)+(D?-6:-4),Y(Math.pow(s[0],N))+(s[0]>.97?(D?-14:-10):(D?30:22)),Math.round(Math.pow(s[0],N)*100)+'%',D?19:14.5,s[1],'end',600);});}
const steps=[
{title:'An agent is a model in a loop',body:'A chatbot answers once and stops. An <b>agent</b> is given a goal and <b>tools</b> (functions it may ask to have run, such as “search” or “run the tests”), and it keeps going round a loop: <b>think → act → observe</b>, like a cook who tastes, adjusts and tastes again until the dish is right.',
 draw(svg,t){const L=lay();heading(L,'Think → act → observe, round and round','Think → act → observe');loop(L,-1,[M.seg(t,.1,.35),M.seg(t,.35,.6),M.seg(t,.6,.85)]);transcript(L,1);
  note(L,G(M.seg(t,.7,1)),['A chatbot answers once.','An agent keeps going until the job is done.']);}},
{title:'Think: the model picks the next action',body:'The model reads everything so far (the goal plus all earlier results) and decides what to do next. It does not run anything itself: it simply <b>writes out a request</b>, called a <b>tool call</b>, naming a tool and its inputs. Here it asks for the tests to be run.',
 draw(svg,t){const L=lay();heading(L,'Think: decide what to do next','1 · Think: choose an action');loop(L,0,[1,1,1],['step 1']);transcript(L,1+M.seg(t,.3,.7));
  note(L,G(M.seg(t,.6,1)),['The model only writes text: “please run this tool”.','It cannot run anything by itself.']);}},
{title:'Act: your code runs the tool',body:'The program wrapped around the model (often called the <b>harness</b>) spots the tool call, runs the real function, and waits for the result. This is where an agent touches the world: reading files, searching, sending messages. It is also where things can go wrong.',
 draw(svg,t){const L=lay();heading(L,'Act: the harness runs the tool for real','2 · Act: the tool really runs');loop(L,1,[1,1,1],['step 1']);dot(L,0,M.seg(t,.1,.7));transcript(L,2);
  note(L,G(M.seg(t,.6,1)),['The harness is ordinary code you write.','It decides which tools exist and what they may touch.']);}},
{title:'Observe: the result goes back into the context',body:'The tool’s output, called an <b>observation</b>, is added to the <b>context</b>: the running transcript the model re-reads on every turn. The model has no other memory of what happened, so the transcript <b>grows with every step</b>.',
 draw(svg,t){const L=lay();heading(L,'Observe: the result is added to the transcript','3 · Observe: read the result');loop(L,2,[1,1,1],['step 1']);dot(L,1,M.seg(t,.05,.45));dot(L,2,M.seg(t,.45,.85));transcript(L,2+M.seg(t,.4,.8));
  note(L,G(M.seg(t,.6,1)),['Now the model knows one test failed,','and can choose a better next step.']);}},
{title:'Repeat until a stop condition',body:'Round it goes: read the file, edit it, test again. The loop ends when the model replies <b>without</b> a tool call (its “I’m done” signal), or when your harness hits a limit you set: a <b>maximum number of steps</b>, a time limit or a spending cap. Always set limits: an agent with none can loop forever.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Repeat… until done, or until a limit is hit','Repeat until done or a limit');const n=3+7*M.seg(t,.05,.8),st=Math.min(4,Math.floor((n-1)/2)+1),done=n>=10;
  loop(L,done?-1:3,[1,1,1],done?['done ✓','4 of max 20 steps']:['step '+st,'of max 20']);transcript(L,n);
  if(D){const g=G(M.seg(t,.75,1));[['Done signal','no more tool calls','olive'],['Max steps','e.g. stop at 20','amber'],['Budget','time or cost cap','amber']].forEach((c,k)=>card(g,40+k*166,420,150,84,c[2],[c[0],c[1]],15,{bold:1,sub:'t-muted'}));}}},
{title:'Why long tasks fail: errors compound',body:'Every step must go right for the whole task to succeed. If each step works with probability <b>p</b>, a task of <b>n</b> steps works with probability <b>p × p × … = pⁿ</b>. At 95% per step, 10 steps succeed only <b>0.95¹⁰ ≈ 60%</b> of the time. At 99% it is <b>0.99¹⁰ ≈ 90%</b>. Small per-step gains matter enormously.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Small slips multiply over many steps','Small slips multiply');curve(L,M.seg(t,0,.75));const g=G(M.seg(t,.7,1));
  if(D){box(g,690,110,275,170,V('olive-soft'),V('olive'),12);txt(g,827,146,'99% right per step',16,'t-ink','middle',600);rich(g,827,196,['0.99',{sup:'10'},' ≈ 0.90'],26,'t-ink','middle',600);lines(g,827,232,['9 in 10 ten-step tasks','finish correctly'],15,22,'t-muted');
   box(g,690,310,275,170,V('clay-soft'),V('clay'),12);txt(g,827,346,'95% right per step',16,'t-ink','middle',600);rich(g,827,396,['0.95',{sup:'10'},' ≈ 0.60'],26,'t-ink','middle',600);lines(g,827,432,['4 in 10 ten-step tasks','go wrong somewhere'],15,22,'t-muted');}
  else{box(g,16,316,158,150,V('olive-soft'),V('olive'),10);txt(g,95,342,'99% per step',13.5,'t-ink','middle',600);rich(g,95,378,['0.99',{sup:'10'},' ≈ 0.90'],17,'t-ink','middle',600);lines(g,95,408,['9 in 10 tasks','finish correctly'],12.5,18,'t-muted');
   box(g,186,316,158,150,V('clay-soft'),V('clay'),10);txt(g,265,342,'95% per step',13.5,'t-ink','middle',600);rich(g,265,378,['0.95',{sup:'10'},' ≈ 0.60'],17,'t-ink','middle',600);lines(g,265,408,['4 in 10 tasks','go wrong'],12.5,18,'t-muted');}}},
{title:'Guardrails and human checkpoints',body:'Because slips are inevitable, good agents are fenced in. <b>Guardrails</b> are rules enforced by your code, not by the model’s good intentions: harmless actions (reading, searching) run automatically, while risky or irreversible ones (sending, deleting, paying) pause for a <b>person to approve</b>. Add step limits, self-checks such as running tests, and a log of everything.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Let safe actions flow; pause the risky ones','Safe flows, risky pauses');const P=['Step and cost limits','Fewest tools needed','Check its own work','Log every step'];
  if(D){card(svg,40,225,180,90,'n',['Model','proposes an action'],16,{bold:1,sub:'t-muted'});arrow(svg,224,270,286,270,'mid',M.seg(t,.05,.2));
   card(svg,292,225,190,90,'amber',['Policy check','is this risky?'],16,{bold:1,sub:'t-muted'});arrow(svg,486,250,574,160,'olive',M.seg(t,.2,.4),2.5);arrow(svg,486,290,574,380,'amber',M.seg(t,.4,.6),2.5);
   card(G(M.seg(t,.3,.5)),580,100,380,100,'olive',['Low risk: read, search, run tests','runs straight away'],16,{bold:1,sub:'t-muted',lh:28});
   card(G(M.seg(t,.5,.7)),580,340,380,100,'amber',['High risk: send, delete, pay','waits for a human to approve'],16,{bold:1,sub:'t-muted',lh:28});
   P.forEach((s,k)=>card(G(M.seg(t,.65+k*.07,.8+k*.07)),30+k*240,476,220,52,'n',[s],15));}
  else{card(svg,90,40,180,42,'n',['Model proposes an action'],12.5);arrow(svg,180,85,180,101,'mid',M.seg(t,.05,.2),1.5);card(svg,90,104,180,42,'amber',['Is this risky?'],13.5,{bold:1});
   arrow(svg,140,149,100,175,'olive',M.seg(t,.2,.4));arrow(svg,220,149,260,175,'amber',M.seg(t,.4,.6));
   card(G(M.seg(t,.3,.5)),16,180,158,92,'olive',['Low risk','read, search, test','runs straight away'],12.5,{bold:1,lh:22});
   card(G(M.seg(t,.5,.7)),186,180,158,92,'amber',['High risk','send, delete, pay','a human approves'],12.5,{bold:1,lh:22});
   P.forEach((s,k)=>card(G(M.seg(t,.65+k*.07,.8+k*.07)),16+(k%2)*170,296+Math.floor(k/2)*52,158,42,'n',[s],12.5));
   lines(G(M.seg(t,.85,1)),180,426,['Rules live in your code,','not in the model’s good intentions.'],13.5,20,'t-muted');}}}
];
