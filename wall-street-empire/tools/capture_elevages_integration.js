#!/usr/bin/env node
// Intégration des fermes d'élevage validées (poulets ext v12 / int v8, cochons ext v10 / int v9 ; bovins inchangés) : captures RÉELLES du jeu (city.html), fenêtre 1280×800.
// Les trois fermes côte à côte avec des commerces voisins devant et derrière (ordre de profondeur), à chacun des 4 paliers de zoom, chaque ferme de près,
// l'onglet « Intérieur » de chaque élevage ; mesure du poids de page, du temps de dessin de la carte et de la scène intérieure.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_elevages_integration.js <dossier> [--prefixe=apres] [--dpr=1]
//   Avant (comparaison) : WSE_URL='file:///…/city_avant.html' … --prefixe=avant
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/elevages_integration', PRE = ((args.find(a => a.startsWith('--prefixe=')) || '').slice(10)) || 'apres', DPR = +((args.find(a => a.startsWith('--dpr=')) || '').slice(6) || 1);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(1); });
  const R = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, KEYS = ['fchicken', 'fpig', 'fcattle'], o = { nv: W.elev ? W.elev.NV : false, size: KEYS.map(k => [W.TYPES[k].w, W.TYPES[k].h]), spots: {}, vois: [] }, sz = W.TYPES.fcattle.w || 2, step = sz + 3;
    const free = (x, y, m) => { for (let j = y; j < y + m; j++) for (let i = x; i < x + m; i++) { if (i >= N || j >= N) return false; const q = j * N + i, d = S.dep[q]; if (W.ZONE[q] !== 0 || S.grid[q] || (d && !W.CROPS[d.k]) || (S.npcFarm && S.npcFarm[q])) return false; } return true; };
    let best = null, bd = 1e9; for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0; if (x < 4 || y < 6 || x + 3 * step + 3 > N || y + sz + 6 > N) continue; const d = Math.abs(x - 75) + Math.abs(y - 69); if (d >= bd) continue; let ok = true; for (let k = 0; k < 3 && ok; k++) if (W.footprintError(x + k * step, y, KEYS[k]) || !free(x + k * step, y, sz)) ok = false; if (ok) { best = [x, y]; bd = d; } }
    if (!best) return Object.assign(o, { err: 'pas de place' });
    KEYS.forEach((k, i) => { const x = best[0] + i * step, y = best[1]; if (!W.place(x, y, k)) { o.err = 'pose refusée ' + k; return; } const c = S.grid[y * N + x]; try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; c.hd = 1; o.spots[k] = [c.x, c.y, c.w, c.h]; });
    // voisins : un commerce devant (côté bas-gauche, y + h) et un derrière (y - 2) de chaque ferme, un sur le flanc bas-droit (x + w) : ordre de profondeur
    Object.keys(o.spots).forEach(k => { const [x, y, w, h] = o.spots[k]; [[x + 1, y + h + 0, 's1'], [x + 3, y - 2, 's1'], [x + w + 0, y + 3, 's2'], [x + 1, y + h + 1, 'f1']].forEach(([vx, vy, vk]) => { try { if (!W.footprintError(vx, vy, vk) && W.place(vx, vy, vk)) { const c = S.grid[vy * N + vx]; if (c) { try { W.autoConnect(c.x, c.y); } catch (e) { } o.vois.push([k, vk, vx, vy]); } } } catch (e) { } }); });
    for (let i = 0; i < 3; i++) W.step();
    return o;
  });
  console.log(JSON.stringify(R)); if (R.err) { await L.closeBrowser(); process.exit(1); }
  const files = [], sp = R.spots, ks = Object.keys(sp);
  const cx = ks.reduce((s, k) => s + sp[k][0] + sp[k][2] / 2, 0) / ks.length, cy = sp[ks[0]][1] + sp[ks[0]][3] / 2;
  const shot = async (name, clip) => { const f = path.join(OUT, `${PRE}_${name}.png`); await pg.screenshot({ path: f, clip }); files.push(f); };
  const mesure = {};
  // 1. les trois fermes + voisins à chacun des 4 paliers de zoom
  for (let lv = 3; lv >= 0; lv--) {
    await pg.evaluate(({ cx, cy, lv }) => { const W = window.WSE; W.zoomTo(W.zlv()[lv], 640, 400, { x: cx, y: cy }); }, { cx, cy, lv }); await pg.waitForTimeout(700);
    await pg.evaluate(({ cx, cy }) => { window.WSE.centerOn(cx - 0.5, cy - 0.5); }, { cx, cy }); await pg.waitForTimeout(900);
    await shot(`carte_zoom${lv}`, { x: 0, y: 0, width: 1280, height: 800 });
  }
  // temps de dessin de la carte (rendu logiciel) : image moyenne sur 20 images au zoom proche
  mesure.carteMs = await pg.evaluate(() => new Promise(res => { const t = []; let n = 0, l = performance.now(); const f = () => { const t1 = performance.now(); t.push(t1 - l); l = t1; if (++n < 25) requestAnimationFrame(f); else { t.shift(); res(+(t.reduce((a, b) => a + b, 0) / t.length).toFixed(1)); } }; requestAnimationFrame(f); }));
  // 2. chaque ferme de près, puis son intérieur (panneau complet et scène seule)
  for (const k of ks) {
    const s = sp[k];
    await pg.evaluate(({ s }) => { const W = window.WSE; W.zoomTo(W.zlv()[0], 640, 400, { x: s[0] + s[2] / 2, y: s[1] + s[3] / 2 }); }, { s }); await pg.waitForTimeout(650);
    await pg.evaluate(({ s }) => { window.WSE.centerOn(s[0] + s[2] / 2 - 0.5, s[1] + s[3] / 2 - 0.5); }, { s }); await pg.waitForTimeout(900);
    await shot(`${k}_carte`, { x: 140, y: 60, width: 1000, height: 700 });
    await pg.evaluate(({ s }) => { window.WSE.openBuilding(s[0], s[1]); }, { s }); await pg.waitForTimeout(500);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(2200);
    const bv = await pg.$('#bview'); if (bv) { const f = path.join(OUT, `${PRE}_${k}_interieur_panneau.png`); await bv.screenshot({ path: f }); files.push(f); }
    const el = await pg.$('#bscene'); if (el) { const f = path.join(OUT, `${PRE}_${k}_interieur.png`); await el.screenshot({ path: f }); files.push(f); }
    mesure[k + '_int'] = await pg.evaluate(() => { const c = document.getElementById('bscene'); const t = []; return new Promise(res => { let n = 0, l = performance.now(); const f = () => { const t1 = performance.now(); t.push(t1 - l); l = t1; if (++n < 25) requestAnimationFrame(f); else { t.shift(); res({ canvas: [c.width, c.height], css: [Math.round(c.clientWidth), Math.round(c.clientHeight)], ms: +(t.reduce((a, b) => a + b, 0) / t.length).toFixed(1) }); } }; requestAnimationFrame(f); }); });
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(250);
  }
  console.log('MESURES ' + JSON.stringify(mesure));
  console.log(files.length + ' captures dans ' + OUT); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; ')); else console.log('0 erreur');
  await L.closeBrowser();
})();
