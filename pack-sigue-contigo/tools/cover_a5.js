// Uso: node tools/cover_a5.js portada.html salida.png altoFoto
// Renderiza la portada en proporción A5 (1600x2263) acortando la foto inferior.
const { chromium } = require('playwright'); const path=require('path');
(async()=>{ const [,,file,out,ph]=process.argv;
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1600,height:2263}});
 await p.goto('file://'+path.resolve(file),{waitUntil:'networkidle'});
 await p.addStyleTag({content:`.cover{height:2263px!important}.photo{height:${ph}px!important}`});
 await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(300);
 await (await p.$('.cover')).screenshot({path:out}); await b.close(); })();
