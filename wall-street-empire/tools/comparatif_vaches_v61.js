#!/usr/bin/env node
// Planche comparative dans le moteur réel : lvCow() du jeu actuel (vache vectorielle) et celle de la copie de test (vaches 3D), mêmes paramètres, mêmes échelles.
// Usage : NODE_PATH=$(npm root -g) WSE_URL=file:///tmp/city_vaches_v61_test.html node wall-street-empire/tools/comparatif_vaches_v61.js <sortie.png>
const L = require('./tests/lib.js');
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.evaluate(async () => {
    const cases = [
      { n: 'debout', o: { pose: 'stand', br: 0, sd: 3, f: 1, ph: 0 } }, { n: 'broute', o: { pose: 'graze', br: 0, sd: 5, f: 1, ph: 1.6 } },
      { n: 'marche E (u+,v-)', o: { pose: 'walk', br: 0, sd: 8, f: 1, ph: 2.1, hx: 1, hy: -1 } }, { n: 'marche N (u-,v-)', o: { pose: 'walk', br: 1, sd: 9, f: -1, ph: 4.0, hx: -1, hy: -1 } },
      { n: 'couchee', o: { pose: 'lie', br: 0, sd: 11, f: 1, ph: 0.4 } }, { n: 'rumine', o: { pose: 'stand', pv1: 'rumine', br: 1, sd: 6, f: -1, ph: 1.1 } },
    ];
    for (const c of cases) { const tmp = document.createElement('canvas').getContext('2d'); window.__lvCow(tmp, 50, 50, 20, c.o); }
    await new Promise(r => setTimeout(r, 4000));
    const ms = [10, 20, 40], W = 190 * cases.length, rowH = [90, 150, 260], H = 28 + rowH.reduce((a, b) => a + b, 0) * 2 + 40;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); g.fillStyle = '#b9c79a'; g.fillRect(0, 0, W, H); g.font = '12px sans-serif';
    let y0 = 20;
    for (const [lab, fn] of [['jeu actuel (vache vectorielle)', window.__lvCow_v1], ['vaches 3D v61 (copie de test)', window.__lvCow]]) {
      g.fillStyle = '#111'; g.fillText(lab, 6, y0 - 6);
      ms.forEach((m, r) => { cases.forEach((c, i) => { fn(g, 95 + i * 190, y0 + rowH[r] - 14, m, Object.assign({}, c.o)); if (r === 0 && lab[0] === 'j') { g.fillStyle = '#111'; g.fillText(c.n, 70 + i * 190, 14 + 0); } }); y0 += rowH[r]; });
      y0 += 24;
    }
    cv.id = 'cmpcv'; cv.style.cssText = 'position:fixed;left:0;top:0;z-index:99999'; document.body.appendChild(cv); return true;
  });
  await (await pg.$('#cmpcv')).screenshot({ path: process.argv[2] || '/tmp/comparatif_vaches_v61.png' });
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 3).join(' ; ') : '0 erreur de page'); await L.closeBrowser();
})();
