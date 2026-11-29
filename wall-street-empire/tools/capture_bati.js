#!/usr/bin/env node
// Captures du bâti résidentiel de la ville de départ (nouvelle partie, Mall central) : centre, couronne, périphérie, à trois zooms (deviceScaleFactor 2).
// Usage : NODE_PATH=/opt/node22/lib/node_modules node wall-street-empire/tools/capture_bati.js <dossier> [prefixe]
//   WSE_URL=… pour capturer une autre version ; CAP_ONLY=nom1,nom2 ; CAP_EXTRA="nom:zoom:x:y;…"
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/bati', PRE = args[1] || '';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} #win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); const q = document.querySelector('#modesel input[name="dif"][value="normal"]'); if (q) { q.checked = true; q.dispatchEvent(new Event('change', { bubbles: true })); }
    W.startMode('round', { start: 'ville' }); W.S.noEv = true; W.setCaste('industriel'); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.step(); W.setTool('view'); W.setSpeed(0); });
  await pg.waitForTimeout(3000);
  const only = process.env.CAP_ONLY ? process.env.CAP_ONLY.split(',') : null;
  const shot = async (n, z, x, y) => { if (only && !only.includes(n)) return; await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(+process.env.CAP_WAIT || 1500); const f = path.join(OUT, PRE + n + '.png'); await pg.screenshot({ path: f }); console.log(f); };
  if (process.env.CAP_EXTRA) { for (const s of process.env.CAP_EXTRA.split(';')) { const [n, z, x, y] = s.split(':'); await shot(n, +z, +x, +y); } if (only) { await L.closeBrowser(); return; } }
  await shot('large', 0.5, 30, 30);
  await shot('centre_moyen', 0.9, 31, 22);
  await shot('centre_proche', 1.5, 24, 30);
  await shot('couronne_moyen', 0.9, 40, 40);
  await shot('couronne_proche', 1.5, 41, 22);
  await shot('peripherie_moyen', 0.9, 18, 44);
  await shot('peripherie_proche', 1.5, 16, 40);
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; ')); else console.log('0 erreur de page');
  await L.closeBrowser();
})();
