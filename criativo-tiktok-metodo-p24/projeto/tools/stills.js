const { chromium } = require('playwright');
(async()=>{
 const [,, dir, ...ts]=process.argv;
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('file://'+dir+'/index.html'); await p.evaluate(()=>window.ready);
 for(const t of ts){ await p.evaluate(t=>window.render(+t),t); await p.screenshot({path:`${dir}/stills/s_${String(t).padStart(6,'0')}.jpg`,type:'jpeg',quality:80}); }
 console.log(errs.join('\n')||'no errors'); await b.close();
})();
