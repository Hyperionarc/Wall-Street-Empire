#!/usr/bin/env node
// Responsable Port : audit automatique du trafic maritime (Rémy : « fais attention aux bateaux qui se croisent : ils ont tendance à FUSIONNER entre eux » ;
// « quand il part, il ne tape pas dans l'autre, ne dégomme pas les grues, ne mange pas un voilier, ne disparaît pas en touchant la digue »).
// Simulation déterministe de plusieurs heures d'animation (horloge du port, pas de 0,25 s) : chaque navire est un rectangle orienté (centre, cap,
// demi-longueur, demi-largeur) mesuré sur les sprites et les dessins (WSE.port.fleet) : cargo d'escale, navire inerte, pétrolier, navires de passage,
// bateaux de plaisance de la baie et des ports du joueur. On compte :
//   - recouvrements de coques : deux coques visibles à moins de MARGE (0,15 case ≈ 22 m) l'une de l'autre (test des axes séparateurs) ;
//   - coques sur la terre (digue, quai, rivage) : un point du contour de la coque dans une case qui n'est pas de la mer (grille ou mer prolongée) ;
//   - traversées d'ouvrages : estacade pétrolière, île de chargement, ducs-d'albe ; flèche de portique abaissée au-dessus d'un navire en mouvement ;
//   - sauts (téléportations) : déplacement > 0,6 case en 0,25 s d'un navire visible ; disparitions : navire opaque qui devient invisible ailleurs qu'aux bouts de la mer ;
//   - marche arrière : navire en route (vitesse > 0,15 case/s) dont le cap dessiné s'écarte de plus de 25° de son déplacement, hors manœuvre latérale aux propulseurs.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/audit_navires.js [--heures=6] [--json] ; exports.run(opts) pour les tests (t126).
const L = require('./tests/lib.js');

const PAGE = ({ hours, dt }) => {
  const W = window.WSE, P = W.port, MARGE = 0.15, out = { steps: 0, pairs: 0, overlap: 0, land: 0, works: 0, boom: 0, jump: 0, vanish: 0, back: 0, ex: { overlap: [], land: [], works: [], boom: [], jump: [], vanish: [], back: [] }, minGap: {}, ids: {}, kinds: {}, tankerSeen: 0, escaleSeen: {} };
  const corners = f => { const c = Math.cos(f.th), s = Math.sin(f.th); return [[-f.hl, -f.hb], [f.hl, -f.hb], [f.hl, f.hb], [-f.hl, f.hb]].map(([a, b]) => [f.u + a * c + b * s, f.v + a * s - b * c]); };
  const axes = Q => [[Q[1][0] - Q[0][0], Q[1][1] - Q[0][1]], [Q[3][0] - Q[0][0], Q[3][1] - Q[0][1]]].map(([x, y]) => { const l = Math.hypot(x, y) || 1; return [x / l, y / l]; });
  const gap = (A, B) => { let g = -1e9; for (const ax of axes(A).concat(axes(B))) { const pa = A.map(p => p[0] * ax[0] + p[1] * ax[1]), pb = B.map(p => p[0] * ax[0] + p[1] * ax[1]); g = Math.max(g, Math.min(...pb) - Math.max(...pa), Math.min(...pa) - Math.max(...pb)); } return g; };   // > 0 : distance minimale le long d'un axe séparateur ; ≤ 0 : recouvrement
  const rectQ = o => [[o.u0, o.v0], [o.u1, o.v0], [o.u1, o.v1], [o.u0, o.v1]];
  const sea = (x, y) => y < P.SEA.Y0 || y >= P.SEA.Y1 || P.zone(Math.floor(x), Math.floor(y)) === 3;   // au-delà des bouts de la mer : hors du monde visible (le navire s'y efface en fondu)
  const onLand = Q => { for (let i = 0; i < 4; i++) { const a = Q[i], b = Q[(i + 1) % 4], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25)); for (let k = 0; k < n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n; if (!sea(x, y)) return [+x.toFixed(2), +y.toFixed(2)]; } } return null; };
  const prev = new Map(), push = (k, e) => { out[k]++; if (out.ex[k].length < 6) out.ex[k].push(e); };
  const N = Math.round(hours * 3600 / dt);
  for (let i = 0; i <= N; i++) {
    const t = i * dt * 1000, F = P.fleet(t).filter(f => f.al > 0.05), O = P.obstacles(t), Q = F.map(corners); out.steps++;
    F.forEach((f, a) => { out.ids[f.id] = 1; out.kinds[f.k] = (out.kinds[f.k] || 0) + 1; if (f.id === 'petrolier') out.tankerSeen++; if (f.id === 'escale') out.escaleSeen[f.ph] = 1;
      for (let b = a + 1; b < F.length; b++) { const g = F[b]; out.pairs++; const d = gap(Q[a], Q[b]), key = [f.id, g.id].sort().join('|'); if (out.minGap[key] == null || d < out.minGap[key]) out.minGap[key] = +d.toFixed(3);
        if (d < MARGE) push('overlap', { t: +(t / 1000).toFixed(2), a: f.id, b: g.id, ph: f.ph + '/' + g.ph, gap: +d.toFixed(3), at: [+f.u.toFixed(2), +f.v.toFixed(2)] }); }
      const l = onLand(Q[a]); if (l) push('land', { t: +(t / 1000).toFixed(2), id: f.id, ph: f.ph, at: l });
      O.forEach(o => { const d = gap(Q[a], rectQ(o)); if (o.boom) { if (f.mv && f.id === 'escale' && d < 0) push('boom', { t: +(t / 1000).toFixed(2), id: f.id, ph: f.ph, o: o.id }); else if (f.id !== 'escale' && d < 0) push('boom', { t: +(t / 1000).toFixed(2), id: f.id, o: o.id }); }
        else if (d < (f.id === 'petrolier' ? 0 : MARGE)) push('works', { t: +(t / 1000).toFixed(2), id: f.id, ph: f.ph, o: o.id, gap: +d.toFixed(3) }); });
      const p = prev.get(f.id);
      if (p && p.i === i - 1) { const du = f.u - p.u, dv = f.v - p.v, d = Math.hypot(du, dv); if (d > 0.6) push('jump', { t: +(t / 1000).toFixed(2), id: f.id, d: +d.toFixed(2) });
        else if (d / dt > 0.15 && !f.lat) { let e = Math.abs(Math.atan2(dv, du) - f.th) % (2 * Math.PI); if (e > Math.PI) e = 2 * Math.PI - e; if (e > 25 * Math.PI / 180) push('back', { t: +(t / 1000).toFixed(2), id: f.id, ph: f.ph, err: Math.round(e * 57.3) }); } }
      prev.set(f.id, { u: f.u, v: f.v, i, al: f.al }); });
    // disparition : un navire opaque au pas précédent qui n'est plus visible, loin des bouts de la mer
    for (const [id, p] of prev) if (p.i === i - 1 && p.al > 0.5 && !F.some(f => f.id === id) && p.v > P.SEA.Y0 + 4 && p.v < P.SEA.Y1 - 4) push('vanish', { t: +(t / 1000).toFixed(2), id, at: [+p.u.toFixed(2), +p.v.toFixed(2)] });
  }
  out.ids = Object.keys(out.ids); out.closest = Object.entries(out.minGap).sort((a, b) => a[1] - b[1]).slice(0, 8);
  delete out.minGap; return out;
};

async function run(opts = {}) {
  const hours = opts.hours || 6, dt = opts.dt || 0.25;
  const pg = await L.newPage({ wait: 1500 }); await L.setup(pg, { cash: 5e9 });
  await pg.evaluate(() => { const W = window.WSE; W.step(); W.port.act(); W.port.oilVis.clear(); if (W.nav && W.nav.loops) W.nav.loops(); });
  const r = await pg.evaluate(PAGE, { hours, dt }); r.hours = hours; r.errs = pg.errs.slice(0, 5);
  await pg.context().close(); if (!opts.keep) await L.closeBrowser(); return r;
}
exports.run = run; exports.PAGE = PAGE;
if (require.main === module) (async () => {
  const h = +((process.argv.find(a => a.startsWith('--heures=')) || '').split('=')[1] || 6);
  const r = await run({ hours: h }); const tot = r.overlap + r.land + r.works + r.boom + r.jump + r.vanish + r.back;
  console.log(JSON.stringify(r, null, process.argv.includes('--json') ? 1 : 0).slice(0, 6000));
  console.log(`\n${r.hours} h simulées (${r.steps} pas, ${r.pairs} paires) : recouvrements ${r.overlap}, sur la terre ${r.land}, ouvrages ${r.works}, flèches ${r.boom}, sauts ${r.jump}, disparitions ${r.vanish}, marche arrière ${r.back} → ${tot ? 'À CORRIGER' : 'zéro défaut'}`);
  process.exit(tot ? 1 : 0);
})();
