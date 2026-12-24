const { chromium } = require('playwright'); const { spawn } = require('child_process'); const net=require('net');
const freePort=()=>new Promise(r=>{const s=net.createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p));});});
const dir='/home/user/U2/.claude/worktrees/agent-a96bc86b2476f3bb0/wall-street-empire';
(async()=>{
 const port=await freePort(); const srv=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{cwd:dir,stdio:'ignore'}); await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800}});
 await ctx.addInitScript(()=>{let s=12345;Math.random=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};});
 const pg=await ctx.newPage(); pg.on('dialog',d=>d.dismiss());
 await pg.goto(`http://127.0.0.1:${port}/city.html?vie=1&vieq=3&heure=12&meteo=soleil`,{timeout:120000}); await pg.waitForTimeout(2500);
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint{display:none!important}'});
 const r=await pg.evaluate(()=>{const W=window.WSE;W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setTool('view');W.setSpeed(0);for(let i=0;i<8;i++)W.step();
  W.zoomTo(2.0,innerWidth/2,innerHeight/2,{x:21.5,y:31.5});W.centerOn(21.5,31.5);return {sites:window.WSE.vie.dbg.SITES?window.WSE.vie.dbg.SITES().length:'?'};});
 console.log(JSON.stringify(r));
 for(let i=0;i<6;i++){await pg.waitForTimeout(700);await pg.screenshot({path:`shots/site_${i}.png`,clip:{x:440,y:240,width:400,height:320}});}
 await b.close(); srv.kill();
})();
