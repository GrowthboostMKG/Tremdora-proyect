const { chromium } = require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1400,height:1600}});
 for(const [out,qs] of JSON.parse(process.argv[2])){
  await p.goto('file://'+path.resolve('book.html')+'?'+qs,{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
  await p.waitForTimeout(300); await (await p.$('#stage')).screenshot({path:out,omitBackground:true}); }
 await b.close(); })();
