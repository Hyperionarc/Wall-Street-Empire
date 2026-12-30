#!/usr/bin/env node
// Inventaire visuel des 12 types de ferme : EXTÉRIEUR en ville (zoom lisible) + INTÉRIEUR (onglet « Intérieur » de la fiche), pour docs/ETAT_FERMES.md.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_fermes_etat.js <dossier> [ferme ...] [--rival] [--dpr=1] [--t=2200]
//   --day=N : jour de l'année de la partie (saisons de la vigne : 20 repos, 100 pousse, 215 maturation, 230 vendange, 260 automne)
//   --rival : la ferme est donnée au rival agriculteur (propriétaire visible : logo/lisière) avant les captures ; la fiche s'ouvre en lecture seule.
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/dev/shm/fermes_etat', DPR = +((args.find(a => a.startsWith('--dpr=')) || '').slice(6) || 1), WT = +((args.find(a => a.startsWith('--t=')) || '').slice(4) || 2200);
const DAY = (args.find(a => a.startsWith('--day=')) || '').slice(6) || null, SUF = DAY ? '_j' + DAY : '';   // --day=N : jour de l'année (saisons)
const ONLY = args.slice(1).filter(a => a[0] !== '-'), RIV = args.includes('--rival'), TAG = RIV ? 'riv_' : '';
const FARMS = ONLY.length ? ONLY : ['fwheat', 'fsugar', 'fcotton', 'frubber', 'fvine', 'fcorn', 'frapeseed', 'fcattle', 'fchicken', 'fpig', 'fsheep', 'falgae'];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1200 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} .toast{display:none!important}' });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const files = [], info = {};
  for (const k of FARMS) {
    const sp = await pg.evaluate(({ k, RIV }) => { const W = window.WSE, S = W.S, N = W.N, CR = W.CROPS, T = W.TYPES[k], g = T.ext, crop = CR[g] === k, m = Math.max(T.w || 2, T.h || 2) + (CR[g] === k ? 1 : 4);
      const room = (x0, y0) => { for (let y = y0; y < y0 + m; y++) for (let x = x0; x < x0 + m; x++) { if (x >= N || y >= N) return false; const j = y * N + x, d = S.dep[j]; if (W.ZONE[j] !== 0 || S.grid[j] || (S.npcFarm && S.npcFarm[j])) return false; } return true; };
      if (k === 'falgae') S.unlockAll = true;
      let best = null; const dep = x => x; for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0, d = S.dep[i]; if (crop ? !(d && d.k === g) : !!d) continue; if (x < 6 || y < 6 || x > N - 8 || y > N - 8) continue; if (!room(x, y) || W.footprintError(x, y, k)) continue; const s = Math.abs(x - 75) + Math.abs(y - 69); if (!best || s < best[0]) best = [s, x, y]; }
      if (!best) return null; if (!W.place(best[1], best[2], k)) return null; const c = S.grid[best[2] * N + best[1]]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1;
      if (RIV) { const r = (S.rivals || []).find(q => q.caste === 'agriculteur') || S.rivals[0]; c.owner = r.id; c.ownerName = r.name; c.rvb = 1; W.rvis.all(); try { window.__rvbBump && window.__rvbBump(); } catch (e) { } }
      return [c.x, c.y, c.w, c.h]; }, { k, RIV });
    if (!sp) { console.log('pas de place pour', k); info[k] = null; continue; }
    info[k] = sp;
    await pg.evaluate(d => { for (let i = 0; i < 3; i++) window.WSE.step(); if (d != null) window.WSE.S.day = +d; }, DAY);
    await pg.evaluate(({ sp }) => { const W = window.WSE, Z = W.zlv(); W.zoomTo(Z[0], 640, 430, { x: sp[0] + sp[2] / 2, y: sp[1] + sp[3] / 2 }); W.centerOn(sp[0] + sp[2] / 2 - 0.5, sp[1] + sp[3] / 2 - 0.5); }, { sp });
    await pg.waitForTimeout(800);
    const f = path.join(OUT, `${TAG}${k}${SUF}_ext.png`); await pg.screenshot({ path: f, clip: { x: 300, y: 200, width: 680, height: 460 } }); files.push(f);
    await pg.evaluate(({ sp }) => { window.WSE.openBuilding(sp[0], sp[1]); }, { sp }); await pg.waitForTimeout(400);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(WT);
    const el = await pg.$('#bscene'); const fi = path.join(OUT, `${TAG}${k}${SUF}_int.png`); if (el) { await el.screenshot({ path: fi }); files.push(fi); }
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(250);
  }
  fs.writeFileSync(path.join(OUT, TAG + 'spots.json'), JSON.stringify(info));
  console.log(files.length + ' captures dans ' + OUT); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
