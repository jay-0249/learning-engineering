const M=Motion, svg=document.querySelector('#stage svg');
const V=c=>`var(--${c})`;
function lay(){const w=M.wide();svg.setAttribute('viewBox',w?'0 0 1000 562':'0 0 360 480');return {w,W:w?1000:360,H:w?562:480,f:w?17:13.5,fs:w?15:12.5};}
function txt(p,x,y,s,size,cls='t-ink',anchor='middle',weight=500,style){const a={x,y,'text-anchor':anchor,'font-size':size,'font-weight':weight,text:s};
  if(cls&&cls.startsWith('t-'))a.class=cls;else if(cls)a.style=`fill:${V(cls)}`;if(style)a.style=(a.style?a.style+';':'')+style;return M.el('text',a,p);}
function lines(p,x,y,arr,size,lh,cls='t-ink',anchor='middle',weight=500){arr.forEach((s,k)=>txt(p,x,y+k*lh,s,size,cls,anchor,weight));}
function box(p,x,y,w,h,fill,stroke,r=10,sw=1.5,dash){return M.el('rect',{x,y,width:w,height:h,rx:r,style:`fill:${fill};stroke:${stroke};stroke-width:${sw}`+(dash?';stroke-dasharray:6 5':'')},p);}
/* card: c = colour name ('clay','sky','olive','amber') or 'n' for neutral. First line bold when o.bold; later lines use o.sub class. */
function card(p,x,y,w,h,c,arr,size,o={}){const fill=c==='n'?V('surface'):V(c+'-soft'),st=c==='n'?V('mid'):V(c);box(p,x,y,w,h,fill,st,o.r||10,o.sw||1.5,o.dash);
  const lh=o.lh||size*1.4,n=arr.length,y0=y+h/2-(n-1)*lh/2+size*.35;
  arr.forEach((s,k)=>txt(p,o.anchor==='start'?x+(o.pad||14):x+w/2,y0+k*lh,s,size,(k>0&&o.sub)?o.sub:'t-ink',o.anchor||'middle',(k===0&&o.bold)?600:(o.weight||500)));}
function arrow(p,x1,y1,x2,y2,c='mid',prog=1,sw=2){if(prog<=0.02)return;const x=M.lerp(x1,x2,prog),y=M.lerp(y1,y2,prog),a=Math.atan2(y2-y1,x2-x1),s=sw*4.5;
  M.el('line',{x1,y1,x2:x-Math.cos(a)*s*.8*Math.min(1,prog*4),y2:y-Math.sin(a)*s*.8*Math.min(1,prog*4),style:`stroke:${V(c)};stroke-width:${sw};stroke-linecap:round`},p);
  M.el('polygon',{points:[[x,y],[x-Math.cos(a-.45)*s*1.3,y-Math.sin(a-.45)*s*1.3],[x-Math.cos(a+.45)*s*1.3,y-Math.sin(a+.45)*s*1.3]].map(q=>q.map(v=>v.toFixed(1)).join(',')).join(' '),style:`fill:${V(c)}`},p);}
function heading(L,d,ph){txt(svg,L.W/2,L.w?36:26,L.w?d:(ph||d),L.w?22:16,'t-ink','middle',600);}
function G(o,p=svg){return M.el('g',{opacity:Math.max(0,Math.min(1,o))},p);}
function tick(p,x,y,r,ok,c){const s=`stroke:${V(c||(ok?'olive':'mid'))};stroke-width:${Math.max(2,r*.22)};stroke-linecap:round;stroke-linejoin:round;fill:none`;
  if(ok)M.el('polyline',{points:`${x-r*.45},${y+r*.02} ${x-r*.1},${y+r*.38} ${x+r*.48},${y-r*.36}`,style:s},p);
  else{M.el('line',{x1:x-r*.36,y1:y-r*.36,x2:x+r*.36,y2:y+r*.36,style:s},p);M.el('line',{x1:x+r*.36,y1:y-r*.36,x2:x-r*.36,y2:y+r*.36,style:s},p);}}
/* rich text with superscripts: parts = ['0.95',{sup:'10'},' ≈ 0.60'] */
function rich(p,x,y,parts,size,cls='t-ink',anchor='middle',weight=500){const t=txt(p,x,y,'',size,cls,anchor,weight);let up=false;
  parts.forEach(q=>{const a={};if(typeof q==='string'){if(up){a.dy=size*.38;up=false;}a.text=q;}else{a.dy=-size*.38;a['font-size']=size*.7;a.text=q.sup;up=true;}M.el('tspan',a,t);});return t;}
