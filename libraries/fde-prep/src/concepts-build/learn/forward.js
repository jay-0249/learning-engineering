const W0=[0.5,-1.0,1.0,0.5,2.0,-0.5], B0=[0.5,-0.5,0.5];
const C={x:'var(--sky)',b:'var(--amber)',r:'var(--clay)',h:'var(--amber)',o:'var(--olive)'};
function relu(L,t){ // mini plot of ReLU with the point z=0.5
 const b=L.w?{x:790,y:120,w:180,h:180}:{x:22,y:322,w:130,h:120},cx=b.x+b.w*.45,cy=b.y+b.h*.72,u=b.w*.2;
 txt(svg,b.x+b.w/2,b.y-(L.w?12:8),'ReLU',L.f,{w:600});
 line(svg,b.x,cy,b.x+b.w,cy,'var(--mid)',1.2);line(svg,cx,b.y,cx,b.y+b.h,'var(--mid)',1.2);
 path(svg,[[b.x,cy],[cx,cy],[cx+u*2.6,cy-u*2.6]],'var(--ink)',3);
 txt(svg,b.x+b.w-2,cy+L.fs+4,'sum in',L.fs,{c:'t-muted',a:'end'});txt(svg,cx-6,b.y+L.fs,'out',L.fs,{c:'t-muted',a:'end'});
 const p=M.seg(t,.2,.6);const px=cx+u*1.0,py=cy-u*1.0*p; // z=0.5 drawn at 1 unit for visibility
 line(svg,px,cy,px,py,'var(--clay)',2,'4 4');M.el('circle',{cx:px,cy:py,r:L.w?8:6,style:'fill:var(--clay)'},svg);
 const q=M.seg(t,.6,.9);M.el('circle',{cx:cx-u*1.6,cy,r:L.w?7:5.5,style:'fill:var(--mid)',opacity:q},svg);
 return b;}
const steps=[
{title:'A network is a pile of numbers',body:'Two inputs feed two <b>hidden neurons</b>, which feed one output. Every line carries a <b>weight</b> and every neuron has a <b>bias</b>. These nine numbers are the model’s <b>parameters</b>: everything it “knows”.',
 draw(svg,t){const L=base();heading(L,L.w?'A tiny neural network: 6 weights + 3 biases':'6 weights + 3 biases');const p=G(M.seg(t,0,.5));net(L,{parent:p,vals:{x1:'2',x2:'1'}});side(L,'What is what',[{dot:'sky',t:'inputs'},{dot:'amber',t:'hidden neurons'},{dot:'olive',t:'output'},{t:'w = weight',c:'t-muted'},{t:'b = bias',c:'t-muted'}],M.seg(t,.3,.7));
  eqs(L,L.w?['Inputs x₁ = 2 and x₂ = 1 go in on the left. What number comes out on the right?',{t:'Weights sit on the lines · biases sit under the neurons',c:'t-muted'}]
   :['Inputs: x₁ = 2, x₂ = 1',{t:'Weights sit on the lines,',c:'t-muted'},{t:'biases sit under the neurons.',c:'t-muted'},{t:'What comes out on the right?',w:600}],t,.4,1);}},
{title:'A neuron: weighted sum plus bias',body:'Neuron h₁ multiplies each input by the weight on its line, adds the results, then adds its bias: <b>0.5×2 + (−1.0)×1 + 0.5 = 0.5</b>. A big weight means “this input matters a lot”; a negative one means “this input pushes me down”.',
 draw(svg,t){const L=base();heading(L,L.w?'Neuron h₁: multiply, add, add the bias':'h₁: multiply, add, add bias');net(L,{vals:{x1:'2',x2:'1'},hi:[0,1],nodeHi:['h1']});dots(L,[0,1],M.seg(t,0,.5));side(L,'Neuron recipe',[[['1 ','var(--clay)',600],['multiply']],[['2 ','var(--clay)',600],['add up']],[['3 ','var(--clay)',600],['add the bias']],{t:'4 activation (next)',c:'t-muted'}],M.seg(t,.2,.6));
  const r=[['sum = '],['0.5','',600],['×'],['2',C.x,600],[' + '],['(−1.0)','',600],['×'],['1',C.x,600],[' + '],['0.5',C.b,600],[' = '],['0.5',C.r,600]];
  eqs(L,L.w?[r,{t:'weight × input, for each line, plus the bias',c:'t-muted'}]:[{t:'sum = w₁×x₁ + w₂×x₂ + b₁',c:'t-muted'},{t:r,size:15},{t:'weight × input for each line,',c:'t-muted'},{t:'then add the bias',c:'t-muted'}],t,.45,1);}},
{title:'Activation: ReLU',body:'The sum then passes through an <b>activation function</b>. The most common is <b>ReLU</b>: keep positive numbers, turn negatives into 0. Here ReLU(0.5) = <b>0.5</b>. Without this bend, stacked layers would collapse into one straight-line formula.',
 draw(svg,t){const L=base();heading(L,L.w?'ReLU: positives pass, negatives become 0':'ReLU: negatives become 0');net(L,{vals:{x1:'2',x2:'1',h1:t>.55?'0.5':undefined},hi:[0,1],nodeHi:['h1']});const b=relu(L,t);
  if(L.w){txt(svg,b.x+b.w/2,b.y+b.h+44,[['ReLU(0.5) = '],['0.5',C.r,600]],19,{op:M.seg(t,.5,.8)});txt(svg,b.x+b.w/2,b.y+b.h+74,'ReLU(−1) would be 0',L.fs,{c:'t-muted',op:M.seg(t,.7,1)});
   eqs(L,[[['h₁ = ReLU(sum) = ReLU(0.5) = '],['0.5',C.r,600]],{t:'h₁ is “on”: its value is passed to the next layer',c:'t-muted'}],t,.5,1);}
  else{const x=256;txt(svg,x,350,'h₁ = ReLU(0.5)',14,{op:M.seg(t,.4,.7)});txt(svg,x,380,[['= '],['0.5',C.r,600]],18,{op:M.seg(t,.5,.8)});txt(svg,x,416,'ReLU(−1)',12.5,{c:'t-muted',op:M.seg(t,.7,1)});txt(svg,x,434,'would be 0',12.5,{c:'t-muted',op:M.seg(t,.7,1)});}}},
{title:'The second hidden neuron',body:'h₂ does the same with its own weights: <b>1.0×2 + 0.5×1 − 0.5 = 2.0</b>, and ReLU(2.0) = <b>2.0</b>. Both neurons see the same inputs but, because their weights differ, each responds to a different pattern.',
 draw(svg,t){const L=base();heading(L,L.w?'Neuron h₂: same recipe, different weights':'h₂: same recipe, new weights');net(L,{vals:{x1:'2',x2:'1',h1:'0.5',h2:t>.6?'2.0':undefined},hi:[2,3],nodeHi:['h2']});dots(L,[2,3],M.seg(t,0,.5));side(L,'Values so far',[[['h₁ = '],['0.5','',600]],[['h₂ = '],[t>.6?'2.0':'?',t>.6?C.r:'',600]],[['ŷ = ?','var(--muted)']]]);
  const r=[['1.0','',600],['×'],['2',C.x,600],[' + '],['0.5','',600],['×'],['1',C.x,600],[' + '],['(−0.5)',C.b,600],[' = '],['2.0',C.r,600]];
  eqs(L,L.w?[[['sum = ']].concat(r),[['h₂ = ReLU(2.0) = '],['2.0',C.r,600]]]:[{t:'sum = w₃×x₁ + w₄×x₂ + b₂',c:'t-muted'},{t:[['= ']].concat(r),size:15},{t:[['h₂ = ReLU(2.0) = '],['2.0',C.r,600]],size:15}],t,.45,1);}},
{title:'The output neuron',body:'The output neuron treats h₁ and h₂ as <em>its</em> inputs: <b>2.0×0.5 + (−0.5)×2.0 + 0.5 = 0.5</b>. That number is the network’s <b>prediction</b>, written ŷ (“y-hat”). Layers simply repeat: the outputs of one are the inputs of the next.',
 draw(svg,t){const L=base();heading(L,L.w?'Output: the hidden values become inputs':'Output: hidden values feed in');net(L,{vals:{x1:'2',x2:'1',h1:'0.5',h2:'2.0',y:t>.6?'0.5':undefined},hi:[4,5],nodeHi:['y']});dots(L,[4,5],M.seg(t,0,.5));side(L,'Values so far',[[['h₁ = '],['0.5','',600]],[['h₂ = '],['2.0','',600]],[['ŷ = '],[t>.6?'0.5':'?',t>.6?C.r:'',600]]]);
  const r=[['2.0','',600],['×'],['0.5',C.h,600],[' + '],['(−0.5)','',600],['×'],['2.0',C.h,600],[' + '],['0.5',C.b,600],[' = '],['0.5',C.r,600]];
  eqs(L,L.w?[[['ŷ = ']].concat(r),{t:'1.0 − 1.0 + 0.5 = 0.5 · this is the prediction',c:'t-muted'}]:[{t:'ŷ = w₅×h₁ + w₆×h₂ + b₃',c:'t-muted'},{t:[['= ']].concat(r),size:15},{t:'1.0 − 1.0 + 0.5 = 0.5',c:'t-muted'},{t:'This is the prediction.',w:600}],t,.45,1);}},
{title:'How wrong is it? The loss',body:'Training data comes with the right answer, the <b>target</b>: here 1.5. A <b>loss function</b> turns “how wrong” into one number. Squared error: (0.5 − 1.5)² = <b>1.0</b>. Zero would be perfect; bigger is worse. Training means making this number small.',
 draw(svg,t){const L=base();heading(L,L.w?'Loss: one number for “how wrong”':'Loss: how wrong, as one number');const g=net(L,{vals:{x1:'2',x2:'1',h1:'0.5',h2:'2.0',y:'0.5'},nodeHi:['y']});
  if(L.w){const x=800,w=175;arrow(svg,g.out[0]+g.r+4,g.out[1],x-6,g.out[1],'var(--clay)',2.5,M.seg(t,0,.3));
   const a=G(M.seg(t,.2,.5));box(a,x,130,w,70,'var(--olive-soft)','var(--olive)');txt(a,x+w/2,158,'target',L.fs,{c:'t-muted'});txt(a,x+w/2,186,'1.5',22,{w:600});
   const b=G(M.seg(t,.4,.7));box(b,x,225,w,80,'var(--clay-soft)','var(--clay)');txt(b,x+w/2,255,'loss',L.fs,{c:'t-muted'});txt(b,x+w/2,288,num(M.lerp(0,1,M.seg(t,.4,.8))),26,{w:600,c:C.r});
   txt(svg,x+w/2,340,'0 = perfect',L.fs,{c:'t-muted',op:M.seg(t,.7,1)});
   eqs(L,[[['loss = (prediction − target)² = (0.5 − 1.5)² = (−1.0)² = '],['1.0',C.r,600]],{t:'squaring makes every error positive and punishes big misses most',c:'t-muted'}],t,.5,1);}
  else eqs(L,[{t:[['prediction '],['0.5','',600],['   ·   target '],['1.5',C.o,600]],size:15},{t:'loss = (prediction − target)²',c:'t-muted'},{t:[['= (0.5 − 1.5)² = '],['1.0',C.r,600]],size:17},{t:'0 = perfect · bigger = worse',c:'t-muted'}],t,.2,1);}},
{title:'That is a forward pass',body:'Inputs in, sums and activations layer by layer, prediction out, loss measured. An LLM does exactly this with <b>billions</b> of weights and many layers. The forward pass only <em>measures</em> the error; fixing the weights is the job of <b>backpropagation</b>.',
 draw(svg,t){const L=base();heading(L,L.w?'Forward pass: left to right, one layer at a time':'Forward pass: left to right');const g=net(L,{vals:{x1:'2',x2:'1',h1:'0.5',h2:'2.0',y:'0.5'}});
  dots(L,[0,1,2,3],M.seg(t,0,.45));dots(L,[4,5],M.seg(t,.45,.9));
  if(L.w){const x=800,w=175;arrow(svg,g.out[0]+g.r+4,g.out[1],x-6,g.out[1],'var(--clay)',2.5);box(svg,x,225,w,80,'var(--clay-soft)','var(--clay)');txt(svg,x+w/2,255,'loss',L.fs,{c:'t-muted'});txt(svg,x+w/2,288,'1.0',26,{w:600,c:C.r});
   eqs(L,['inputs → weighted sums → ReLU → prediction 0.5 → loss 1.0',{t:'Next: which way should each weight move to shrink the loss? See “Backpropagation”.',c:'t-muted'}],t,.3,1);}
  else eqs(L,[{t:'inputs → sums → ReLU',size:15},{t:[['→ prediction 0.5 → loss '],['1.0',C.r,600]],size:15},{t:'An LLM: same steps,',c:'t-muted'},{t:'billions of weights.',c:'t-muted'},{t:'Next: backpropagation',w:600}],t,.3,1);}}
];
M.player({svg,steps,stepMs:3400});M.flips();
