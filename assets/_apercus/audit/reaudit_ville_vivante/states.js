const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net'); const fs=require('fs');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const dir='/home/user/U2/.claude/worktrees/agent-a96bc86b2476f3bb0/wall-street-empire';
const STATES=[['jour',{hour:12,meteo:'soleil',saison:2}],['aube8',{hour:8,meteo:'soleil',saison:2}],['crepuscule19',{hour:19,meteo:'soleil',saison:2}],['nuit',{hour:23.5,meteo:'soleil',saison:2}],['pluie',{hour:11,meteo:'pluie',saison:2}],['nuit_pluie',{hour:22,meteo:'pluie',saison:2}],['neige',{hour:11,meteo:'neige',saison:0}],['brume',{hour:9,meteo:'brume',saison:1}],['ete',{hour:14,meteo:'soleil',saison:1}]];
const VIEWS=[['z1',29,28,1.0],['ens',29,28,0.55],['chantier',22,30,1.5]];
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800}});
 await ctx.addInitScript(()=>{let s=12345;Math.random=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};});
 const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('pe:'+e.message)); pg.on('console',m=>{if(m.type()==='error')errs.push('c:'+m.text())}); pg.on('dialog',d=>d.dismiss());
 await pg.goto(`http://127.0.0.1:${port}/city.html?vie=1&vieq=3`,{timeout:120000}); await pg.waitForTimeout(2500);
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint{display:none!important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setTool('view');W.setSpeed(0);for(let i=0;i<8;i++)W.step();});
 const res={};
 for(const [sn,st] of STATES){
  await pg.evaluate(st=>window.WSE.vie.set(st),st); await pg.waitForTimeout(sn.includes('pluie')||sn==='neige'||sn==='brume'?12000:5000);
  res[sn]=await pg.evaluate(()=>{const V=window.WSE.vie;return {hour:V.hour,dark:+V.dark.toFixed(2),rain:+V.rain.toFixed(2),snow:+V.snow.toFixed(2),fog:+V.fog.toFixed(2),cold:+V.cold.toFixed(2),season:V.season,q:V.q};});
  for(const [n,x,y,z] of VIEWS){
   if(sn!=='jour'&&sn!=='nuit'&&sn!=='pluie'&&sn!=='neige'&&n==='chantier') continue;
   await pg.evaluate(([x,y,z])=>{const W=window.WSE;W.zoomTo(z,innerWidth/2,innerHeight/2,{x,y});W.centerOn(x,y);},[x,y,z]); await pg.waitForTimeout(2500);
   await pg.screenshot({path:`shots/vie_${sn}_${n}.png`});
  }
 }
 console.log(JSON.stringify(res)); console.log('erreurs',JSON.stringify(errs.slice(0,5))); await b.close(); srv.kill();
})();
