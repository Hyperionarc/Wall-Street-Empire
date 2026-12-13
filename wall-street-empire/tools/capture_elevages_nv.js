#!/usr/bin/env node
// Nouvelles fermes d'élevage 6×6 (bovins, poulets, cochons) : captures RÉELLES du jeu (city.html) : les trois fermes posées côte à côte sur la carte,
// chaque ferme de près, une ferme agrandie (pâturages annexés) et l'onglet « Intérieur » de chaque élevage.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_elevages_nv.js <dossier> [--prefixe=nv] [--dpr=1]
//   Ancien rendu (comparaison) : WSE_URL='file:///…/city.html?elevages=ancien' … --prefixe=ancien
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/elevages_nv', PRE = ((args.find(a => a.startsWith('--prefixe=')) || '').slice(10)) || 'nv', DPR = +((args.find(a => a.startsWith('--dpr=')) || '').slice(6) || 1);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(1); });
  const R = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, KEYS = ['fcattle', 'fchicken', 'fpig'], o = { nv: W.elev ? W.elev.NV : false, size: KEYS.map(k => [W.TYPES[k].w, W.TYPES[k].h]), spots: {} }, sz = W.TYPES.fcattle.w || 2, step = sz + 1;
    const free = (x, y, m) => { for (let j = y; j < y + m; j++) for (let i = x; i < x + m; i++) { if (i >= N || j >= N) return false; const q = j * N + i, d = S.dep[q]; if (W.ZONE[q] !== 0 || S.grid[q] || (d && !W.CROPS[d.k]) || (S.npcFarm && S.npcFarm[q])) return false; } return true; };
    let best = null, bd = 1e9; for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0; if (x < 3 || y < 3 || x + 3 * step + 2 > N || y + step + 2 > N) continue; const d = Math.abs(x - 75) + Math.abs(y - 69); if (d >= bd) continue; let ok = true; for (let k = 0; k < 3 && ok; k++) if (W.footprintError(x + k * step, y, KEYS[k]) || !free(x + k * step, y, sz)) ok = false; if (ok) { best = [x, y]; bd = d; } }
    if (!best) return Object.assign(o, { err: 'pas de place' });
    KEYS.forEach((k, i) => { const x = best[0] + i * step, y = best[1]; if (!W.place(x, y, k)) { o.err = 'pose refusée ' + k; return; } const c = S.grid[y * N + x]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; c.hd = 1; o.spots[k] = [c.x, c.y, c.w, c.h]; });
    for (let i = 0; i < 3; i++) W.step();
    return o;
  });
  console.log(JSON.stringify(R)); if (R.err) { await L.closeBrowser(); process.exit(1); }
  const files = [], sp = R.spots, ks = Object.keys(sp), sz = R.size[0][0];
  const cx = ks.reduce((s, k) => s + sp[k][0] + sp[k][2] / 2, 0) / ks.length, cy = sp[ks[0]][1] + sp[ks[0]][3] / 2;
  const shot = async (name, clip) => { const f = path.join(OUT, `${PRE}_${name}.png`); await pg.screenshot({ path: f, clip }); files.push(f); };
  // 1. les trois fermes côte à côte (vue large)
  for (const [nm, zz] of [['3fermes_large', 0.62], ['3fermes_proche', 0.95]]) {
    await pg.evaluate(({ cx, cy, zz }) => { const W = window.WSE; W.zoomTo(zz, 640, 450, { x: cx, y: cy }); }, { cx, cy, zz }); await pg.waitForTimeout(700);
    await pg.evaluate(({ cx, cy }) => { window.WSE.centerOn(cx - 0.5, cy - 0.5); }, { cx, cy }); await pg.waitForTimeout(900);
    await shot(nm, { x: 0, y: 60, width: 1280, height: 780 });
  }
  // 2. chaque ferme de près, puis son intérieur (panneau complet et scène seule)
  for (const k of ks) {
    const s = sp[k];
    await pg.evaluate(({ s }) => { const W = window.WSE; W.zoomTo(W.zlv()[0], 640, 450, { x: s[0] + s[2] / 2, y: s[1] + s[3] / 2 }); }, { s }); await pg.waitForTimeout(650);
    await pg.evaluate(({ s }) => { window.WSE.centerOn(s[0] + s[2] / 2 - 0.5, s[1] + s[3] / 2 - 0.5); }, { s }); await pg.waitForTimeout(900);
    await shot(`${k}_carte`, { x: 140, y: 120, width: 1000, height: 680 });
    await pg.evaluate(({ s }) => { window.WSE.openBuilding(s[0], s[1]); }, { s }); await pg.waitForTimeout(500);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(2200);
    const bv = await pg.$('#bview'); if (bv) { const f = path.join(OUT, `${PRE}_${k}_interieur_panneau.png`); await bv.screenshot({ path: f }); files.push(f); }
    const el = await pg.$('#bscene'); if (el) { const f = path.join(OUT, `${PRE}_${k}_interieur.png`); await el.screenshot({ path: f }); files.push(f); }
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(250);
  }
  // 3. ferme de bovins agrandie (pâturages annexés : les bêtes dessinées par le code ne reviennent que sur les cases ajoutées)
  const ext = await pg.evaluate(({ sz }) => { const W = window.WSE, S = W.S, N = W.N; let o = null, bd = 1e9;
    const free = (x, y, m) => { for (let j = y; j < y + m; j++) for (let i = x; i < x + m; i++) { if (i >= N || j >= N) return false; const q = j * N + i, d = S.dep[q]; if (W.ZONE[q] !== 0 || S.grid[q] || (d && !W.CROPS[d.k]) || (S.npcFarm && S.npcFarm[q])) return false; } return true; };
    for (let y = 3; y < N - sz - 6; y++) for (let x = 3; x < N - sz - 6; x++) { const d = Math.abs(x - 60) + Math.abs(y - 40); if (d >= bd || W.footprintError(x, y, 'fcattle') || !free(x, y, sz + 4)) continue; o = [x, y]; bd = d; }
    if (!o || !W.place(o[0], o[1], 'fcattle')) return null; const c = S.grid[o[1] * N + o[0]]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; c.hd = 1; const r = W.farmx.exec ? W.farmx.exec(c, 4, 'free') : null; for (let i = 0; i < 2; i++) W.step(); return { x: c.x, y: c.y, w: c.w, h: c.h, r: r && r.ok ? r.n : (r && r.why) }; }, { sz });
  console.log('agrandie :', JSON.stringify(ext));
  if (ext) { await pg.evaluate(({ e }) => { const W = window.WSE; W.zoomTo(W.zlv()[1], 640, 450, { x: e.x + e.w / 2, y: e.y + e.h / 2 }); }, { e: ext }); await pg.waitForTimeout(700);
    await pg.evaluate(({ e }) => { window.WSE.centerOn(e.x + e.w / 2 - 0.5, e.y + e.h / 2 - 0.5); }, { e: ext }); await pg.waitForTimeout(900); await shot('fcattle_agrandie', { x: 40, y: 60, width: 1200, height: 780 }); }
  console.log(files.length + ' captures dans ' + OUT); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
