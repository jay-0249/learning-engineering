const K='var(--clay)',OL='var(--olive)',MU='var(--muted)',SK='var(--sky)',AM='var(--amber)';
const ST=[['Pretraining','Pretrain','sky'],['Supervised fine-tuning','SFT','amber'],['Preference tuning','Preference','olive'],['Reasoning RL','Reason RL','clay']];
function strip(L,act){const n=4,gap=L.w?26:8,x0=L.w?40:10,w=(L.W-2*x0-gap*(n-1))/n,y=L.w?66:44,h=L.w?40:28;
 ST.forEach((s,i)=>{const x=x0+i*(w+gap),on=i===act;box(svg,x,y,w,h,on?`var(--${s[2]}-soft)`:'var(--bg)',on?`var(--${s[2]})`:'var(--line)',h/2,on?2.5:1.5);
  txt(svg,x+w/2,y+h/2+L.fs*.36,(L.w?(i+1)+' · '+s[0]:s[1]),L.fs,{w:on?600:500,c:on?'t-ink':'t-muted'});
  if(i<n-1&&L.w)txt(svg,x+w+gap/2,y+h/2+6,'→',17,{c:'t-muted'});});}
/* a card with a small title and lines of text; lines: string | {t,c,w,size} */
function card(p,L,x,y,w,h,title,lines,col,o={}){box(p,x,y,w,h,o.fill||'var(--bg)',col||'var(--line)',12,col?2:1.5);let yy=y+(L.w?28:21);
 if(title){txt(p,x+(L.w?16:11),yy,title,L.fs,{a:'start',c:o.tc||'t-muted',w:600});yy+=L.w?28:21;}
 lines.forEach(s=>{const sz=s.size||(L.w?17:13.5);txt(p,x+(L.w?16:11),yy,s.t||s,sz,{a:'start',c:s.c,w:s.w,mono:s.mono});yy+=s.gap||(L.w?27:20);});}
function arr(p,x1,y1,x2,y2,pr=1,col='var(--mid)'){arrow(p,x1,y1,x2,y2,col,2.5,pr);}
function flow(tokens,x0,y0,maxW,cw,pad,h,gap){let x=x0,y=y0;return tokens.map(tk=>{const w=pad*2+tk.length*cw;if(x+w>x0+maxW){x=x0;y+=h+gap;}const r={x,y,w,h,tk};x+=w+gap;return r;});}
function foot(L,lines,t,a=.6,b=1){lines.forEach((s,k)=>{const n=lines.length,op=M.seg(t,a+(b-a)*k/n,a+(b-a)*(k+1)/n);
 if(L.w)txt(svg,500,(lines.length>1?496:512)+k*30,s.t||s,s.size||(k?17:19),{c:s.c,w:s.w,op});else txt(svg,180,(s.y0||416)+k*22,s.t||s,13.5,{c:s.c,w:s.w,op});});}
const TOK=['The','capital','of','France','is','Paris',',','a','city','on','the','Seine'];
function type(lines,pr){let n=Math.round(lines.join('').length*pr);return lines.map(l=>{const s=l.slice(0,Math.max(0,n));n-=l.length;return s;});}
const steps=[
{title:'One model, several rounds of schooling',body:'A chat assistant is not trained in one go. First it <b>reads</b> a vast amount of text (pretraining). Then it is shown <b>worked examples</b> of good answers (supervised fine-tuning). Then it gets <b>feedback</b> on which answers people prefer (preference tuning). Newer models add <b>practice with an answer key</b> to get better at reasoning.',
 draw(svg,t){const L=base();heading(L,L.w?'From random numbers to a helpful assistant':'From random numbers to assistant');
  const C=[['Pretraining','Read almost everything','Learns language and facts','→ base model','sky'],['Supervised fine-tuning','Study worked examples','Learns to answer','→ assistant','amber'],['Preference tuning','Get feedback on answers','Learns what people prefer','→ helpful and safe','olive'],['Reasoning RL','Practise, get checked','Learns to reason','→ reasoning model','clay']];
  C.forEach((c,i)=>{const p=M.seg(t,i*.2,i*.2+.35),g=G(p),col=`var(--${c[4]})`;
   if(L.w){const w=215,x=32+i*240,y=110+(1-p)*14,h=330;box(g,x,y,w,h,`var(--${c[4]}-soft)`,col,14,2);M.el('circle',{cx:x+w/2,cy:y+52,r:26,style:`fill:${col}`},g);txt(g,x+w/2,y+60,String(i+1),24,{w:600,c:'var(--surface)'});
    txt(g,x+w/2,y+118,c[0],17,{w:600});txt(g,x+w/2,y+170,c[1],15.5);txt(g,x+w/2,y+214,c[2],15,{c:'t-muted'});txt(g,x+w/2,y+282,c[3],17,{w:600,c:col});if(i<3)txt(g,x+w+12.5,y+h/2+6,'→',20,{c:'t-muted'});}
   else{const x=12,w=336,h=96,y=44+i*107;box(g,x,y,w,h,`var(--${c[4]}-soft)`,col,12,2);M.el('circle',{cx:x+32,cy:y+h/2,r:18,style:`fill:${col}`},g);txt(g,x+32,y+h/2+6,String(i+1),17,{w:600,c:'var(--surface)'});
    txt(g,x+62,y+28,c[0],15,{a:'start',w:600});txt(g,x+62,y+50,c[1],13,{a:'start',c:'t-muted'});txt(g,x+62,y+76,c[3],14,{a:'start',w:600,c:col});}});
  if(L.w)foot(L,['Each stage starts from the weights the previous one produced, with less data and a sharper goal.'],t,.7,1);}},
{title:'Pretraining: guess the next word',body:'Take any text, hide what comes next, and ask the model to guess it. Text is split into <b>tokens</b> (words or pieces of words), and every token is a free practice question, because the text itself holds the answer. Repeat over <b>trillions</b> of tokens of web pages, books and code, and the model has to absorb grammar, facts and reasoning patterns to guess well.',
 draw(svg,t){const L=base();heading(L,L.w?'Data: raw text. Task: predict the next token':'Raw text → predict the next token');strip(L,0);
  const P=flow(TOK,L.w?50:16,L.w?190:112,L.w?900:330,L.w?12:9,L.w?12:9,L.w?48:34,L.w?10:7),idx=Math.min(TOK.length-1,1+Math.floor(M.seg(t,.05,.9)*(TOK.length-1))),sub=(M.seg(t,.05,.9)*(TOK.length-1))%1;
  txt(svg,L.w?50:16,L.w?166:98,'One line of training text',L.fs,{a:'start',c:'t-muted'});
  P.forEach((r,i)=>{const cur=i===idx,seen=i<idx,rev=cur&&(sub>.5||t>=.9);if(seen||cur){box(svg,r.x,r.y,r.w,r.h,cur?'var(--clay-soft)':'var(--sky-soft)',cur?K:SK,8,cur?2.5:1.5);txt(svg,r.x+r.w/2,r.y+r.h/2+L.f*.36,rev||seen?r.tk:'?',L.f,{w:cur?600:500});}
   else M.el('rect',{x:r.x,y:r.y,width:r.w,height:r.h,rx:8,style:'fill:none;stroke:var(--line);stroke-width:1.5',"stroke-dasharray":'5 4'},svg);});
  const c=P[idx],ly=c.y+c.h+(L.w?50:30);arr(svg,c.x+c.w/2,ly-6,c.x+c.w/2,c.y+c.h+6,1,K);txt(svg,Math.max(L.w?150:84,Math.min(L.W-(L.w?150:84),c.x+c.w/2)),ly+(L.w?16:12),'guess it, then check',L.fs,{c:K,w:600});
  if(L.w){txt(svg,500,372,'read the blue tokens → guess the next → compare with the real one → adjust the weights',17,{c:'t-muted'});
   txt(svg,500,440,[['Llama 3 was pretrained on over '],['15 trillion',K,600],[' tokens']],22,{op:M.seg(t,.3,.6)});foot(L,[{t:'No human labelling needed: the next word in the text is the answer. Result: a base model.',c:'t-muted',size:17}],t,.5,.8);}
  else{txt(svg,180,300,'read blue → guess next → compare',13.5,{c:'t-muted'});txt(svg,180,322,'→ adjust the weights',13.5,{c:'t-muted'});txt(svg,180,364,[['Llama 3: over '],['15 trillion',K,600],[' tokens']],16,{op:M.seg(t,.3,.6)});
   foot(L,[{t:'No labelling needed: the next word',c:'t-muted',y0:400},{t:'in the text is the answer.',c:'t-muted',y0:400},{t:'Result: a base model',w:600,y0:404}],t,.5,.8);}}},
{title:'A base model only continues text',body:'The result is a <b>base model</b>. It knows a great deal, but all it does is continue whatever text you give it. Ask a question and it may simply write more questions, because on the web a question is often followed by another one. It has no idea it is supposed to be an assistant.',
 draw(svg,t){const L=base();heading(L,L.w?'A base model completes; it does not answer':'It completes; it does not answer');strip(L,0);
  const out=L.w?['What is the capital of Germany? What is the','capital of Italy? What is the capital of Spain?','Answers on page 12…']:['What is the capital of Germany?','What is the capital of Italy?','Answers on page 12…'],ty=type(out,M.seg(t,.25,.9));
  if(L.w){card(svg,L,60,200,340,130,'You type',[{t:'What is the capital',w:600,size:19},{t:'of France?',w:600,size:19}],SK,{fill:'var(--sky-soft)'});arr(svg,410,265,470,265,M.seg(t,.1,.3));
   card(svg,L,480,200,460,170,'Base model continues the page',ty.map(s=>({t:s,size:18})),'var(--mid)');
   foot(L,['It is finishing a document that starts with your question, not replying to you.',{t:'Knowledge: yes. Manners of an assistant: not yet.',c:'t-muted'}],t,.7,1);}
  else{card(svg,L,14,92,332,76,'You type',[{t:'What is the capital of France?',w:600,size:15}],SK,{fill:'var(--sky-soft)'});arr(svg,180,172,180,196,M.seg(t,.1,.3));
   card(svg,L,14,202,332,116,'Base model continues the page',ty.map(s=>({t:s,size:13.5})),'var(--mid)');
   foot(L,[{t:'It is finishing a document that starts',y0:356},{t:'with your question, not replying to you.',y0:356},{t:'Knowledge: yes. Assistant manners: not yet.',c:'t-muted',y0:366}],t,.7,1);}}},
{title:'Supervised fine-tuning: worked examples',body:'<b>Supervised fine-tuning</b> (SFT) continues training on a much smaller, carefully written set of conversations: an instruction and the ideal response. It is still next-token prediction, but only the assistant’s reply is scored. After thousands of examples the model picks up the format: when a user asks, <b>answer</b>, helpfully and in the right tone.',
 draw(svg,t){const L=base();heading(L,L.w?'Data: instruction → ideal response pairs':'Data: instruction → response');strip(L,1);const p=M.seg(t,.5,.8);
  if(L.w){[2,1,0].forEach(k=>{const g=G(M.seg(t,(2-k)*.1,(2-k)*.1+.25));box(g,60+k*14,160+k*12,400,200,'var(--surface)','var(--amber)',12,2);});
   const g=G(M.seg(t,.2,.45));txt(g,78,190,'One training example',15,{a:'start',c:'t-muted',w:600});txt(g,78,226,[['User  ',SK,600],['What is the capital of France?']],17,{a:'start'});
   txt(g,78,270,[['Assistant  ',AM,600],['The capital of France']],17,{a:'start'});txt(g,78,296,'is Paris.',17,{a:'start'});txt(g,78,338,'only the assistant’s words are scored',15,{a:'start',c:AM,w:600});
   arr(svg,500,265,560,265,M.seg(t,.4,.6));const r=G(p);card(r,L,575,170,370,190,'After SFT',[[['You  ',SK,600],['What is the capital of France?']],{t:' ',gap:10},[['Model  ',OL,600],['The capital of France is Paris.']],{t:'It answers the question ✓',c:OL,w:600}],OL,{fill:'var(--olive-soft)'});
   foot(L,['Typical size: thousands to millions of examples, a tiny fraction of the pretraining data.',{t:'Same training recipe as pretraining; the data is what changed.',c:'t-muted'}],t,.7,1);}
  else{const g=G(M.seg(t,.1,.4));card(g,L,14,98,332,112,'One training example',[[['User  ',SK,600],['What is the capital of France?']],[['Assistant  ',AM,600],['The capital of France is Paris.']],{t:' ',gap:4},{t:'only the assistant’s words are scored',c:AM,w:600,size:12.5}],AM);
   arr(svg,180,218,180,240,M.seg(t,.4,.6));const r=G(p);card(r,L,14,246,332,110,'After SFT',[[['You  ',SK,600],['What is the capital of France?']],[['Model  ',OL,600],['The capital of France is Paris.']],{t:'It answers the question ✓',c:OL,w:600}],OL,{fill:'var(--olive-soft)'});
   foot(L,[{t:'Thousands to millions of examples:',y0:392},{t:'tiny next to the pretraining data.',y0:392},{t:'Same recipe; the data is what changed.',c:'t-muted',y0:400}],t,.7,1);}}},
{title:'Preference tuning with a reward model (RLHF)',body:'Many answers are acceptable; some are <b>better</b>. People compare pairs of answers and pick the one they prefer. A second network, the <b>reward model</b>, learns to predict those choices and give any answer a score. The assistant then practises: write an answer, get scored, shift towards higher scores. This is <b>RLHF</b>: reinforcement learning from human feedback.',
 draw(svg,t){const L=base();heading(L,L.w?'Data: which of two answers do people prefer?':'Data: which answer is preferred?');strip(L,2);const a=M.seg(t,0,.3),b=M.seg(t,.3,.6),c=M.seg(t,.6,.9);
  if(L.w){const g1=G(a);txt(g1,50,160,'1 · People compare',16,{a:'start',w:600});card(g1,L,50,174,300,74,'',[{t:'“How do I reset my password?”',size:15.5,c:'var(--muted)'}],'var(--line)');
    card(g1,L,50,258,300,84,'Answer A  ✓ preferred',[{t:'“Go to Settings → Security…”',size:15.5}],OL,{fill:'var(--olive-soft)',tc:OL});card(g1,L,50,352,300,84,'Answer B  ✗',[{t:'“Not my problem.”',size:15.5}],'var(--mid)');
   arr(svg,358,300,392,300,b);const g2=G(b);txt(g2,400,160,'2 · A reward model is trained',16,{a:'start',w:600});box(g2,400,214,250,110,'var(--amber-soft)',AM,14,2);txt(g2,525,262,'reward model',19,{w:600});txt(g2,525,292,'scores any answer',15,{c:'t-muted'});
    txt(g2,400,362,[['A → ',MU],['0.9',OL,600],['      B → ',MU],['0.2',K,600]],19,{a:'start'});txt(g2,400,392,'(illustrative scores)',15,{a:'start',c:'t-muted'});
   arr(svg,658,270,692,270,c);const g3=G(c);txt(g3,700,160,'3 · The assistant practises',16,{a:'start',w:600});box(g3,700,214,250,110,'var(--olive-soft)',OL,14,2);txt(g3,825,262,'assistant',19,{w:600});txt(g3,825,292,'write → get scored → adjust',15,{c:'t-muted'});
    txt(g3,700,362,'Answers drift towards',17,{a:'start'});txt(g3,700,390,'what people prefer.',17,{a:'start'});
   foot(L,['Helpfulness, honesty, tone and refusing harmful requests are shaped mostly at this stage.'],t,.8,1);}
  else{const g1=G(a);txt(g1,14,94,'1 · People compare two answers',13.5,{a:'start',w:600});box(g1,14,104,162,62,'var(--olive-soft)',OL,10,2);txt(g1,95,128,'A ✓ preferred',13,{w:600,c:OL});txt(g1,95,150,'“Go to Settings…”',12.5);
    box(g1,184,104,162,62,'var(--bg)','var(--mid)',10,1.5);txt(g1,265,128,'B ✗',13,{w:600,c:'t-muted'});txt(g1,265,150,'“Not my problem.”',12.5);
   arr(svg,180,170,180,190,b);const g2=G(b);txt(g2,14,210,'2 · A reward model learns their taste',13.5,{a:'start',w:600});box(g2,14,220,332,58,'var(--amber-soft)',AM,10,2);txt(g2,180,244,'reward model: scores any answer',13.5,{w:600});txt(g2,180,266,[['A → ',MU],['0.9',OL,600],['    B → ',MU],['0.2',K,600],['   (illustrative)',MU]],13);
   arr(svg,180,282,180,302,c);const g3=G(c);txt(g3,14,322,'3 · The assistant practises',13.5,{a:'start',w:600});box(g3,14,332,332,58,'var(--olive-soft)',OL,10,2);txt(g3,180,356,'write → get scored → adjust',13.5,{w:600});txt(g3,180,378,'answers drift towards what people prefer',12.5,{c:'t-muted'});
   foot(L,[{t:'Helpfulness, tone and safety are',y0:424},{t:'shaped mostly at this stage.',y0:424}],t,.8,1);}}},
{title:'DPO: learn straight from the pairs',body:'RLHF has many moving parts. <b>DPO</b> (direct preference optimisation) gets a similar effect with ordinary training: each example is a prompt with a <b>chosen</b> answer and a <b>rejected</b> one, and the loss simply makes the chosen answer more likely and the rejected one less likely than they were in a frozen copy of the model. No reward model, no practice loop.',
 draw(svg,t){const L=base();heading(L,L.w?'Data: prompt + chosen answer + rejected answer':'Prompt + chosen + rejected');strip(L,2);const p=M.seg(t,.35,.8);
  const bar=(g,x,y,w,lab,v0,v1,col)=>{const h=L.w?24:18;txt(g,x,y-8,lab,L.fs,{a:'start',c:'t-muted'});M.el('rect',{x,y,width:w,height:h,rx:6,style:'fill:var(--line)'},g);M.el('rect',{x,y,width:w*M.lerp(v0,v1,p),height:h,rx:6,style:`fill:${col}`},g);};
  if(L.w){const g1=G(M.seg(t,0,.3));card(g1,L,50,160,360,230,'One training example',[{t:'“How do I reset my password?”',size:15.5,c:'var(--muted)'},{t:' ',gap:8},{t:'✓ chosen',c:OL,w:600,size:15.5},{t:'“Go to Settings → Security…”',size:15.5},{t:' ',gap:8},{t:'✗ rejected',c:K,w:600,size:15.5},{t:'“Not my problem.”',size:15.5}],OL);
   arr(svg,420,275,476,275,M.seg(t,.25,.45));const g2=G(M.seg(t,.3,.5));txt(g2,490,180,'How likely the model is to write each answer',16,{a:'start',w:600});bar(g2,490,224,300,'chosen answer  ↑',.35,.85,OL);bar(g2,490,300,300,'rejected answer  ↓',.4,.08,K);txt(g2,490,366,'(bars are illustrative)',15,{a:'start',c:'t-muted'});
   const g3=G(M.seg(t,.6,.9));box(g3,820,214,140,90,'var(--bg)','var(--mid)',12,1.5);txt(g3,890,252,'reward',16,{c:'t-muted'});txt(g3,890,276,'model',16,{c:'t-muted'});line(g3,826,220,954,298,K,3);line(g3,954,220,826,298,K,3);txt(g3,890,334,'not needed',15,{c:K,w:600});
   foot(L,['Simpler and more stable than RLHF, so it is a common choice for open models.',{t:'Both methods teach the same thing: prefer the answers people prefer.',c:'t-muted'}],t,.7,1);}
  else{const g1=G(M.seg(t,0,.3));card(g1,L,14,86,332,128,'One training example',[{t:'“How do I reset my password?”',c:'var(--muted)',size:13},[['✓ chosen  ',OL,600],['“Go to Settings…”']],[['✗ rejected  ',K,600],['“Not my problem.”']]],OL);
   arr(svg,180,217,180,231,M.seg(t,.25,.45));const g2=G(M.seg(t,.3,.5));txt(g2,14,246,'How likely the model is to write it',13.5,{a:'start',w:600});bar(g2,14,276,332,'chosen answer ↑',.35,.85,OL);bar(g2,14,326,332,'rejected answer ↓',.4,.08,K);
   foot(L,[{t:'No reward model, no practice loop:',w:600,y0:384},{t:'just ordinary training on the pairs.',y0:384},{t:'(bars are illustrative)',c:'t-muted',y0:392}],t,.6,1);}}},
{title:'Reasoning RL: practise with an answer key',body:'The newest step trains <b>reasoning</b>. Give the model problems whose answers can be <b>checked automatically</b>: maths with a known result, code that must pass its tests. The model writes out its thinking and an answer; a checker awards 1 if it is right and 0 if not; training reinforces the ways of thinking that led to correct answers. No human has to grade anything.',
 draw(svg,t){const L=base();heading(L,L.w?'Data: problems with checkable answers':'Problems with checkable answers');strip(L,3);const th=['17 × 20 = 340','17 × 4 = 68','340 + 68 = 408'],n=Math.floor(M.seg(t,.15,.6)*3.01),c=M.seg(t,.6,.8),d=M.seg(t,.75,1);
  if(L.w){card(svg,L,40,160,190,110,'Problem',[{t:'17 × 24 = ?',size:22,w:600}],SK,{fill:'var(--sky-soft)'});arr(svg,236,215,268,215,M.seg(t,.05,.2));
   card(svg,L,276,160,270,170,'Model thinks out loud',th.slice(0,n).map(s=>({t:s,size:18,mono:true})),AM,{fill:'var(--amber-soft)'});arr(svg,552,215,584,215,c);
   const g=G(c);card(g,L,592,160,150,110,'Answer',[{t:'408',size:24,w:600}],'var(--mid)');arr(g,748,215,780,215);card(g,L,788,160,180,110,'Checker',[{t:'✓ reward 1',size:20,w:600,c:OL}],OL,{fill:'var(--olive-soft)'});
   const g2=G(d);txt(g2,276,376,'Another attempt, sloppier thinking:',16,{a:'start',c:'t-muted'});card(g2,L,592,346,150,84,'Answer',[{t:'398',size:20,w:600}],'var(--mid)');arr(g2,748,388,780,388);card(g2,L,788,346,180,84,'Checker',[{t:'✗ reward 0',size:18,w:600,c:K}],K,{fill:'var(--clay-soft)'});
   foot(L,['Rewarded attempts become more likely. DeepSeek-R1 was trained this way.'],t,.8,1);}
  else{card(svg,L,14,86,150,70,'Problem',[{t:'17 × 24 = ?',size:16,w:600}],SK,{fill:'var(--sky-soft)'});card(svg,L,172,86,174,118,'Model thinks out loud',th.slice(0,n).map(s=>({t:s,size:13,mono:true})),AM,{fill:'var(--amber-soft)'});
   const g=G(c);arr(g,180,208,180,228);card(g,L,14,234,150,70,'Answer',[{t:'408',size:17,w:600}],'var(--mid)');arr(g,168,269,188,269);card(g,L,194,234,152,70,'Checker',[{t:'✓ reward 1',size:15,w:600,c:OL}],OL,{fill:'var(--olive-soft)'});
   const g2=G(d);card(g2,L,14,314,150,70,'Sloppy attempt',[{t:'398',size:17,w:600}],'var(--mid)');arr(g2,168,349,188,349);card(g2,L,194,314,152,70,'Checker',[{t:'✗ reward 0',size:15,w:600,c:K}],K,{fill:'var(--clay-soft)'});
   foot(L,[{t:'Rewarded attempts become more likely.',y0:420},{t:'No human grading: the check is automatic.',c:'t-muted',y0:420}],t,.8,1);}}}
];
M.player({svg,steps,stepMs:3800});M.flips();
