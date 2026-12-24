const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net = require('net'); const fs=require('fs');
const freePort = () => new Promise(r => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });
const VIEWS=[['port_max',1.3,89,79],['cote_nord',0.55,96,28],['baie_marina',0.9,90,21],['port_normal',0.55,90,70]];
const mode=process.argv[2]; // v2q3 | v1
(async()=>{
 const dir=mode==='v1'?'/tmp/revue_avant/wall-street-empire':'/tmp/claude-0/s/008671911035/scratchpad/eau/v2fix'; const q=mode==='v2q3'?'?eau=v2&q=3':''; const port=await freePort();
 const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800}}); const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message)); pg.on('dialog',d=>d.dismiss());
 await pg.addInitScript(()=>{ let T=1000; const real=window.requestAnimationFrame.bind(window); window.__fake=true; window.requestAnimationFrame=cb=>real(()=>{T+=16.667;cb(T);}); });
 await pg.goto(`http://127.0.0.1:${port}/city.html${q}`,{timeout:180000}); await pg.waitForTimeout(1500);
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.setSpeed(0);['caste','hint','endscr','modesel','win'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});W.setTool('view');});
 await pg.addStyleTag({content:'#modesel{display:none !important}'});
 for(const [n,zz,cx,cy] of VIEWS){
  await pg.evaluate(([zz,cx,cy])=>{const W=window.WSE;W.setTool('view');W.zoomTo(zz,innerWidth/2,innerHeight/2,{x:cx,y:cy});W.centerOn(cx,cy);try{W.port.setClock(15000);}catch(e){}},[zz,cx,cy]);
  await pg.waitForTimeout(2500);
  for(let k=0,last='';k<27;k++){const g=await pg.evaluate(()=>window.WSE.eau2?JSON.stringify(window.WSE.eau2.gt()):'');if(g==='')break;if(g===last)break;last=g;await pg.waitForTimeout(1500);}
  await pg.waitForTimeout(1500);
  if(mode==='v2q3') await pg.evaluate(()=>{window.WSE.eau2.setQ(3);});
  await pg.waitForTimeout(1500);
  await pg.screenshot({path:`shots/${mode}_${n}.png`});
  const r=await pg.evaluate(async()=>{const cv=document.getElementById('view');const s=document.createElement('canvas');s.width=480;s.height=300;const g=s.getContext('2d',{willReadFrequently:true});let out='';const N=24;const buf=new Uint8Array(N*480*300*3);
    for(let i=0;i<N;i++){await new Promise(r=>requestAnimationFrame(r));g.drawImage(cv,500,250,480,300,0,0,480,300);const d=g.getImageData(0,0,480,300).data;let o=i*480*300*3;for(let k=0;k<d.length;k+=4){buf[o++]=d[k];buf[o++]=d[k+1];buf[o++]=d[k+2];}}
    let bin='';const CH=0x8000;for(let i=0;i<buf.length;i+=CH)bin+=String.fromCharCode.apply(null,buf.subarray(i,i+CH));
    const E=window.WSE.eau2; return {b64:btoa(bin),q:E?E.W2.q:null,nrender:E?E.W2.nrender:null};});
  fs.writeFileSync(`shots/${mode}_${n}_fl.json`,JSON.stringify(r)); console.log(mode,n,'q',r.q,'nrender',r.nrender);
 }
 console.log('erreurs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.kill();
})();
