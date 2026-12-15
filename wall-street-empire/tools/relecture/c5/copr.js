const { chromium } = require('playwright'); const fs = require('fs');
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
(async()=>{ for (const pk of process.argv.slice(2)) { const b = await chromium.launch(); const pg = await (await b.newContext()).newPage(); await pg.goto('http://localhost:8765/city.html'); await pg.waitForTimeout(800);
 await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.unlockAll = true; W.S.cash = 1e10; ['caste','hint','endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
 await pg.evaluate(HELP+';0'); await pg.evaluate(`window.__pk='${pk}'`);
 await pg.evaluate(`(()=>{const W=window.WSE,T=window.T;T.inP('port');return W.quickProduce('${pk}',{scope:'all'});})()`);
 for (let d=0; d<45; d++) await pg.evaluate(()=>{window.T.frz();window.WSE.step();});
 const r = await pg.evaluate(()=>{ const W=window.WSE,S=W.S,T=window.T; const f=T.bldgs().find(c=>W.recOf(c)&&W.recOf(c).out===window.__pk); const b=W.fac.book(f), ch=b.chain, F=S.fin;
  const pre=F.revRetail+F.revExport+F.revTech+F.revBank-F.wages-F.upkeep-F.transport-F.adv-F.interest-F.imports;
  // revenus exterieurs reels par bien (export + local), hors bien final
  const ext={}; Object.keys(S._xv||{}).forEach(g=>{ if(S._xv[g]>0.5) ext[g]=(ext[g]||0)+S._xv[g]; }); Object.keys(S.locSold||{}).forEach(g=>{ const v=S.locSold[g]*S.price[g]*0.97; if(v>0.5) ext[g]=(ext[g]||0)+v; });
  const cq = T.bldgs().filter(c=>c._cq&&Object.keys(c._cq).length).map(c=>c.t+':'+JSON.stringify(c._cq));
  return {pre, chain:ch.total, diff: ch.total-pre, revTot:F.revExport+F.revRetail, ext:Object.fromEntries(Object.entries(ext).map(([k,v])=>[k,Math.round(v)])), cq, rowsGoods: ch.rows.map(r=>r.name)}; });
 console.log(pk, JSON.stringify(r)); await b.close(); } })();
