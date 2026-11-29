const M=Motion, svg=document.querySelector('#stage svg');
function base(){const w=M.wide();svg.setAttribute('viewBox',w?'0 0 1000 562':'0 0 360 480');return {w,W:w?1000:360,H:w?562:480,f:w?18:14,fs:w?15:12.5,hs:w?22:16,head:w?38:26};}
function txt(p,x,y,s,size,o={}){const c=o.c||'t-ink';const a={x,y,'text-anchor':o.a||'middle','font-size':size,'font-weight':o.w||500};let st='';
 if(c.startsWith('var'))st+='fill:'+c+';';else a.class=c;if(o.mono)st+='font-family:var(--mono);';if(st)a.style=st;if(o.op!==undefined)a.opacity=o.op;
 const e=M.el('text',a,p);if(Array.isArray(s)){s.forEach(q=>{const ts=M.el('tspan',{text:q[0].replace(/ {2,}/g,m=>'\u00a0'.repeat(m.length))},e);if(q[1])ts.setAttribute('style','fill:'+q[1]);if(q[2])ts.setAttribute('font-weight',q[2]);});}else e.textContent=s;return e;}
function box(p,x,y,w,h,fill,stroke,r=10,sw=1.5){return M.el('rect',{x,y,width:w,height:h,rx:r,style:`fill:${fill};stroke:${stroke};stroke-width:${sw}`},p);}
function line(p,x1,y1,x2,y2,col,sw=2,dash){const a={x1,y1,x2,y2,style:`stroke:${col};stroke-width:${sw};stroke-linecap:round`};if(dash)a['stroke-dasharray']=dash;return M.el('line',a,p);}
function arrow(p,x1,y1,x2,y2,col,sw=2,pr=1){const ex=M.lerp(x1,x2,pr),ey=M.lerp(y1,y2,pr);line(p,x1,y1,ex,ey,col,sw);const an=Math.atan2(y2-y1,x2-x1),h=5+sw*2;
 if(pr>.05)M.el('polygon',{points:[[ex+Math.cos(an)*h*.6,ey+Math.sin(an)*h*.6],[ex-Math.cos(an-.5)*h,ey-Math.sin(an-.5)*h],[ex-Math.cos(an+.5)*h,ey-Math.sin(an+.5)*h]].map(q=>q.map(v=>v.toFixed(1)).join(',')).join(' '),style:`fill:${col}`},p);}
function G(op=1,p=svg){return M.el('g',{opacity:op},p);}
function heading(L,s){txt(svg,L.W/2,L.head,s,L.hs,{w:600});}
function num(v,d=1){const s=Math.abs(v).toFixed(d);return (v<0&&+s!==0?'−':'')+s;}
function sg(v,d=1){return (v>0?'+':'')+num(v,d);}
function path(p,pts,col,sw=2.5,fill='none',extra=''){return M.el('path',{d:pts.map((q,i)=>(i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)).join(''),style:`fill:${fill};stroke:${col};stroke-width:${sw};stroke-linejoin:round;stroke-linecap:round;${extra}`},p);}
