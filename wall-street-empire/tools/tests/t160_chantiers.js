// Chantiers animés (interrupteur ?chantiers=1, désactivé par défaut) : (1) allumés par défaut (aucun chantier, aucune erreur), (2) avec l'interrupteur : sprites de site et accessoires présents dans le build,
// étapes 1 à 5 liées à la durée visuelle, bâtiment dessiné à la fin, économie identique (coût de pose, trésorerie), (3) extension de la ville (voirie en pose, parcelles piquetées, blocs annoncés),
// (4) aucune erreur de page, grues et ouvriers dessinés. Esthétique : validée par Rémy (captures dans assets/_apercus_jeu/chantiers/), pas par ce test.
exports.name = 'Chantiers animés (?chantiers=1) : étapes, durées, économie, extension, allumés par défaut';
exports.run = async (t, L) => {
  const mk = async (q) => {
    const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }), p = await ctx.newPage(); p.errs = [];
    p.on('pageerror', e => p.errs.push('pageerror: ' + e.message)); p.on('console', m => { if (m.type() === 'error') p.errs.push('console: ' + m.text()); }); p.on('dialog', d => d.dismiss());
    await p.goto(L.URL + (L.URL.includes('?') ? '&' : '?') + q, { timeout: 120000 }); await p.waitForTimeout(3500);
    await L.setup(p, { cash: 5e10 }); return p;
  };
  const place = (p, key) => p.evaluate(key => { const W = window.WSE, S = W.S; for (let y = 54; y < 90; y++) for (let x = 60; x < 95; x++) if (!W.footprintError(x, y, key)) { const c0 = S.cash; if (W.place(x, y, key)) { const c = S.grid[y * W.N + x]; return { x, y, cost: c0 - S.cash, sd: c.sd, sdur: c.sdur, w: c.w, h: c.h }; } } return null; }, key);

  // ---- 1. Défaut
  const p0 = await mk('x=0');
  const D = await p0.evaluate(() => ({ on: window.WSE.ch.on }));
  const d1 = await place(p0, 'f1'); await p0.waitForTimeout(1500);
  t.check('défaut : chantiers animés allumés, un chantier est créé à la pose', D.on === true && d1 && Number.isFinite(d1.sd) && d1.sdur > 0, JSON.stringify(d1));
  const pz = await mk('chantiers=0'), dz = await pz.evaluate(() => ({ on: window.WSE.ch.on })), d0 = await place(pz, 'f1');
  t.check('?chantiers=0 : éteint, aucun chantier à la pose', dz.on === false && d0 && d0.sd === undefined, JSON.stringify(d0)); await pz.context().close();
  t.check('défaut : aucune erreur de page', p0.errs.length === 0, p0.errs.slice(0, 2).join(' ; '));

  // ---- 2. Interrupteur
  const p1 = await mk('chantiers=1');
  const O = await p1.evaluate(() => { const C = window.WSE.ch, P = window.WSE.p2; const nm = [];
    for (let n = 1; n <= 4; n++) for (let s = 1; s <= 5; s++) nm.push('chantier_n' + n + '_e' + s);
    for (let k = 0; k < 12; k++) { nm.push('chantier_grue_b_' + k); nm.push('chantier_grue_h_' + k); }
    ['chantier_pelle_0', 'chantier_pelle_3', 'chantier_toupie_0', 'chantier_toupie_1', 'chantier_benne'].forEach(x => nm.push(x));
    const miss = nm.filter(x => !(P.img[x] && P.img[x].ok)); return { on: C.on, n: nm.length, miss }; });
  t.check('chantiers : interrupteur allumé, 20 sprites de site + 24 grues + 5 engins chargés', O.on === true && O.miss.length === 0, `${O.n - O.miss.length}/${O.n} ; manquants ${O.miss.slice(0, 4).join(',')}`);
  const base = await p0.evaluate(() => { const W = window.WSE; return W.TYPES.f1.cost; });
  const a = await place(p1, 'f1'), b3 = await place(p1, 'f3'), c4 = await place(p1, 'nuclear');
  t.check('pose : coût identique à l\'interrupteur éteint (économie inchangée)', !!a && Math.abs(a.cost - d1.cost) < 1e-6, `${a && a.cost} contre ${d1 && d1.cost} (barème ${base})`);
  t.check('pose : durée visuelle par taille croissante (1×1 < 2×2 < 3×3), ≥ 20 jours pour 1 case (un jour = 0,75 s en round : ≥ 15 s)', !!a && !!b3 && !!c4 && a.sdur >= 20 && a.sdur < b3.sdur && b3.sdur < c4.sdur, [a, b3, c4].map(x => x && x.sdur).join(' < '));
  const P = await p1.evaluate(() => { const W = window.WSE; let c = null; for (let i = 0; i < W.N * W.N; i++) { const q = W.S.grid[i]; if (q && q.sd != null && q.t === 'f1') { c = q; break; } } if (!c) return null;
    const k = [c.x, c.y, c.sd, c.sdur]; W.save(); W.load(); const d = W.S.grid[k[1] * W.N + k[0]]; return { k, d: d ? [d.sd, d.sdur] : null }; });
  t.check('sauvegarde : début et durée visuels du chantier retrouvés après enregistrement et rechargement', !!P && !!P.d && P.d[0] === P.k[2] && P.d[1] === P.k[3], JSON.stringify(P));
  const E = await p1.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch, out = [], c = (() => { for (let i = 0; i < W.N * W.N; i++) { const q = S.grid[i]; if (q && q.sd != null && q.t === 'f1') return q; } })();
    const d0 = S.day; for (const p of [0.05, 0.12, 0.25, 0.5, 0.9, 0.999]) { c.sd = S.day - p * c.sdur; const s = C.siteOf(c); out.push(s ? s.st : 0); }
    c.sd = S.day - 1.2 * c.sdur; const fin = C.siteOf(c) === null; c.sd = S.day - 0.3 * c.sdur; return { out, fin, d0 }; });
  t.check('étapes : 1 à 5 dans l\'ordre selon l\'avancement 5 %, 12 %, 25 %, 50 %, 90 %, 99,9 %', E.out.join() === '1,2,3,4,5,5', E.out.join());
  t.check('étapes : à la fin du chantier le bâtiment réel est rendu (plus de site)', E.fin === true, '');
  const hqS = await place(p1, 'hq');   // siège social : seul immeuble haut du test, il porte la grue
  // Rendu : plusieurs chantiers à l'écran, grues et ouvriers dessinés, aucune erreur
  const R = await p1.evaluate(async () => { const W = window.WSE, S = W.S, C = W.ch;
    for (let i = 0; i < W.N * W.N; i++) { const q = S.grid[i]; if (q && q.sd != null) q.sd = S.day - 0.7 * q.sdur; }
    W.zoomTo(1.0, 640, 400, { x: 75, y: 68 }); C.stat.drawn = 0; C.stat.workers = 0; C.stat.cranes = 0;
    await new Promise(r => setTimeout(r, 2500)); const o = { drawn: C.stat.drawn, workers: C.stat.workers };
    let h = null, u = null; for (let i = 0; i < W.N * W.N; i++) { const q = S.grid[i]; if (q && q.sd != null) { if (q.t === 'hq') h = q; if (q.t === 'f3') u = q; } }
    o.basHq = h && C.siteOf(h).bas; o.basF3 = u && C.siteOf(u).bas; const sd = h && h.sd;
    if (h) { W.zoomTo(1.0, 640, 400, { x: h.x + 1, y: h.y + 1 }); C.stat.cranes = 0; await new Promise(r => setTimeout(r, 1500)); o.cranes = C.stat.cranes; h.sd = S.day - 2 * h.sdur; const nu = S.grid.filter(q => q && q.t === 'nuclear' && q.sd != null), nsd = nu.map(q => q.sd); nu.forEach(q => { q.sd = S.day - 2 * q.sdur; });   /* la centrale a sa propre grue : elle est terminée le temps de compter celles des usines basses */ await new Promise(r => setTimeout(r, 800)); C.stat.cranes = 0; await new Promise(r => setTimeout(r, 1200)); o.cranesBas = C.stat.cranes; h.sd = sd; nu.forEach((q, i) => { q.sd = nsd[i]; }); }
    return o; });
  t.check('rendu : sites dessinés, ouvriers animés et grue à tour (étape 4) à l\'écran', !!hqS && R.drawn > 0 && R.workers > 0 && R.cranes > 0, JSON.stringify(R));
  t.check('bâtiments bas (commerces, usines) : structure à deux niveaux, sans grue à tour ; siège social : structure à étages', R.basHq === false && R.basF3 === true && R.cranesBas === 0, JSON.stringify(R));
  // Travaux réels du promoteur : l'avancement suit works.t0 / works.due
  const W2 = await p1.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch; let c = null;
    for (let y = 54; y < 90 && !c; y++) for (let x = 60; x < 95 && !c; x++) if (!W.footprintError(x, y, 'res') && W.place(x, y, 'res')) c = S.grid[y * W.N + x];
    if (!c) return null; const sd0 = c.sd; c.works = { k: 'new', to: 1, due: S.day + 5, cost: 0, t0: S.day - 5 }; const s = C.siteOf(c); const r = { sd0, st: s && s.st, mode: s && s.mode, p: s && +s.p.toFixed(2) };
    delete c.works; return r; });
  t.check('travaux réels (logements du promoteur) : avancement = (jour − début) / (fin − début), étape 4 (le bâtiment monte) à mi-chemin', !!W2 && W2.sd0 === undefined && W2.mode === 'site' && W2.st === 4 && W2.p === 0.5, JSON.stringify(W2));
  // ---- 3. Extension de la ville
  const X = await p1.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch; for (let i = 0; i < 30; i++) W.step(); C.rebuild(); const nx = C.next(); let k = [0, 0, 0, 0, 0]; for (let i = 0; i < C.MASK.length; i++) k[C.MASK[i]]++;
    const e0 = (S.cityExt || []).length; return { nx: nx.length, k, e0, day: S.day, trucks: C.sites().length >= 0 }; });
  t.check('extension : blocs annoncés (≥ 1) avec bordures et parcelles piquetées marquées', X.nx >= 1 && X.k[3] + X.k[4] > 0, JSON.stringify(X));
  const Y = await p1.evaluate(() => { const W = window.WSE, S = W.S, C = W.ch; const n0 = (S.cityExt || []).length; S.cityExt = S.cityExt || []; const bk = C.next()[0]; if (!bk) return null;
    S.cityExt.push([bk[0], bk[1], S.day]); C.rebuild(); let k = [0, 0, 0, 0, 0]; for (let i = 0; i < C.MASK.length; i++) k[C.MASK[i]]++; S.cityExt.pop(); C.rebuild(); return { k, n0 }; });
  const AM = await p1.evaluate(async () => { const W = window.WSE, C = W.ch; C.rebuild(); const nx = C.next()[0]; if (!nx) return null; W.zoomTo(1.0, 640, 400, { x: nx[0] * 6 + 3, y: nx[1] * 6 + 3 }); for (const q of W.S.grid) if (q && q.t === 'npc' && q.cd != null) q.cd = null;   // vrais chantiers de la ville écartés : il ne doit rien rester
    await new Promise(r => setTimeout(r, 300)); C.stat.drawn = 0; await new Promise(r => setTimeout(r, 2500)); return { drawn: C.stat.drawn }; });
  t.check('extension : aucun faux chantier sur les blocs annoncés (Rémy, 31/12 : un chantier se termine toujours en bâtiment)', !!AM && AM.drawn === 0, JSON.stringify(AM));
  // ---- 4. Le vrai bâtiment monte au fil du temps, puis reste
  const PR = await p1.evaluate(async () => { const W = window.WSE, S = W.S, C = W.ch; W.setSpeed(0); const pick = t => { for (let i = 0; i < W.N * W.NY; i++) { const q = S.grid[i]; if (q && q.t === t && q.sdur) return q; } };
    const cvs = [...document.querySelectorAll('canvas')].sort((a, b) => b.width * b.height - a.width * a.height)[0], g = cvs.getContext('2d'), r = {};
    for (const t of ['f3', 'hq']) { const c = pick(t); if (!c) { r[t] = null; continue; } W.zoomTo(1.0, 640, 400, { x: c.x + 1, y: c.y + 1 }); const im = [], dt = () => new Uint8ClampedArray(g.getImageData(cvs.width / 2 - 150, cvs.height / 2 - 220, 300, 320).data);
      for (const p of [0.2, 0.4, 0.55, 0.7, 0.8, 0.95, 1.2]) { c.sd = S.day - p * c.sdur; if (!c.sdur) c.sdur = 30; await new Promise(q => setTimeout(q, 450)); im.push(dt()); }
      const E = im.slice(0, -1).map(a => { const b = im[im.length - 1]; let d = 0; for (let i = 0; i < a.length; i += 4) d += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60 ? 1 : 0; return Math.round(1000 * d / (a.length / 4)) / 10; });
      r[t] = { ecart: E, fini: C.siteOf(c) === null, libere: !c._chF }; }
    return r; });
  for (const k of ['f3', 'hq']) { const q = PR[k]; t.check('le bâtiment monte (' + k + ') : l\'image se rapproche du bâtiment fini, le chantier se termine et libère son dessin', !!q && q.fini && q.libere && q.ecart[5] < q.ecart[1] && q.ecart[4] < q.ecart[0], JSON.stringify(q)); }
  t.check('extension : un bloc ouvert ce jour montre voirie en pose (1) et parcelles piquetées (2)', !!Y && Y.k[1] + Y.k[2] > 0, JSON.stringify(Y));
  await p1.evaluate(() => window.WSE.zoomTo(0.9, 640, 400, { x: 9, y: 27 })); await p1.waitForTimeout(1500);
  t.check('chantiers : aucune erreur de page (rendu, extension, pose)', p1.errs.length === 0, p1.errs.slice(0, 3).join(' ; '));
  await p0.context().close(); await p1.context().close();
};
