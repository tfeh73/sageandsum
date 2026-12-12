// usage: node render.js page.html stills t1,t2,...   |  node render.js page.html video out.mp4 [t0 t1]
const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');const path=require('path');
(async()=>{const [page_,mode,a,b,c]=process.argv.slice(2);const cfg=JSON.parse(fs.readFileSync('config.json'));
const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.addInitScript(`window.CFG=${JSON.stringify(cfg)}`);
p.on('pageerror',e=>console.error('PAGEERR',e.message));
await p.goto('file://'+path.resolve(page_));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
if(mode==='stills'){for(const t of a.split(',')){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`still_${t}.jpg`,type:'jpeg',quality:90});}}
else{const t0=b?+b:0,t1=c?+c:cfg.T;const tmp=a.replace(/\.mp4$/,'.part.mp4');
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30',tmp]);
 const n=Math.round((t1-t0)*30);for(let i=0;i<n;i++){const t=t0+i/30;await p.evaluate(t=>render(t),t);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();await new Promise(r=>ff.on('close',code=>{if(code===0)fs.renameSync(tmp,a);else console.error('ffmpeg fail',code);r()}));}
await br.close();})();
