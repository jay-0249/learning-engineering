const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
const slug=process.argv[2], out=process.argv[3];
for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('http://localhost:8765/c/'+slug+'.html');await p.waitForTimeout(900);
 const N=await p.evaluate(()=>+document.querySelector('[data-scrub]').max+1);
 // animated pass: catch mid-animation errors
 for(let s=0;s<N-1;s++){await p.click('[data-next]');await p.waitForTimeout(350);}
 for(let s=0;s<N;s++){await p.evaluate(s=>{const e=document.querySelector('[data-scrub]');e.value=s;e.dispatchEvent(new Event('input'));},s);await p.waitForTimeout(120);
  await (await p.$('.stage')).screenshot({path:`${out}/${slug}-${n}-${s}.png`});}
 // text overflow check: any svg text outside viewBox or (optionally) flagged
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);
 const clip=[];for(let s=0;s<N;s++){const c=await p.evaluate(s=>{const e=document.querySelector('[data-scrub]');e.value=s;e.dispatchEvent(new Event('input'));const svg=document.querySelector('#stage svg');const vb=svg.viewBox.baseVal;const r=[];
   const ts=[...svg.querySelectorAll('text')].map(t=>({t,b:t.getBBox()}));
   ts.forEach(({t,b})=>{if(b.x<2||b.y<0||b.x+b.width>vb.width-2||b.y+b.height>vb.height)r.push('OUT:'+t.textContent);if(+t.getAttribute('font-size')<12.5)r.push('SMALL:'+t.textContent);});
   for(let i=0;i<ts.length;i++)for(let j=i+1;j<ts.length;j++){const a=ts[i].b,c=ts[j].b;if(!a.width||!c.width)continue;const ox=Math.min(a.x+a.width,c.x+c.width)-Math.max(a.x,c.x),oy=Math.min(a.y+a.height*.8,c.y+c.height*.8)-Math.max(a.y+a.height*.2,c.y+c.height*.2);if(ox>1&&oy>1)r.push('OVERLAP:'+ts[i].t.textContent+' | '+ts[j].t.textContent);}
   return r;},s);if(c.length)clip.push('step'+(s+1)+': '+c.join('; '));}
 console.log(n,'steps',N,'sw',sw,'w',w,'errors',JSON.stringify(errs.slice(0,3)),clip.length?'\n  '+clip.join('\n  '):'no text issues');}
await b.close();})();
