#!/usr/bin/env node
// Élevages visibles : captures de la ferme d'élevage sur la carte et dans la fenêtre intérieure (docs/journal/elevages.md).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_elevages.js <dossier> [fchicken fcattle fpig fsheep] [--dpr=2] [--t=2200] [--rival] [--day=N]
//   --rival : la ferme est posée puis donnée à un rival (lecture seule, champ rvb) avant d'ouvrir sa fenêtre intérieure.
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/elevages', DPR = +((args.find(a => a.startsWith('--dpr=')) || '').slice(6) || 2), WT = +((args.find(a => a.startsWith('--t=')) || '').slice(4) || 2200);
const DAY = args.find(a => a.startsWith('--day=')) ? +args.find(a => a.startsWith('--day=')).slice(6) : null;   // --day=N : date du jeu (tonte : jour 75 à 195 de l'année)
const ONLY = args.slice(1).filter(a => a[0] !== '-'), FARMS = ONLY.length ? ONLY : ['fchicken', 'fcattle', 'fpig', 'fsheep'];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1200 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} .toast{display:none!important}' });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(1); });
  const spots = await pg.evaluate(({ FARMS, RIV, DAY }) => { const W = window.WSE, S = W.S, N = W.N, o = {};
    const room = (x0, y0, m) => { for (let y = y0; y < y0 + m; y++) for (let x = x0; x < x0 + m; x++) { if (x >= N || y >= N) return false; const j = y * N + x, d = S.dep[j]; if (W.ZONE[j] !== 0 || S.grid[j] || (d && !W.CROPS[d.k]) || (S.npcFarm && S.npcFarm[j])) return false; } return true; };
    FARMS.forEach(k => { let best = null; for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0; if (!room(x, y, (W.TYPES[k].w || 2) + 2) || W.footprintError(x, y, k)) continue; const d = Math.abs(x - 75) + Math.abs(y - 69); if (!best || d < best[0]) best = [d, x, y]; }
      if (!best || !W.place(best[1], best[2], k)) return; const c = S.grid[best[2] * N + best[1]]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; if (RIV) { const r = (S.rivals || [])[0]; if (r) c.owner = r.id || r.name || 'r0'; c.rvb = 1; } o[k] = [c.x, c.y, c.w, c.h]; });
    for (let i = 0; i < 3; i++) W.step(); if (DAY != null) S.day = DAY; return o; }, { FARMS, RIV: args.includes('--rival'), DAY });
  const files = [];
  for (const k of FARMS) {
    const sp = spots[k]; if (!sp) { console.log('pas de place pour', k); continue; }
    await pg.evaluate(({ sp }) => { const W = window.WSE, Z = W.zlv(); W.zoomTo(Z[0], 640, 430, { x: sp[0] + sp[2] / 2, y: sp[1] + sp[3] / 2 }); W.centerOn(sp[0] + sp[2] / 2 - 0.5, sp[1] + sp[3] / 2 - 0.5); }, { sp });
    await pg.waitForTimeout(700);
    const f = path.join(OUT, `${k}_carte.png`); await pg.screenshot({ path: f, clip: { x: 340, y: 230, width: 600, height: 420 } }); files.push(f);
    await pg.evaluate(({ sp }) => { window.WSE.openBuilding(sp[0], sp[1]); }, { sp }); await pg.waitForTimeout(400);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(WT);
    const el = await pg.$('#bscene'); const fi = path.join(OUT, `${k}_interieur.png`); if (el) { await el.screenshot({ path: fi }); files.push(fi); }
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(200);
  }
  console.log(files.length + ' captures dans ' + OUT); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
