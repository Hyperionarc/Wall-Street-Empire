#!/usr/bin/env node
// Captures AVANT / APRÈS du terrain AAA aux mêmes cadrages (1280x900 @2x, sans interface) : ville_centre, ville_large, carrefour (zoom x2), route_proche.
// Usage : WSE_URL='file:///.../city.html?terrain=aaa' NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_terrain.js <dossier> <prefixe> [sans_ui=1]
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const OUT = process.argv[2] || '/tmp/terrain', PRE = process.argv[3] || '', NOUI = process.argv[4] !== '0';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 2500 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); const q = document.querySelector('#modesel input[name="dif"][value="normal"]'); if (q) { q.checked = true; q.dispatchEvent(new Event('change', { bubbles: true })); }
    W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.step(); W.setTool('view'); });
  await pg.waitForTimeout(3500);
  if (NOUI) await pg.evaluate(() => { const cv = document.querySelector('canvas'); document.querySelectorAll('body *').forEach(el => { if (el === cv || el.contains(cv) || cv.contains(el)) return; el.style.setProperty('visibility', 'hidden', 'important'); }); });
  // carrefour (croix) le plus proche du centre de la ville
  const cx = await pg.evaluate(() => { const W = window.WSE; let best = null, bd = 1e9; for (let y = 14; y < 46; y++) for (let x = 14; x < 46; x++) { if (W.ground.roadSpr(x, y) === 'route_croix' && W.S.grid[y * W.N + x] && W.S.grid[y * W.N + x].t === 'road') { const d = Math.hypot(x - 31, y - 31); if (d < bd) { bd = d; best = [x, y]; } } } return best; });
  const rt = await pg.evaluate(() => { const W = window.WSE; let best = null, bd = 1e9; for (let y = 14; y < 46; y++) for (let x = 14; x < 46; x++) { if (W.ground.roadSpr(x, y) === 'route_droite_nw' && W.S.grid[y * W.N + x] && W.S.grid[y * W.N + x].t === 'road') { const d = Math.hypot(x - 33, y - 28); if (d < bd) { bd = d; best = [x, y]; } } } return best; });
  console.log('carrefour', cx, 'route', rt);
  const shot = async (n, z, x, y) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(+process.env.CAP_WAIT || 5000); const f = path.join(OUT, PRE + n + '.png'); await pg.screenshot({ path: f }); console.log(f); };
  await shot('ville_ensemble', 0.3, 34, 34); await shot('ville_large', 0.42, 30, 30); await shot('ville_centre', 0.8, 31, 31);
  if (cx) await shot('carrefour_x2', 1.6, cx[0] + 0.5, cx[1] + 0.5);
  if (rt) await shot('route_x2', 1.6, rt[0] + 0.5, rt[1] + 0.5);
  await shot('ville_sud', 0.8, 34, 40);
  const st = await pg.evaluate(() => { const W = window.WSE; return W.ground && { active: W.ground.active(), ready: W.ground.GT.ready, ft: W.ground.GT.ft, baked: W.ground.GT.stat.baked }; });
  console.log('sol', JSON.stringify(st));
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 5).join(' ; '));
  await L.closeBrowser();
})();
