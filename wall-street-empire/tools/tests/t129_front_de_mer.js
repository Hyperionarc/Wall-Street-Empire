// Responsable Front de mer de luxe (demande de Rémy) : « vis-à-vis de la marina, quelque chose de type Ibiza, Saint-Tropez, Saint-Raphaël : des boutiques de luxe,
// une zone à forte intensité commerciale, et donc là où il est intéressant d'avoir la possibilité de construire ».
// Vérifie : le quartier existe dans une nouvelle partie (quai piéton, lots libres, commerces de la ville, rue de desserte) ; la fréquentation des lots du quai dépasse celle
// d'un lot comparable éloigné et monte avec le remplissage de la marina ; une maison de luxe y rapporte plus qu'ailleurs ; le terrain y coûte plus cher ; survol et fiche
// de la marina ; aucune voiture sur le quai piéton ; sauvegarde et rechargement intacts ; ancienne sauvegarde relue sans quartier ; 0 erreur de page.
// Marina et plage : le lot (75, 20) porte désormais la 2e case de l'Hôtel du Port ; le lot de quai mesuré est (75, 18).
exports.name = 'Front de mer de luxe : quai, lots, pôle nautique, clientèle aisée';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 2000 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  const a = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, F = W.fdm, o = {}; S.noEv = true;
    const npc = [], free = []; F.FDM_LOTS.forEach(([x, y]) => { const c = S.grid[y * N + x]; if (c && c.t === 'npc' && c.k === 'fdm') npc.push(F.kind(c)); else if (!c && !W.footprintError(x, y, 'slux')) free.push([x, y]); });
    o.q = { v: S.fdmV, on: F.FDM.on, prom: F.FDM_PROM.every(([x, y]) => !S.grid[y * N + x] && /promenade/.test(W.footprintError(x, y, 's1') || '')), npc, free: free.length, street: [18, 19, 20, 21, 22].every(y => S.grid[y * N + 74] && S.grid[y * N + 74].t === 'road') };
    for (let d = 0; d < 30; d++) W.step();
    // lot comparable éloigné : même distance de la ville, campagne libre, loin de toute marina
    let far = null; for (let y = 30; y < 40 && !far; y++) for (let x = 72; x < 80; x++) if (!S.grid[y * N + x] && !S.dep[y * N + x] && W.ZONE[y * N + x] === 0 && F.pole(x, y) < 0.02 && !W.footprintError(x, y, 'slux')) { far = [x, y]; break; }
    o.far = far;
    const tr = (x, y) => +W.landPrice(x, y, 'com');
    o.t0 = { quai: F.trf(75, 18), back: F.trf(73, 20), far: F.trf(far[0], far[1]) };
    o.land = { quai: tr(75, 18), back: tr(73, 20), far: tr(far[0], far[1]) };
    o.lab = W.mapLabel(75, 18); o.labP = W.mapLabel(76, 20);
    o.V = F.V();
    // une maison de luxe sur le quai, une sur le lot éloigné
    o.place = [W.place(75, 18, 'slux'), W.place(far[0], far[1], 'slux')];
    const A = S.grid[18 * N + 75], B = S.grid[far[1] * N + far[0]]; let ra = 0, rb = 0, ua = 0, ub = 0;
    for (let d = 0; d < 40; d++) { W.step(); if (d >= 15) { ra += A._rev; rb += B._rev; ua += A._sold; ub += B._sold; } }
    o.rev = { quai: ra, far: rb, uq: ua, uf: ub, mk: F.mk(A, 'lux'), mkB: F.mk(A, 'basic') };
    // remplissage de la marina : la flotte de plaisance de la région s'effondre (moins de bateaux) -> marina moins pleine -> pôle plus faible
    o.fill0 = { occ: S.nav.tm.occ, p: S.fdmP.t, trf: F.trf(75, 18) };
    const pf0 = S.nav.pf; for (let d = 0; d < 60; d++) { S.nav.pf = Math.max(1, pf0 * 0.12); W.step(); }
    o.fill1 = { occ: S.nav.tm.occ, p: S.fdmP.t, trf: F.trf(75, 18), land: tr(75, 18) };
    S.nav.pf = pf0; for (let d = 0; d < 60; d++) W.step(); o.fill2 = { occ: S.nav.tm.occ, p: S.fdmP.t, trf: F.trf(75, 18) };
    // ton port de plaisance ailleurs sur la côte : même logique, à plus petite échelle
    let mar = null; for (let y = 2; y < 12 && !mar; y++) for (let x = 80; x < 92; x++) if (!W.footprintError(x, y, 'marina')) { mar = [x, y]; break; }
    o.mar = mar && W.place(mar[0], mar[1], 'marina'); if (o.mar) { for (let d = 0; d < 25; d++) W.step(); const M = S.grid[mar[1] * N + mar[0]]; o.marP = { near: Math.max(F.pole(mar[0] - 1, mar[1]), F.pole(mar[0], mar[1] + 2), F.pole(mar[0] - 1, mar[1] + 1)), src: F.src().length, card: F.card(M) }; }
    // aucune voiture sur le quai piéton (voitures en circulation pendant 400 images)
    let onProm = 0; for (let i = 0; i < 400; i++) { W.traffic.update(0.05); W.traffic.cars().forEach(c => { [[c.x, c.y], [c.nx, c.ny]].forEach(([x, y]) => { if (x != null && F.FDM_C[Math.round(y) * N + Math.round(x)] === 1) onProm++; }); }); }
    o.cars = { n: W.traffic.cars().length, onProm };
    // cycle : dépenses des visiteurs très sensibles à la récession (luxe), biens de base sans prime
    { const ph0 = S.macro.phase; let rec = ph0, exp = ph0, lo = 9, hi = -9; for (let i = 0; i < 400; i++) { S.macro.phase = ph0 + i * 0.02; const c = W.nav.cyc(); if (c.dv < lo) { lo = c.dv; rec = S.macro.phase; } if (c.dv > hi) { hi = c.dv; exp = S.macro.phase; } }
      S.macro.phase = exp; W.step(); const se = F.V().sp; S.macro.phase = rec; W.step(); const sr = F.V().sp; S.macro.phase = ph0; o.cyc = { exp: Math.round(se), rec: Math.round(sr) }; }
    o.scan = window.T.scan().slice(0, 5);
    W.save(); o.sv = { v: S.fdmV, p: +S.fdmP.t.toFixed(4), day: S.day, npc: npc.length, lux: !!(S.grid[18 * N + 75] && S.grid[18 * N + 75].t === 'slux') };
    return o;
  });
  t.info(JSON.stringify({ q: a.q, far: a.far, t0: a.t0, land: a.land, rev: a.rev, fill0: a.fill0, fill1: a.fill1, fill2: a.fill2, V: a.V, marP: a.marP && { near: a.marP.near, src: a.marP.src }, cars: a.cars }).slice(0, 1600));
  t.check('nouvelle partie : quartier du front de mer (quai piéton public, rue de desserte, commerces de la ville sur une partie des lots, lots libres pour le joueur)',
    a.q.v === 1 && a.q.on === 1 && a.q.prom && a.q.street && a.q.npc.length >= 5 && ['hotel', 'club', 'cafe'].every(k => a.q.npc.includes(k)) && a.q.free >= 8, JSON.stringify(a.q));
  t.check('fréquentation : lot du quai nettement plus fréquenté qu\'un lot comparable éloigné (et la rue derrière entre les deux)', a.t0.quai > 0.5 && a.t0.quai > a.t0.back && a.t0.back > a.t0.far + 0.2, JSON.stringify(a.t0));
  t.check('la fréquentation monte et descend avec le remplissage de la marina (flotte de la région)', a.fill1.occ < a.fill0.occ && a.fill1.trf < a.fill0.trf - 0.1 && a.fill2.trf > a.fill1.trf + 0.1, `${JSON.stringify(a.fill0)} → ${JSON.stringify(a.fill1)} → ${JSON.stringify(a.fill2)}`);
  t.check('une maison de luxe sur le quai rapporte plus qu\'ailleurs (clientèle et panier moyen ; biens de base sans prime)', a.place.every(Boolean) && a.rev.quai > 2 * a.rev.far && a.rev.uq > a.rev.uf && a.rev.mk > 1.05 && a.rev.mkB === 1, `${Math.round(a.rev.quai)} $ contre ${Math.round(a.rev.far)} $ · prime ×${a.rev.mk.toFixed(3)}`);
  t.check('le terrain du quai coûte plus cher (valeur de marché du sol commercial), et baisse quand la marina se vide', a.land.quai > 3 * a.land.far && a.land.back > a.land.far, JSON.stringify(a.land) + ' · marina vide ' + a.fill1.land);
  t.check('survol d\'un lot : « Front de mer · fréquentation X · loyer de marché Y » ; quai : promenade', /^Front de mer · fréquentation \d+\/100 · loyer de marché .+\/mois/.test(a.lab.t) && /Quai/.test(a.labP.t), a.lab.t + ' | ' + a.labP.t);
  t.check('clientèle de passage (bateaux, visiteurs) : dépenses positives venues de l\'extérieur', a.V && a.V.sp > 0 && a.V.boats > 0, JSON.stringify(a.V));
  t.check('ton port de plaisance ailleurs crée son propre pôle (plus petit) et sa fiche montre le front de mer', !!a.mar && a.marP.near > 0.05 && a.marP.src >= 2 && /Front de mer/.test(a.marP.card), JSON.stringify(a.marP && { near: a.marP.near, src: a.marP.src }));
  t.check('cycle : les dépenses des visiteurs du quai chutent fortement en récession', a.cyc.rec < 0.5 * a.cyc.exp, JSON.stringify(a.cyc));
  t.check('aucune voiture sur le quai piéton', a.cars.onProm === 0, JSON.stringify(a.cars));
  t.check('aucune valeur non finie dans l\'état', !a.scan.length, a.scan.join(' '));
  const p2 = await pg.context().newPage(); p2.errs = []; p2.on('pageerror', x => p2.errs.push(x.message)); await p2.goto(L.URL); await p2.waitForTimeout(1800);
  const re = await p2.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, F = W.fdm; W.setSpeed(0); let npc = 0; F.FDM_LOTS.forEach(([x, y]) => { const c = S.grid[y * N + x]; if (c && c.t === 'npc' && c.k === 'fdm') npc++; });
    const o = { v: S.fdmV, on: F.FDM.on, p: S.fdmP && +S.fdmP.t.toFixed(4), day: S.day, npc, lux: !!(S.grid[18 * N + 75] && S.grid[18 * N + 75].t === 'slux') }; for (let d = 0; d < 3; d++) W.step(); o.ok = true; return o; });
  t.check('sauvegarde wse-city-v8 : quartier, commerces, pôle lissé et ta boutique relus à l\'identique', re.v === 1 && re.on === 1 && re.p === a.sv.p && re.npc === a.sv.npc && re.lux && Math.abs(re.day - a.sv.day) <= 1 && re.ok, `avant ${JSON.stringify(a.sv)} après ${JSON.stringify(re)}`);
  await p2.evaluate(() => { const k = 'wse-city-v8', d = JSON.parse(localStorage.getItem(k)); delete d.fdmV; delete d.fdmP; d.cty = (d.cty || []).filter(q => q[2] !== 'fdm'); localStorage.setItem(k, JSON.stringify(d)); });
  const p3 = await pg.context().newPage(); p3.errs = []; p3.on('pageerror', x => p3.errs.push(x.message)); await p3.goto(L.URL); await p3.waitForTimeout(1800);
  const old = await p3.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, F = W.fdm; W.setSpeed(0); const o = { v: S.fdmV || 0, on: F.FDM.on, prom: F.FDM_C.reduce((s, v) => s + v, 0), street: !!(S.grid[20 * N + 74] && S.grid[20 * N + 74].t === 'road'), bay: S.bay }; for (let d = 0; d < 3; d++) W.step(); o.ok = true; return o; });
  // Marina et plage (Rémy : « c'est un bac à sable ») : une ancienne partie reçoit désormais le quartier au chargement (quai, rue, lots, plage : mpOpen, docs/journal/marina_plage.md)
  t.check('ancienne sauvegarde (sans le champ fdmV) : rechargée avec le quartier du front de mer ajouté (quai, rue, lots), la partie continue', old.v === 1 && old.on === 1 && old.prom > 0 && old.street && old.ok, JSON.stringify(old));
  t.check('0 erreur de page', pg.errs.length === 0 && p2.errs.length === 0 && p3.errs.length === 0, pg.errs.concat(p2.errs, p3.errs).slice(0, 3).join(' ; '));
  await pg.context().close();
};
