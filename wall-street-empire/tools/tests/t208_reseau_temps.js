// t208 : une mine posée au milieu de son gisement se relie au réseau (prix affiché sur le bouton = prix payé) ; temps restant et rang visibles en partie chronométrée.
exports.name = 'Raccordement d\'une mine entourée par son gisement, temps restant visible';
exports.run = async (t, L) => {
  const pg = await L.newPage({ w: 1440, h: 900, wait: 2500 });
  await pg.click('[data-mode="round"]'); await pg.waitForTimeout(500); await pg.click('[data-cview="industriel"]'); await pg.waitForTimeout(400); await pg.click('[data-caste="industriel"]'); await pg.waitForTimeout(900); await L.inject(pg);
  const r = await pg.evaluate(async () => {
    const W = window.WSE, S = W.S, N = W.N || Math.sqrt(S.grid.length), o = {}; S.noEv = true; S.cash = 5e8; W.step();
    o.px = document.getElementById('vPx').textContent; o.ti = document.getElementById('chipCap').title;
    const k = { coal: 1, iron: 1, stone: 1, copper: 1, gold: 1 }; let c = null;
    for (let y = 2; y < N - 2 && !c; y++) for (let x = 2; x < N - 2 && !c; x++) { let ok = true; for (let a = -1; a < 2 && ok; a++) for (let b = -1; b < 2 && ok; b++) { const d = S.dep[(y + a) * N + x + b]; ok = !!d && !!k[d.k] && !S.grid[(y + a) * N + x + b]; } if (!ok) continue;
      const g = S.dep[y * N + x].k, T = Object.keys(W.TYPES).find(q => W.TYPES[q].ext === g); if (!T) continue; if (W.place(x, y, T)) c = S.grid[y * N + x]; }
    if (!c) { o.none = 1; return o; }
    W.step(); W.openBuilding(c.x, c.y); await new Promise(q => setTimeout(q, 900)); const b = document.querySelector('#bview [data-act="link"]');
    o.t = c.t; o.link0 = c.linked; o.btn = b && b.textContent; const c0 = S.cash; let v = c0, mn = c0; Object.defineProperty(S, 'cash', { configurable: true, enumerable: true, get: () => v, set: z => { v = z; if (z < mn) mn = z; } }); W.bAct('link'); o.paid = c0 - mn; Object.defineProperty(S, 'cash', { configurable: true, enumerable: true, writable: true, value: v }); W.step(); W.step(); o.link1 = c.linked; return o;
  });
  t.check('temps restant et rang affichés sous la capitalisation', /\d+ min · \d+(er|e) sur \d+/.test(r.px) && /Objectif/.test(r.ti), r.px);
  t.check('mine entourée par le gisement : trouvée et posée', !r.none, r.t);
  if (!r.none) { t.check('le bouton affiche le prix', r.link0 !== false || /\$/.test(r.btn || ''), r.btn); t.check('la route est construite et la mine est reliée', r.link0 !== false || (r.paid > 0 && r.link1 !== false), JSON.stringify(r)); }
  t.check('aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | '));
};
