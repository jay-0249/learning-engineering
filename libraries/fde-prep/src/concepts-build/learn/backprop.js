const W0=[0.5,-1.0,1.0,0.5,2.0,-0.5], B0=[0.5,-0.5,0.5];
const GW=[-8,-4,2,1,-1,-4], GB=[-4,1,-2], LR=0.01;          // gradients, checked numerically in python
const W1=[0.58,-0.96,0.98,0.49,2.01,-0.46], B1=[0.54,-0.51,0.52]; // after one update
const K='var(--clay)',OL='var(--olive)',MU='var(--muted)',SK='var(--sky)',AM='var(--amber)';
const V0={x1:'2',x2:'1',h1:'0.5',h2:'2.0',y:'0.5'};
const bn=['b₁ ','b₂ ','b₃ '];
function gl(set){return i=>set.includes(i)?[[NAMES[i]+' ',MU],[sg(GW[i],0),K,600]]:[[NAMES[i]+' ',MU],[num(W0[i]),MU]];}
function gb(set){return [0,1,2].map(i=>set.includes(i)?[[bn[i],MU],[sg(GB[i],0),K,600]]:[[bn[i],MU],[sg(B0[i]),MU]]);}
function lossbox(L,g,v,o={}){if(!L.w)return;const x=800,w=175,rev=o.rev;
 if(rev)arrow(svg,x-6,g.out[1],g.out[0]+g.r+6,g.out[1],K,3,o.pr===undefined?1:o.pr);else arrow(svg,g.out[0]+g.r+4,g.out[1],x-6,g.out[1],'var(--mid)',2);
 box(svg,x,225,w,80,'var(--clay-soft)',K);txt(svg,x+w/2,255,'loss',L.fs,{c:'t-muted'});txt(svg,x+w/2,288,v,26,{w:600,c:K});
 txt(svg,x+w/2,200,'target 1.5',L.fs,{c:'t-muted'});}
const steps=[
{title:'Where the forward pass left us',body:'The network predicted <b>0.5</b>, the target was 1.5, so the loss is <b>1.0</b>. Nine numbers (6 weights, 3 biases) produced that answer. To learn, we need to know for <b>each one</b>: if I nudge you up a little, does the loss go up or down, and by how much?',
 draw(svg,t){const L=base();heading(L,L.w?'Loss = 1.0. Which numbers are to blame?':'Loss = 1.0. Who is to blame?');const g=net(L,{vals:V0});lossbox(L,g,'1.0');
  eqs(L,L.w?['For every weight we want its gradient: the slope of the loss if only that weight changes.',{t:'Trying each weight one at a time would need one forward pass per weight. Backpropagation gets them all in one sweep.',c:'t-muted',size:16}]
   :[{t:[['prediction 0.5 · target 1.5 · loss '],['1.0',K,600]]},{t:'We want each weight’s gradient:',w:600},{t:'the slope of the loss if only',c:'t-muted'},{t:'that one weight changes.',c:'t-muted'},{t:'Backprop finds all 9 in one sweep.'}],t,.2,1);}},
{title:'Start at the end: the slope of the loss',body:'A <b>gradient</b> is a slope: how fast the loss changes when one number changes. For squared error the slope with respect to the prediction is 2 × (prediction − target) = 2 × (0.5 − 1.5) = <b>−2</b>. Negative means: <b>raise</b> the prediction and the loss <b>falls</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'Step back from the loss to the prediction':'From the loss back to ŷ');const g=net(L,{vals:V0,nodeHi:['y'],badge:{y:{t:'−2',op:M.seg(t,.4,.7)}}});lossbox(L,g,'1.0',{rev:1,pr:M.seg(t,0,.45)});
  eqs(L,L.w?[[['slope of loss at ŷ = 2 × (ŷ − target) = 2 × (0.5 − 1.5) = '],['−2',K,600]],{t:'written dL/dŷ: “how much L changes per small change in ŷ” · shown as the clay badge',c:'t-muted'}]
   :[{t:'loss = (ŷ − target)²',c:'t-muted'},{t:'slope at ŷ = 2 × (ŷ − target)'},{t:[['= 2 × (0.5 − 1.5) = '],['−2',K,600]],size:16},{t:'Negative: raising ŷ lowers the loss.',c:'t-muted'},{t:'Clay badge = gradient at that node',c:'t-muted'}],t,.35,1);}},
{title:'Gradients for the output weights',body:'ŷ = w₅×h₁ + w₆×h₂ + b₃, so nudging w₅ moves ŷ by h₁ times as much. Multiply that <b>local slope</b> by the gradient arriving from the loss: w₅ gets −2 × 0.5 = <b>−1</b>, w₆ gets −2 × 2.0 = <b>−4</b>, and the bias b₃ gets −2 × 1 = <b>−2</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'Weight gradient = incoming gradient × its input':'Gradient = incoming × input');const on=t>.5;
  const g=net(L,{vals:V0,hi:[4,5],badge:{y:{t:'−2'}},el:gl(on?[4,5]:[]),bias:gb(on?[2]:[])});lossbox(L,g,'1.0');dots(L,[4,5],M.seg(t,0,.5),true);
  eqs(L,L.w?[[['w₅: '],['−2',K,600],[' × h₁ = −2 × 0.5 = '],['−1',K,600],['        w₆: '],['−2',K,600],[' × h₂ = −2 × 2.0 = '],['−4',K,600]],{t:'w₆ has the bigger gradient because its input h₂ was bigger: it had more say in the answer',c:'t-muted'}]
   :[{t:[['w₅: −2 × h₁ = −2 × 0.5 = '],['−1',K,600]],size:15},{t:[['w₆: −2 × h₂ = −2 × 2.0 = '],['−4',K,600]],size:15},{t:[['b₃: −2 × 1 = '],['−2',K,600]],size:15},{t:'Bigger input → bigger share',c:'t-muted'},{t:'of the blame.',c:'t-muted'}],t,.45,1);}},
{title:'Pass the gradient back to the hidden layer',body:'The same trick tells us how the loss reacts to each hidden value: h₁ reaches ŷ through w₅, so its gradient is −2 × 2.0 = <b>−4</b>; h₂ goes through w₆: −2 × (−0.5) = <b>+1</b>. Both neurons were “on”, so ReLU’s slope is 1 and passes the gradient through unchanged. A neuron that output 0 would pass back <b>0</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'Hidden gradient = output gradient × connecting weight':'Back through w₅ and w₆');
  const g=net(L,{vals:V0,hi:[4,5],nodeHi:['h1','h2'],badge:{y:{t:'−2'},h1:{t:'−4',op:M.seg(t,.45,.7)},h2:{t:'+1',op:M.seg(t,.55,.8)}},el:gl([4,5]),bias:gb([2])});lossbox(L,g,'1.0');dots(L,[4,5],M.seg(t,0,.5),true);
  eqs(L,L.w?[[['h₁: '],['−2',K,600],[' × w₅ = −2 × 2.0 = '],['−4',K,600],['        h₂: '],['−2',K,600],[' × w₆ = −2 × (−0.5) = '],['+1',K,600]],{t:'ReLU slope: 1 if the neuron was on (both are), 0 if it was off',c:'t-muted'}]
   :[{t:[['h₁: −2 × w₅ = −2 × 2.0 = '],['−4',K,600]],size:15},{t:[['h₂: −2 × (−0.5) = '],['+1',K,600]],size:15},{t:'ReLU slope: 1 if the neuron',c:'t-muted'},{t:'was on, 0 if it was off.',c:'t-muted'},{t:'Both on → passes straight through.'}],t,.45,1);}},
{title:'The chain rule: multiply slopes along the path',body:'Follow the path from the loss back to w₁: loss → ŷ → h₁ → w₁. The <b>chain rule</b> says the gradient is every local slope on that path multiplied together: (−2) × 2.0 × 1 × 2 = <b>−8</b>. Do the same for the others: w₂ = −4, w₃ = +2, w₄ = +1. Now every parameter has its gradient.',
 draw(svg,t){const L=base();heading(L,L.w?'Chain rule: multiply every slope on the path':'Chain rule: multiply the path');const all=t>.7;
  const g=net(L,{vals:V0,hi:[0,4],nodeHi:['h1'],badge:{y:{t:'−2'},h1:{t:'−4'},h2:{t:'+1'}},el:gl(all?[0,1,2,3,4,5]:(t>.45?[0,4,5]:[4,5])),bias:gb(all?[0,1,2]:[2])});lossbox(L,g,'1.0');
  dots(L,[4],M.seg(t,0,.25),true);dots(L,[0],M.seg(t,.25,.5),true);
  const r=[['(−2)',K,600],[' × '],['2.0',OL,600],[' × '],['1',AM,600],[' × '],['2',SK,600],[' = '],['−8',K,600]];
  const n=[['slope at ŷ',K],[' × '],['w₅',OL],[' × '],['ReLU slope',AM],[' × '],['input x₁',SK]];
  eqs(L,L.w?[[['gradient of w₁ = ']].concat(r),n]:[{t:'gradient of w₁ =',w:600},{t:r,size:16},{t:n},{t:'w₂: −4×1 = −4 · w₃: +1×2 = +2',c:'t-muted'},{t:'w₄: +1×1 = +1',c:'t-muted'}],t,.35,.9);}},
{title:'Update: a small step downhill',body:'Move each parameter <b>against</b> its gradient: new = old − learning rate × gradient. With a <b>learning rate</b> of 0.01, w₁ becomes 0.5 − 0.01 × (−8) = <b>0.58</b>. Negative gradient, so the weight goes up; positive gradient, down. Big gradients move furthest.',
 draw(svg,t){const L=base();heading(L,L.w?'new weight = old − 0.01 × gradient':'new = old − 0.01 × gradient');const p=M.seg(t,.2,.7);
  const el=i=>{const v=M.lerp(W0[i],W1[i],p);return L.w?[[NAMES[i]+' ',MU],[num(W0[i])+' → ',MU],[num(v,2),OL,600]]:[[NAMES[i]+' ',MU],[num(v,2),OL,600]];};
  const bias=[0,1,2].map(i=>[[bn[i],MU],[sg(M.lerp(B0[i],B1[i],p),2),OL,600]]);
  const g=net(L,{vals:{x1:'2',x2:'1'},el,bias,lw:L.w?124:56,fr:L.w?.37:.42});lossbox(L,g,'?');
  eqs(L,L.w?[[['w₁: 0.5 − 0.01 × '],['(−8)',K,600],[' = '],['0.58',OL,600],['        w₆: −0.5 − 0.01 × '],['(−4)',K,600],[' = '],['−0.46',OL,600]],{t:'All nine parameters move at once, each by its own gradient × the learning rate',c:'t-muted'}]
   :[{t:[['w₁: 0.5 − 0.01×'],['(−8)',K,600],[' = '],['0.58',OL,600]],size:15},{t:[['w₆: −0.5 − 0.01×'],['(−4)',K,600],[' = '],['−0.46',OL,600]],size:15},{t:[['w₃: 1.0 − 0.01×'],['(+2)',K,600],[' = '],['0.98',OL,600]],size:15},{t:'All nine move at once, each',c:'t-muted'},{t:'by its own gradient × 0.01.',c:'t-muted'}],t,.3,1);}},
{title:'Check: run forward again',body:'With the new weights the forward pass gives h₁ = 0.74, h₂ = 1.94 and a prediction of <b>1.115</b>, much closer to 1.5. The loss drops from 1.0 to (1.115 − 1.5)² = <b>0.148</b>. That is one <b>training step</b>. Real training repeats forward → backward → update millions of times.',
 draw(svg,t){const L=base();heading(L,L.w?'One step later: loss 1.0 → 0.148':'Loss: 1.0 → 0.148');const a=t>.3,b=t>.6;
  const el=i=>[[NAMES[i]+' ',MU],[num(W1[i],2),'',600]],bias=[0,1,2].map(i=>[[bn[i],MU],[sg(B1[i],2),'',600]]);
  const g=net(L,{vals:{x1:'2',x2:'1',h1:a?'0.74':undefined,h2:a?'1.94':undefined,y:b?'1.115':undefined},el,bias,lw:L.w?92:56,fr:L.w?.3:.42});dots(L,[0,1,2,3],M.seg(t,0,.3));dots(L,[4,5],M.seg(t,.3,.6));
  const p=M.seg(t,.6,.95);
  if(L.w){const x=815,base0=330,bw=58,sc=170;arrow(svg,g.out[0]+g.r+4,g.out[1],x-22,g.out[1],'var(--mid)',2);
   M.el('rect',{x,y:base0-sc,width:bw,height:sc,rx:6,style:'fill:var(--mid)'},svg);txt(svg,x+bw/2,base0-sc-10,'1.0',L.f,{w:600});txt(svg,x+bw/2,base0+22,'before',L.fs,{c:'t-muted'});
   const h=sc*M.lerp(1,.148,p);M.el('rect',{x:x+bw+30,y:base0-h,width:bw,height:h,rx:6,style:'fill:var(--olive)'},svg);txt(svg,x+bw*1.5+30,base0-h-10,num(M.lerp(1,.148,p),3),L.f,{w:600,c:OL});txt(svg,x+bw*1.5+30,base0+22,'after',L.fs,{c:'t-muted'});
   txt(svg,x+bw+15,120,'loss',L.fs,{c:'t-muted',w:600});
   eqs(L,[[['new prediction '],['1.115',OL,600],[' (target 1.5)  →  loss = (1.115 − 1.5)² = '],['0.148',OL,600]],{t:'forward → backward → update = one training step · repeat millions of times',c:'t-muted'}],t,.6,1);}
  else{const x=70,mw=200;[['before',1,'var(--mid)',1],['after',M.lerp(1,.148,p),'var(--olive)',.148]].forEach((r,k)=>{const y=318+k*34;txt(svg,x-8,y+16,r[0],12.5,{a:'end',c:'t-muted'});M.el('rect',{x,y,width:mw*r[1],height:22,rx:5,style:`fill:${r[2]}`},svg);txt(svg,x+mw*r[1]+8,y+16,num(r[1],k?3:1),14,{a:'start',w:600});});
   txt(svg,180,410,[['loss = (1.115 − 1.5)² = '],['0.148',OL,600]],15,{op:M.seg(t,.6,.9)});txt(svg,180,438,'forward → backward → update',12.5,{c:'t-muted',op:M.seg(t,.7,1)});txt(svg,180,458,'= one training step. Repeat.',12.5,{c:'t-muted',op:M.seg(t,.7,1)});}}}
];
M.player({svg,steps,stepMs:3600});M.flips();
