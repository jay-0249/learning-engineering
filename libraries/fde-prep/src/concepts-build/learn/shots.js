// fast contact sheets: every step (t=1 via scrub), stage only; desk light + phone dark
const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
const slug=process.argv[2],out=process.argv[3],only=process.argv[4];
for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){if(only&&only!==n)continue;const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('http://localhost:8765/c/'+slug+'.html');await p.waitForTimeout(900);
 const N=await p.evaluate(()=>+document.querySelector('[data-scrub]').max+1);const shots=[];
 for(let s=0;s<N;s++){await p.evaluate(s=>{const e=document.querySelector('[data-scrub]');e.value=s;e.dispatchEvent(new Event('input'));},s);await p.waitForTimeout(120);
  shots.push((await p.locator('#stage').screenshot()).toString('base64'));}
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(n,'steps',N,'sw',sw,'w',w,'errors',JSON.stringify(errs.slice(0,3)));
 const per=n==='desk'?4:4,q=await b.newPage({viewport:{width:n==='desk'?1600:1580,height:1100}});
 for(let i=0;i<shots.length;i+=per){await q.setContent('<body style="margin:0;display:flex;flex-wrap:wrap;gap:6px;align-items:flex-start;background:#888">'+shots.slice(i,i+per).map(s=>`<img style="width:${n==='desk'?797:390}px" src="data:image/png;base64,${s}">`).join('')+'</body>');
  await q.waitForTimeout(150);await q.locator('body').screenshot({path:`${out}-${n}-${i/per}.png`});}
}
await b.close();})();
