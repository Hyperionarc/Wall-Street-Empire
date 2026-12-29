#!/usr/bin/env node
// Mesure du coût du rendu par défaut : ?rendu=aaa contre ?rendu=ancien, mêmes vues, ALTERNANCE (A B A B ...) pour annuler la dérive de charge de la machine (partagée, sans GPU : rendu logiciel). Une seule page ouverte à la fois.
// Par tranche : images par seconde et durée active du rappel d'image (temps passé dans frame(), qui exclut l'attente du navigateur). On rapporte les MÉDIANES et l'écart (%).
// DPR=2 pour Retina ; QUALITES=3,1,0 pour comparer les niveaux de qualité graphique. Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/mesure_rendu_fps.js [tours=5] [secondes=4]      (ajouter VIE_SEULE=1 : mesure aussi ?vie=0 pour isoler la ville vivante)
const L = require('./tests/lib.js');
const TOURS = +process.argv[2] || 5, SEC = +process.argv[3] || 4, DPR = +process.env.DPR || 1;   // DPR=2 : écran Retina (4 fois plus de pixels)
const med = a => { const b = a.slice().sort((x, y) => x - y); return b.length ? b[Math.floor(b.length / 2)] : NaN; };
const VUES = [['vue large z=0,42', 0.42, 30, 30], ['centre z=0,8', 0.8, 31, 31], ['quartier z=1,5', 1.5, 30, 22]];
async function ouvre(query) {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: DPR });
  await ctx.addInitScript(() => { window.__f = 0; window.__busy = 0; const r = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = cb => r(t => { const t0 = performance.now(); cb(t); window.__busy += performance.now() - t0; window.__f++; }); });
  const pg = await L.newPage({ ctx, wait: 2500, query });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(1); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.waitForTimeout(2500); return pg;
}
const mesure = async (pg, z, x, y) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(3500);
  const a = await pg.evaluate(() => [window.__f, window.__busy]), t0 = Date.now(); await pg.waitForTimeout(SEC * 1000); const c = await pg.evaluate(() => [window.__f, window.__busy]), dt = (Date.now() - t0) / 1000; return { fps: (c[0] - a[0]) / dt, busy: (c[1] - a[1]) / Math.max(1, c[0] - a[0]) }; };
(async () => {
  // Une seule page ouverte à la fois (les autres pages continueraient à dessiner et fausseraient la mesure) : pour chaque vue, on alterne ouverture / mesure / fermeture, TOURS fois.
  const modes = { ancien: 'rendu=ancien', aaa: '' }; if (process.env.VIE_SEULE) modes.aaa_sans_vie = 'vie=0';
  if (process.env.QUALITES) process.env.QUALITES.split(',').forEach(q => { modes['qualite_' + q] = 'qualite=' + q; });   // ex. QUALITES=3,2,1,0 : niveaux de qualité forcés (le défaut, « aaa », est le niveau 2)
  for (const v of VUES) {
    const R = {}; Object.keys(modes).forEach(k => { R[k] = { fps: [], busy: [] }; });
    for (let i = 0; i < TOURS; i++) for (const k of Object.keys(modes)) { const pg = await ouvre(modes[k]); const m = await mesure(pg, v[1], v[2], v[3]); R[k].fps.push(m.fps); R[k].busy.push(m.busy); await pg.context().close(); }
    const o = { f: med(R.ancien.fps), b: med(R.ancien.busy) };
    let line = `${v[0]} : ancien ${o.f.toFixed(1)} i/s (${o.b.toFixed(1)} ms actives/image)`;
    Object.keys(modes).filter(k => k !== 'ancien').forEach(k => { const f = med(R[k].fps), b = med(R[k].busy); line += ` ; ${k} ${f.toFixed(1)} i/s (${b.toFixed(1)} ms), écart ${((f / o.f - 1) * 100).toFixed(1)} % d'images/s, ${((b / o.b - 1) * 100).toFixed(1)} % de temps actif`; });
    console.log(line);
  }
  await L.closeBrowser();
})();
