#!/usr/bin/env node
// Banc de rentabilité de la FERME D'ALGUES (docs/journal/algues.md) : une ferme d'algues posée près de la côte et un puits de pétrole témoin (l'algue en mode bio-pétrole est son substitut), par caste et par valorisation.
// Mesure sur 30 jours (après 20 jours de chauffe, macro figée) : CA, intrants (nutriments + consommables), salaires, entretien, fret, EBITDA, retour sur capex (années).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/bench_algues.js [castes séparées par des virgules] [modes séparés par des virgules]
//   (construire d'abord : python3 wall-street-empire/tools/build.py)
const lib = require('./tests/lib.js');
const CASTES = (process.argv[2] || 'agriculteur,industriel,innovateur,banquier,promoteur,negociant').split(',');
const MODES = (process.argv[3] || 'auto').split(',');
async function one(caste, mode) {
  const pg = await lib.newPage({ wait: 600 }); await lib.setup(pg, { caste, cash: 5e9, noAid: true }); await lib.inject(pg);
  const r = await pg.evaluate(({ mode }) => {
    const W = window.WSE, S = W.S, N = W.N, T = window.T; S.tech = S.tech || {}; S.tech.algae = 1; if (mode === 'chem2') S.tech.algae2 = 1;
    const spot = (key, near) => { let best = null; for (let y = 4; y < N - 4; y++) for (let x = 2; x < N - 4; x++) { if (W.footprintError(x, y, key)) continue; const s = near(x, y); if (!best || s < best[2]) best = [x, y, s]; } return best; };
    const coast = (x, y) => { let cx = x; while (cx < N && W.ZONE[y * N + cx] !== 3) cx++; return (cx - x) + 0.05 * Math.abs(y - 50); };
    const a = spot('falgae', coast); if (!a || !W.place(a[0], a[1], 'falgae')) return { err: 'pose algues ' + (a ? W.footprintError(a[0], a[1], 'falgae') : 'pas de site') }; try { W.autoConnect(a[0], a[1]); } catch (e) {}
    const c = S.grid[a[1] * N + a[0]]; c.am = mode === 'chem2' ? 'chem' : mode;
    const w = T.onDep('well', 'oil');
    T.stepN(20, true); const acc = {}, add = (k, b) => { const o = acc[k] || (acc[k] = { pRev: 0, inCost: 0, wages: 0, upk: 0, tr: 0, H: 0, mode: {} }); o.pRev += b.pRev || 0; o.inCost += b.inCost || 0; o.wages += b.wages || 0; o.upk += b.upk || 0; o.tr += b.transport || 0; o.H += b._ah || b.out || 0; if (b._ak) o.mode[b._ak] = (o.mode[b._ak] || 0) + 1; };
    for (let d = 0; d < 30; d++) { T.frz(); W.step(); add('falgae', c); if (w) add('well', w); }
    const res = {}; Object.keys(acc).forEach(k => { const o = acc[k], R = x => x / 30, b = k === 'falgae' ? c : w, eb = R(o.pRev - o.inCost - o.wages - o.upk - o.tr), cost = (b.invest != null ? b.invest : W.TYPES[b.t].cost) * (k === 'falgae' && S.caste === 'agriculteur' ? 0.75 : 1);   // prix payé : l'exploitant agricole paie la ferme d'algues 25 % de moins
      res[k] = { ca: R(o.pRev), in: R(o.inCost), wag: R(o.wages), upk: R(o.upk), tr: R(o.tr), eb, ebp: o.pRev > 0 ? eb / R(o.pRev) : 0, capex: cost, pay: eb > 0 ? cost / (eb * 360) : null, H: R(o.H), mode: o.mode, x: b.x, y: b.y }; });
    const px = {}; ['oil', 'plastic', 'chem', 'api', 'algae', 'fert'].forEach(g => { px[g] = +(S.price[g] || 0).toFixed(2); });
    return { res, px, water: W.alg ? W.alg.waterK(c.x, c.y) : null };
  }, { mode });
  r.errs = pg.errs.slice(0, 3); await pg.context().close(); return r;
}
(async () => {
  console.log('caste        | mode   | bâtiment | CA $/j | intrants | salaires | entretien | fret  | EBITDA $/j | EBITDA % | capex M$ | retour (ans) | biomasse u/j | valorisation');
  for (const caste of CASTES) for (const mode of MODES) {
    const r = await one(caste, mode); if (r.res == null) { console.log(caste, mode, r.err || r.errs); continue; }
    Object.keys(r.res).forEach(k => { const o = r.res[k]; console.log(`${caste.padEnd(12)} | ${mode.padEnd(6)} | ${k.padEnd(8)} | ${String(Math.round(o.ca)).padStart(6)} | ${String(Math.round(o.in)).padStart(8)} | ${String(Math.round(o.wag)).padStart(8)} | ${String(Math.round(o.upk)).padStart(9)} | ${String(Math.round(o.tr)).padStart(5)} | ${String(Math.round(o.eb)).padStart(10)} | ${(100 * o.ebp).toFixed(1).padStart(7)} % | ${(o.capex / 1e6).toFixed(2).padStart(8)} | ${o.pay ? o.pay.toFixed(2).padStart(12) : '           —'} | ${String(Math.round(o.H)).padStart(12)} | ${Object.keys(o.mode).join(',')}`); });
    console.log('   cours : ' + JSON.stringify(r.px) + (r.water ? ' · eau ×' + r.water.toFixed(2) : '') + (r.errs.length ? ' · ERREURS ' + r.errs.join(' | ') : ''));
  }
  await lib.closeBrowser();
})();
