/* 100 items ordered: 80 both pass, 5 human pass / judge fail, 9 human fail / judge pass, 6 both fail */
const hum=i=>i<85, jud=i=>i<80||(i>=85&&i<94);
function squares(p,x,y,s,gp,fn,t,mark){for(let i=0;i<100;i++){const ok=fn(i),a=M.seg(t,i*.004,i*.004+.2);
  M.el('rect',{x:x+(i%10)*(s+gp),y:y+Math.floor(i/10)*(s+gp),width:s,height:s,rx:s*.2,opacity:a,style:`fill:${V(ok?'olive':'amber')}`+(mark&&mark>0&&hum(i)!==jud(i)?`;stroke:${V('ink')};stroke-width:${2.5*mark}`:'')},p);}}
function matrix(L,o,t,dim){const D=L.w,{x,y,cw,ch,gp}=o,cells=[[80,'both say pass','olive'],[5,'judge too harsh','amber'],[9,'judge too lenient','amber'],[6,'both say fail','olive']];
  ['Judge: pass','Judge: fail'].forEach((s,k)=>txt(svg,x+k*(cw+gp)+cw/2,y-(D?12:9),s,L.fs,'t-ink','middle',600));
  ['pass','fail'].forEach((s,k)=>{if(D)txt(svg,x-16,y+k*(ch+gp)+ch/2+6,'Human: '+s,15,'t-ink','end',600);else lines(svg,x-10,y+k*(ch+gp)+ch/2-4,['Human:',s],12.5,17,'t-ink','end',600);});
  cells.forEach((c,k)=>{const cx=x+(k%2)*(cw+gp),cy=y+Math.floor(k/2)*(ch+gp),a=M.seg(t,k*.12,k*.12+.3),agree=k===0||k===3,g=G(a*(dim&&!agree?.35:1));
   box(g,cx,cy,cw,ch,V(c[2]+'-soft'),V(c[2]),12,dim&&agree?3:1.5);txt(g,cx+cw/2,cy+ch/2+(o.small?(D?6:3):(D?4:2)),String(Math.round(c[0]*M.seg(t,k*.12,k*.12+.45))),o.small?(D?30:22):(D?44:28),'t-ink','middle',600);
   txt(g,cx+cw/2,cy+ch-(D?16:9),c[1],o.small&&!D?12.5:L.fs,'t-muted');});}
function scale(L,y,t,goal){const D=L.w,x0=D?110:20,x1=D?890:340,h=D?26:16,X=v=>x0+(x1-x0)*v,B=[['slight',0,.2],['fair',.2,.4],['moderate',.4,.6],['substantial',.6,.8],['near-perfect',.8,1]];
  B.forEach((b,k)=>{M.el('rect',{x:X(b[1])+1,y,width:X(b[2])-X(b[1])-2,height:h,rx:5,style:`fill:${V(goal&&k>=3?'olive':'line')}`,opacity:goal&&k>=3?.35+.45*goal:1},svg);
   if(D)txt(svg,(X(b[1])+X(b[2]))/2,y+h+22,b[0],15,'t-muted');});
  if(!D)[0,.2,.4,.6,.8,1].forEach(v=>txt(svg,X(v),y+h+16,v.toFixed(1),12.5,'t-muted','middle',400));
  const mx=X(.383*t);M.el('polygon',{points:`${mx},${y-2} ${mx-8},${y-15} ${mx+8},${y-15}`,style:`fill:${V('clay')}`},svg);M.el('line',{x1:mx,y1:y,x2:mx,y2:y+h,style:`stroke:${V('clay')};stroke-width:3`},svg);
  txt(svg,mx,y-(D?24:22),'κ = '+(.383*t).toFixed(2)+(t>=1?(goal?' today':': only “fair”'):''),D?17:13.5,'clay','middle',600);}
function trio(L,t,c,items,foot){const D=L.w;items.forEach((it,k)=>{const g=G(M.seg(t,k*.2,k*.2+.3));
   if(D){const x=35+k*320;box(g,x,84,290,336,V(c+'-soft'),V(c),12);txt(g,x+145,126,it.t,18,'t-ink','middle',600);
    it.pills.forEach((p,j)=>{card(g,x+20+j*130,150,120,108,'n',[p[0],p[1]],16,{sub:'t-ink',lh:38});});txt(g,x+145,294,it.cap,15,'t-muted','middle',500);lines(g,x+145,346,it.d,15,26,'t-ink');}
   else{const y=40+k*146;box(g,16,y,328,134,V(c+'-soft'),V(c),10);txt(g,30,y+24,it.t,14.5,'t-ink','start',600);lines(g,30,y+45,it.p,12.5,17,'t-ink','start');
    it.pills.forEach((p,j)=>card(g,30+j*154,y+86,146,36,'n',[p[0]+': '+p[1]],12.5));}});
  if(D&&foot)txt(G(M.seg(t,.8,1)),500,480,foot,17,'t-ink','middle',600);}
const steps=[
{title:'A judge model grades the outputs',body:'Checking thousands of AI answers by hand is slow. An <b>LLM judge</b> is a second language model given each answer plus a <b>rubric</b> (a written marking scheme, like a teacher’s) and asked for a verdict and a reason. It is fast and cheap. The catch: the marker is itself an AI that can be wrong.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'An AI marker with a marking scheme','An AI marker with a rubric');
  if(D){card(G(M.seg(t,0,.15)),40,90,330,120,'n',['Answer to grade','“Your refund will arrive','in 5 working days.”'],16,{bold:1,lh:28});
   card(G(M.seg(t,.1,.25)),40,240,330,180,'sky',['Rubric','1. Is it factually correct?','2. Does it answer the question?','3. Is it polite?'],16,{bold:1,lh:32,anchor:'start',pad:24});
   arrow(svg,374,150,444,240,'mid',M.seg(t,.25,.4));arrow(svg,374,330,444,280,'mid',M.seg(t,.25,.4));card(svg,450,205,160,110,'clay',['Judge','model'],19,{bold:1,sub:'t-ink'});arrow(svg,614,260,674,260,'mid',M.seg(t,.45,.6));
   card(G(M.seg(t,.55,.8)),680,170,285,180,'olive',['Verdict: PASS','Reason: correct timing,','answers directly, polite.'],16,{bold:1,lh:30});
   txt(G(M.seg(t,.8,1)),500,490,'Cheap enough to grade 10,000 answers overnight. But is the judge right?',17,'t-ink','middle',600);}
  else{card(G(M.seg(t,0,.15)),16,40,328,58,'n',['Answer to grade','“Your refund will arrive in 5 working days.”'],12.5,{bold:1,lh:21});
   card(G(M.seg(t,.1,.25)),16,108,328,92,'sky',['Rubric','1. Is it factually correct?','2. Does it answer the question?','3. Is it polite?'],12.5,{bold:1,lh:19,anchor:'start'});
   arrow(svg,180,203,180,219,'mid',M.seg(t,.25,.4),1.5);card(svg,110,222,140,38,'clay',['Judge model'],14,{bold:1});arrow(svg,180,263,180,279,'mid',M.seg(t,.45,.6),1.5);
   card(G(M.seg(t,.55,.8)),16,282,328,84,'olive',['Verdict: PASS','Reason: correct timing,','answers directly, polite.'],13,{bold:1,lh:21});
   lines(G(M.seg(t,.8,1)),180,406,['Cheap enough to grade 10,000 answers','overnight. But is the judge right?'],14,21,'t-ink','middle',600);}}},
{title:'Check the judge against people',body:'Before trusting the judge, test it like any new marker: have <b>humans</b> grade a sample, then compare. Here people and the judge each graded the same 100 answers. Humans passed 85; the judge passed 89. The outlined squares are the <b>14 answers where they disagree</b>.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Same 100 answers, graded by people and by the judge','100 answers, graded twice');const m=M.seg(t,.6,.9);
  if(D){txt(svg,260,90,'Human labels: 85 pass · 15 fail',17,'t-ink','middle',600);txt(svg,740,90,'Judge labels: 89 pass · 11 fail',17,'t-ink','middle',600);
   squares(svg,85,110,30,5.5,hum,M.seg(t,0,.5));squares(svg,565,110,30,5.5,jud,M.seg(t,.15,.65),m);
   const g=G(m);txt(g,500,508,'86 agree · 14 disagree',20,'t-ink','middle',600);M.el('rect',{x:310,y:525,width:14,height:14,rx:3,style:`fill:${V('olive')}`},g);txt(g,330,538,'pass',15,'t-muted','start');M.el('rect',{x:390,y:525,width:14,height:14,rx:3,style:`fill:${V('amber')}`},g);txt(g,410,538,'fail',15,'t-muted','start');
   M.el('rect',{x:470,y:525,width:14,height:14,rx:3,style:`fill:${V('surface')};stroke:${V('ink')};stroke-width:2.5`},g);txt(g,490,538,'judge disagrees with human',15,'t-muted','start');}
  else{lines(svg,94,54,['Human labels','85 pass · 15 fail'],12.5,17,'t-ink','middle',600);lines(svg,266,54,['Judge labels','89 pass · 11 fail'],12.5,17,'t-ink','middle',600);
   squares(svg,16,84,13.6,2.4,hum,M.seg(t,0,.5));squares(svg,188,84,13.6,2.4,jud,M.seg(t,.15,.65),m*.6);
   const g=G(m);txt(g,180,286,'86 agree · 14 disagree',18,'t-ink','middle',600);
   [['olive','green = pass'],['amber','yellow = fail']].forEach((c,k)=>{M.el('rect',{x:60+k*130,y:308,width:12,height:12,rx:3,style:`fill:${V(c[0])}`},g);txt(g,78+k*130,319,c[1],12.5,'t-muted','start');});
   txt(g,180,346,'outlined = judge disagrees with human',12.5,'t-muted');card(g,16,376,328,76,'n',['Humans are the reference here.','The judge is the one on trial.'],13.5,{lh:24});}}},
{title:'Lay it out as a confusion matrix',body:'A <b>confusion matrix</b> is just a 2 × 2 tally of the four possible outcomes. Rows are what the human said, columns what the judge said. The two <b>green</b> cells are agreements (80 + 6). The <b>yellow</b> cells are the judge’s mistakes: 5 good answers it failed, and 9 bad answers it let through.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Four outcomes, four boxes','Four outcomes, four boxes');
  if(D){matrix(L,{x:260,y:110,cw:250,ch:150,gp:12},M.seg(t,0,.7));const g=G(M.seg(t,.6,.85));txt(g,810,192,'= 85',22,'t-ink','start',600);txt(g,810,354,'= 15',22,'t-ink','start',600);txt(g,385,460,'89',22,'t-ink','middle',600);txt(g,647,460,'11',22,'t-ink','middle',600);txt(g,810,460,'100 answers',17,'t-muted','start');
   txt(G(M.seg(t,.8,1)),500,518,'Of the 15 bad answers, the judge caught only 6. It waved 9 through.',17,'amber','middle',600);}
  else{matrix(L,{x:76,y:70,cw:132,ch:98,gp:8},M.seg(t,0,.7));const g=G(M.seg(t,.6,.85));lines(g,180,306,['Humans: 85 pass, 15 fail','Judge: 89 pass, 11 fail'],13.5,21,'t-ink');
   card(G(M.seg(t,.8,1)),16,356,328,84,'amber',['Of the 15 bad answers,','the judge caught only 6.','It waved 9 through.'],13.5,{lh:21,weight:600});}}},
{title:'Raw agreement looks great: 86%',body:'The obvious score is <b>raw agreement</b>: how often do judge and humans match? (80 + 6) ÷ 100 = <b>86%</b>. Sounds excellent. But 85 of the 100 answers were good, so a lazy judge that stamped “pass” on <b>everything</b> without reading would score 85%. Most of that 86% is free.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'86% agreement… but “always pass” scores 85%','86% agree… but is that good?');
  if(D){matrix(L,{x:150,y:130,cw:170,ch:120,gp:10,small:1},1,1);const g=G(M.seg(t,.15,.45));txt(g,750,150,'Raw agreement',17,'t-muted','middle',600);txt(g,750,200,'(80 + 6) ÷ 100 = 86%',30,'t-ink','middle',600);
   card(G(M.seg(t,.5,.8)),560,250,380,130,'amber',['A lazy judge: always says “pass”','agrees on all 85 good answers','= 85% agreement, zero skill'],16,{bold:1,lh:30});
   txt(G(M.seg(t,.8,1)),500,480,'When one label dominates, high agreement is mostly luck. We need to subtract the luck.',17,'t-ink','middle',600);}
  else{matrix(L,{x:76,y:66,cw:132,ch:64,gp:8,small:1},1,1);const g=G(M.seg(t,.15,.45));txt(g,180,240,'Raw agreement',13.5,'t-muted','middle',600);txt(g,180,272,'(80 + 6) ÷ 100 = 86%',21,'t-ink','middle',600);
   card(G(M.seg(t,.5,.8)),16,296,328,88,'amber',['A lazy judge: always says “pass”','agrees on all 85 good answers','= 85% agreement, zero skill'],13,{bold:1,lh:22});
   lines(G(M.seg(t,.8,1)),180,416,['When one label dominates, high','agreement is mostly luck.'],14,21,'t-ink','middle',600);}}},
{title:'Cohen’s kappa: agreement beyond luck',body:'<b>Cohen’s kappa</b> (written κ) asks: of the agreement that was <b>not</b> available by chance, how much did the judge earn? Chance agreement here is 0.773 (both happen to say pass, or both happen to say fail). So κ = (0.86 − 0.773) ÷ (1 − 0.773) ≈ <b>0.38</b>. 0 means no better than luck; 1 means perfect. This judge is only “fair”.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Subtract the agreement you would get by luck','Subtract the luck');
  const R=[['Observed agreement','0.86'],[D?'Chance both say pass (0.85 × 0.89)':'Chance both pass: 0.85 × 0.89','0.7565'],[D?'Chance both say fail (0.15 × 0.11)':'Chance both fail: 0.15 × 0.11','0.0165'],['Agreement by chance (sum)','0.773']];
  R.forEach((r,k)=>{const g=G(M.seg(t,k*.1,k*.1+.2)),y=D?92+k*42:58+k*28;txt(g,D?150:20,y,r[0],D?17:12.5,k===0||k===3?'t-ink':'t-muted','start',k===0||k===3?600:500);txt(g,D?850:340,y,r[1],D?19:14,'t-ink','end',600);
   if(k===3)M.el('line',{x1:D?150:20,y1:y-(D?27:18),x2:D?850:340,y2:y-(D?27:18),style:`stroke:${V('line')};stroke-width:1.5`},g);});
  const g=G(M.seg(t,.45,.7));
  if(D){txt(g,500,290,'κ  =  (observed − chance) ÷ (1 − chance)',20,'t-muted','middle',500);txt(g,500,336,'=  (0.86 − 0.773) ÷ (1 − 0.773)  =  0.087 ÷ 0.227  ≈  0.38',23,'t-ink','middle',600);scale(L,440,M.seg(t,.65,1));}
  else{lines(g,180,196,['κ = (observed − chance)','÷ (1 − chance)'],14,20,'t-muted');txt(g,180,252,'(0.86 − 0.773) ÷ (1 − 0.773)',14.5,'t-ink','middle',600);txt(g,180,282,'= 0.087 ÷ 0.227 ≈ 0.38',18,'t-ink','middle',600);scale(L,358,M.seg(t,.65,1));
   lines(G(M.seg(t,.9,1)),180,424,['0 = no better than luck · 1 = perfect','0.6 or more is a common target'],12.5,19,'t-muted');}}},
{title:'Judges have habits: three known biases',body:'LLM judges are not just noisy; they lean in predictable directions. <b>Position bias</b>: when comparing two answers, favouring whichever is shown first. <b>Verbosity bias</b>: rewarding longer answers. <b>Self-preference</b>: scoring text from its own model family more kindly. (Scores shown are illustrative.) A lean like this does not average out with more data.',
 draw(svg,t){const L=lay();heading(L,'Three ways a judge leans','Three ways a judge leans');
  trio(L,t,'amber',[{t:'Position bias',pills:[['shown 1st','8 / 10'],['shown 2nd','6 / 10']],cap:'the same answer both times',d:['It favours whichever answer','it happens to read first.'],p:['Favours whichever answer it reads first.','Same answer, different slot:']},
   {t:'Verbosity bias',pills:[['40 words','6 / 10'],['400 words','9 / 10']],cap:'the same facts both times',d:['Longer, more polished text','scores higher, even if wrong.'],p:['Longer text scores higher, even if wrong.','Same facts, different length:']},
   {t:'Self-preference',pills:[['own model','9 / 10'],['other model','7 / 10']],cap:'the same quality both times',d:['It is kinder to answers from','its own model family.'],p:['Kinder to answers from its own family.','Same quality, different author:']}],'These are steady leans, not random noise: more samples will not wash them out.');}},
{title:'Fixes: swap, sharpen, calibrate',body:'<b>Swap the order</b>: judge each pair both ways round and only count a win if both agree. <b>Sharpen the rubric</b>: concrete pass/fail criteria with examples beat a vague 1–10 score. <b>Calibrate</b>: keep a set of human-graded answers, adjust the judge’s instructions until kappa is high, and re-check whenever the judge or the product changes.',
 draw(svg,t){const L=lay(),D=L.w;heading(L,'Make the judge earn your trust, then keep checking','Earn trust, then keep checking');
  const I=[['Swap the order',['Judge A-then-B and B-then-A.','Count a win only if both','verdicts agree.'],['Judge A–B and B–A; count a win','only if both verdicts agree.']],['Sharpen the rubric',['Clear pass/fail criteria,','with an example of each.','Avoid vague 1–10 scores.'],['Clear pass/fail criteria with examples,','not a vague 1–10 score.']],
   ['Calibration set',['Keep ~100 human-graded','answers. Tune the judge,','then re-measure kappa.'],['Keep ~100 human-graded answers.','Tune the judge, re-measure kappa.']]];
  I.forEach((it,k)=>{const g=G(M.seg(t,k*.18,k*.18+.3));
   if(D){const x=35+k*320;box(g,x,84,290,220,V('olive-soft'),V('olive'),12);txt(g,x+145,128,it[0],18,'t-ink','middle',600);lines(g,x+145,174,it[1],15,26,'t-ink');}
   else{const y=40+k*94;box(g,16,y,328,84,V('olive-soft'),V('olive'),10);txt(g,30,y+26,it[0],14.5,'t-ink','start',600);lines(g,30,y+48,it[2],12.5,18,'t-ink','start');}});
  const a=M.seg(t,.6,1);if(D){scale(L,400,1,a);txt(G(a),X6(.8),388-12,'goal: 0.6 or higher',17,'olive','middle',600);txt(G(a),500,520,'Re-measure against humans after every change to the judge.',16,'t-muted');}
  else{scale(L,384,1,a);txt(G(a),244,362,'goal: 0.6+',13.5,'olive','middle',600);txt(G(a),180,452,'Re-measure against humans after every change.',12.5,'t-muted');}}}
];
function X6(v){return 110+780*v;}
