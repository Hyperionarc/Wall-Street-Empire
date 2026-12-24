const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const dir='/home/user/U2/.claude/worktrees/agent-a96bc86b2476f3bb0/wall-street-empire';
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); pg.on('dialog',d=>d.dismiss());
 await pg.goto(`http://127.0.0.1:${port}/city.html?vie=1&vieq=3`,{timeout:120000}); await pg.waitForTimeout(2500);
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint{display:none!important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setTool('view');W.setSpeed(0);W.zoomTo(0.8,innerWidth/2,innerHeight/2,{x:50,y:60});W.centerOn(50,60);});
 for(const [n,st] of [['ete',{hour:12,meteo:'soleil',saison:2}],['printemps',{hour:12,meteo:'soleil',saison:1}],['automne',{hour:12,meteo:'soleil',saison:3}],['hiver',{hour:11,meteo:'neige',saison:0}]]){
  await pg.evaluate(st=>window.WSE.vie.set(st),st); await pg.waitForTimeout(n==='hiver'?10000:4000); await pg.screenshot({path:`shots/grass_${n}.png`});}
 await b.close(); srv.kill();
})();
