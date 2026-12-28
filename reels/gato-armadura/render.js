// node render.js jobs.json  |  node render.js --stills jobs.json carpeta
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const still=process.argv[2]=='--stills',jobs=JSON.parse(fs.readFileSync(process.argv[still?3:2]));const b=await chromium.launch({args:['--allow-file-access-from-files']});
const run=async j=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',j.name,e.message));await p.goto('file://'+__dirname+'/graficos.html');await p.evaluate(n=>init(n),j.name);
 if(still){for(const f of [.45,.96]){await p.evaluate(([t,e])=>draw(t,e),[j.dur*f,j.ev]);await p.screenshot({path:`${process.argv[4]}/${j.name}_${f}.jpg`,type:'jpeg'})}return p.close()}
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-c:v','libx264','-preset','veryfast','-crf','15',j.out],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<j.frames;i++){await p.evaluate(([t,e])=>draw(t,e),[i/30,j.ev]);const s=await p.screenshot({type:'jpeg',quality:96});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(j.name,j.frames);await p.close()};
const q=[...jobs].sort((a,b)=>b.frames-a.frames);await Promise.all([0,1,2,3].map(async()=>{while(q.length)await run(q.shift())}));await b.close()})();
