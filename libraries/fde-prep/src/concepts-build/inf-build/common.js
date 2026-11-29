/* Drawing units ≈ CSS pixels: desktop viewBox 1000×562 (16:9), phone 360×480 (3:4). */
const M=Motion, svg=document.querySelector('#stage svg');
let L;
function lay(){const w=M.wide();svg.setAttribute('viewBox',w?'0 0 1000 562':'0 0 360 480');L={w,W:w?1000:360,H:w?562:480,f:w?18:14,fs:w?15:12.5};return L;}
const P=(d,p)=>L.w?d:p;
const V=n=>`var(--${n})`;
function txt(p,x,y,s,size,cls='t-ink',anchor='middle',weight=500){return M.el('text',{x,y,'text-anchor':anchor,'font-size':size,'font-weight':weight,class:cls,text:s},p);}
function ctxt(p,x,y,s,size,col,anchor='middle',weight=600){return M.el('text',{x,y,'text-anchor':anchor,'font-size':size,'font-weight':weight,style:`fill:${V(col)}`,text:s},p);}
function mono(p,x,y,s,size,cls='t-ink',anchor='middle',weight=600){const e=txt(p,x,y,s,size,cls,anchor,weight);e.setAttribute('font-family','JetBrains Mono, ui-monospace, Menlo, monospace');return e;}
function box(p,x,y,w,h,fill,stroke,r=10,sw=1.5){return M.el('rect',{x,y,width:Math.max(0,w),height:Math.max(0,h),rx:r,style:`fill:${fill?V(fill):'none'};stroke:${stroke?V(stroke):'none'};stroke-width:${sw}`},p);}
function chip(p,x,y,w,h,s,fill,stroke,size,weight=500,cls='t-ink'){box(p,x,y,w,h,fill,stroke,Math.min(10,h/3));return txt(p,x+w/2,y+h/2+size*.35,s,size,cls,'middle',weight);}
function head(s,sp){txt(svg,L.W/2,P(40,26),P(s,sp||s),P(22,16),'t-ink','middle',600);}
function G(op=1,p=svg){return M.el('g',{opacity:op},p);}
function ln(p,x1,y1,x2,y2,col,w=2,dash){const a={x1,y1,x2,y2,style:`stroke:${V(col)};stroke-width:${w};stroke-linecap:round`};if(dash)a['stroke-dasharray']=dash;return M.el('line',a,p);}
function arrow(p,x1,y1,x2,y2,col,w=2){ln(p,x1,y1,x2,y2,col,w);const a=Math.atan2(y2-y1,x2-x1),s=P(9,7);
  M.el('path',{d:`M${x2} ${y2}L${x2-s*Math.cos(a-.45)} ${y2-s*Math.sin(a-.45)}L${x2-s*Math.cos(a+.45)} ${y2-s*Math.sin(a+.45)}Z`,style:`fill:${V(col)}`},p);}
function path(p,d,col,w=2,fill){return M.el('path',{d,style:`fill:${fill?V(fill):'none'};stroke:${V(col)};stroke-width:${w};stroke-linecap:round;stroke-linejoin:round`},p);}
function dot(p,x,y,r,col,op=1){return M.el('circle',{cx:x,cy:y,r,style:`fill:${V(col)}`,opacity:op},p);}
function fmt(v,d=1){return v.toFixed(d);}
function bars(t,rows,max,unit,o={}){const x0=o.x0??P(150,15),mw=o.mw??P(620,250),y0=o.y0??P(118,78),gap=o.gap??P(100,86),h=o.h??P(40,28),dec=o.dec??0;
 rows.forEach((r,k)=>{const y=y0+k*gap,p=M.seg(t,k*.15,k*.15+.5),bw=Math.max(4,mw*(r[1]/max)*p);
  txt(svg,x0,y-10,P(r[0],r[3]||r[0]),P(16,13),'t-muted','start',500);box(svg,x0,y,mw,h,'line',null,7);box(svg,x0,y,bw,h,r[2],null,7);
  txt(svg,x0+bw+10,y+h/2+P(7,5),(o.pre||'')+fmt(r[1]*p,dec)+unit,P(19,14.5),'t-ink','start',600);});}
function mark(p,x,y,ok,s=9){if(ok)path(p,`M${x-s} ${y}L${x-s*.3} ${y+s*.7}L${x+s} ${y-s*.7}`,'olive',3);else path(p,`M${x-s*.75} ${y-s*.75}L${x+s*.75} ${y+s*.75}M${x+s*.75} ${y-s*.75}L${x-s*.75} ${y+s*.75}`,'amber',3);}
function dchip(p,x,y,w,h,s,fill,stroke,size,weight=500){const r=box(p,x,y,w,h,fill,stroke,Math.min(10,h/3));r.setAttribute('stroke-dasharray','5 4');return txt(p,x+w/2,y+h/2+size*.35,s,size,'t-ink','middle',weight);}
