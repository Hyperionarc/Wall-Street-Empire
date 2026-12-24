#!/usr/bin/env node
// Comparatif « poupée vectorielle » (jeu actuel) / « acteurs 3D » (copie de test) dans le jeu réel : foule du Mall, intérieur de supermarché, intérieur d'usine.
// Usage : python3 wall-street-empire/tools/humains_v2_test_build.py /tmp/city_h2.html
//         NODE_PATH=$(npm root -g) WSE_URL=file:///tmp/city_h2.html node wall-street-empire/tools/capture_humains_v2.js <dossier> <etiquette>   (sans WSE_URL : jeu actuel)
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/h2cap', TAG = args[1] || 'v1', DPR = +(process.env.CAP_DPR || 2);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1800 });
  await pg.evaluate(() => { if (window.__H2) { window.__n = { ok: 0, nul: 0, par: {} }; const d = window.__H2.draw; window.__H2.draw = function (...a) { const r = d.apply(this, a); if (r) { window.__n.ok++; } else window.__n.nul++; return r; }; } });
  await pg.addStyleTag({ content: '#modesel{display:none !important} #win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); const q = document.querySelector('#modesel input[name="dif"][value="normal"]'); if (q) { q.checked = true; q.dispatchEvent(new Event('change', { bubbles: true })); } W.startMode('round', { start: 'ville' }); W.S.noEv = true; W.setCaste('industriel'); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.setSpeed(1); });
  await pg.waitForTimeout(2500);
  const shot = async (n, z, x, y, clip) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(+(process.env.CAP_WAIT || 1500)); await pg.screenshot({ timeout: 180000, path: path.join(OUT, `${TAG}_${n}.png`), clip: clip || { x: 240, y: 160, width: 800, height: 580 } }); };
  await shot('mall_esplanade', 1.8, 29.5, 34.5);
  await shot('mall_marche', 2.2, 31.5, 35);
  // intérieurs : supermarché (clients, caissiers) et usine moyenne (ouvriers)
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(1); });
  for (const [key, nm] of [['s2', 'super'], ['f2', 'usine']]) {
    const sp = await pg.evaluate(k => { const W = window.WSE, S = W.S, N = W.N, T = window.T; let c = null; const zone = k[0] === 's' ? [14, 44, 14, 44] : [66, 84, 54, 84];
      for (let y = zone[2]; y < zone[3] && !c; y++) for (let x = zone[0]; x < zone[1] && !c; x++) if (!W.footprintError(x, y, k) && W.place(x, y, k)) { c = S.grid[y * N + x]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; }
      if (!c) return null; for (let i = 0; i < 4; i++) W.step(); return [c.x, c.y]; }, key);
    if (!sp) { console.log('pas de place pour', key); continue; }
    await pg.evaluate(({ sp }) => { window.WSE.openBuilding(sp[0], sp[1]); }, { sp }); await pg.waitForTimeout(400);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(+(process.env.CAP_WAIT || 3500));
    const el = await pg.$('#bscene'); if (el) await el.screenshot({ timeout: 180000, path: path.join(OUT, `${TAG}_${nm}_interieur.png`) });
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(200);
  }
  console.log('appels __H2.draw :', JSON.stringify(await pg.evaluate(() => window.__n || null)));
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; ')); else console.log('0 erreur de page');
  await L.closeBrowser();
})();
