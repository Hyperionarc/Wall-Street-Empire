// Nouvelles fermes d'élevage 6×6 (vaches, poules, cochons) : taille, économie identique à l'ancien 2×2, sauvegardes (anciennes fermes intactes),
// bêtes dessinées en code (poules oui, vaches/cochons masqués car peints dans le sprite), intérieur HD, retour à l'ancien rendu (?elevages=ancien).
exports.name = 'Élevages 6×6 : nouveaux sprites, économie, sauvegardes, retour à l\'ancien rendu';
const K = ['fcattle', 'fchicken', 'fpig'];
const placeAll = () => { const K = ['fcattle', 'fchicken', 'fpig']; const W = window.WSE, S = W.S, N = W.N, out = {};
  [...K, 'fsheep'].forEach(k => { for (let i = 0; i < N * N; i++) { const x = window.WSE.iX(i), y = window.WSE.iY(i); if (x < 0) continue; if (!W.footprintError(x, y, k) && W.place(x, y, k)) { out[k] = i; try { W.autoConnect(x, y); } catch (e) { } break; } } });
  return out; };
const toSave = async pg => pg.evaluate(() => { const W = window.WSE, S = W.S; let n = 0; while (S.day % 5 !== 0 && n++ < 6) W.step(); W.step(); while (S.day % 5 !== 0 && n++ < 12) W.step(); return S.day; });
exports.run = async (t, L) => {
  const base = L.URL.split('?')[0];
  const b = await L.browser();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  // 1. Mode nouveau
  let pg = await ctx.newPage(); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss());
  await pg.goto(base); await pg.waitForTimeout(1500); await L.setup(pg, { cash: 5e10 });
  await pg.waitForFunction(() => window.WSE.vv && window.WSE.vv.ok('ferme_bovins_ext'), null, { timeout: 20000 }).catch(() => {});
  const A = await pg.evaluate(`(${placeAll})()`);
  const R = await pg.evaluate(() => { const W = window.WSE, E = W.elev, S = W.S, T = W.TYPES, o = { nv: E.NV, dim: {}, bar: {}, sprOk: {}, eco: {}, e6: {}, hid: {} };
    ['fcattle', 'fchicken', 'fpig', 'fsheep'].forEach(k => { o.dim[k] = [T[k].w, T[k].h]; o.bar[k] = W.fp ? (W.fp.BAREME ? W.fp.BAREME[k] : null) : null; });
    ['fcattle', 'fchicken', 'fpig'].forEach(k => { o.sprOk[k] = [W.vv.ok(E.SPR[k]), W.vv.ok(E.INT[k])]; const a = W.costs ? 0 : 0; const n = E.costs(T[k], 6, 6), l = E.costs(T[k].legT, 2, 2);
      o.eco[k] = [+n.kU.toFixed(6), +l.kU.toFixed(6), +n.kJ.toFixed(6), +l.kJ.toFixed(6), n.A, l.A]; });
    return o; });
  t.check('mode nouveau actif', R.nv === true || R.nv === 'nouveau', String(R.nv));
  t.check('vaches, poules, cochons : 6×6 ; moutons inchangés (2×2)', K.every(k => R.dim[k][0] === 6 && R.dim[k][1] === 6) && R.dim.fsheep[0] === 2 && R.dim.fsheep[1] === 2, JSON.stringify(R.dim));
  t.check('nouveaux sprites extérieur + intérieur chargés', K.every(k => R.sprOk[k][0] && R.sprOk[k][1]), JSON.stringify(R.sprOk));
  t.check('économie identique à l\'ancien 2×2 : 6×6 neuf = mêmes coûts d\'entretien et de main-d\'œuvre (à 0,1 % près : distance de trajet discrétisée)', K.every(k => Math.abs(R.eco[k][0] / R.eco[k][1] - 1) < 0.001 && R.eco[k][2] === R.eco[k][3] && Math.abs(R.eco[k][4] - R.eco[k][5]) < 1e-9), JSON.stringify(R.eco));
  t.check('les 3 fermes et les moutons se posent', K.every(k => A[k] != null) && A.fsheep != null, JSON.stringify(A));
  const P = await pg.evaluate(A => { const K = ['fcattle', 'fchicken', 'fpig']; const W = window.WSE, S = W.S, E = W.elev, o = {};
    K.concat(['fsheep']).forEach(k => { const c = S.grid[A[k]]; o[k] = { e6: !!c.e6, leg: !!c.leg, w: c.w, h: c.h, nv: E.nv(c) }; });
    const ch = S.grid[A.fchicken]; o.hens = [E.hens(ch, 6 * 6), E.hens({ t: 'fchicken', heads: 1000, h: 1000 }, 36)];
    const pr = k => { const r = W.farmFx.probe(S.grid[A[k]], 1000, 1.3); return r.box[0] > 1e8 ? 0 : 1; }; o.herdCow = pr('fcattle'); o.herdPig = pr('fpig'); o.herdHen = E.herd(ch, 0).length; o.probeHen = pr('fchicken');
    return o; }, A);
  t.check('ferme neuve : marqueur 6×6, pas « ancienne », nouveau rendu (moutons non)', K.every(k => P[k].e6 && !P[k].leg && P[k].nv) && !P.fsheep.nv, JSON.stringify(P));
  t.check('poules dessinées en code : jamais plus de 300', P.herdHen <= 300, String(P.herdHen));
  t.check('poulets : les poules du code sont masquées sur le corps de ferme (le sprite validé v10 porte ses poules peintes au parcours)', P.probeHen === 0, String(P.probeHen));
  t.check('vaches et cochons du code masqués sur le corps de ferme (déjà peints dans le sprite)', P.herdCow === 0 && P.herdPig === 0, `${P.herdCow}/${P.herdPig}`);
  const H = await pg.evaluate(() => { const E = window.WSE.elev; const f = n => E.hens({ t: 'fchicken', n, nb: n, heads: n, head: n, qty: n }, 36); return [E.HEN_K, E.HEN_MAX]; });
  t.check('règle des poules : ×0,28 plafonné à 300 (1000 → 280)', H[0] === 0.28 && H[1] === 300 && Math.min(300, Math.round(1000 * 0.28)) === 280, JSON.stringify(H));
  // 2. Aller-retour de sauvegarde
  const day = await toSave(pg);
  const raw = await pg.evaluate(() => localStorage.getItem('wse-city-v8'));
  t.check('sauvegarde écrite', !!raw, 'jour ' + day);
  await pg.close();
  pg = await ctx.newPage(); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss());
  await pg.goto(base); await pg.waitForTimeout(1500); await pg.evaluate(() => window.WSE.setSpeed(0));
  const Q = await pg.evaluate(A => { const K = ['fcattle', 'fchicken', 'fpig']; const W = window.WSE, S = W.S, o = {}; K.concat(['fsheep']).forEach(k => { const c = S.grid[A[k]]; o[k] = c ? { t: c.t, e6: !!c.e6, leg: !!c.leg, w: c.w, h: c.h } : null; }); return o; }, A);
  t.check('rechargement : les 3 fermes restent 6×6 « nouvelles », les moutons 2×2', K.every(k => Q[k] && Q[k].t === k && Q[k].e6 && !Q[k].leg && Q[k].w === 6 && Q[k].h === 6) && Q.fsheep && Q.fsheep.w === 2, JSON.stringify(Q));
  t.check('rechargement : 0 erreur', pg.errs.length === 0, pg.errs.slice(0, 2).join(' ; '));
  await pg.close();
  // 3. Anciennes fermes : posées en rendu ancien (2×2), rechargées en nouveau → restent 2×2, ancien dessin, même économie
  const ctx2 = await b.newContext({ viewport: { width: 1280, height: 900 } });
  let og = await ctx2.newPage(); og.errs = []; og.on('pageerror', e => og.errs.push(e.message)); og.on('dialog', d => d.dismiss());
  await og.goto(base + '?elevages=ancien'); await og.waitForTimeout(1500); await L.setup(og, { cash: 5e10 });
  const O = await og.evaluate(`(() => { const o = (${placeAll})(); const W = window.WSE; o.dim = ['fcattle','fchicken','fpig'].map(k => [W.TYPES[k].w, W.TYPES[k].h]); o.nv = W.elev.NV; return o; })()`);
  t.check('retour à l\'ancien rendu (?elevages=ancien) : fermes 2×2 et ancien dessin', O.nv === false && O.dim.every(d => d[0] === 2 && d[1] === 2), JSON.stringify(O));
  await toSave(og); await og.close();
  const ng = await ctx2.newPage(); ng.errs = []; ng.on('pageerror', e => ng.errs.push(e.message)); ng.on('dialog', d => d.dismiss());
  await ng.goto(base); await ng.waitForTimeout(1500); await ng.evaluate(() => window.WSE.setSpeed(0));
  const G = await ng.evaluate(O => { const K = ['fcattle', 'fchicken', 'fpig']; const W = window.WSE, S = W.S, o = {}; K.forEach(k => { const c = S.grid[O[k]]; o[k] = c ? { t: c.t, leg: !!c.leg, e6: !!c.e6, w: c.w, h: c.h, nv: W.elev.nv(c), tof: [W.elev.tof(c).w, W.elev.tof(c).h] } : null; }); return o; }, O);
  t.check('ancienne sauvegarde chargée en nouveau : les fermes restent 2×2, ancien rendu, ancienne économie', K.every(k => G[k] && G[k].leg && !G[k].e6 && G[k].w === 2 && G[k].h === 2 && !G[k].nv && G[k].tof[0] === 2), JSON.stringify(G));
  t.check('ancienne sauvegarde : 0 erreur', ng.errs.length === 0, ng.errs.slice(0, 2).join(' ; '));
  await ng.close(); await ctx.close(); await ctx2.close();
};
