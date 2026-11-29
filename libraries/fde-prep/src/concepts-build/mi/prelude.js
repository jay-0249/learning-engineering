const M=Motion, svg=document.querySelector('#stage svg');
const cv=n=>n==='none'?'none':'var(--'+n+')';
function base(){const w=M.wide();svg.setAttribute('viewBox',w?'0 0 1000 562':'0 0 360 480');return {w,W:w?1000:360,H:w?562:480,f:w?18:14.5,fs:w?15:12.5};}
function txt(p,x,y,s,size,cls,anchor,weight,mono){const a={x,y,'text-anchor':anchor||'middle','font-size':size,'font-weight':weight||500,text:s};
  cls=cls||'t-ink';let st='';if(cls[0]==='t'&&cls[1]==='-')a.class=cls;else st='fill:var(--'+cls+');';if(mono)st+='font-family:var(--mono);';if(st)a.style=st;return M.el('text',a,p);}
function lines(p,x,y,arr,size,lh,cls,anchor,weight){arr.forEach((s,k)=>txt(p,x,y+k*lh,s,size,cls,anchor,weight));}
function box(p,x,y,w,h,fill,stroke,r,sw,dash){return M.el('rect',{x,y,width:Math.max(0,w),height:Math.max(0,h),rx:r===undefined?10:r,style:'fill:'+cv(fill)+';stroke:'+cv(stroke||'none')+';stroke-width:'+(sw||1.5)+(dash?';stroke-dasharray:'+dash:'')},p);}
function chip(p,x,y,w,h,label,fill,stroke,size,cls,weight,mono){box(p,x,y,w,h,fill,stroke,Math.min(10,h/3));return txt(p,x+w/2,y+h/2+size*.35,label,size,cls,'middle',weight,mono);}
function ln(p,x1,y1,x2,y2,col,sw,op,dash){return M.el('line',{x1,y1,x2,y2,opacity:op===undefined?1:op,style:'stroke:'+cv(col)+';stroke-width:'+(sw||2)+';stroke-linecap:round'+(dash?';stroke-dasharray:'+dash:'')},p);}
function arrow(p,x1,y1,x2,y2,col,sw,prog,op){prog=prog===undefined?1:prog;if(prog<=0.02)return;sw=sw||2;const ex=M.lerp(x1,x2,prog),ey=M.lerp(y1,y2,prog),a=Math.atan2(y2-y1,x2-x1),h=4+sw*2.5;
  const g=M.el('g',{opacity:op===undefined?1:op},p);ln(g,x1,y1,ex-Math.cos(a)*h*.6,ey-Math.sin(a)*h*.6,col,sw);
  const pt=(d,o)=>(ex-Math.cos(a)*d+Math.sin(a)*o)+','+(ey-Math.sin(a)*d-Math.cos(a)*o);M.el('polygon',{points:ex+','+ey+' '+pt(h,h*.55)+' '+pt(h,-h*.55),style:'fill:'+cv(col)},g);}
function G(op,p){return M.el('g',{opacity:op===undefined?1:op},p||svg);}
function heading(L,s,sp){txt(svg,L.W/2,L.w?38:26,L.w?s:(sp||s),L.w?22:16,'t-ink','middle',600);}
