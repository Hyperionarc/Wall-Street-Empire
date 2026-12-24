const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await (await b.newContext({viewport:{width:1280,height:900}})).newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message)); pg.on('dialog',d=>d.dismiss());
 await pg.goto('file:///tmp/claude-0/s/008671911035/scratchpad/v3/city_v3.html',{timeout:240000}); await pg.waitForTimeout(2000);
 const r=await pg.evaluate(async()=>{
   const H=[['u+',1,0],['v+',0,1],['u-',-1,0],['v-',0,-1],['u+v+',1,1],['u+v-',1,-1],['u-v+',-1,1],['u-v-',-1,-1]];
   const cv=document.createElement('canvas'); cv.width=1200; cv.height=620; cv.id='ori'; cv.style.cssText='position:fixed;left:0;top:0;z-index:99999'; document.body.appendChild(cv); const g=cv.getContext('2d'); g.fillStyle='#b9c79a'; g.fillRect(0,0,1200,620); g.font='12px sans-serif';
   const H2=[['u+',1,0],['v+',0,1],['u-',-1,0],['v-',0,-1],['u+v+',1,1],['u+v-',1,-1],['u-v+',-1,1],['u-v-',-1,-1]];
   const REST=[['debout f+',{pose:'stand',f:1}],['debout f-',{pose:'stand',f:-1}],['couchee f+',{pose:'lie',f:1}],['couchee f-',{pose:'lie',f:-1}],['mange f+',{pose:'graze',f:1}],['boit',{pose:'drink',f:1}],['rumine',{pose:'ruminate',f:-1}]];
   const pass=(g)=>{ g.fillStyle='#b9c79a'; g.fillRect(0,0,1200,620); g.font='12px sans-serif';
     H2.forEach((h,i)=>{ const x=80+i*145; g.fillStyle='#111'; g.fillText(h[0],x-20,20); const sx=h[1]-h[2], sy=(h[1]+h[2])/2, n=Math.hypot(sx,sy); g.strokeStyle='#d00'; g.lineWidth=2; g.beginPath(); g.moveTo(x,60); g.lineTo(x+sx/n*40,60+sy/n*40); g.stroke();
       window.__lvCow(g,x,170,40,{pose:'walk',br:1,sd:8,f:1,ph:0.5,hx:h[1],hy:h[2]}); window.__lvCow(g,x,270,40,{pose:'walk',br:0,sd:5,f:1,ph:3.0,hx:h[1],hy:h[2]}); });
     REST.forEach(([n,o],i)=>{ const x=80+i*165; g.fillStyle='#111'; g.fillText(n,x-30,330); window.__lvCow(g,x,420,40,Object.assign({br:0,sd:4,ph:1.0},o)); window.__lvCow(g,x,540,40,Object.assign({br:1,sd:9,ph:2.0},o)); }); };
   pass(g); await new Promise(r=>setTimeout(r,12000)); pass(g);
   return true; });
 await (await pg.$('#ori')).screenshot({path:'/tmp/claude-0/s/008671911035/scratchpad/v3/orient.png'}); console.log(errs.length?errs.slice(0,3):'0 erreur'); await b.close();
})();
