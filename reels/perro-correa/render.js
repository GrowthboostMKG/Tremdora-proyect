// node render.js jobs.json  (o --stills jobs.json carpeta)
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const still=process.argv[2]=='--stills';const jobs=JSON.parse(fs.readFileSync(process.argv[still?3:2]));const b=await chromium.launch();
const run=async j=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/graficos.html');
 if(still){for(const f of [.35,.7,.98]){await p.evaluate(([n,t,e])=>draw(n,t,e),[j.name,j.dur*f,j.ev]);await p.screenshot({path:`${process.argv[4]}/${j.name}_${f}.jpg`,type:'jpeg'})}return p.close()}
 const n=j.frames,ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-c:v','libx264','-preset','veryfast','-crf','16',j.out],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<n;i++){await p.evaluate(([n,t,e])=>draw(n,t,e),[j.name,i/30,j.ev]);const s=await p.screenshot({type:'jpeg',quality:96});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(j.name,n);await p.close()};
const q=[...jobs].sort((a,b)=>b.frames-a.frames);await Promise.all([0,1,2,3].map(async()=>{while(q.length)await run(q.shift())}));await b.close()})();
