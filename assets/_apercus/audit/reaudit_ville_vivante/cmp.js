const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const [,, dir, q, tag] = process.argv;
const VIEWS=[['ens',29,28,0.55],['z1',29,28,1.0],['z15',28,28,1.5],['chantier',22,30,1.5],['chantier2',25,22,1.5]];
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800}});
 await ctx.addInitScript(()=>{let s=12345;Math.random=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};});
 const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('pe:'+e.message)); pg.on('console',m=>{if(m.type()==='error')errs.push('c:'+m.text())}); pg.on('dialog',d=>d.dismiss());
 await pg.goto(`http://127.0.0.1:${port}/city.html${q}`,{timeout:120000}); await pg.waitForTimeout(2500);
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint{display:none!important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setTool('view');W.setSpeed(0);for(let i=0;i<8;i++)W.step();['caste','hint','endscr','modesel','win'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});});
 for(const [n,x,y,z] of VIEWS){
  await pg.evaluate(([x,y,z])=>{const W=window.WSE;W.zoomTo(z,innerWidth/2,innerHeight/2,{x,y});W.centerOn(x,y);},[x,y,z]); await pg.waitForTimeout(3500);
  await pg.screenshot({path:`shots/${tag}_${n}.png`});
 }
 console.log(tag,'erreurs',JSON.stringify(errs.slice(0,4))); await b.close(); srv.kill();
})();
