#!/usr/bin/env node
// Front de mer de luxe : captures de contrôle (deviceScaleFactor 2) du quai de la baie de plaisance à plusieurs zooms (docs/journal/front_de_mer.md).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_fdm.js <dossier> [préfixe] [--shops] [--days=N]
//   --shops : pose aussi une maison de luxe et une boutique de mode du joueur sur deux lots libres du quai ; WSE_URL : autre fichier (version d'avant)
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || 'captures', PRE = (args[1] && args[1][0] !== '-') ? args[1] : 'fdm', SHOPS = args.includes('--shops');
const DAYS = +((args.find(a => a.startsWith('--days=')) || '').slice(7) || 20);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 2500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.waitForFunction(() => Object.values(window.WSE.gfx ? window.WSE.gfx.P2_IMG : {}).every(e => e.ok), null, { timeout: 30000 }).catch(() => {});
  const info = await pg.evaluate(({ SHOPS, DAYS }) => {
    const W = window.WSE, S = W.S; S.noEv = true; const o = {};
    if (SHOPS) [['slux', 75, 20], ['smode', 73, 20]].forEach(([k, x, y]) => { o[k] = !W.footprintError(x, y, k) && !!W.place(x, y, k); });
    for (let d = 0; d < DAYS; d++) W.step(); W.setSpeed(2); return o;
  }, { SHOPS, DAYS });
  const files = [];
  for (const [nm, zz, cx, cy] of [['large', 0.42, 77, 22], ['moyen', 0.85, 75.5, 21], ['proche', 1.5, 75.5, 20.5]]) {
    await pg.evaluate(({ zz, cx, cy }) => { const W = window.WSE; W.zoomTo(zz, 640, 430, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400);
    await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(900);
    const f = path.join(OUT, `${PRE}_${nm}.jpg`); await pg.screenshot({ path: f, type: 'jpeg', quality: 86 }); files.push(f);
  }
  console.log(JSON.stringify(info)); console.log(files.join('\n')); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
