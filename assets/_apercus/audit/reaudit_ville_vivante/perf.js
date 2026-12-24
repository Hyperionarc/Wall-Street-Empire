const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const BR='/home/user/U2/.claude/worktrees/agent-a96bc86b2476f3bb0/wall-street-empire';
const CFG={base:['/tmp/revue_avant/wall-street-empire','',null],def:[BR,'',null],vie_auto:[BR,'?vie=1',null],vie_q3:[BR,'?vie=1&vieq=3',null],vie_q0:[BR,'?vie=1&vieq=0',null]};
const STATES={jour:{hour:12,meteo:'soleil',saison:2},nuit:{hour:23.5,meteo:'soleil',saison:2},pluie:{hour:11,meteo:'pluie',saison:2},neige:{hour:11,meteo:'neige',saison:0}};
const cfg=process.argv[2]; const [dir,q]=CFG[cfg];
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800}}); await ctx.addInitScript(()=>{let s=12345;Math.random=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};});
 const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('pe:'+e.message)); pg.on('console',m=>{if(m.type()==='error'&&!/404/.test(m.text()))errs.push('c:'+m.text())}); pg.on('dialog',d=>d.dismiss());
 const cdp=await ctx.newCDPSession(pg); await cdp.send('Performance.enable');
 await pg.goto(`http://127.0.0.1:${port}/city.html${q}`,{timeout:120000}); await pg.waitForTimeout(2500);
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint{display:none!important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setTool('view');W.setSpeed(0);for(let i=0;i<8;i++)W.step();W.zoomTo(1.0,innerWidth/2,innerHeight/2,{x:29,y:28});W.centerOn(29,28);});
 const out={};
 for(const [sn,st] of Object.entries(STATES)){
  if(cfg.startsWith('vie')) await pg.evaluate(st=>window.WSE.vie.set(st),st); else if(sn!=='jour') continue;
  await pg.waitForTimeout(sn==='pluie'||sn==='neige'?9000:5000);
  const m0=await cdp.send('Performance.getMetrics');
  const r=await pg.evaluate(async()=>{ const cv=[...document.querySelectorAll('canvas')].sort((a,b)=>b.width*b.height-a.width*a.height)[0]; const o=document.createElement('canvas');o.width=64;o.height=40;const g=o.getContext('2d',{willReadFrequently:true});
    const ts=[],lum=[]; let last=performance.now(); const V=window.WSE.vie||{on:false};
    await new Promise(res=>{let n=0;const f=t=>{ts.push(t-last);last=t; g.drawImage(cv,0,0,64,40); const d=g.getImageData(0,0,64,40).data; let s=0; for(let i=0;i<d.length;i+=4)s+=.3*d[i]+.59*d[i+1]+.11*d[i+2]; lum.push(s/2560); if(++n<240)requestAnimationFrame(f); else res();};requestAnimationFrame(f);});
    const s=[...ts].sort((a,b)=>a-b); const m=lum.reduce((a,b)=>a+b)/lum.length; const sd=Math.sqrt(lum.reduce((a,b)=>a+(b-m)**2,0)/lum.length); let mj=0;for(let i=1;i<lum.length;i++)mj=Math.max(mj,Math.abs(lum[i]-lum[i-1]));
    return {med:s[s.length>>1],p95:s[Math.floor(s.length*.95)],mean:ts.reduce((a,b)=>a+b)/ts.length,lum_mean:m,lum_sd:sd,lum_maxjump:mj,q:V.on?V.q:null,walkers:V.on?V.stats().walkers:null,cars:V.on?V.stats().cars:null}; });
  const m1=await cdp.send('Performance.getMetrics'); const g=m=>Object.fromEntries(m.metrics.map(x=>[x.name,x.value]));
  r.cpu_ms=+(((g(m1).TaskDuration-g(m0).TaskDuration)*1000)/240).toFixed(1); for(const k of ['med','p95','mean','lum_mean','lum_sd','lum_maxjump']) r[k]=+r[k].toFixed(2);
  out[sn]=r;
 }
 console.log(cfg,JSON.stringify(out),'err',JSON.stringify(errs.slice(0,3))); await b.close(); srv.kill();
})();
