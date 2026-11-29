#!/usr/bin/env node
// Chantier naval HD : captures de contrôle (deviceScaleFactor 2) de la zone du chantier, du chantier de la ville et du chantier du joueur (docs/journal/chantier_naval_hd.md).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_chantier.js <dossier> [préfixe] [--days=N] [--df=J] [--ord=cargo:0.3,yacht:0.7] [--only=nom1,nom2] [--dpr=2]
//   pose un chantier du joueur en (86, 27) ; --df : décalage de jours du chantier de la ville (étapes) ; --ord : commandes du joueur forcées (aperçu des étapes, rien n'est sauvegardé)
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || 'captures', PRE = (args[1] && args[1][0] !== '-') ? args[1] : 'chantier';
const opt = k => (args.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3);
const DAYS = +(opt('days') || 20), DF = +(opt('df') || 0), ORD = opt('ord'), ONLY = opt('only').split(',').filter(Boolean), DPR = +(opt('dpr') || 2);
const SHOTS = [['zone', 0.62, 85.5, 31], ['ville', 1.15, 86.2, 33.2], ['joueur', 1.15, 88.2, 28.2], ['proche', 1.8, 86.6, 33.4], ['large', 0.42, 84, 28]];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 2500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.waitForFunction(() => Object.values(window.WSE.gfx ? window.WSE.gfx.P2_IMG : {}).every(e => e.ok), null, { timeout: 30000 }).catch(() => {});
  const info = await pg.evaluate(({ DAYS, DF, ORD }) => {
    const W = window.WSE, S = W.S; S.noEv = true; const o = {};
    o.yard = !W.footprintError(86, 27, 'shipyd') && !!W.place(86, 27, 'shipyd');
    for (let d = 0; d < DAYS; d++) W.step(); W.setSpeed(0); S._mpDf = DF;
    if (ORD) { const A = S.nav, yi = 27 * W.N + 86; A.ord = A.ord.filter(q => q.y !== yi); ORD.split(',').forEach((t, i) => { const [k, pr] = t.split(':'); A.ord.push({ id: 9000 + i, k, y: yi, pr: +pr, due: S.day + 30, b: 'test' }); }); }
    o.day = S.day; o.yardSt = W.mpq.yard(); o.ord = S.nav.ord.filter(q => q.y === 27 * W.N + 86).map(q => q.k + ':' + q.pr.toFixed(2)); return o;
  }, { DAYS, DF, ORD });
  const files = [];
  for (const [nm, zz, cx, cy] of SHOTS) {
    if (ONLY.length && !ONLY.includes(nm)) continue;
    await pg.evaluate(({ zz, cx, cy }) => { const W = window.WSE; W.zoomTo(zz, 640, 430, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400);
    await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(1200);
    const f = path.join(OUT, `${PRE}_${nm}.jpg`); await pg.screenshot({ path: f, type: 'jpeg', quality: 88 }); files.push(f);
  }
  console.log(JSON.stringify(info)); console.log(files.join('\n')); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
