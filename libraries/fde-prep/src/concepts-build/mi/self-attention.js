const TOK=['The','cat','sat'],QS=['[0, 1, 0, 1]','[2, 0, 0, 0]','[2, 0, 2, 0]'],KS=['[1, 0, 0, 1]','[2, 1, 2, 0]','[1, 1, 1, 1]'],VS=['[1, 0]','[0, 2]','[1, 1]'];
const WORK=['2×1 + 0×0 + 2×0 + 0×1','2×2 + 0×1 + 2×2 + 0×0','2×1 + 0×1 + 2×1 + 0×1'],RAW=[2,8,4],SC=[1,4,2],EX=['2.72','54.60','7.39'],WT=[.042,.844,.114],PCT=['4.2%','84.4%','11.4%'];
function curve(p,x1,y1,cx,cy,x2,y2,col,sw,prog){if(prog<=0)return;M.el('path',{d:'M'+x1+' '+y1+' Q'+cx+' '+cy+' '+x2+' '+y2,pathLength:1,style:'fill:none;stroke:'+cv(col)+';stroke-width:'+sw+';stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:'+(1-prog)},p);
 if(prog>.97)M.el('circle',{cx:x2,cy:y2,r:sw/2+3,style:'fill:'+cv(col)},p);}
const steps=[
{title:'A word on its own is not enough',body:'Each word starts as its own list of numbers (a <b>vector</b>), knowing nothing about its neighbours. But to understand “sat” you need to know <b>who</b> sat. <b>Self-attention</b> is the step where every word looks back over the others and pulls in what it needs.',
 draw(svg,t){const L=base();heading(L,'“sat” needs to know who sat');
  const D=L.w?{x:[170,420,670],w:160,y:250,h:70,f:26}:{x:[30,135,240],w:90,y:190,h:50,f:18};
  TOK.forEach((s,k)=>chip(G(M.seg(t,k*.08,k*.08+.2)),D.x[k],D.y,D.w,D.h,s,k===2?'clay-soft':'surface',k===2?'clay':'mid',D.f,'t-ink',600));
  const g=G(M.seg(t,.3,.45)),sx=D.x[2]+D.w/2,by=D.y+D.h;
  if(L.w){box(g,560,92,380,62,'sky-soft','sky',14);txt(g,750,130,'“Who is doing the sitting?”',19);ln(g,750,154,750,250,'sky',2,1,'4 5');}
  else{box(g,40,82,280,44,'sky-soft','sky',12);txt(g,180,109,'“Who is doing the sitting?”',14.5);ln(g,285,126,285,190,'sky',2,1,'4 5');}
  curve(svg,sx,by,(sx+D.x[1]+D.w/2)/2,by+(L.w?90:64),D.x[1]+D.w/2,by,'clay',L.w?9:6,M.seg(t,.45,.7));
  curve(svg,sx-(L.w?40:20),D.y,(sx+D.x[0]+D.w/2)/2,D.y-(L.w?120:60),D.x[0]+D.w/2,D.y,'mid',L.w?3:2,M.seg(t,.55,.8));
  const g2=G(M.seg(t,.75,.95));
  if(L.w){txt(g2,625,400,'strong link',17,'clay','middle',600);txt(g2,470,176,'weak link',17,'t-muted','middle',500);txt(g2,500,506,'Attention lets every word pull in information from the words that matter to it.',18,'t-ink','middle',500);}
  else{txt(g2,232,296,'strong link',13.5,'clay','middle',600);txt(g2,108,150,'weak link',13.5,'t-muted','middle',500);txt(g2,180,410,'Attention lets every word pull in',14.5);txt(g2,180,432,'information from the words that matter.',14.5);}}},
{title:'Every token makes a query, a key and a value',body:'Think of a library. Each token writes a <b>query</b> (what am I looking for?), wears a <b>key</b> (a label saying what I contain) and holds a <b>value</b> (the information I hand over if chosen). All three are short lists of numbers made from the token’s own vector.',
 draw(svg,t){const L=base();heading(L,'Three vectors per token: Q, K and V');
  const R=[['Query','what am I looking for?','clay',QS],['Key','what do I contain?','sky',KS],['Value','what I hand over','olive',VS]];
  if(L.w){TOK.forEach((s,k)=>chip(svg,400+k*190,72,170,48,s,'surface','mid',20,'t-ink',600));
   R.forEach((r,j)=>{const y=158+j*92,g=G(M.seg(t,j*.25,j*.25+.3));txt(g,40,y+26,r[0],20,r[2],'start',600);txt(g,40,y+50,r[1],15.5,'t-muted','start',400);
    TOK.forEach((s,k)=>{ln(g,485+k*190,y-34+(j?0:-4),485+k*190,y-4,'line',2);chip(g,400+k*190,y,170,56,r[3][k],r[2]+'-soft',r[2],17,'t-ink',500,true);});});
   const g=G(M.seg(t,.8,1));txt(g,500,470,'Each is the token’s vector multiplied by its own learned table of numbers, so the model',16,'t-muted','middle',400);txt(g,500,496,'learns what to ask for, what to advertise and what to share. (Toy numbers.)',16,'t-muted','middle',400);}
  else{TOK.forEach((s,k)=>chip(svg,22+k*108,42,100,34,s,'surface','mid',15,'t-ink',600));
   R.forEach((r,j)=>{const y=118+j*88,g=G(M.seg(t,j*.25,j*.25+.3));txt(g,22,y-10,r[0],14.5,r[2],'start',600);txt(g,22+(j===0?52:j===1?36:46),y-10,'· '+r[1],12.5,'t-muted','start',400);
    TOK.forEach((s,k)=>chip(g,22+k*108,y,100,40,r[3][k],r[2]+'-soft',r[2],12.5,'t-ink',500,true));});
   const g=G(M.seg(t,.8,1));lines(g,180,390,['Each is the token’s vector multiplied by','its own learned table of numbers.','(Toy numbers, small enough to check.)'],12.5,20,'t-muted','middle',400);}}},
{title:'Score: compare the query with every key',body:'Take the query from “sat” and compare it with each key using a <b>dot product</b>: multiply the matching numbers and add them up. The better a key matches what the query is looking for, the bigger the score. Here “cat” scores <b>8</b>, well ahead of the others.',
 draw(svg,t){const L=base();heading(L,'How well does each key match the query?','Match the query against each key');
  if(L.w){chip(svg,300,62,400,48,'query from “sat” = [2, 0, 2, 0]','clay-soft','clay',17,'t-ink',600,true);
   TOK.forEach((s,k)=>{const y=150+k*112,p=M.seg(t,k*.25,k*.25+.2),p2=M.seg(t,k*.25+.15,k*.25+.4);
    chip(svg,50,y,100,56,s,'surface','mid',19,'t-ink',600);chip(svg,166,y,190,56,KS[k],'sky-soft','sky',17,'t-ink',500,true);txt(svg,261,y-8,'key',15,'t-muted');
    txt(G(p),382,y+28+17*.35,WORK[k],17,'t-ink','start',500,true);txt(G(p),612,y+28+17*.35,'=',17,'t-muted','start',500,true);
    box(svg,640,y+10,RAW[k]*34*p2,36,k===1?'clay':'mid','none',7);txt(G(p2),640+RAW[k]*34*p2+12,y+28+22*.35,String(RAW[k]),22,'t-ink','start',600);});
   txt(G(M.seg(t,.85,1)),500,506,'Bigger score = better match between what “sat” wants and what the token offers.',17,'t-muted','middle',400);}
  else{chip(svg,30,40,300,34,'query from “sat” = [2, 0, 2, 0]','clay-soft','clay',13.5,'t-ink',600,true);
   TOK.forEach((s,k)=>{const y=90+k*128,p=M.seg(t,k*.25,k*.25+.2),p2=M.seg(t,k*.25+.15,k*.25+.4);box(svg,12,y,336,116,'surface','line',12);
    chip(svg,24,y+12,70,32,s,'surface','mid',15,'t-ink',600);chip(svg,104,y+12,150,32,'key '+KS[k],'sky-soft','sky',13,'t-ink',500,true);
    txt(G(p),24,y+68,WORK[k],13.5,'t-ink','start',500,true);
    box(svg,24,y+82,RAW[k]*30*p2,20,k===1?'clay':'mid','none',5);txt(G(p2),24+RAW[k]*30*p2+10,y+92+16*.35,'= '+RAW[k],16,'t-ink','start',600);});}}},
{title:'Turn scores into shares of attention',body:'Two tidy-up moves. First divide each score by √4 = 2 (4 is the length of our vectors), which stops big vectors producing extreme scores. Then apply <b>softmax</b>: raise e (about 2.718) to each number and divide by the total. Out come positive shares that add up to 100%: “cat” gets <b>84%</b>.',
 draw(svg,t){const L=base();heading(L,'Scale, then softmax: scores become shares','Scale, then softmax → shares');
  if(L.w){[['score',270],['÷ √4 = 2',400],['e to that power',540],['share of attention',765]].forEach(h=>txt(svg,h[1],98,h[0],15,'t-muted'));
   TOK.forEach((s,k)=>{const y=118+k*84,a=M.seg(t,0,.15),b=M.seg(t,.15,.35),c=M.seg(t,.35,.55),d=M.seg(t,.55,.85);
    chip(svg,60,y,110,56,s,'surface','mid',19,'t-ink',600);txt(G(a),270,y+36,String(RAW[k]),22,'t-ink','middle',600,true);
    txt(G(b),335,y+35,'→',18,'t-muted');txt(G(b),400,y+36,String(SC[k]),22,'t-ink','middle',600,true);txt(G(c),470,y+35,'→',18,'t-muted');txt(G(c),540,y+36,EX[k],22,'t-ink','middle',600,true);txt(G(d),606,y+35,'→',18,'t-muted');
    box(svg,640,y+10,250,36,'line','none',7);box(svg,640,y+10,250*WT[k]*d,36,k===1?'clay':'mid','none',7);txt(G(d),904,y+36,PCT[k],20,'t-ink','start',600);});
   txt(G(M.seg(t,.55,.7)),500,400,'Total of the third column = 64.71. Each share is its number ÷ 64.71, so shares add up to 100%.',16,'t-ink','middle',400);
   const g=G(M.seg(t,.88,1));box(g,90,430,820,84,'amber-soft','amber',14);txt(g,500,464,'Why divide first? Without the ÷ 2 the shares would be 0.2%, 98.0% and 1.8%:',16.5,'t-ink','middle',500);txt(g,500,492,'one token grabs nearly everything and learning becomes sluggish.',16.5,'t-ink','middle',500);}
  else{txt(svg,180,54,'score → ÷ 2 → e to that power → share',12.5,'t-muted');
   TOK.forEach((s,k)=>{const y=66+k*96,b=M.seg(t,.1,.3),c=M.seg(t,.3,.5),d=M.seg(t,.55,.85);box(svg,12,y,336,86,'surface','line',12);chip(svg,24,y+10,70,30,s,'surface','mid',15,'t-ink',600);
    txt(svg,112,y+30,String(RAW[k]),15,'t-ink','start',600,true);txt(G(b),132,y+30,'→ '+SC[k],15,'t-ink','start',600,true);txt(G(c),176,y+30,'→ '+EX[k],15,'t-ink','start',600,true);
    box(svg,24,y+52,236,22,'line','none',6);box(svg,24,y+52,236*WT[k]*d,22,k===1?'clay':'mid','none',6);txt(G(d),272,y+63+15*.35,PCT[k],15,'t-ink','start',600);});
   txt(G(M.seg(t,.55,.7)),180,372,'Total = 64.71; share = number ÷ 64.71',12.5,'t-muted');
   const g=G(M.seg(t,.88,1));box(g,12,386,336,84,'amber-soft','amber',12);lines(g,180,410,['Why divide first? Without the ÷ 2 the','shares would be 0.2%, 98.0%, 1.8%:','one token grabs nearly everything.'],12.5,20,'t-ink','middle',500);}}},
{title:'Blend the values using those shares',body:'Now “sat” collects information: it takes <b>84%</b> of cat’s value, <b>11%</b> of its own and <b>4%</b> of The’s, and adds them up. The result is a new vector for “sat” that carries mostly cat-information: the word now knows who sat.',
 draw(svg,t){const L=base();heading(L,'New “sat” = weighted mix of the values','New “sat” = a mix of the values');const po=M.seg(t,.6,.85);
  if(L.w){TOK.forEach((s,k)=>{const y=96+k*112,p=M.seg(t,k*.12,k*.12+.45);chip(svg,60,y,250,60,'value of '+s+' = '+VS[k],'olive-soft','olive',16.5,'t-ink',500,true);
    arrow(svg,318,y+30,690,236,k===1?'clay':'mid',1.5+WT[k]*9,p);txt(G(M.seg(t,k*.12,k*.12+.2)),372,y+30+(k===0?-14:k===1?-12:38),'× '+WT[k].toFixed(3),17,k===1?'clay':'t-ink','start',600,true);});
   const g=G(po);box(g,700,186,250,100,'clay-soft','clay',14,2.5);txt(g,825,226,'new “sat”',19,'t-ink','middle',600);txt(g,825,260,'[0.16, 1.80]',20,'t-ink','middle',600,true);
   const g2=G(M.seg(t,.8,1));txt(g2,500,462,'0.042×[1, 0] + 0.844×[0, 2] + 0.114×[1, 1] = [0.16, 1.80]',18,'t-ink','middle',500,true);txt(g2,500,500,'Every other token does the same with its own query, all at the same time.',16,'t-muted','middle',400);}
  else{TOK.forEach((s,k)=>{const y=52+k*78,p=M.seg(t,k*.12,k*.12+.45);chip(svg,14,y,170,36,'value of '+s+' '+VS[k],'olive-soft','olive',12.5,'t-ink',500,true);
    txt(G(M.seg(t,k*.12,k*.12+.2)),18,y+56,'× '+WT[k].toFixed(3),13.5,k===1?'clay':'t-ink','start',600,true);arrow(svg,190,y+18,240,148,k===1?'clay':'mid',1.2+WT[k]*6,p);});
   const g=G(po);box(g,244,112,104,72,'clay-soft','clay',12,2.5);txt(g,296,140,'new “sat”',13.5,'t-ink','middle',600);txt(g,296,166,'[0.16, 1.80]',12.5,'t-ink','middle',600,true);
   const g2=G(M.seg(t,.8,1));lines(g2,180,316,['  0.042 × [1, 0]','+ 0.844 × [0, 2]','+ 0.114 × [1, 1]','= [0.16, 1.80]  '],14,24,'t-ink','middle',500);
   lines(g2,180,430,['Every other token does the same with','its own query, all at the same time.'],12.5,20,'t-muted','middle',400);}}},
{title:'The causal mask: no peeking at the future',body:'A language model is trained to guess the next word, so a word must never look at words that come <b>after</b> it: that would be copying the answer. Before the softmax, the scores for future positions are set to minus infinity, which makes their share exactly <b>0</b>.',
 draw(svg,t){const L=base();heading(L,'Each word may only look backwards');const W=[[1,null,null],[.269,.731,null],[.042,.844,.114]],pm=M.seg(t,.45,.75);
  const D=L.w?{x:320,y:128,cw:140,ch:86,g:8,f:20}:{x:84,y:92,cw:84,ch:62,g:6,f:15};
  TOK.forEach((s,k)=>{txt(svg,D.x+k*(D.cw+D.g)+D.cw/2,D.y-12,s,L.w?18:14.5,'t-ink','middle',600);txt(svg,D.x-14,D.y+k*(D.ch+D.g)+D.ch/2+6,s,L.w?18:14.5,'t-ink','end',600);});
  W.forEach((row,i)=>row.forEach((w,j)=>{const x=D.x+j*(D.cw+D.g),y=D.y+i*(D.ch+D.g),p=M.seg(t,i*.12,i*.12+.3);
   if(w===null){box(svg,x,y,D.cw,D.ch,'line','mid',10,1.5,'5 5');const g=G(pm);txt(g,x+D.cw/2,y+D.ch/2-(L.w?2:1),'0%',D.f,'t-muted','middle',600);txt(g,x+D.cw/2,y+D.ch/2+(L.w?22:17),'hidden',L.w?15:12.5,'t-muted','middle',400);}
   else{box(svg,x,y,D.cw,D.ch,'surface','clay',10);M.el('rect',{x,y,width:D.cw,height:D.ch,rx:10,opacity:(.12+.6*w)*p,style:'fill:var(--clay)'},svg);txt(G(p),x+D.cw/2,y+D.ch/2+D.f*.35,(w*100).toFixed(w===1?0:1)+'%',D.f,'t-ink','middle',600);}}));
  if(L.w){lines(svg,40,214,['Each row is one','word deciding','where to look.'],16,24,'t-muted','start',400);txt(svg,40,150,'looking ↓  at →',15,'t-muted','start');
   lines(G(pm),790,190,['Grey cells are','future words. Their','scores are set to −∞,','so their share is','exactly 0%.'],16,25,'t-ink','start',400);
   txt(G(M.seg(t,.85,1)),500,466,'The bottom row is the one we worked out. “The” and “cat” never see “sat” at all.',17,'t-ink','middle',500);
   txt(G(M.seg(t,.85,1)),500,498,'Every row still adds up to 100%.',16,'t-muted','middle',400);}
  else{txt(svg,180,54,'rows: who is looking · columns: at whom',12.5,'t-muted');
   lines(G(pm),180,326,['Grey cells are future words. Their scores','are set to −∞, so their share is exactly 0%.'],12.5,20,'t-ink','middle',400);
   lines(G(M.seg(t,.85,1)),180,392,['The bottom row is the one we worked out.','“The” and “cat” never see “sat” at all.','Every row still adds up to 100%.'],12.5,20,'t-muted','middle',400);}}},
{title:'Many heads ask different questions at once',body:'One round of attention can only ask one kind of question. So each layer runs several <b>heads</b> side by side, each with its own query, key and value tables. One might track who did what, another the previous word. Their answers are joined together and passed on.',
 draw(svg,t){const L=base();heading(L,'Several attention heads run in parallel','Several heads run in parallel');
  const H=[['Head A · who did it?','clay',[[2,1,7]]],['Head B · the word just before','sky',[[1,0,4],[2,1,4]]],['Head C · how the sentence began','olive',[[1,0,3],[2,0,5]]]];
  H.forEach((h,k)=>{const g=G(M.seg(t,k*.2,k*.2+.2)),p=M.seg(t,k*.2+.1,k*.2+.4);
   if(L.w){const x=40+(k%2)*475,y=70+Math.floor(k/2)*230;box(g,x,y,445,215,'surface','line',16);txt(g,x+22,y+36,h[0],17,h[1],'start',600);
    const cx=[x+90,x+222,x+354];TOK.forEach((s,j)=>chip(g,cx[j]-50,y+146,100,44,s,'surface','mid',18));
    h[2].forEach(a=>curve(svg,cx[a[0]],y+142,(cx[a[0]]+cx[a[1]])/2,y+(a[0]-a[1]>1?28:70),cx[a[1]],y+142,h[1],a[2],p));}
   else{const y=40+k*108;box(g,12,y,336,100,'surface','line',12);txt(g,26,y+22,h[0],13.5,h[1],'start',600);const cx=[78,180,282];TOK.forEach((s,j)=>chip(g,cx[j]-38,y+60,76,30,s,'surface','mid',14.5));
    h[2].forEach(a=>curve(svg,cx[a[0]],y+57,(cx[a[0]]+cx[a[1]])/2,y+(a[0]-a[1]>1?6:28),cx[a[1]],y+57,h[1],a[2]*.7,p));}});
  const g=G(M.seg(t,.7,.9));
  if(L.w){box(g,515,300,445,215,'amber-soft','amber',16);txt(g,537,336,'GPT-2 small, for scale',17,'t-ink','start',600);lines(g,537,372,['12 heads in each of 12 layers = 144 heads','Each head works with 64 numbers (768 ÷ 12)'],16,28,'t-ink','start',500);
   lines(g,537,446,['Heads are learned, not assigned, and real','ones are rarely this tidy.'],15.5,24,'t-muted','start',400);}
  else{box(g,12,364,336,108,'amber-soft','amber',12);txt(g,26,388,'GPT-2 small: 12 heads × 12 layers = 144',13.5,'t-ink','start',600);txt(g,26,412,'Each head works with 64 numbers (768 ÷ 12)',12.5,'t-ink','start',500);
   lines(g,26,438,['Heads are learned, not assigned, and real','ones are rarely this tidy.'],12.5,18,'t-muted','start',400);}}}
];
