const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const MODES={def:['/tmp/revue_avant/wall-street-empire',''],base2:['/home/user/U2/.claude/worktrees/agent-a3d8558463184cd72/wall-street-empire',''],v2q0:['/tmp/claude-0/s/008671911035/scratchpad/eau/v2fix','?eau=v2&q=0'],v2q2:['/tmp/claude-0/s/008671911035/scratchpad/eau/v2fix','?eau=v2&q=2'],v2q3:['/tmp/claude-0/s/008671911035/scratchpad/eau/v2fix','?eau=v2&q=3'],v2:['/home/user/U2/.claude/worktrees/agent-a3d8558463184cd72/wall-street-empire','?eau=v2']};
const VIEWS=[['port_max',1.3,89,79],['cote_nord',0.55,96,28]];
const mode=process.argv[2]; const [dir,q]=MODES[mode];
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message)); pg.on('dialog',d=>d.dismiss());
 const cdp=await pg.context().newCDPSession(pg); await cdp.send('Performance.enable');
 await pg.goto(`http://127.0.0.1:${port}/city.html${q}`,{timeout:120000}); await pg.waitForTimeout(2000);
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.setSpeed(0);try{W.setCaste('industriel');}catch(e){}['caste','hint','endscr','modesel','win'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});W.setTool('view');});
 await pg.addStyleTag({content:'#modesel{display:none !important}'});
 const out={};
 for(const [n,zz,cx,cy] of VIEWS){
  await pg.evaluate(([zz,cx,cy])=>{const W=window.WSE;W.zoomTo(zz,innerWidth/2,innerHeight/2,{x:cx,y:cy});W.centerOn(cx,cy);},[zz,cx,cy]);
  await pg.waitForTimeout(6000);
  const m0=await cdp.send('Performance.getMetrics'); const g=m=>Object.fromEntries(m.metrics.map(x=>[x.name,x.value]));
  const qs=[]; const t0=Date.now();
  const r=await pg.evaluate(async()=>{ const ts=[]; let last=performance.now(); const qs=[]; const E=window.WSE.eau2;
     await new Promise(res=>{ let n=0; const f=t=>{ts.push(t-last);last=t; if(n%30===0) qs.push(E?E.W2.q:null); if(++n<300) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
     ts.sort((a,b)=>a-b); return {med:ts[ts.length>>1],p95:ts[Math.floor(ts.length*.95)],mean:ts.reduce((a,b)=>a+b,0)/ts.length,qs}; });
  const m1=await cdp.send('Performance.getMetrics'); const a=g(m0),c=g(m1);
  out[n]={dt_med_ms:+r.med.toFixed(1),dt_p95:+r.p95.toFixed(1),dt_mean:+r.mean.toFixed(1),cpu_ms_par_image:+(((c.TaskDuration-a.TaskDuration)*1000)/300).toFixed(1),q:r.qs};
 }
 console.log(mode,JSON.stringify(out),'erreurs',errs.slice(0,2)); await b.close(); srv.kill();
})();
