#!/usr/bin/env node
// Chantiers animés (?chantiers=1) : captures de contrôle (docs/journal/chantiers.md). Planche de contact : python3 wall-street-empire/tools/chantiers/planche.py <dossier>
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_chantiers.js <dossier> [--dpr=1]   (WSE_URL pour un autre serveur ; l'interrupteur est ajouté ici)
const fs = require('fs');
process.env.WSE_URL = (process.env.WSE_URL || 'file://' + require('path').resolve(__dirname, '..', 'city.html')) + '?chantiers=1';
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || 'captures', opt = k => (args.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3), DPR = +(opt('dpr') || 1);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 3500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.waitForTimeout(2500);
  const shot = async (name, cx, cy, z, clip) => {
    await pg.evaluate(({ cx, cy, z }) => window.WSE.zoomTo(z, 640, 400, { x: cx, y: cy }), { cx, cy, z }); await pg.waitForTimeout(1100);
    await pg.screenshot(Object.assign({ path: OUT + '/' + name + '.png' }, clip ? { clip } : {}));
  };
  // 1. séquences : un bâtiment de chaque taille, cinq étapes (1×1, 2×2, 3×3) ; chaque pose cherche un emplacement libre loin des autres
  const kinds = [['n1', 'f1', 1.7, 420, 520], ['n2', 'f3', 1.25, 560, 640], ['n3', 'nuclear', 0.95, 700, 760]];
  let x0 = 62;
  for (const [nm, key, z, w, h] of kinds) {
    const pos = await pg.evaluate(({ key, x0 }) => { const W = window.WSE; for (let y = 54; y < 90; y++) for (let x = x0; x < 98; x++) if (!W.footprintError(x, y, key) && W.place(x, y, key)) { const c = W.S.grid[y * W.N + x]; return { x: c.x, y: c.y, w: c.w, h: c.h }; } return null; }, { key, x0 });
    if (!pos) { console.log('pas de place pour', key); continue; }
    for (let s = 1; s <= 5; s++) {
      await pg.evaluate(({ x, y, p }) => { const W = window.WSE, c = W.S.grid[y * W.N + x]; c.sd = W.S.day - p * c.sdur; }, { x: pos.x, y: pos.y, p: (s - 0.5) / 5 });
      await shot(`seq_${nm}_e${s}`, pos.x + (pos.w - 1) / 2 + 0.5, pos.y + (pos.h - 1) / 2 + 0.5, z, { x: 640 - w / 2, y: 400 - h * 0.66, width: w, height: h });
    }
    x0 = pos.x + pos.w + 3;
  }
  // 2. carte : 60 chantiers à des étapes variées, trois zooms
  const n = await pg.evaluate(() => { const W = window.WSE, S = W.S, ks = ['f1', 'f1', 'f3', 'f1', 'nuclear', 'f2']; let n = 0, k = 0;
    for (let y = 50; y < 96 && n < 60; y += 2) for (let x = 56; x < 98 && n < 60; x += 2) { const key = ks[k % ks.length]; if (!W.footprintError(x, y, key) && W.place(x, y, key)) { n++; k++; } }
    for (let i = 0; i < W.N * W.N; i++) { const c = S.grid[i]; if (c && c.sd != null) c.sd = S.day - c.sdur * (0.08 + 0.9 * (((i * 37) % 100) / 100)); } return n; });
  console.log('chantiers posés :', n);
  await shot('carte_z0.45', 76, 70, 0.45); await shot('carte_z0.9', 74, 66, 0.9); await shot('carte_z1.4', 72, 64, 1.4);
  // 3. extension de la ville : blocs annoncés, voirie en pose
  const ex = await pg.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch; for (let i = 0; i < 40; i++) W.step(); C.rebuild(); const nx = C.next(); if (nx[0]) { S.cityExt = S.cityExt || []; } return nx; });
  if (ex[0]) { await shot('extension_annonce', ex[0][0] * 6 + 3, ex[0][1] * 6 + 3, 0.9); await shot('extension_annonce_proche', ex[0][0] * 6 + 4, ex[0][1] * 6 + 4, 1.6); }
  const v = await pg.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch, bk = C.next()[1] || C.next()[0]; if (!bk) return null; S.cityExt = S.cityExt || []; S.cityExt.push([bk[0], bk[1], S.day - 4]); C.rebuild(); return bk; });
  if (v) await shot('extension_voirie', v[0] * 6 + 3, v[1] * 6 + 3, 1.1);
  await shot('ville_npc', 30, 30, 0.8);
  console.log('erreurs :', pg.errs.slice(0, 3)); await L.closeBrowser();
})();
