const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
for(const slug of process.argv.slice(2)){for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8765/c/'+slug+'.html');await p.waitForTimeout(700);await p.click('details.deeper summary');await p.click('.flip');await p.waitForTimeout(700);
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(slug,n,'sw',sw,'w',w,JSON.stringify(errs));
 if(slug==='backprop'||n==='phone'&&slug==='lora')await p.screenshot({path:`/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/learn/full-${slug}-${n}.png`,fullPage:true});await p.close();}}
await b.close();})();
