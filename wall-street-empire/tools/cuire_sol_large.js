// Peint le sol de la carte de départ en une seule image, pour la vue large (gtLarge dans le jeu). À relancer dès que le terrain, les routes de campagne, les gisements ou la ville de départ changent, puis reconstruire le jeu.
// NODE_PATH=$(npm root -g) node tools/cuire_sol_large.js [page.html]   -> assets/terrain_aaa_v2/ta_sol_large.webp + .json
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), page = path.resolve(process.argv[2] || path.join(R, 'city.html'));
process.env.WSE_URL = 'file://' + page; const L = require('./tests/lib.js');
(async () => {
  const b = await L.browser(), pg = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); await pg.goto(process.env.WSE_URL); await pg.waitForTimeout(2500);
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('free'); W.setSpeed(0); const { GT, bake } = W.sol; window.__l = []; const CH = GT.CH;
    for (let cy = -2; cy <= Math.ceil(W.NY / CH) + 1; cy++) for (let cx = Math.floor(W.GX0 / CH); cx <= 14; cx++) if (W.sol.has(cx, cy)) window.__l.push([cx, cy]); GT.off = false; });
  const passe = async fin => { const n = await pg.evaluate(() => window.__l.length); for (let i = 0; i < n; i += 12) await pg.evaluate(([i, fin]) => { const { bake, sig, W: GW, H: GH } = window.WSE.sol, K = 0.16;
      if (fin && !window.__c) { const q = window.__l.map(c => { const x0 = c[0] * 8, y0 = c[1] * 8; return [(x0 - y0 - 8) * 66 - 4, (x0 + y0) * 33 - 4]; }), x = Math.min(...q.map(a => a[0])), y = Math.min(...q.map(a => a[1])), X = Math.max(...q.map(a => a[0])) + GW, Y = Math.max(...q.map(a => a[1])) + GH; const cv = document.createElement('canvas'); cv.width = Math.ceil((X - x) * K); cv.height = Math.ceil((Y - y) * K); window.__c = { cv, g: cv.getContext('2d'), x, y, s: {} }; }
      window.__l.slice(i, i + 12).forEach(c => { const r = bake(c[0], c[1], fin ? 0.5 : 0.125, false, 0, null); if (fin) { const o = window.__c; o.g.imageSmoothingQuality = 'high'; o.g.drawImage(r.cv, (r.bx - o.x) * K, (r.by - o.y) * K, GW * K, GH * K); o.s[c.join(',')] = sig(c[0], c[1], 1); } }); }, [i, fin]); };
  let r0 = -1; for (let k = 0; k < 6; k++) { await passe(false); await pg.waitForTimeout(2500); const r = await pg.evaluate(() => Object.values(window.WSE.sol.GT.ready ? { a: window.WSE.sol.GT.ready } : { a: 0 })[0]); console.log('tuiles prêtes', r); if (r === r0) break; r0 = r; }
  await passe(true); const o = await pg.evaluate(() => { const c = window.__c; return { u: c.cv.toDataURL('image/webp', 0.86), j: JSON.stringify({ k: 0.16, x: c.x, y: c.y, s: c.s }), wh: [c.cv.width, c.cv.height] }; });
  const D = path.join(R, 'assets', 'terrain_aaa_v2', 'ta_sol_large'); fs.writeFileSync(D + '.webp', Buffer.from(o.u.split(',')[1], 'base64')); fs.writeFileSync(D + '.json', o.j); console.log(o.wh, fs.statSync(D + '.webp').size, o.j.length); await L.closeBrowser();
})();
