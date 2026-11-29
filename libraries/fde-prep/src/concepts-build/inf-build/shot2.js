const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
const slug=process.argv[2];const url='http://localhost:8765/c/'+slug+'.html';
for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto(url);await p.waitForTimeout(900);
 const N=await p.evaluate(()=>+document.querySelector('[data-scrub]').max+1);
 for(let s=0;s<N;s++){await p.evaluate(s=>{const e=document.querySelector('[data-scrub]');e.value=s;e.dispatchEvent(new Event('input'));},s);await p.waitForTimeout(120);
  await p.locator('.stage').screenshot({path:`/tmp/s2-${slug}-${n}-${s}.png`});}
 // overflow check on svg text: any text whose bbox leaves the viewBox, per step
 const over=await p.evaluate(()=>{const out=[];const e=document.querySelector('[data-scrub]');const svg=document.querySelector('#stage svg');for(let s=0;s<=+e.max;s++){e.value=s;e.dispatchEvent(new Event('input'));const vb=svg.viewBox.baseVal;svg.querySelectorAll('text').forEach(t=>{const r=t.getBBox();if(r.x<2||r.x+r.width>vb.width-2||r.y+r.height>vb.height)out.push(s+1+':'+t.textContent.slice(0,30)+'@'+Math.round(r.x)+'..'+Math.round(r.x+r.width));const fs=+t.getAttribute('font-size');if(fs<(vb.width>500?15:12.5))out.push(s+1+':small '+fs+' '+t.textContent.slice(0,20));});}return out;});
 // animated run for errors
 await p.evaluate(()=>{const e=document.querySelector('[data-scrub]');e.value=0;e.dispatchEvent(new Event('input'));const sp=document.querySelector('[data-speed]');sp.value='2';sp.dispatchEvent(new Event('change'));});
 await p.click('[data-play]');await p.waitForTimeout(N*1750+800);
 const fin=await p.evaluate(()=>document.querySelector('[data-stepn]').textContent+' / '+document.querySelector('[data-play]').textContent);
 await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await p.waitForTimeout(200);
 await p.screenshot({path:`/tmp/s2-${slug}-${n}-page.png`,fullPage:true});
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);
 console.log(slug,n,'steps',N,'sw',sw,'w',w,'errors',JSON.stringify(errs.slice(0,3)),'overflow',JSON.stringify(over),'after-play:',fin);}
await b.close();})();
