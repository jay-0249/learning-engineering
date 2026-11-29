const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
for(const [w,h,n,dark] of [[1280,900,'desk',false],[390,844,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:dark?'dark':'light'});
 await p.goto('http://localhost:8765/c/'+process.argv[2]+'.html');await p.waitForTimeout(900);await p.evaluate(()=>{document.querySelector('details.deeper').open=true;document.querySelector('.flip').click();});await p.waitForTimeout(700);
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(n,'sw',sw);
 const box=await p.evaluate(()=>{const r=document.querySelector('.stagecard').getBoundingClientRect();return r.bottom+scrollY;});
 await p.screenshot({path:'shots/full-'+n+'.png',fullPage:true,clip:undefined});
 const H=await p.evaluate(()=>document.documentElement.scrollHeight);await p.screenshot({path:'shots/below-'+n+'.png',clip:{x:0,y:box-180,width:w,height:Math.min(H-box+180,n==='desk'?1500:2600)},fullPage:true});}
await b.close();})();
