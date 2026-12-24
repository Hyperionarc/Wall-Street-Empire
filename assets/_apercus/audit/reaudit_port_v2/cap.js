const { chromium } = require('playwright');
const W0='/home/user/U2/.claude/worktrees/port-v2/wall-street-empire/';
const URLS={base:'file://'+W0+'city_test_base.html',def:'file://'+W0+'city_port_v2.html',v2:'file://'+W0+'city_port_v2.html?port=v2'};
const which=process.argv[2]; const VIEWS=[['ens',0.45,88,72],['navire_old',0.8,88.6,60.5],['navire_new',0.8,88.6,68.4],['quai',0.8,87,80],['petro_old',0.8,90,88.5],['petro_new',0.8,90,60.5],['quai15',1.5,87,80],['navire15',1.5,88.6,68.4]];
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:1}); const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message)); pg.on('dialog',d=>d.dismiss());
 await pg.goto(URLS[which],{timeout:240000}); await pg.waitForTimeout(2500);
 await pg.evaluate(()=>{const W=window.WSE,S=W.S;W.setSpeed(0);W.setCaste('industriel');S.noEv=true;S.cash=5e9;S.unlockAll=true;['caste','hint','endscr'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});});
 await pg.addStyleTag({content:'#modesel{display:none !important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.setSpeed(0);W.step();W.port.act();W.port.oilVis.clear();});
 const T=await pg.evaluate(()=>{const P=window.WSE.port;return {P:P.PL_T.P,un0:P.PL_T.un[0]};}); const f0=(T.un0+30)/T.P;
 for(const [n,zz,cx,cy] of VIEWS){
  await pg.evaluate(([zz,cx,cy,f])=>{const W=window.WSE,P=W.port,s0=P.cycle(0,0).s;P.setClock(((f-s0+1)%1)*P.SH.P);W.setTool('view');W.zoomTo(zz,innerWidth/2,innerHeight/2,{x:cx,y:cy});W.centerOn(cx,cy);},[zz,cx,cy,f0]);
  await pg.waitForTimeout(which==='v2'?7000:5000);
  await pg.screenshot({path:`port/${which}_${n}.png`,timeout:120000}); console.log(which,n);
 }
 console.log('errs',JSON.stringify(errs.slice(0,5))); await b.close();
})();
