const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:720,height:1280}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:8790/${process.env.EP||'ep01'}/scene.html`);await p.waitForFunction('window.ready');
for(const k of ['avatar','banner']){const d=await p.evaluate(k=>renderBrand(k),k);fs.writeFileSync(`${__dirname}/out/${k}.png`,Buffer.from(d.split(',')[1],'base64'));}
await b.close();console.log('ok');})();
