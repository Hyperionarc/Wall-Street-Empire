#!/usr/bin/env node
// Propriété des bâtiments rivaux : captures de la ferme (vignoble) de « Mega Mart » et d'un autre bâtiment rival (magasin), à 3 zooms.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_rival_logo.js <dossier> <préfixe>
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const OUT = process.argv[2] || '/dev/shm/rival', PRE = process.argv[3] || 'avant';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const pg = await L.newPage({ w: 1280, h: 860, wait: 1200 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} .toast{display:none!important}' });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const sp = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, r = (S.rivals || []).find(q => q.name === 'Mega Mart') || S.rivals.find(q => q.caste === 'agriculteur'), o = { rid: r.id, name: r.name };
    const v = W.rvis.place(r.id, 'grapes'); if (v) o.vine = [v.x, v.y, v.w, v.h];
    // un magasin rival (s2) posé sur une case libre de la ville, donné au rival
    for (let y = 18; y < 40 && !o.shop; y++) for (let x = 18; x < 40 && !o.shop; x++) if (!W.footprintError(x, y, 's2') && W.place(x, y, 's2')) { const c = S.grid[y * N + x]; c.owner = r.id; c.ownerName = r.name; o.shop = [c.x, c.y, c.w, c.h]; }
    for (let i = 0; i < 2; i++) W.step(); return o; });
  console.log(JSON.stringify(sp));
  const shot = async (nm, b, lv) => { if (!b) return; await pg.evaluate(({ b, lv }) => { const W = window.WSE, Z = W.zlv(); W.zoomTo(lv < 0 ? 1.8 : Z[lv], 640, 430, { x: b[0] + b[2] / 2, y: b[1] + b[3] / 2 }); W.centerOn(b[0] + b[2] / 2 - 0.5, b[1] + b[3] / 2 - 0.5); }, { b, lv }); await pg.waitForTimeout(800);
    await pg.screenshot({ path: path.join(OUT, `${PRE}_${nm}.png`), clip: { x: 240, y: 180, width: 800, height: 560 } }); };
  await shot('vignoble_z0', sp.vine, 0); await shot('vignoble_z1', sp.vine, 1); await shot('vignoble_zmax', sp.vine, -1);
  await shot('magasin_z0', sp.shop, 0); await shot('magasin_z1', sp.shop, 1);
  if (sp.vine) { await pg.evaluate(({ b }) => { const W = window.WSE; W.openBuilding(b[0], b[1]); }, { b: sp.vine }); await pg.waitForTimeout(2500); const el = await pg.$('#bscene'); if (el) await el.screenshot({ path: path.join(OUT, `${PRE}_vignoble_int.png`) }); await pg.screenshot({ path: path.join(OUT, `${PRE}_vignoble_fiche.png`) }); }
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
