#!/usr/bin/env node
// Marina et plage : captures de contrôle (deviceScaleFactor 2) de la baie, de la plage, de l'Hôtel du Port, des lots jaunes et du chantier naval (docs/journal/marina_plage.md).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_marina.js <dossier> [préfixe] [--days=N] [--yard] [--only=nom1,nom2]
//   --yard : pose aussi un chantier naval du joueur dans la zone jaune du chantier (commande de yacht) ; WSE_URL : autre fichier (version d'avant)
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || 'captures', PRE = (args[1] && args[1][0] !== '-') ? args[1] : 'marina', YARD = args.includes('--yard');
const DAYS = +((args.find(a => a.startsWith('--days=')) || '').slice(7) || 20), ONLY = ((args.find(a => a.startsWith('--only=')) || '').slice(7)).split(',').filter(Boolean);
const SHOTS = [['ensemble', 0.45, 80, 24], ['plage', 1.15, 80.5, 17], ['plage_proche', 2.0, 79.5, 17.6], ['hotel', 1.5, 75.5, 19.5], ['lots', 0.8, 78, 18], ['chantier', 1.0, 85, 31.5], ['chantier_large', 0.6, 82, 27]];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 2500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.waitForFunction(() => Object.values(window.WSE.gfx ? window.WSE.gfx.P2_IMG : {}).every(e => e.ok), null, { timeout: 30000 }).catch(() => {});
  const info = await pg.evaluate(({ YARD, DAYS }) => {
    const W = window.WSE, S = W.S; S.noEv = true; const o = {};
    if (YARD) { o.yard = !W.footprintError(86, 28, 'shipyd') && !!W.place(86, 28, 'shipyd'); }
    for (let d = 0; d < DAYS; d++) W.step(); W.setSpeed(2); o.day = S.day; o.yardSt = W.mpq.yard(); return o;
  }, { YARD, DAYS });
  const files = [];
  for (const [nm, zz, cx, cy] of SHOTS) {
    if (ONLY.length && !ONLY.includes(nm)) continue;
    await pg.evaluate(({ zz, cx, cy }) => { const W = window.WSE; W.zoomTo(zz, 640, 430, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400);
    await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(1100);
    const f = path.join(OUT, `${PRE}_${nm}.jpg`); await pg.screenshot({ path: f, type: 'jpeg', quality: 86 }); files.push(f);
  }
  console.log(JSON.stringify(info)); console.log(files.join('\n')); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
