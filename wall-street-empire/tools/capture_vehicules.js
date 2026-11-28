#!/usr/bin/env node
// Responsable Véhicules : rafales de captures du trafic (constat visuel à l'œil). Vitesse de jeu 2, deviceScaleFactor 2.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_vehicules.js <dossier> [prefixe] [n=8] [pas_ms=400]
//   Plans : carrefours et avenues de la ville (zoom 1,5 / 2 / 3), parking du Mall, aéroport, une vue d'ensemble zoom 1.
//   Le menu « Nouvelle partie » est masqué (#modesel) ; la ville de départ est celle du mode « round » moyen.
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = path.resolve(args[0] || '/tmp/vehicules'), PRE = args[1] || '', NB = +(args[2] || 8), DT = +(args[3] || 400);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.step(); W.setTool('view'); W.setSpeed(+(2)); });
  await pg.waitForTimeout(4000);
  // carrefours : cases de route à 3 ou 4 voisines routières, proches du centre-ville, où passent des voitures
  const spots = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, R = (x, y) => x >= 0 && y >= 0 && x < N && y < N && S.grid[y * N + x] && S.grid[y * N + x].t === 'road';
    const out = []; for (let y = 2; y < N - 2; y++) for (let x = 2; x < N - 2; x++) { if (!R(x, y)) continue; const k = R(x + 1, y) + R(x - 1, y) + R(x, y + 1) + R(x, y - 1); if (k >= 3 && W.ZONE[y * N + x] === 1) out.push([x, y, k]); }
    const cars = W.traffic.cars(); const dens = q => cars.filter(c => Math.abs(c.x - q[0]) + Math.abs(c.y - q[1]) <= 3).length;
    out.forEach(q => q.push(dens(q))); out.sort((a, b) => b[3] - a[3] || b[2] - a[2]); const pick = []; for (const q of out) if (!pick.some(p => Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) < 6)) pick.push(q);
    const mall = W.S.grid.find(c => c && c.t === 'npc' && c.k === 'mon' && /mall/.test(c.m || '')); return { pick: pick.slice(0, 4), n: cars.length };
  });
  console.log('voitures', spots.n, 'carrefours', JSON.stringify(spots.pick));
  const plans = [];   // zoom : valeur du jeu (1,3 = zoom maximal) ; points fixes (mêmes plans avant / après) sauf SPOTS=auto
  if (process.env.SPOTS === 'auto') { spots.pick.slice(0, 3).forEach((q, i) => plans.push(['carrefour' + i, 1.3, q[0] + 0.5, q[1] + 0.5])); }
  else [['carrefour_a', 1.3, 24.5, 30.5], ['carrefour_b', 1.3, 25.5, 33.5], ['carrefour_c', 1.3, 34.5, 24.5], ['avenue_d', 1.3, 18.5, 36.5], ['carrefour_a_moyen', 0.68, 24.5, 30.5]].forEach(p => plans.push(p));
  const mp = await pg.evaluate(() => { const W = window.WSE; for (let i = 0; i < W.S.grid.length; i++) { const c = W.S.grid[i]; if (c && /mall/i.test(c.m || c.t || '')) return [c.x, c.y, c.w || 1]; } return null; });
  if (mp) plans.push(['mall', 1.3, mp[0] + mp[2] / 2, mp[1] + mp[2] + 0.5]);
  const ap = await pg.evaluate(() => { const p = window.WSE.air.pos(); return p ? [p.x, p.y, p.w, p.h] : null; });
  if (ap) plans.push(['aeroport', 1.3, ap[0] + ap[2] * 0.3, ap[1] + ap[3] * 0.6]);
  const only = process.env.PLANS ? process.env.PLANS.split(',') : null;
  for (const [n, z, x, y] of plans) {
    if (only && !only.some(o => n.includes(o))) continue;
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); }, { z, x, y });
    await pg.waitForTimeout(800); await pg.evaluate(({ x, y }) => window.WSE.centerOn(x, y), { x, y }); await pg.waitForTimeout(700);
    for (let k = 0; k < NB; k++) { const jpg = process.env.JPG, f = path.join(OUT, PRE + n + '_' + String(k).padStart(2, '0') + (jpg ? '.jpg' : '.png')); await pg.screenshot(Object.assign({ path: f }, jpg ? { type: 'jpeg', quality: 78, clip: { x: 160, y: 90, width: 960, height: 600 } } : {})); await pg.waitForTimeout(DT); }
    console.log(n, z, x, y);
  }
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
