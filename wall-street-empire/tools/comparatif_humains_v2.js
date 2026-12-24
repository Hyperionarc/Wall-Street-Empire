#!/usr/bin/env node
// Planche comparative dans le moteur réel : la fonction person() du jeu actuel (person_v1) et celle de la copie de test (acteurs 3D), mêmes paramètres, mêmes échelles.
// Usage : NODE_PATH=$(npm root -g) WSE_URL=file:///tmp/city_h2.html node wall-street-empire/tools/comparatif_humains_v2.js <sortie.png>
const fs = require('fs'), L = require('./tests/lib.js');
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 1250 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.evaluate(async () => {
    const cases = [
      { n: 'client debout', o: { shirt: '#c0392b', skin: '#e0b090', hair: '#3a2415', moving: false, arm: 0, dir: 1, face: 'f' } },
      { n: 'cliente marche', o: { shirt: '#2f6fd0', skin: '#f0c8a0', hair: '#8a5a2b', moving: true, ph: 0.0, fs: 1, fl: 0.2, arm: 0.5, dir: 1 } },
      { n: 'ouvrier casque', o: { shirt: '#e07a20', skin: '#c8906a', hair: '#222222', moving: true, ph: 2.0, fs: 0.3, fl: 1, arm: 0.5, dir: -1, hat: '#ffd23a' } },
      { n: 'porte caisse', o: { shirt: '#4a7a4a', skin: '#e0b090', hair: '#5a3a1a', moving: true, ph: 3.2, fs: -0.2, fl: -1, arm: 1.3, dir: -1, hat: '#ffd23a' } },
      { n: 'assis', o: { shirt: '#6a4a9a', skin: '#f0c8a0', hair: '#1a1a1a', moving: false, seated: true, arm: 0, dir: 1, face: 'f' } },
      { n: 'enfant', o: { s: 0.4, shirt: '#e8b030', skin: '#f0c8a0', hair: '#5a3a1a', moving: true, ph: 1.0, fs: 0.5, fl: 1, arm: 0.5, dir: 1 } },
    ];
    { const tmp = document.createElement('canvas').getContext('2d'); for (const c of cases) for (const m of [true, false]) for (const sm of [true, false]) window.__person(tmp, 50, 50, Object.assign({}, c.o, { moving: m, seated: sm && !m })); }   // déclenche le chargement des atlas
    await new Promise(r => setTimeout(r, 4000));
    const scales = [1, 2, 4], W = 150 * cases.length, rowH = [90, 160, 300], H = 28 + rowH.reduce((a, b) => a + b, 0) * 2 + 20;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); g.fillStyle = '#e6e2d6'; g.fillRect(0, 0, W, H); g.font = '12px sans-serif';
    let y0 = 20;
    for (const [lab, fn] of [['jeu actuel (poupée vectorielle)', window.__person_v1], ['acteurs 3D (copie de test)', window.__person]]) {
      g.fillStyle = '#222'; g.fillText(lab, 6, y0 - 6);
      scales.forEach((sc, r) => { cases.forEach((c, i) => { const o = Object.assign({}, c.o); o.s = (o.s || 1) * sc; fn(g, 75 + i * 150, y0 + rowH[r] - 14, o); if (r === 0 && lab[0] === 'j') { g.fillStyle = '#222'; g.fillText(c.n, 20 + i * 150, 12); } }); y0 += rowH[r]; });
      y0 += 24;
    }
    cv.id = 'cmpcv'; cv.style.cssText = 'position:fixed;left:0;top:0;z-index:99999'; document.body.appendChild(cv); return true;   // canevas « taché » par les images file:// : capture d'écran plutôt que toDataURL
  });
  await (await pg.$('#cmpcv')).screenshot({ path: process.argv[2] || '/tmp/comparatif_humains_v2.png' });
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 3).join(' ; ') : '0 erreur de page'); await L.closeBrowser();
})();
