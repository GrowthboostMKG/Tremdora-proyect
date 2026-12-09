const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();
for(const s of [1,2]){const p=await b.newPage({viewport:{width:1200,height:1400},deviceScaleFactor:s});
await p.goto('file://'+path.resolve('posts.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(const id of ['p1','p2','p3']) await (await p.$('#'+id)).screenshot({path:`${id}_x${s}.png`});}
await b.close()})();
