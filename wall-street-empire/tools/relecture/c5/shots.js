const { chromium } = require('playwright'); const fs = require('fs');
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
(async()=>{ const b = await chromium.launch(); const out=[];
 for (const [w,h] of [[1280,720],[800,900],[390,844]]) { for (const pk of ['bread','yogurt']) {
  const ctx = await b.newContext({ viewport:{width:w,height:h}, isMobile: w<500, hasTouch: w<500 }); const pg = await ctx.newPage(); const errs=[];
  pg.on('pageerror',e=>errs.push(e.message)); pg.on('console',m=>{ if(m.type()==='error') errs.push(m.text()); });
  await pg.goto('http://localhost:8765/city.html'); await pg.waitForTimeout(900);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.unlockAll = true; W.S.cash = 1e10; ['caste','hint','endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.evaluate(HELP+';0'); await pg.addStyleTag({ content: '#modesel,#win,#endscr{display:none!important}' });
  await pg.evaluate(`window.__pk='${pk}'; (()=>{const W=window.WSE,T=window.T;T.inP('port');W.quickProduce('${pk}',{scope:'all'});})()`);
  for (let d=0; d<45; d++) await pg.evaluate(()=>{window.T.frz();window.WSE.step();});
  const chk = async tag => { const r = await pg.evaluate(()=>{ const de=document.documentElement; const bad=[]; document.querySelectorAll('#vnMyb, #bvit, .cbk, .kp, .kcv, .cbg, .myr, .mybg').forEach(e=>{ const r=e.getBoundingClientRect(); if(r.width>0 && (e.scrollWidth>e.clientWidth+2 || r.right>innerWidth+2)) bad.push((e.id||e.className)+':'+e.scrollWidth+'>'+e.clientWidth+' right='+Math.round(r.right)); }); return {sw:de.scrollWidth, cw:de.clientWidth, bad:bad.slice(0,6)}; }); out.push(`${w}x${h} ${pk} ${tag}: scrollW=${r.sw}/${r.cw} debordements=${JSON.stringify(r.bad)}`); };
  // Mes etablissements
  await pg.evaluate(()=>{ window.WSE.vn.go('myb'); }); await pg.waitForTimeout(700); await chk('etablissements');
  await pg.evaluate(()=>{ const e=document.querySelector('#vnMyb .mybg'); if(e) e.scrollIntoView({block:'start'}); }); await pg.screenshot({ path:`cap/${pk}_${w}_etab.png` });
  // usine + carnet
  await pg.evaluate(async()=>{ const W=window.WSE,T=window.T; const f=T.bldgs().find(c=>W.recOf(c)&&W.recOf(c).out===window.__pk); window.__f=f; try{ W.vn.close&&W.vn.close(); }catch(e){} W.openBuilding(f.x,f.y); await new Promise(r=>setTimeout(r,900)); }); await pg.waitForTimeout(400); await chk('usine'); await pg.screenshot({ path:`cap/${pk}_${w}_usine.png` });
  await pg.evaluate(()=>{ window.WSE.fac.openBook(); }); await pg.waitForTimeout(500); await chk('carnet'); await pg.screenshot({ path:`cap/${pk}_${w}_carnet.png` });
  out.push(`${w}x${h} ${pk} erreurs console: ${errs.length} ${errs.slice(0,2).join(' | ')}`);
  await ctx.close(); } }
 console.log(out.join('\n')); await b.close(); })();
