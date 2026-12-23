const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:720,height:1280}});
p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:8790/${process.env.EP||'ep01'}/scene.html`);await p.waitForFunction('window.ready',null,{timeout:60000});
const ts=process.argv.slice(2).map(Number);
for(const t of ts){const t0=Date.now();const d=await p.evaluate(t=>renderAt(t),t);fs.writeFileSync(`${__dirname}/test/f_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(t,Date.now()-t0,'ms');}
await b.close();})();
