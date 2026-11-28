#!/usr/bin/env node
// Captures des abords du Mall central (esplanade et foule, marché, parking, voirie des quatre côtés), deviceScaleFactor 2.
// Usage : NODE_PATH=/opt/node22/lib/node_modules node wall-street-empire/tools/capture_mall.js <dossier> [prefixe]
//   (WSE_URL=… pour capturer une autre version ; CAP_WAIT=ms d'animation avant chaque capture)
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/mall', PRE = args[1] || '';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} #win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); const q = document.querySelector('#modesel input[name="dif"][value="normal"]'); if (q) { q.checked = true; q.dispatchEvent(new Event('change', { bubbles: true })); }
    W.startMode('round', { start: 'ville' }); W.S.noEv = true; W.setCaste('industriel'); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.step(); W.setTool('view'); W.setSpeed(2); });
  await pg.waitForTimeout(2500);
  const only = process.env.CAP_ONLY ? process.env.CAP_ONLY.split(',') : null;
  const shot = async (n, z, x, y) => { if (only && !only.includes(n)) return; await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(+process.env.CAP_WAIT || 2000); const f = path.join(OUT, PRE + n + '.png'); await pg.screenshot({ path: f }); console.log(f); };
  if (process.env.CAP_EXTRA) { for (const s of process.env.CAP_EXTRA.split(';')) { const [n, z, x, y] = s.split(':'); await shot(n, +z, +x, +y); } if (only) { await L.closeBrowser(); return; } }   // CAP_EXTRA="nom:zoom:x:y;…"
  await shot('mall_large', 0.55, 31, 31);
  await shot('mall_esplanade_sud', 1.4, 29.5, 34.5);
  await shot('mall_esplanade_est', 1.4, 34.5, 30);
  await shot('mall_marche', 1.8, 31.5, 35);
  await shot('mall_parking', 1.6, 34.5, 27.5);
  await shot('voirie_ouest', 1.0, 24.5, 31);
  await shot('voirie_nord', 1.0, 31, 24.5);
  await shot('voirie_est', 1.0, 36.5, 31);
  await shot('voirie_sud', 1.0, 31, 36.5);
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; ')); else console.log('0 erreur de page');
  await L.closeBrowser();
})();
