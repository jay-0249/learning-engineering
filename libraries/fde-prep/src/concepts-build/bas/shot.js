// usage: node shot.js <slug> -> /tmp/.../shots/<slug>-{desk,phone}-<i>.png (stage+caption at t=1 for every step)
const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();const slug=process.argv[2];const out=__dirname+'/shots/';
for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('http://localhost:8765/c/'+slug+'.html');await p.waitForTimeout(700);
 const N=await p.evaluate(()=>+document.querySelector('[data-scrub]').max+1);
 for(let s=0;s<N;s++){await p.evaluate(s=>{const e=document.querySelector('[data-scrub]');e.value=s;e.dispatchEvent(new Event('input'));},s);await p.waitForTimeout(80);
  await p.locator('.stage').screenshot({path:`${out}${slug}-${n}-${s}.png`});}
 // mid-animation sanity: draw every step at several t values via Next clicks is slow; instead check no errors at t partial by clicking next once
 await p.evaluate(()=>{const e=document.querySelector('[data-scrub]');e.value=0;e.dispatchEvent(new Event('input'));});
 for(let s=0;s<N-1;s++){await p.click('[data-next]');await p.waitForTimeout(250);await p.click('[data-next]');await p.waitForTimeout(60);}
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(n,'steps',N,'sw',sw,'w',w,'errors',JSON.stringify(errs.slice(0,3)));}
await b.close();})();
