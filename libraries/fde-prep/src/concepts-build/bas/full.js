const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
for(const [w,n,dark] of [[1280,'desk',false],[390,'phone',true]]){const p=await b.newPage({viewport:{width:w,height:900},colorScheme:dark?'dark':'light'});
await p.goto('http://localhost:8765/c/'+process.argv[2]+'.html');await p.waitForTimeout(900);await p.evaluate(()=>{document.querySelector('details.deeper').open=true;document.querySelector('.flip').click()});await p.waitForTimeout(700);
await p.screenshot({path:__dirname+`/shots/full-${process.argv[2]}-${n}.png`,fullPage:true});console.log(n,await p.evaluate(()=>document.documentElement.scrollWidth));}
await b.close();})();
