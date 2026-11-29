const D={xt:[0.03,0.134,0.239,0.343,0.448,0.552,0.657,0.761,0.866,0.97],yt:[0.229,0.633,0.907,0.296,0.718,-0.071,-0.905,-0.827,-0.686,-0.309],xv:[0.1,0.24,0.38,0.55,0.69,0.83,0.92],yv:[0.803,0.93,0.612,-0.483,-0.83,-0.898,-0.362],c3:[0.168,0.243,0.313,0.378,0.439,0.494,0.545,0.592,0.635,0.673,0.707,0.737,0.763,0.786,0.804,0.819,0.831,0.839,0.844,0.846,0.845,0.841,0.834,0.824,0.812,0.797,0.78,0.76,0.738,0.714,0.688,0.66,0.631,0.599,0.566,0.532,0.496,0.459,0.421,0.382,0.342,0.301,0.259,0.217,0.174,0.131,0.087,0.043,-0.001,-0.045,-0.088,-0.132,-0.175,-0.218,-0.26,-0.302,-0.343,-0.383,-0.422,-0.46,-0.497,-0.532,-0.567,-0.599,-0.63,-0.66,-0.688,-0.713,-0.737,-0.759,-0.778,-0.795,-0.81,-0.822,-0.831,-0.838,-0.842,-0.842,-0.84,-0.835,-0.826,-0.814,-0.799,-0.779,-0.757,-0.73,-0.699,-0.665,-0.626,-0.583,-0.536,-0.484,-0.428,-0.367,-0.301],c9:[0.229,-1.13,-1.847,-2.097,-2.022,-1.733,-1.32,-0.849,-0.371,0.079,0.477,0.808,1.066,1.249,1.362,1.411,1.405,1.353,1.265,1.153,1.026,0.892,0.759,0.635,0.523,0.429,0.354,0.3,0.267,0.255,0.262,0.285,0.322,0.369,0.423,0.481,0.539,0.593,0.64,0.679,0.705,0.718,0.716,0.699,0.666,0.618,0.554,0.477,0.388,0.289,0.183,0.07,-0.045,-0.16,-0.274,-0.383,-0.486,-0.58,-0.665,-0.738,-0.8,-0.849,-0.886,-0.912,-0.927,-0.932,-0.929,-0.919,-0.905,-0.889,-0.871,-0.854,-0.84,-0.828,-0.821,-0.817,-0.816,-0.818,-0.819,-0.817,-0.81,-0.794,-0.765,-0.719,-0.655,-0.57,-0.464,-0.341,-0.206,-0.071,0.047,0.123,0.122,-0.002,-0.309]};
/* Real least-squares polynomial fits (numpy.polyfit) to 10 noisy samples of sin(2πx); errors are mean squared errors. */
const K='var(--clay)',OL='var(--olive)',MU='var(--muted)',SK='var(--sky)',AM='var(--amber)';
const XS=i=>0.03+0.94*i/94, C1=i=>0.739+(-0.742-0.739)*i/94;
const FITS={1:{c:i=>C1(i),tr:0.172,va:0.166},3:{c:i=>D.c3[i],tr:0.046,va:0.033},9:{c:i=>D.c9[i],tr:0.000,va:0.434}};
function fr(L){return L.w?{x:50,y:80,w:600,h:400}:{x:20,y:46,w:320,h:236};}
function fitplot(L,deg,t,o={}){const b=fr(L),X=x=>b.x+x*b.w,Y=y=>b.y+(1.7-y)/4.0*b.h;
 box(svg,b.x,b.y,b.w,b.h,'var(--bg)','var(--line)',12,1);
 const F=FITS[deg],n=Math.round(94*M.seg(t,0,.5)),pts=[];for(let i=0;i<=n;i++)pts.push([X(XS(i)),Y(Math.max(-2.25,F.c(i)))]);
 const near=x=>{const i=Math.round((x-0.03)/0.94*94);return F.c(Math.max(0,Math.min(94,i)));};
 if(o.resid){const p=M.seg(t,.5,.8);D.xv.forEach((x,i)=>{const y0=D.yv[i],y1=near(x);line(svg,X(x),Y(y0),X(x),Y(M.lerp(y0,y1,p)),K,L.w?3:2.2,'5 4');});}
 if(pts.length>1)path(svg,pts,o.col||'var(--ink)',L.w?3.5:2.8);
 D.xt.forEach((x,i)=>M.el('circle',{cx:X(x),cy:Y(D.yt[i]),r:L.w?8:6,style:'fill:var(--sky);stroke:var(--surface);stroke-width:1.5'},svg));
 const vo=o.vop===undefined?1:o.vop;D.xv.forEach((x,i)=>M.el('circle',{cx:X(x),cy:Y(D.yv[i]),r:L.w?7.5:5.5,style:'fill:var(--surface);stroke:var(--olive);stroke-width:3',opacity:vo},svg));
 // legend
 const lx=b.x+b.w-(L.w?190:150),ly=b.y+(L.w?28:20);M.el('circle',{cx:lx,cy:ly-5,r:L.w?7:5.5,style:'fill:var(--sky)'},svg);txt(svg,lx+14,ly,'training points',L.fs,{a:'start',c:'t-muted'});
 M.el('circle',{cx:lx,cy:ly+(L.w?24:19)-5,r:L.w?6:5,style:'fill:var(--surface);stroke:var(--olive);stroke-width:3'},svg);txt(svg,lx+14,ly+(L.w?24:19),'validation points',L.fs,{a:'start',c:'t-muted'});
 return F;}
function errs(L,F,t,verdict,vcol,lines){const p=M.seg(t,.45,.85),mx=.45;
 const rows=[['training error',F.tr,SK],['validation error',F.va,OL]];
 if(L.w){const x=680,w=300;txt(svg,x,112,verdict,21,{a:'start',w:600,c:vcol,op:M.seg(t,.3,.6)});
  rows.forEach((r,k)=>{const y=150+k*84;txt(svg,x,y+4,r[0],L.fs,{a:'start',c:'t-muted'});M.el('rect',{x,y:y+14,width:w-80,height:26,rx:6,style:'fill:var(--line)'},svg);
   M.el('rect',{x,y:y+14,width:Math.max(3,(w-80)*Math.min(1,r[1]/mx)*p),height:26,rx:6,style:`fill:${r[2]}`},svg);txt(svg,x+w-70,y+34,num(r[1]*p,3),19,{a:'start',w:600});});
  lines.forEach((s,k)=>txt(svg,x,346+k*30,s.t||s,16,{a:'start',c:s.c||'t-muted',w:s.w,op:M.seg(t,.6+k*.08,.8+k*.08)}));}
 else{rows.forEach((r,k)=>{const x=14+k*168,w=164;box(svg,x,296,w,54,'var(--bg)','var(--line)',8);txt(svg,x+w/2,315,r[0],12.5,{c:'t-muted'});txt(svg,x+w/2,340,num(r[1]*p,3),17,{w:600,c:r[2]});});
  txt(svg,180,382,verdict,16,{w:600,c:vcol,op:M.seg(t,.3,.6)});lines.forEach((s,k)=>txt(svg,180,410+k*24,s.t||s,13.5,{c:s.c||'t-muted',w:s.w,op:M.seg(t,.6+k*.08,.8+k*.08)}));}}
const TR=e=>0.12+2.3*Math.exp(-e/7), VA=e=>0.42+2.1*Math.exp(-e/6)+0.0011*e*e; // illustrative shapes; validation minimum at epoch 14
function curves(L,pr,stop){const b=L.w?{x:90,y:90,w:620,h:370}:{x:44,y:56,w:296,h:230},X=e=>b.x+e/40*b.w,Y=l=>b.y+b.h-l/2.7*b.h;
 if(stop>0){M.el('rect',{x:X(14),y:b.y,width:X(40)-X(14),height:b.h,style:'fill:var(--clay-soft)',opacity:stop*.7},svg);}
 line(svg,b.x,b.y,b.x,b.y+b.h,'var(--mid)',1.5);line(svg,b.x,b.y+b.h,b.x+b.w,b.y+b.h,'var(--mid)',1.5);
 txt(svg,b.x+b.w,b.y+b.h+(L.w?30:22),'epochs →',L.fs,{a:'end',c:'t-muted'});txt(svg,b.x-(L.w?10:6),b.y-(L.w?12:8),'loss ↑',L.fs,{a:'start',c:'t-muted'});
 [0,10,20,30].forEach(e=>txt(svg,X(e),b.y+b.h+(L.w?30:22),String(e),L.fs,{c:'t-muted',a:e?'middle':'start'}));
 const n=Math.round(160*pr),a=[],v=[];for(let i=0;i<=n;i++){const e=i/4;a.push([X(e),Y(TR(e))]);v.push([X(e),Y(VA(e))]);}
 if(n>0){path(svg,a,SK,L.w?4:3);path(svg,v,OL,L.w?4:3);const e=n/4;
  txt(svg,X(e)+(e>30?-8:10),Y(TR(e))-(L.w?12:9),'training',L.fs+1,{a:e>30?'end':'start',c:SK,w:600});txt(svg,X(e)+(e>30?-8:10),Y(VA(e))-(L.w?12:9),'validation',L.fs+1,{a:e>30?'end':'start',c:OL,w:600});}
 if(stop>0){line(svg,X(14),b.y,X(14),b.y+b.h,K,L.w?3:2.5,'7 5');M.el('circle',{cx:X(14),cy:Y(VA(14)),r:L.w?9:7,style:'fill:var(--clay);stroke:var(--surface);stroke-width:2',opacity:stop},svg);
  txt(svg,X(14),b.y-(L.w?12:8),'stop here',L.fs+1,{c:K,w:600,op:stop});txt(svg,X(29),Y(0.72),'overfitting',L.fs+1,{c:K,w:600,op:stop});}
 return {b,X,Y};}
function side(L,title,lines,t,a=.4){if(L.w){const x=740;txt(svg,x,130,title,19,{a:'start',w:600,op:M.seg(t,a,a+.2)});lines.forEach((s,k)=>txt(svg,x,172+k*32,s.t||s,16,{a:'start',c:s.c||'t-muted',w:s.w,op:M.seg(t,a+.1+k*.04,a+.3+k*.04)}));}
 else{txt(svg,180,340,title,15,{w:600,op:M.seg(t,a,a+.2)});lines.forEach((s,k)=>txt(svg,180,368+k*25,s.t||s,13.5,{c:s.c||'t-muted',w:s.w,op:M.seg(t,a+.1+k*.04,a+.3+k*.04)}));}}
const steps=[
{title:'Hold some data back',body:'Think of revising for an exam. If you only ever check yourself on questions you have already seen, you cannot tell whether you <b>understand</b> or have just <b>memorised</b>. So before training we set aside part of the data as a <b>validation set</b>: here 20 of 100 examples. The model never learns from them; we only use them to check.',
 draw(svg,t){const L=base();heading(L,L.w?'100 examples: 80 to learn from, 20 to check with':'80 to learn from, 20 to check');const s=L.w?36:25,r=L.w?12:8.5,p=M.seg(t,.2,.7),sh=(L.w?150:44)*p,x0=L.w?263:36,y0=L.w?100:62;
  for(let i=0;i<100;i++){const c=i%10,rw=Math.floor(i/10),val=c>=8;M.el('circle',{cx:x0+c*s+(val?sh:0),cy:y0+rw*s,r,style:`fill:var(--${val?'olive':'sky'});opacity:${val?(.5+.5*p):1}`},svg);}
  const yb=y0+10*s+(L.w?16:10);
  txt(svg,x0+3.5*s,yb,[['training set · ',SK,600],['80']],L.f,{op:M.seg(t,.5,.8)});txt(svg,x0+8.5*s+sh,yb,[['validation · ',OL,600],['20']],L.f,{op:M.seg(t,.6,.9)});
  if(L.w){txt(svg,x0+3.5*s,yb+28,'the model learns from these',L.fs,{c:'t-muted',op:M.seg(t,.6,.9)});txt(svg,x0+8.5*s+sh,yb+28,'held back, only for checking',L.fs,{c:'t-muted',op:M.seg(t,.7,1)});}
  else{txt(svg,180,yb+38,'Training = practice questions',14,{op:M.seg(t,.6,.9)});txt(svg,180,yb+64,'Validation = a mock exam the model',14,{op:M.seg(t,.7,1)});txt(svg,180,yb+86,'has never seen',14,{op:M.seg(t,.7,1)});}}},
{title:'Too simple: underfitting',body:'Ten noisy measurements follow a wave. Our first model is a <b>straight line</b>: too simple to bend, so it misses the pattern. Its error (the average squared gap between dots and curve) is high on the training points <b>and</b> on the held-back ones. That is <b>underfitting</b>: the model has not learned enough.',
 draw(svg,t){const L=base();heading(L,L.w?'A straight line cannot follow a wave':'A straight line: too simple');const F=fitplot(L,1,t);errs(L,F,t,'Underfit',AM,L.w?['Bad on both sets.','The model is too simple','to capture the pattern.']:['Bad on both: too simple to bend']);}},
{title:'About right: a good fit',body:'A gentle curve (a cubic, with just 4 adjustable numbers) follows the wave without chasing every dot. Training error drops to 0.046 and validation error is just as low: 0.033. Doing well on data it <b>never saw</b> is called <b>generalisation</b>, and it is the whole point of machine learning.',
 draw(svg,t){const L=base();heading(L,L.w?'A smooth curve captures the pattern, not the noise':'A smooth curve: just right');const F=fitplot(L,3,t,{col:OL});errs(L,F,t,'Good fit',OL,L.w?['Low on both sets.','It learned the pattern,','so new points fit too.']:['Low on both: it learned the pattern']);}},
{title:'Too flexible: overfitting',body:'Give the model 10 adjustable numbers and it threads <b>every</b> training point exactly: training error 0.000. It looks perfect, but it did it by wiggling wildly to fit the random noise. On the held-back points (dashed gaps) the error jumps to <b>0.434</b>, thirteen times worse than the simple curve. It memorised; it did not learn.',
 draw(svg,t){const L=base();heading(L,L.w?'Perfect on training points, wrong everywhere else':'Perfect on training, wrong elsewhere');const F=fitplot(L,9,t,{col:K,resid:true});errs(L,F,t,'Overfit',K,L.w?['Zero training error,','large validation error.','It memorised the noise.']:['Training 0, validation large:','it memorised the noise']);}},
{title:'Watch both losses while training',body:'The same thing happens over time when a big model trains. Each <b>epoch</b> is one pass through the training data. At first both losses fall together: the model is learning real patterns. Then the <b>training</b> loss keeps falling while the <b>validation</b> loss turns and climbs. The growing gap is the model memorising its training set.',
 draw(svg,t){const L=base();heading(L,L.w?'Training loss keeps falling. Validation loss turns up.':'Validation loss turns back up');curves(L,M.seg(t,0,.85),0);
  side(L,'Reading the curves',L.w?['Both falling:','still learning patterns.',{t:'Validation rising:',c:K},{t:'now memorising.',c:K},'Curves are illustrative.']:['Both falling: learning real patterns',{t:'Validation rising: memorising',c:K},'(illustrative curves)'],t,.5);}},
{title:'Early stopping',body:'The best model is not the last one; it is the one at the <b>bottom of the validation curve</b>, here epoch 14. <b>Early stopping</b> means saving a copy (a <b>checkpoint</b>) as you go and keeping the one with the lowest validation loss. Everything to the right of the dashed line made the model worse on new data.',
 draw(svg,t){const L=base();heading(L,L.w?'Keep the checkpoint where validation loss is lowest':'Keep the best checkpoint');curves(L,1,M.seg(t,.1,.6));
  side(L,'At epoch 14',L.w?[[['validation loss ','var(--muted)'],['0.84',OL,600],[' (lowest)','var(--muted)']],[['training loss ','var(--muted)'],['0.43',SK,600]],'By epoch 40:',[['validation ','var(--muted)'],['2.18',K,600],[' · training ','var(--muted)'],['0.13',SK,600]],'Lower training loss,','worse model.']:[[['epoch 14: validation ','var(--muted)'],['0.84',OL,600],[' (lowest)','var(--muted)']],[['epoch 40: validation ','var(--muted)'],['2.18',K,600]],'Lower training loss, worse model'],t,.5);}},
{title:'Four ways to fight overfitting',body:'<b>More data</b>: harder to memorise, easier to see the real pattern. <b>Regularisation</b> (such as weight decay): gently pulls weights towards zero so curves stay smooth. <b>Dropout</b>: randomly switches off some neurons in each training step so no single one can memorise. <b>Early stopping</b>: quit at the validation minimum.',
 draw(svg,t){const L=base();heading(L,L.w?'Four standard fixes':'Four standard fixes');
  const C=[['More data','Harder to memorise;','the real pattern stands out.',SK,'sky'],['Regularisation','Weight decay keeps weights','small, so curves stay smooth.',OL,'olive'],['Dropout','Randomly switch off neurons','while training.',AM,'amber'],['Early stopping','Keep the checkpoint with the','lowest validation loss.',K,'clay']];
  C.forEach((c,i)=>{const p=M.seg(t,i*.18,i*.18+.35),g=G(p);
   if(L.w){const w=420,h=180,x=65+(i%2)*450,y=80+Math.floor(i/2)*205+(1-p)*16;box(g,x,y,w,h,`var(--${c[4]}-soft)`,c[3],14);icon(g,i,x+70,y+h/2,1.5,c[3]);txt(g,x+140,y+62,c[0],21,{a:'start',w:600});txt(g,x+140,y+100,c[1],16,{a:'start',c:'t-muted'});txt(g,x+140,y+126,c[2],16,{a:'start',c:'t-muted'});}
   else{const w=336,h=96,x=12,y=44+i*106;box(g,x,y,w,h,`var(--${c[4]}-soft)`,c[3],12);icon(g,i,x+44,y+h/2,1,c[3]);txt(g,x+88,y+32,c[0],15.5,{a:'start',w:600});txt(g,x+88,y+56,c[1],12.5,{a:'start',c:'t-muted'});txt(g,x+88,y+75,c[2],12.5,{a:'start',c:'t-muted'});}});}}
];
function icon(g,i,cx,cy,s,col){const c=(x,y,r,f)=>M.el('circle',{cx:cx+x*s,cy:cy+y*s,r:r*s,style:f?`fill:${col}`:`fill:var(--surface);stroke:${col};stroke-width:2`},g);
 if(i===0){[[-18,-14],[-4,-18],[12,-12],[-14,2],[2,-2],[18,4],[-8,16],[8,14],[22,-22],[-22,18]].forEach(q=>c(q[0],q[1],4.5,1));}
 if(i===1){[30,18,10,5].forEach((h,k)=>M.el('rect',{x:cx+(-24+k*13)*s,y:cy+(16-h)*s,width:9*s,height:h*s,rx:2,style:`fill:${col}`},g));line(g,cx-28*s,cy+18*s,cx+28*s,cy+18*s,col,2);}
 if(i===2){[[-16,-14,1],[-16,14,0],[14,-18,1],[14,0,0],[14,18,1]].forEach(q=>{c(q[0],q[1],7,q[2]);if(!q[2]){line(g,cx+(q[0]-5)*s,cy+(q[1]-5)*s,cx+(q[0]+5)*s,cy+(q[1]+5)*s,col,2);}});}
 if(i===3){const pts=[];for(let k=0;k<=20;k++){const x=-24+k*2.4,e=k/20*3;pts.push([cx+x*s,cy+(-14+28*(1-Math.exp(-e*1.6))-9*e*e/9*1.6)*s]);}path(g,pts,col,2.5);line(g,cx+2*s,cy-22*s,cx+2*s,cy+22*s,col,2,'4 3');}}
M.player({svg,steps,stepMs:3600});M.flips();
