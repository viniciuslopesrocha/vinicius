const { chromium } = require('playwright'); const { spawn } = require('child_process');
(async()=>{
 const [,, dir, f0, f1, out]=process.argv; const FPS=30;
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+dir+'/index.html'); await p.evaluate(()=>window.ready);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-profile:v','high','-r','30',out],{stdio:['pipe','inherit','inherit']});
 const t0=Date.now();
 for(let f=+f0; f<+f1; f++){ await p.evaluate(t=>window.render(t),f/FPS); const buf=await p.screenshot({type:'png'}); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(f%100==0) console.log(out.split('/').pop(),f,((Date.now()-t0)/1000).toFixed(0)+'s'); }
 ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await b.close(); console.log('done',out);
})();
