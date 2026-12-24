const fs = require('fs'), path = require('path');
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const URL = process.argv[2], LAB = process.argv[3], OUT = process.argv[4];
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const pg = await ctx.newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push('pageerror: ' + e.message)); pg.on('console', m => { if (m.type() === 'error') pg.errs.push('console: ' + m.text().slice(0, 200)); }); pg.on('dialog', d => d.dismiss());
  await pg.goto(URL, { timeout: 120000 }); await pg.waitForTimeout(3500);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await pg.evaluate(() => { const W = window.WSE, S = W.S; W.setSpeed(0); S.noEv = true; S.cash = 5e10; S.unlockAll = true; });
  await pg.evaluate(HELP);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  const R = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, o = [];
    const L = [['nuclear', 68, 58], ['f4', 71, 58], ['plant', 68, 62], ['foundry', 71, 62], ['wh', 72, 62], ['f1', 73, 62], ['f2', 68, 64], ['wh', 71, 63], ['f1', 74, 62], ['f2', 71, 64], ['plant', 74, 58], ['bank', 74, 60], ['foundry', 76, 60], ['wh', 76, 62]];
    for (const [k, x, y] of L) { const e = W.footprintError(x, y, k); const ok = !e && W.place(x, y, k); o.push([k, x, y, ok ? 'ok' : String(e)]); }
    for (let i = 0; i < 3; i++) W.step(); return o; });
  console.log(JSON.stringify(R));
  for (const [nm, z] of [['c', 1.1], ['d', 1.6]]) {
    await pg.evaluate(({ z }) => { const W = window.WSE; const x = 72, y = 61; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); W.setTool('view'); }, { z });
    await pg.waitForTimeout(1500);
    await pg.screenshot({ path: path.join(OUT, `cluster_${LAB}_${nm}.png`) });
  }
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 5).join(' ; ') : '0 erreur de page');
  await b.close();
})();
