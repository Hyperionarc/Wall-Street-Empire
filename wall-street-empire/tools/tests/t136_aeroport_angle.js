// Aéroport dans l'angle et une seule route (Rémy : « L'aéroport, il aurait fallu le mettre vraiment dans l'ANGLE … la route qui y amène, il faut qu'elle
// TRAVERSE le terrain et qu'elle RESSORTE … qu'il n'y ait pas deux routes complètement incohérentes … Il faut que tu la supprimes de l'ASSET de l'aéroport,
// cette route sur la gauche, et qu'elle continue dans le jeu, pour l'animation, en bas. »)
// Vérifie : aéroport collé à l'angle (0, 0) ; route de façade = vraies cases de route du bord de la carte à l'angle est de l'aéroport, prolongée tout droit par
// la route d'accès jusqu'au réseau (une seule route, reliée au mall) ; sortie de carte (tuile droite, pas de bout de cul-de-sac) ; plus de voie peinte dans le
// dessin (pixel clair du trottoir là où était la chaussée peinte) ; circulation : voitures qui s'arrêtent devant l'aérogare dans leur voie, sortent de la carte,
// rentrent par la même route, jamais de demi-tour au bord, jamais deux véhicules l'un sur l'autre ; ancienne partie : même angle, même route, rechargement identique.
exports.name = 'Aéroport dans l\'angle, une seule route qui traverse et ressort (passe 136)';
const fs = require('fs'), path = require('path');
const FX = n => fs.readFileSync(path.join(__dirname, 'fixtures', n), 'utf8');

const ROUTE = () => { const W = window.WSE, S = W.S, N = W.N, P = W.air.pos(), isR = (x, y) => x >= 0 && y >= 0 && x < window.WSE.GX1 && y < N && !!S.grid[y * N + x] && S.grid[y * N + x].t === 'road';
  const Y = P.y + P.h, front = []; for (let x = 0; x < P.x + P.w; x++) front.push(isR(x, Y));
  let inA = 0; for (let y = P.y; y < P.y + P.h; y++) for (let x = P.x; x < P.x + P.w; x++) if (isR(x, y)) inA++;
  // la route continue tout droit à l'est de la façade (au moins jusqu'au premier virage), puis rejoint le réseau
  let straight = 0; for (let x = P.x + P.w; isR(x, Y); x++) straight++;
  const seen = new Uint8Array(N * N), q = [[0, Y]]; seen[Y * N] = 1; while (q.length) { const [x, y] = q.pop(); [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(d => { const X = x + d[0], Yy = y + d[1]; if (!isR(X, Yy) || seen[Yy * N + X]) return; seen[Yy * N + X] = 1; q.push([X, Yy]); }); }
  const RB = W.mall.ring ? W.mall.ring() : null, M = W.mall.pos(), net = RB ? seen[RB.y0 * N + RB.x0] === 1 : !!M && seen[(M.y - 1) * N + M.x - 1] === 1;
  let n = 0; for (let i = 0; i < N * N; i++) n += seen[i];
  const ex = W.traffic.air.exit(), spr = W.ground.roadSpr, R = S.airR || null;
  return { P, front: front.every(Boolean), nFront: front.length, inA, straight, net, n, ex, sprEdge: spr(0, Y), sprMid: spr(2, Y), airR0: R && R[0], cash: Math.round(S.cash), day: S.day };
};

exports.run = async (t, L) => {
  const b = await L.browser();
  // ---- 1. Nouvelle partie
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 }); await L.setup(pg); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); try { W.mk.act('close'); } catch (e) {} W.setTool('view'); W.traffic.refresh(); });
  const r = await pg.evaluate(ROUTE);
  t.check('aéroport collé à l\'angle du haut : (0, 0), aucune marge d\'herbe entre lui et les bords de la carte', r.P.x === 0 && r.P.y === 0 && r.P.w === 6 && r.P.h === 4, JSON.stringify(r.P));
  t.check('route de façade : vraies cases de route sur toute la façade, du bord de la carte à l\'angle est ; aucune route dans l\'emprise', r.front && r.nFront === 6 && r.inA === 0, `${r.nFront} cases, ${r.inA} dans l'emprise`);
  t.check('une seule route : la façade se prolonge tout droit (≥ 3 cases) puis rejoint le réseau de la ville (mall)', r.straight >= 3 && r.net && r.n > 200, `tout droit ${r.straight} cases, réseau ${r.net}, ${r.n} cases reliées`);
  t.check('la route sort de la carte : sortie de circulation au bord ouest (-42, 4), tuile droite comme au milieu de la façade (pas de bout de cul-de-sac)', r.ex && r.ex.x === -42 && r.ex.y === 4 && r.ex.ox === -43 && r.sprEdge === r.sprMid, JSON.stringify({ ex: r.ex, bord: r.sprEdge, milieu: r.sprMid }));
  t.check('route d\'accès sauvegardée (airR) depuis la case qui prolonge la façade', r.airR0 && r.airR0[0] === 6 && r.airR0[1] === 4, JSON.stringify(r.airR0));

  // ---- 2. Dessin : plus de chaussée peinte dans l'aéroport (trottoir clair le long de la façade)
  await pg.evaluate(() => { const W = window.WSE, P = W.air.pos(); W.zoomTo(1.1, innerWidth / 2, innerHeight / 2, { x: P.x + 3, y: P.y + 3 }); W.centerOn(P.x + 3, P.y + 3.5); W.air.anim(40); });
  await pg.waitForTimeout(600);
  const px = await pg.evaluate(() => { const W = window.WSE, P = W.air.pos(), cv = document.getElementById('view'), g = cv.getContext('2d'), r = cv.getBoundingClientRect(), d = cv.width / cv.clientWidth;
    const at = (u, v) => { const s = W.tileToScreen(P.x + u - 0.5, P.y + v - 0.5);   // tileToScreen(x, y) : centre de la case (x, y)
    const p = g.getImageData(Math.round((s.x - r.left) * d), Math.round((s.y - r.top) * d), 1, 1).data; return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]; };
    return { walk: [2.3, 2.9, 4.6].map(u => Math.round(at(u, 3.74))), road: Math.round(at(2.5, 4.38)) }; });
  t.check('l\'ancienne voie peinte (fond gris foncé, axe pointillé) est retirée : trottoir clair devant l\'aéroport, chaussée sombre sur la vraie route', px.walk.every(v => v > 140) && px.road < 120, JSON.stringify(px));

  // ---- 3. Circulation sur la vraie route : dépose, sortie de carte, retour, jamais de demi-tour au bord
  const tr = await pg.evaluate(() => { const W = window.WSE, T = W.traffic, S0 = T.air.stop(), X = T.air.exit(), o = { stops: 0, stopOk: 0, stopBad: [], outs: 0, ins: 0, uturn: 0, overlap: 0, stillBad: 0, apMax: 0 };
    const was = new Map(), dwellT = new Map(); W.setSpeed(1);
    for (let i = 0; i < 6000; i++) { T.update(0.05); const all = T.all();
      o.apMax = Math.max(o.apMax, all.filter(c => c.ap && !c.ap.done).length);
      all.forEach(c => { const w = was.get(c) || {}; const off = c.off != null;
        if (off && !w.off) o.outs++; if (!off && w.off) o.ins++;
        if (!off && c.x === X.x && c.y === X.y && c.nx === X.x + 1 && c.px === X.x + 1 && c.py === X.y) o.uturn++;   // revenu du bord sans en sortir
        if (c.ap && c.ap.w > 0 && !c.ap.done) { const g = T.geom(c); if (!dwellT.has(c)) { o.stops++; dwellT.set(c, c.t); if (c.x === S0.a[0] && c.y === S0.a[1] && c.nx === S0.b[0] && c.ny === S0.b[1] && g.dir === 'NW') o.stopOk++; else if (o.stopBad.length < 3) o.stopBad.push([c.x, c.y, c.nx, c.ny, g.dir]); } else if (Math.abs(dwellT.get(c) - c.t) > 1e-9) o.stillBad++; }
        else dwellT.delete(c);
        was.set(c, { off }); });
      if (i % 4 === 0) { const R = T.cars().filter(c => c.y === X.y && c.ny === X.y && c.x <= 12).map(c => ({ c, g: T.geom(c) }));
        for (let a = 0; a < R.length; a++) for (let b2 = a + 1; b2 < R.length; b2++) { const A = R[a], B = R[b2]; if (A.g.dir === B.g.dir && Math.hypot(A.g.px - B.g.px, A.g.py - B.g.py) < 0.42 * 73.8) o.overlap++; } } }
    W.setSpeed(0); return o; });
  t.check('300 s de circulation : des voitures partent pour l\'aéroport (au plus 3 à la fois) et s\'arrêtent devant l\'aérogare, dans leur voie le long du trottoir, cap vers le bord (jamais en marche arrière)', tr.stops >= 3 && tr.stopOk === tr.stops && tr.apMax <= 3 && tr.stillBad === 0, JSON.stringify({ arrêts: tr.stops, bons: tr.stopOk, mauvais: tr.stopBad, simultanés: tr.apMax, bouge_pendant_arrêt: tr.stillBad }));
  t.check('la route ressort : des véhicules sortent de la carte par le bord et d\'autres entrent par là, aucun demi-tour au bord', tr.outs >= 3 && tr.ins >= 3 && tr.uturn === 0, JSON.stringify({ sorties: tr.outs, entrées: tr.ins, demiTours: tr.uturn }));
  t.check('route de façade : jamais deux véhicules l\'un sur l\'autre dans une même voie', tr.overlap === 0, `${tr.overlap} chevauchements`);
  t.check('aucune erreur de page (nouvelle partie)', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | '));
  await ctx.close();

  // ---- 4. Ancienne partie (96 × 96, aéroport au sud) : même angle, même route ; rechargement identique
  const save = FX('save_v8_96_ancienne.json'), c2 = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await c2.addInitScript(s => { try { if (!localStorage.getItem('wse_fx')) { localStorage.setItem('wse-city-v8', s); localStorage.setItem('wse_fx', '1'); } } catch (e) { } }, save);
  const p2 = await L.newPage({ ctx: c2, wait: 1500 }); await L.inject(p2); await p2.evaluate(() => { window.WSE.setSpeed(0); window.WSE.traffic.refresh(); });
  const o1 = await p2.evaluate(ROUTE), od = JSON.parse(save);
  t.check('ancienne partie : aéroport déplacé dans l\'angle (0, 0), route de façade du bord de la carte, reliée au réseau, sortie de carte', o1.P.x === 0 && o1.P.y === 0 && o1.front && o1.inA === 0 && o1.straight >= 3 && o1.net && o1.ex && o1.sprEdge === o1.sprMid, JSON.stringify({ P: o1.P, front: o1.front, droit: o1.straight, net: o1.net, ex: o1.ex }));
  t.check('ancienne partie : même jour, trésorerie intacte (hors remboursements de la migration)', o1.day === od.day && o1.cash >= Math.round(od.cash) - 1, `jour ${o1.day}/${od.day}, ${o1.cash} $ / ${Math.round(od.cash)} $`);
  await p2.evaluate(() => { window.WSE.save(); });
  await p2.waitForTimeout(500); const p3 = await L.newPage({ ctx: c2, wait: 1500 }); await L.inject(p3); await p3.evaluate(() => { window.WSE.setSpeed(0); window.WSE.traffic.refresh(); });   // nouvel onglet (même navigateur) : relit la sauvegarde
  const o2 = await p3.evaluate(ROUTE); p2.errs.push(...p3.errs);
  t.check('rechargée : aéroport, façade et route d\'accès au même endroit (même nombre de cases reliées)', o2.P.x === o1.P.x && o2.P.y === o1.P.y && o2.front && o2.n === o1.n && JSON.stringify(o2.airR0) === JSON.stringify(o1.airR0), JSON.stringify({ avant: [o1.P, o1.n], après: [o2.P, o2.n] }));
  t.check('aucune erreur de page (ancienne partie)', p2.errs.length === 0, p2.errs.slice(0, 2).join(' | '));
  await c2.close();
};
