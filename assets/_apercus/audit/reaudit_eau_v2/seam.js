const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
(async()=>{
 const dir='/home/user/U2/.claude/worktrees/agent-a3d8558463184cd72/wall-street-empire'; const port=await freePort();
 const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message)); pg.on('dialog',d=>d.dismiss());
 for(const q of ['eau=v2&q=0','']){
  await pg.goto(`http://127.0.0.1:${port}/city.html${q?'?'+q:''}`,{timeout:120000}); await pg.waitForTimeout(1500);
  await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.setSpeed(0);try{W.setCaste('industriel');}catch(e){}['caste','hint','endscr','modesel','win'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});W.setTool('view');}); await pg.addStyleTag({content:'#modesel{display:none !important}'});
  await pg.evaluate(()=>{const W=window.WSE;W.zoomTo(0.55,innerWidth/2,innerHeight/2,{x:99,y:28});W.centerOn(99,28);});
  for(let k=0,last='';k<30;k++){await pg.waitForTimeout(1500);const s=await pg.evaluate(()=>window.WSE.eau2?JSON.stringify(window.WSE.eau2.gt()):'x');if(s===last)break;last=s;}
  await pg.waitForTimeout(800);
  await pg.screenshot({path:`shots/seam_${q?'v2q0':'def'}.png`}); console.log('ok',q);
 }
 console.log(errs.slice(0,3)); await b.close(); srv.kill();
})();
