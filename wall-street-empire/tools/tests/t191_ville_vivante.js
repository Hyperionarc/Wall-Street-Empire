// Ville vivante (?vie=1, éteint par défaut) : piétons sur les trottoirs, voitures garées sur les lots libres, feux qui arrêtent la circulation, bancs et corbeilles.
// Ce test vérifie, sur toute la carte et sur 2 minutes de jeu simulées (WSE.vie.tick : mêmes mises à jour que l'image, sans dessin) :
//  1. interrupteur éteint : aucun piéton, aucune image de humains_v2 demandée au réseau, aucune voiture garée dessinée, feux inchangés (phase statique du terrain) ;
//  2. interrupteur allumé : nombre de piétons non nul et JAMAIS au-dessus du plafond ; aucun piéton hors trottoir (bande 0,05-0,25 ou 0,75-0,95 de la case, perpendiculairement à la rue) ni hors d'une case de route ;
//     un piéton ne traverse que si les voitures de la rue traversée ont rouge ; aucun piéton sous une voiture ; aucune voiture au carrefour au-delà de 2 s de rouge ;
//  3. voitures garées : toutes sur un lot libre de la ville, dans la case, contre une rue droite, sans chevauchement entre elles ; une case construite perd ses voitures ;
//  4. bancs et corbeilles : sur un trottoir de rue droite, jamais sur la chaussée ni dans la voie ; 5. déterminisme (même ville, même graine : mêmes positions) ;
//  6. le sol de l'économie n'est pas touché (trésorerie et jour identiques avec et sans l'interrupteur après le même nombre de pas).
exports.name = 'Ville vivante ?vie=1 : piétons, voitures garées, feux, mobilier (interrupteur éteint = rien)';
const START = `(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(1); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); })()`;
// Page « gelée » : la boucle d'affichage (requestAnimationFrame) est retenue dès le chargement, seul WSE.vie.tick fait avancer la simulation, avec une graine remise à zéro ; l'état ne dépend ni de la vitesse de la machine ni de sa charge (les mesures de simulation y sont exactement reproductibles)
const HOLD = `(() => { const r = window.requestAnimationFrame.bind(window); window.__hold = true; window.requestAnimationFrame = f => window.__hold ? (window.__q = f, 0) : r(f); })()`;
const RESET = `(() => { const V = window.WSE.vie; V.cars().length = 0; V.rebuild(); V.S.rs = 0x9e3779b9; V.S.t = 0; V.S.fr = 0; V.S.target = 0; V.S.view = null; })()`;
async function frozen(L, query) { const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }); await ctx.addInitScript(HOLD); const p = await L.newPage({ ctx, wait: 2500, query }); await p.evaluate(START); await p.waitForTimeout(300); await p.evaluate(RESET); return p; }
exports.run = async (t, L) => {
  // ---------- 1. interrupteur éteint
  const pg0 = await L.newPage({ wait: 2500, w: 1280, h: 800, query: 'rendu=ancien' }); const req0 = [];   /* ?rendu=aaa (défaut) allume la vie ; l'état éteint = ?rendu=ancien (ou ?vie=0) */ pg0.on('request', r => { if (/humains_v2/.test(r.url())) req0.push(r.url()); });
  await pg0.evaluate(START); await pg0.waitForTimeout(3500);
  const off = await pg0.evaluate(() => { const V = window.WSE.vie; return { on: V.on, peds: V.S.peds.length, drawn: V.S.drawn, parked: V.S.parked, lit: V.S.lit.size, t: V.S.t }; });
  t.check('interrupteur éteint : aucun piéton, rien de dessiné, aucun feu géré, horloge des feux à 0', !off.on && off.peds === 0 && off.drawn === 0 && off.parked === 0 && off.lit === 0 && off.t === 0, JSON.stringify(off));
  t.check('interrupteur éteint : aucune image de humains_v2 demandée', req0.length === 0, req0.slice(0, 2).join(' '));
  const ph0 = await pg0.evaluate(() => { const W = window.WSE, N = W.N; let n = 0, ok = 0; for (let y = 0; y < N; y++) for (let x = 0; x < window.WSE.GX1; x++) { const p = W.ter.furnPlan(x, y); p.forEach(f => { if (f.k === 'light') { n++; if (f.ph === 0 || f.ph === 2) ok++; } }); } return { n, ok }; });
  t.check('interrupteur éteint : les 4 feux de chaque carrefour gardent leur phase statique du terrain (0 ou 2)', ph0.n > 100 && ph0.ok === ph0.n, JSON.stringify(ph0));
  const SIM = () => { const W = window.WSE; W.setSpeed(0); const c0 = W.S.cash, d0 = W.S.day; for (let i = 0; i < 40; i++) W.step(); return { dcash: Math.round(W.S.cash - c0), dday: W.S.day - d0 }; };
  const sim0 = await pg0.evaluate(SIM);
  await pg0.context().close();

  // ---------- 2. interrupteur allumé
  const pg = await L.newPage({ wait: 2500, w: 1280, h: 800, query: 'vie=1' }); const req = []; pg.on('request', r => { if (/humains_v2/.test(r.url())) req.push(r.url()); });
  await pg.evaluate(START); await pg.waitForTimeout(3500);
  const pf = await frozen(L, 'vie=1');   // toute la simulation mesurée ici tourne sur la page gelée
  const r = await pf.evaluate(() => {
    const W = window.WSE, V = W.vie, I = V.S, N = W.N, { isRoad, roadMask } = W.ter, CAP = V.cap;
    const LC = V.VIE_LC, band = v => v >= 0.05 && v <= 0.25 || v >= 0.75 && v <= 0.95, out = { on: V.on, cap: CAP, maxN: 0, minN: 1e9, offWalk: 0, offEx: [], crossRed: 0, crossBad: 0, crossEx: [], crossN: 0, underCar: 0, underEx: [], zebraStop: 0, zebraEx: [], obHit: 0, obEx: [], runRed: 0, runEx: [], stopRed: 0, lateClear: 0, lateEx: [], tests: 0, excur: 0, walkPlz: 0, sit: 0, idle: 0, sitBn: new Set(), parkHit: 0, parkEx: [],  occ: 0, occEx: [], looks: new Set(), clone: 0 };
    const prevT = new WeakMap(), prevE = new WeakMap(), stillT = new WeakMap(); let PLZ = new Set(V.plaza()); const PK = V.parkSlots();
    for (let k = 0; k < 480; k++) {   // 120 s de jeu, un relevé tous les 0,25 s
      V.tick(0.25, 0.05); out.tests++; PLZ = new Set(V.plaza());   // l'ensemble des places est relu à chaque relevé : la ville peut raser et rebâtir un lot pendant la mesure
      const n = I.peds.length; out.maxN = Math.max(out.maxN, n); if (k > 40) out.minN = Math.min(out.minN, n);
      if (k % 8 === 0) { const L = I.peds; for (const p of L) out.looks.add(p.pi + ':' + p.tv); for (let a = 0; a < L.length; a++) for (let b = a + 1; b < L.length; b++) if (L[a].pi === L[b].pi && L[a].tv === L[b].tv && Math.abs(L[a].x - L[b].x) < 0.2 && Math.abs(L[a].y - L[b].y) < 0.2 && L[a].hx * L[b].hx + L[a].hy * L[b].hy > 0.5 && L[a].st === 'walk' && L[b].st === 'walk') out.clone++; }
      const cp = []; for (const c of V.cars()) { if (c.off != null) continue; const g = V.geom(c), o = 0; cp.push([g.px, g.py, c, g.hd]); }
      for (const p of I.peds) {
        if (p.st !== 'sit' && p.al > 0.3) { const OB = V.obs(), ox0 = Math.floor(p.x), oy0 = Math.floor(p.y); for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const Lb = OB.get((oy0 + dy) * N + ox0 + dx); if (!Lb) continue; for (const o of Lb) { if (p.bn && Math.abs(o.wx - p.bn.wx) < 0.01 && Math.abs(o.wy - p.bn.wy) < 0.01) continue; if (Math.abs(p.x - o.wx) < o.hx + V.OBC - 0.015 && Math.abs(p.y - o.wy) < o.hy + V.OBC - 0.015) { out.obHit++; if (out.obEx.length < 4) out.obEx.push([+p.x.toFixed(3), +p.y.toFixed(3), p.st, o.k, +o.wx.toFixed(2), +o.wy.toFixed(2)]); } } } }   // emprise du mobilier (banc, corbeille, tronc, lampadaire, abribus) agrandie de 0,035 case : personne dedans, sauf assis sur son banc
        const cx = Math.floor(p.x), cy = Math.floor(p.y), fx = p.x - cx, fy = p.y - cy; let ok = isRoad(cx, cy);
        if (ok) { const m = roadMask(cx, cy); ok = m === 3 ? band(fy) : m === 12 ? band(fx) : band(fx) || band(fy); }
        if (p.lat > 0 && !ok) ok = isRoad(cx, cy) ? true : PLZ.has(cy * N + cx) && p.lat <= 0.95;   // excursion : porte (reste dans la bande) ou place piétonne libre
        if (!ok && (p.st === 'go' || p.st === 'ret' || p.st === 'sit' || p.st === 'idle')) { ok = isRoad(cx, cy) || (PLZ.has(cy * N + cx) && !W.S.grid[cy * N + cx]); out.walkPlz++; if (p.st === 'sit') { const b = p.bn; if (!b || Math.hypot(b.wx - p.x, b.wy - p.y) > 0.05) { ok = false; } } }   // traversée de la place / assis : sur une case de place libre (ou le trottoir pour un banc de rue), un assis est sur son banc
        if (!ok && (p.st === 'go' || p.st === 'ret' || p.st === 'idle' || p.st === 'sit')) { for (const [ex, ey] of [[0.04, 0], [-0.04, 0], [0, 0.04], [0, -0.04]]) { const ax = Math.floor(p.x + ex), ay = Math.floor(p.y + ey); if (isRoad(ax, ay) || (PLZ.has(ay * N + ax) && !W.S.grid[ay * N + ax])) ok = true; } }   // tolérance de 0,04 case (0,4 m) : frôlement d'un coin de case à l'arrivée sur la place
        if (!ok) { out.offWalk++; if (out.offEx.length < 4) out.offEx.push([+p.x.toFixed(2), +p.y.toFixed(2), p.st, +p.lat.toFixed(2), p.P0 && p.P0.map(v => +v.toFixed(2)), p.T && p.T.map(v => +v.toFixed(2)), p.e, p.bn ? 'bn' : '', [-1, 0, 1].map(b => [-1, 0, 1].map(a => { const k = (cy + b) * N + cx + a; return isRoad(cx + a, cy + b) ? 'R' : PLZ.has(k) ? (W.S.grid[k] ? 'P!' : 'P') : W.S.grid[k] ? 'B' : V.plaza().includes(k) ? 'p?' : PK.some(q => q.cell === k) ? 'K' : '.'; }).join(' '))]); }
        if (p.cross) { const e = I.edges[p.e]; out.crossN++; const ph = V.phase(e.jx, e.jy, e.ax, I.t); if (ph !== 0) { out.crossBad++; if (out.crossEx.length < 4) out.crossEx.push([e.jx, e.jy, e.ax, ph]); } else out.crossRed++; }
        if (p.st === 'out' || p.st === 'stay' || p.st === 'back' || p.st === 'in' || p.st === 'go' || p.st === 'ret' || p.st === 'idle' || p.st === 'sit') out.excur++; if (p.st === 'sit') { out.sit++; out.sitBn.add(p.bn && p.bn.wx + ',' + p.bn.wy); } if (p.st === 'idle') out.idle++;
        if (p.al > 0.5 && PK.length) for (const b of PK) { const dx = p.x - b.u, dy = p.y - b.v, l = dx * Math.cos(b.hd) + dy * Math.sin(b.hd), w = -dx * Math.sin(b.hd) + dy * Math.cos(b.hd); if (Math.abs(l) < b.len / 2 + 0.02 && Math.abs(w) < 0.09 + 0.02 && !W.S.grid[b.cell]) { out.parkHit++; if (out.parkEx.length < 4) out.parkEx.push([+p.x.toFixed(2), +p.y.toFixed(2), p.st]); } }   // aucun piéton dans l'emprise d'une voiture garée
        if (p.al > 0.9) { let oc = false; for (let i = 1; i <= 42 && !oc; i++) { const t = i * 0.04; { const gx = Math.floor(p.x + t), gy = Math.floor(p.y + t), rc = gx >= 0 && gy >= 0 && gx < window.WSE.GX1 && gy < N ? W.S.grid[gy * N + gx] : null; if (rc && !['road', 'pylon', 'cable', 'pipeline'].includes(rc.t)) { if (rc.t === 'npc' && rc.k === 'mon' && rc.m === 'mall') { const MP = V.mallPos(), H = MP ? V.mallH(p.x + t - MP.x, p.y + t - MP.y) : 0; if (H && t <= H / 66) oc = true; } else oc = true; } } }  if (oc) { out.occ++; if (out.occEx.length < 4) out.occEx.push([+p.x.toFixed(2), +p.y.toFixed(2), +p.al.toFixed(2)]); } }
        const q = V.iso(p.x, p.y); if ((p.cf == null ? 1 : p.cf) >= 0.3) for (const [px, py, c, hd] of cp) { if (Math.abs(px - q.x) > 40 || Math.abs(py - q.y) > 40) continue; const m = V.toMap(q.x - px, q.y - py), al = m[0] * Math.cos(hd) + m[1] * Math.sin(hd), la = -m[0] * Math.sin(hd) + m[1] * Math.cos(hd); if (Math.abs(al) < ((c.len || 0.45) / 2 - 0.02) && Math.abs(la) < 0.07) { out.underCar++; if (out.underEx.length < 4) out.underEx.push([+p.x.toFixed(2), +p.y.toFixed(2)]); } }
      }
      // feux : voitures arrêtées avant la ligne au rouge ; voitures qui ont passé la ligne alors que le rouge dure depuis plus de 4 s
      let stop = 0; for (const c of V.cars()) { if (c.off != null || c.x === c.nx && c.y === c.ny) continue; const J = I.lit.get(c.ny * N + c.nx); if (!J) continue; const ax = c.nx !== c.x ? 'u' : 'v', s = V.sOf(J.x, J.y, ax, I.t), line = 1 - 0.31 - (c.len || 0.45) / 2 - V.backOf(c), ek = c.x + ',' + c.y + ',' + c.nx + ',' + c.ny, pr = prevE.get(c) === ek ? prevT.get(c) : undefined;   // même tronçon d'une relève à l'autre (pas de saut dû à un changement de tronçon)
        if (pr != null && pr <= line + 0.02 && c.t > line + 0.02 && s >= LC.G + 0.5) { out.runRed++; if (out.runEx.length < 4) out.runEx.push([J.x, J.y, ax, +pr.toFixed(2), +c.t.toFixed(2), +s.toFixed(1)]); }   // franchit la ligne d'arrêt plus d'une demi-seconde après la fin du vert
        prevT.set(c, c.t); prevE.set(c, ek); if (s >= LC.G + LC.A && c.t > 0.2 && c.t < 0.4) stop++; }
      for (const c of V.cars()) { if (c.off != null) continue; const pe = stillT.get(c), key = c.x + ',' + c.y + ',' + c.nx + ',' + c.ny;   // ÉVÉNEMENT = une voiture qui s'immobilise plus de 1,5 s (relevés de 0,25 s) avec sa carrosserie sur les bandes du passage d'arrivée d'un carrefour à feux ; un seul événement par arrêt ; les 20 premières secondes (mise en place des voitures par le jeu de base) ne comptent pas
        if (pe && pe.key === key && Math.abs(c.t - pe.t) < 0.003) pe.s += 0.25; else stillT.set(c, { key, t: c.t, s: 0, done: 0 });
        const q = stillT.get(c); if (q.s >= 1.5 && !q.done) { const hl = (c.len || 0.45) / 2, lo = c.t - hl, hi = c.t + hl, b = I.lit.get(c.ny * N + c.nx); if (b && hi > 0.5 && lo < 0.58) { q.done = 1; if (k >= 80) { out.zebraStop++; if (out.zebraEx.length < 3) out.zebraEx.push([c.x, c.y, c.nx, c.ny, +c.t.toFixed(2), +hl.toFixed(2), c.vm && c.vm[0], c.q]); } } } }
      out.stopRed = Math.max(out.stopRed, stop);
    }
    out.looks = out.looks.size; out.sitBn = out.sitBn.size; return out;
  });
  t.check('piétons : au moins 20 en permanence, jamais plus que le plafond', r.on && r.minN >= 20 && r.maxN <= r.cap, `min ${r.minN}, max ${r.maxN}, plafond ${r.cap}`);
  t.check('aucun piéton hors trottoir ni hors d\'une case de route (bande 0,05-0,25 / 0,75-0,95), sur 480 relevés (tolérance de 0,04 case au coin d\'une case de place)', r.offWalk === 0, `${r.offWalk} ${JSON.stringify(r.offEx)}`);
  t.check('traversées : des piétons traversent, et toujours quand les voitures de la rue traversée ont rouge', r.crossN > 50 && r.crossBad === 0, `${r.crossN} relevés en traversée, ${r.crossBad} hors rouge ${JSON.stringify(r.crossEx)}`);
  t.check('aucun piéton dont le pied est caché par un bâtiment (tolérance 2 relevés sur 86 000 : frôlement d\'un coin de case ; test indépendant, pas de 0,04 case jusqu\'à 1,7 case devant lui ; le jeu échantillonne tous les 0,025)', r.occ <= 2, `${r.occ} ${JSON.stringify(r.occEx)}`);
  t.check('piétons : plus de 30 silhouettes x teintes différentes, pas de clones qui MARCHENT côte à côte dans le même sens (moins de 0,2 case ; deux inconnus identiques qui se croisent en sens inverse ne comptent pas)', r.looks > 30 && r.clone <= 8, `${r.looks} apparences, ${r.clone} paires de clones voisins`);
  t.check('piétons : ils vont aux portes et sur les places piétonnes (excursions hors de la voie de marche observées)', r.excur > 20, String(r.excur));
  t.check('aucun piéton (visible à plus de 30 %) dans l\'emprise d\'une voiture en circulation, garde de 0,02 case au-delà du gabarit', r.underCar === 0, `${r.underCar} ${JSON.stringify(r.underEx)}`);
  t.check('aucun piéton dans l\'emprise d\'une voiture garée', r.parkHit === 0, `${r.parkHit} ${JSON.stringify(r.parkEx)}`);
  t.check('places piétonnes : des piétons les traversent et s\'y arrêtent (idle), d\'autres sont assis sur au moins 4 bancs différents, chacun sur son banc (à 0,05 case)', r.walkPlz > 200 && r.idle > 100 && r.sit > 100 && r.sitBn >= 4, `traversée ${r.walkPlz}, arrêtés ${r.idle}, assis ${r.sit}, bancs ${r.sitBn}`);
  t.check('feux : des voitures attendent au rouge devant des carrefours à feux (au moins 3 en même temps)', r.stopRed >= 3, `max ${r.stopRed} voitures arrêtées au rouge`);
  t.check('feux : aucun ÉVÉNEMENT « voiture immobilisée plus de 1,5 s sur les bandes du passage piéton d\'arrivée d\'un carrefour à feux » (tous rangs de file, simulation à graine fixe, horloge du jeu gelée ; seuil 0 ; les 20 premières secondes de mise en place ne comptent pas)', r.zebraStop === 0, `${r.zebraStop} événements ${JSON.stringify(r.zebraEx)}`);
  const wh = await pg.evaluate(() => { const V = window.WSE.vie, o = V.vehWhite(), cs = V.cars(); let wu = 0; for (const c of cs) if (c.vm && c.vm[1] === 'blanc' && ['pickup', 'camionnette', 'fourgon', 'camion'].includes(c.vm[0])) wu++; return { o, wu, n: cs.length }; });
  t.check('véhicules blancs : plus de blanc pur (aucun pixel de peinture blanche au-dessus de 241 sur 255 dans l\'atlas retouché) et aucun utilitaire (pickup, camionnette, fourgon, camion) blanc en circulation', wh.o && wh.o.n > 10000 && wh.o.max <= 241 && wh.o.hi === 0 && wh.wu === 0, JSON.stringify(wh));
  t.check('mobilier : aucun piéton (hors assis sur son banc) dans l\'emprise d\'un banc, d\'une corbeille, d\'un tronc d\'arbre, d\'un lampadaire ou d\'un abribus (emprise + 0,035 case), sur 480 relevés', r.obHit === 0, `${r.obHit} ${JSON.stringify(r.obEx)}`);
  t.check('feux : aucune voiture ne franchit la ligne d\'arrêt plus d\'une demi-seconde après la fin du vert de son axe', r.runRed === 0, `${r.runRed} ${JSON.stringify(r.runEx)}`);
  await pg.waitForTimeout(1500);
  t.check('humains_v2 : les images des piétons sont demandées à la demande (et seulement avec ?vie=1)', req.length > 0, req.length + ' demandes');
  const sim1 = await pg.evaluate(SIM);
  t.check('la simulation économique n\'est pas touchée : même variation de trésorerie et de jours sur 40 pas avec et sans l\'interrupteur', sim0.dday === sim1.dday && sim0.dcash === sim1.dcash, `sans ${JSON.stringify(sim0)} / avec ${JSON.stringify(sim1)}`);

  // ---------- 3. voitures garées : places marquées en épi le long du bord de trottoir
  const pk = await pg.evaluate(() => {
    const W = window.WSE, V = W.vie, S = W.S, N = W.N, { isRoad, roadMask, ZONE, special } = W.ter, sl = V.parkSlots(); let bad = [], ov = 0, white = 0; const models = {}, clones = [];
    sl.forEach(q => { const x = q.cell % N, y = Math.floor(q.cell / N), hl = q.len / 2, perp = q.dy ? Math.abs(q.v - y - (q.dy < 0 ? 0 : 1)) : Math.abs(q.u - x - (q.dx < 0 ? 0 : 1));   // distance du centre au bord de trottoir
      const nose = Math.abs(Math.cos(q.hd - Math.atan2(q.dy, q.dx))) > 0.99, along = q.dy ? q.u - x : q.v - y;   // dans l'axe perpendiculaire à la rue
      const adj = isRoad(x + q.dx, y + q.dy) && roadMask(x + q.dx, y + q.dy) === (q.dy ? 3 : 12);
      if (!(ZONE[q.cell] === 1 && !isRoad(x, y) && !special(x, y) && adj && nose && perp - hl >= 0.04 && perp + hl <= 0.52 && along >= 0.06 && along <= 0.94)) bad.push([x, y, +perp.toFixed(2), +along.toFixed(2)]);
      models[q.m] = (models[q.m] || 0) + 1; if (q.t === 'blanc') white++; });
    for (let i = 0; i < sl.length; i++) for (let j = i + 1; j < sl.length; j++) { const a = sl[i], b = sl[j], d = Math.hypot(a.u - b.u, a.v - b.v); if (d < 0.3) ov++; if (a.m === b.m && a.t === b.t && d < 1.3) clones.push([a.cell, b.cell]); }
    const fr = sl.filter(q => !S.grid[q.cell]), cell = fr.length ? fr[Math.floor(fr.length / 2)].cell : -1;
    return { n: sl.length, nFree: fr.length, bad: bad.slice(0, 4), nBad: bad.length, ov, models, white: white / Math.max(1, sl.length), clones: clones.length, cells: V.parkCells().length, cell, cx: cell % N, cy: window.WSE.iY(cell), nCell: sl.filter(q => q.cell === cell).length };
  });
  t.check('voitures garées : en épi dans des places marquées contre le bord de trottoir (jamais sur le parvis, ni hors de la case)', pk.n > 100 && pk.nBad === 0, `${pk.n} voitures dans ${pk.cells} cases ; ${pk.nBad} hors règle ${JSON.stringify(pk.bad)}`);
  t.check('voitures garées : deux voitures sont toujours à au moins 0,3 case l’une de l’autre (une par place de 0,33, avec de l’air entre les carrosseries)', pk.ov === 0, String(pk.ov));
  t.check('voitures garées : au moins 7 gabarits différents, blanc au plus 20 %, aucun clone (même modèle et même teinte) à moins de 1,3 case', Object.keys(pk.models).length >= 7 && pk.white <= 0.2 && pk.clones === 0, `${JSON.stringify(pk.models)} ; blanc ${(pk.white * 100).toFixed(1)} % ; ${pk.clones} clones voisins`);
  // une case construite perd ses voitures : on pose sur un lot la référence d'un bâtiment existant (case occupée) et on compte les voitures garées dessinées avant / après
  await pg.evaluate(({ x, y }) => { const W = window.WSE; W.setSpeed(0); W.zoomTo(1.3, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { x: pk.cx, y: pk.cy }); await pg.waitForTimeout(1500);
  const dr = await pg.evaluate(async ({ cell }) => { const W = window.WSE, S = W.S, V = W.vie.S, wait = () => new Promise(r => setTimeout(r, 1800)); await wait(); const a = V.parked, g0 = S.grid[cell]; const ref = S.grid.find(c => c && c.t === 'npc') || S.grid.find(c => c && c.t !== 'road'); S.grid[cell] = ref; await wait(); const b = V.parked; S.grid[cell] = g0; await wait(); const c = V.parked; return { a, b, c, hadRef: !!ref }; }, { cell: pk.cell });
  t.check('voitures garées : la case qui reçoit un bâtiment perd ses voitures, et les retrouve si elle se libère', dr.hadRef && dr.a - dr.b >= pk.nCell && dr.a - dr.b <= pk.nCell + 8 && dr.c === dr.a && dr.a > 0, `avant ${dr.a}, case occupée ${dr.b} (au moins ${pk.nCell} voitures de moins : celles de la case, et les places d\'extrémité des cases voisines), libérée ${dr.c}`);

  // ---------- 4. mobilier
  const fu = await pg.evaluate(() => {
    const W = window.WSE, V = W.vie, N = W.N, { isRoad, roadMask, ZONE } = W.ter, F = V.furn(); let bad = [], ben = 0, bin = 0;
    F.forEach(f => { const x = f.cell % N, y = Math.floor(f.cell / N), m = roadMask(x, y), perp = m === 3 ? f.wy - y : f.wx - x, par = m === 3 ? f.wx - x : f.wy - y; if (f.k === 'bench') ben++; else bin++;
      const nb = m === 3 ? (perp < 0.5 ? [x, y - 1] : [x, y + 1]) : (perp < 0.5 ? [x - 1, y] : [x + 1, y]), lot = ZONE[nb[1] * N + nb[0]] === 1 && !isRoad(nb[0], nb[1]), inS = perp >= 0.05 && perp <= 0.25 || perp >= 0.75 && perp <= 0.95;
      if (!(isRoad(x, y) && (m === 3 || m === 12) && inS && lot && par >= 0.2 && par <= 0.8 && Math.floor(f.wx) === x && Math.floor(f.wy) === y)) bad.push([x, y, f.k, +perp.toFixed(2), +par.toFixed(2)]); });
    return { n: F.length, ben, bin, bad: bad.slice(0, 4), nBad: bad.length };
  });
  t.check('mobilier : bancs et corbeilles présents, tous sur le trottoir d\'une rue droite, côté lot de la ville, jamais sur la chaussée ni dans la voie', fu.ben >= 5 && fu.bin >= 5 && fu.nBad === 0, JSON.stringify(fu));

  const pz = await pg.evaluate(() => { const W = window.WSE, V = W.vie, N = W.N, { special, isRoad, ZONE } = W.ter, P = V.plz(), pl = new Set(V.plaza()); let bad = 0, sp = 0, n = 0; P.forEach(c => c.items.forEach(f => { n++; const x = c.cell % N, y = Math.floor(c.cell / N); if (!(pl.has(c.cell) && ZONE[c.cell] === 1 && !isRoad(x, y) && Math.floor(f.wx) === x && Math.floor(f.wy) === y)) bad++; if (special(x, y)) sp++; })); return { n, bad, sp, cars: V.cars().length }; });
  t.check('places piétonnes : au moins 8 bancs et corbeilles, dont 4 sur le parvis du Mall, tous dans leur case de lot libre', pz.n >= 8 && pz.sp >= 4 && pz.bad === 0, JSON.stringify(pz));
  t.check('circulation : au moins 60 voitures en service avec ?vie=1 (les rues du plan large ne sont plus vides)', pz.cars >= 60, `${pz.cars} voitures`);

  // ---------- 4 bis. passe 4 : remplissage des parkings, corbeilles / poteaux, ouvriers hors du parvis, silhouette sur le toit du silo, densité du parvis
  const r4 = await pg.evaluate(() => {
    const W = window.WSE, V = W.vie, I = V.S, N = W.N, sl = V.parkSlots(), cells = V.parkCells(), per = new Map();
    sl.forEach(q => per.set(q.cell, (per.get(q.cell) || 0) + 1));
    const freeCells = cells.filter(c => !W.S.grid[c]); let max = 0, full = 0, tot = 0; freeCells.forEach(c => { const n = per.get(c) || 0; max = Math.max(max, n); if (n >= 2) full++; tot += n; });
    const fill = tot / Math.max(1, freeCells.length * 2);
    const F = V.furn(), poles = V.lit(); let binPole = 0, minD = 9; F.forEach(f => { if (f.k !== 'bin') return; poles.forEach(J => { for (const cx of [0.09, 0.91]) for (const cy of [0.09, 0.91]) { const d = Math.hypot(f.wx - J.x - cx, f.wy - J.y - cy); minD = Math.min(minD, d); if (d < 0.8) binPole++; } }); });
    P: for (const c of V.plz()) for (const f of c.items) if (f.k === 'bin') poles.forEach(J => { for (const cx of [0.09, 0.91]) for (const cy of [0.09, 0.91]) { const d = Math.hypot(f.wx - J.x - cx, f.wy - J.y - cy); minD = Math.min(minD, d); if (d < 0.8) binPole++; } });
    // ouvriers : aucun sur le parvis (états go / idle / sit / ret), mesuré sur 90 s
    const work = new Set(V.perso.map((n, i) => /ouvri/.test(n) ? i : -1).filter(i => i >= 0)); let workPlz = 0, plzN = 0, wk = 0, tot2 = 0;
    // silo du Mall : emprise T (7,25-9,3 x 0,35-3,05) et hauteur 156 px ; un pied situé derrière lui (t <= 156 / 66 le long de la diagonale d'écran) ne doit jamais être un piéton visible
    const MP = V.mallPos(); let siloHid = 0, siloEx = [], siloVis = 0, plzCnt = 0, plzTick = 0;
    for (let k = 0; k < 360; k++) { V.tick(0.25, 0.05); for (const p of I.peds) { tot2++; const st = p.st === 'go' || p.st === 'idle' || p.st === 'sit' || p.st === 'ret'; if (work.has(p.pi)) { wk++; if (st) workPlz++; } if (st) plzN++;
      if (MP && p.al > 0.3) for (let t = 0.02; t <= 156 / 66 + 0.3; t += 0.02) { const lu = p.x + t - MP.x, lv = p.y + t - MP.y; if (lu >= 7.25 && lu <= 9.3 && lv >= 0.35 && lv <= 3.05 && t <= 156 / 66) { siloHid++; if (siloEx.length < 3) siloEx.push([+p.x.toFixed(2), +p.y.toFixed(2), +t.toFixed(2)]); break; } } } }
    return { max, full, fill, nCells: freeCells.length, binPole, minD, workPlz, wk, plzN, tot2, siloHid, siloEx };
  });
  t.check('voitures garées : deux places de 0,5 case par case (3 m d\'air entre carrosseries), au plus 40 % de cases pleines, remplissage moyen entre 50 et 80 %', r4.max <= 2 && r4.full <= r4.nCells * 0.4 && r4.fill >= 0.5 && r4.fill <= 0.8, `max ${r4.max}/2, cases pleines ${r4.full}, remplissage ${(r4.fill * 100).toFixed(0)} % sur ${r4.nCells} cases`);
  t.check('mobilier : aucune corbeille à moins de 0,8 case d\'un poteau de feu', r4.binPole === 0, `${r4.binPole} collées ; distance mini ${r4.minD.toFixed(2)}`);
  t.check('piétons : aucun ouvrier (casque, gilet) sur le parvis civil (ils sont réservés aux abords des usines et chantiers)', r4.workPlz === 0, `${r4.workPlz} relevés d'ouvriers en état de place sur ${r4.wk} relevés d'ouvriers (${r4.plzN} relevés de place)`);
  t.check('silo du parking du Mall (156 px) : aucun piéton visible dont le pied serait derrière le silo (silhouette tête / torse au-dessus du bord du toit), sur 90 s', r4.siloHid === 0, `${r4.siloHid} ${JSON.stringify(r4.siloEx)}`);
  const dn = await pf.evaluate(() => { const V = window.WSE.vie, I = V.S; V.tick(20, 0.1); let sum = 0, n = 0; for (let k = 0; k < 100; k++) { V.tick(0.5, 0.1); n++; for (const p of I.peds) { if (p.al < 0.5) continue; const X = (p.x - p.y) * 66, Y = (p.x + p.y) * 33; if (X >= 706 && X <= 937 && Y >= 1781 && Y <= 1942) sum++; } } return sum / n; });   // même rectangle que la capture 1280 x 900 à z = 1,3 centrée en (30, 20), exprimé en coordonnées monde : indépendant de la caméra et du rythme d'affichage
  const cl = await pg.evaluate(async () => { const W = window.WSE, V = W.vie, I = V.S, wait = ms => new Promise(r => setTimeout(r, ms)); W.setSpeed(1); W.zoomTo(1.3, innerWidth / 2, innerHeight / 2, { x: 30, y: 20 }); W.centerOn(30, 20); await wait(1500);
    let pairs = 0, n = 0, frames = 0, maxN = 0, distinctMin = 1e9, ex = []; const isoXY = p => { const s = W.tileToScreen(p.x - 0.5, p.y - 0.5); return s; };
    for (let k = 0; k < 200; k++) { V.tick(0.5, 0.1); if (k < 40 || k % 4) continue; const vis = I.peds.filter(p => { if (p.al < 0.3) return false; const s = isoXY(p); return s.x > 0 && s.x < innerWidth && s.y > 0 && s.y < innerHeight; }); frames++; n += vis.length; maxN = Math.max(maxN, vis.length);
      const seen = new Map(); vis.forEach(p => { const key = p.pi + '/' + (p.vr || 0) + '/' + p.tv; seen.set(key, (seen.get(key) || 0) + 1); }); seen.forEach((c, key) => { if (c > 1) { pairs += c - 1; if (ex.length < 3) ex.push(key); } }); distinctMin = Math.min(distinctMin, seen.size); }
    return { pairs, frames, avg: n / frames, maxN, ex, nLooks: new Set(I.peds.map(p => p.pi + '/' + (p.vr || 0) + '/' + p.tv)).size, nPeds: I.peds.length }; });
  t.check('piétons : aucune apparence (silhouette, variante de vêtements et de cheveux, teinte) répétée parmi les piétons visibles d\'un même cadre (mesuré sur 40 cadres, ~' + cl.avg.toFixed(0) + ' piétons visibles) ; au moins 100 apparences différentes dans la ville', cl.pairs <= 1 && cl.nLooks >= 100, `${cl.pairs} doublons visibles sur ${cl.frames} cadres (max ${cl.maxN} visibles) ${JSON.stringify(cl.ex)} ; ${cl.nLooks} apparences pour ${cl.nPeds} piétons`);
  t.check('parvis : la moitié droite (x 700-1000, y 590-800 de la capture 1280 x 900 à z = 1,3 centrée en (30, 20)) n\'est plus vide : au moins 1 piéton en moyenne', dn >= 1, dn.toFixed(2) + ' piétons en moyenne');
  // densité autour de la caméra (zoom 2,0 : cadre de 640 x 400 px monde) : la caméra est posée successivement sur 3 quartiers ; la fenêtre visible est fixée à la main (page gelée) pour que la mise à niveau locale (WSE.vie : piétons et voitures ramenés vers le cadre) tourne
  const dl = await pf.evaluate(() => { const V = window.WSE.vie, I = V.S, res = []; for (const cen of [[35, 35], [25, 25], [50, 50]]) { const c = V.iso(cen[0], cen[1]), view = [c.x - 320, c.y - 200, c.x + 320, c.y + 200]; I.view = view; V.tick(40, 0.05); let sp = 0, sc = 0, n = 0; for (let k = 0; k < 60; k++) { V.tick(0.5, 0.05); I.view = view; n++; for (const q of I.peds) { const s = V.iso(q.x, q.y); if (q.al > 0.5 && s.x > view[0] && s.x < view[2] && s.y > view[1] && s.y < view[3]) sp++; } for (const q of V.cars()) { if (q.off != null) continue; const s = V.iso(q.x, q.y); if (s.x > view[0] && s.x < view[2] && s.y > view[1] && s.y < view[3]) sc++; } } res.push([cen.join(','), +(sp / n).toFixed(1), +(sc / n).toFixed(1)]); } I.view = null; return res; });
  t.check('densité locale (zoom 2,0, cadre de 640 x 400 px monde, 3 quartiers) : en moyenne au moins 6 piétons et 5 voitures dans le cadre, et jamais moins de 3 piétons ni de 3 voitures dans un quartier', dl.reduce((a, q) => a + q[1], 0) / 3 >= 6 && dl.reduce((a, q) => a + q[2], 0) / 3 >= 5 && dl.every(q => q[1] >= 3 && q[2] >= 3), JSON.stringify(dl));

  // ---------- 4 ter. passe 5 : profondeur mât de feu / véhicule long (le mât dont le pied est plus près de la caméra passe DEVANT le camion)
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.vie.S.target = 0; W.vie.S.peds.length = 0; for (const c of W.vie.cars()) c.off = 1; });
  const depCfg = await pg.evaluate(async () => {
    const W = window.WSE, V = W.vie, cars = V.cars(), fr = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))), res = [], c = cars[0];
    const J = V.lit()[0]; W.zoomTo(1.8, innerWidth / 2, innerHeight / 2, { x: J.x, y: J.y }); W.centerOn(J.x, J.y); await fr(); await fr();
    const tint = (V.vehFrames().find(n => /^pompiers_/.test(n)) || 'pompiers_rouge_SE').split('_').slice(1, -1).join('_'); c.vm = ['pompiers', tint]; c.len = 0.62;
    for (const [px, py] of [[0.91, 0.91], [0.09, 0.91], [0.91, 0.09]]) for (const ax of ['u', 'v']) for (const d of [0.3, 0.5]) {
      const wx = J.x + px, wy = J.y + py, u = wx - d, v = wy - d;
      c.off = null; c.x = Math.floor(u); c.y = Math.floor(v); c.nx = ax === 'u' ? c.x + 1 : c.x; c.ny = ax === 'u' ? c.y : c.y + 1; c.t = ax === 'u' ? u - c.x : v - c.y; await fr(); await fr();
      const lm = V.lm().find(o => o.car === c); if (!lm || !V.front(wx, wy, lm)) continue; const q = V.iso(wx, wy), ov = Math.min(lm.y1, q.y + 2) - Math.max(lm.y0, q.y - 22);
      if (!(lm.x0 < q.x - 2.4 && lm.x1 > q.x + 2.4 && ov >= 12)) continue;   // le sprite du véhicule recouvre bien au moins 12 px de mât
      const s0 = W.tileToScreen(wx - 0.5, wy - 0.5); res.push({ px, py, ax, d, x: s0.x, y: s0.y + 2 * 1.8, u, v }); }
    return res;
  });
  const shotAt = async (cfg, off) => { await pg.evaluate(({ cfg, off }) => { const W = window.WSE, V = W.vie, c = V.cars()[0], u = cfg.u, v = cfg.v; c.off = off ? 1 : null; c.x = Math.floor(u); c.y = Math.floor(v); c.nx = cfg.ax === 'u' ? c.x + 1 : c.x; c.ny = cfg.ax === 'u' ? c.y : c.y + 1; c.t = cfg.ax === 'u' ? u - c.x : v - c.y; }, { cfg, off }); await pg.waitForTimeout(250); return (await pg.screenshot({ clip: { x: Math.floor(cfg.x) - 1, y: Math.round(cfg.y) - 40, width: 2, height: 36 } })).toString('base64'); };
  const dep = []; for (const cfg of depCfg) { const A = await shotAt(cfg, false), B = await shotAt(cfg, true); dep.push(Object.assign({}, await pg.evaluate(async ({ A, B }) => { const ld = b => new Promise(r => { const i = new Image(); i.onload = () => { const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0); r(g.getImageData(0, 0, i.width, i.height).data); }; i.src = 'data:image/png;base64,' + b; }); const a = await ld(A), b = await ld(B); let diff = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 18) diff++; return { diff, n: a.length / 4 }; }, { A, B }), { px: cfg.px, py: cfg.py, ax: cfg.ax, d: cfg.d })); }
  const depBad = dep.filter(o => o.diff > o.n * 0.08);
  t.check('profondeur : un camion de pompiers dont le pied est derrière le pied d\'un mât de feu ne le cache pas (mât redessiné devant, pixel du mât identique avec et sans camion)', dep.length >= 2 && depBad.length === 0, `${dep.length} configurations ; ${depBad.length} mâts masqués ${JSON.stringify(depBad.slice(0, 3))}`);

  // ---------- 5. déterminisme : même ville, mêmes positions
  const sig = async () => { const p = await frozen(L, 'vie=1'); const s = await p.evaluate(() => { const V = window.WSE.vie; V.tick(20, 0.05); return { peds: V.S.peds.map(q => q.e + ':' + q.s.toFixed(3) + ':' + q.pi + ':' + (q.vr || 0) + ':' + q.tv + ':' + q.st).join('|'), cars: V.cars().map(c => [c.x, c.y, c.nx, c.ny, c.t.toFixed(3), c.vm && c.vm.join('_')].join(',')).join('|'), n: V.S.peds.length, nc: V.cars().length }; }); await p.context().close(); return s; };
  const a = await sig(), b = await sig();
  t.check('déterminisme : deux parties identiques (page gelée, même graine) donnent exactement les mêmes piétons (arête, avancement, silhouette, tenue, état) et les mêmes voitures (tronçon, avancement, modèle) après 20 s', a.n > 100 && a.nc > 100 && a.peds === b.peds && a.cars === b.cars, `${a.n} piétons, ${a.nc} voitures ; piétons ${a.peds === b.peds ? 'identiques' : 'DIFFÉRENTS'}, voitures ${a.cars === b.cars ? 'identiques' : 'DIFFÉRENTES'}`);

  const errs = pg.errs.concat(pf.errs).filter(e => !/ERR_FILE_NOT_FOUND/.test(e)); t.check('aucune erreur de page avec ?vie=1', errs.length === 0, errs.slice(0, 2).join(' | '));
  await pg.context().close(); await pf.context().close();
};
