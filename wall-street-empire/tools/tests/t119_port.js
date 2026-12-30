// Le port ressemble à un vrai terminal ET laisse la place de bâtir. Rémy (passe 2) : « une petite bande de conteneurs derrière le quai sur toute la longueur du port ;
// pas 10 blocs de conteneurs : il faut laisser construire usines et entrepôts » ; passe 4 : « tu as laissé VIDE là où doivent se trouver des CONTAINERS et tu as PRIS
// DE LA PLACE SUR LES USINES » (le parc remplit le terre-plein du quai, le terre-plein et ses marges restent aux usines) :
//  1. terre-plein clair (sol_terminal) ; parc à conteneurs sur TOUT le quai x 85-87 de bout en bout (aucune case vide hors emprise des portiques et voie des camions),
//     ~20 conteneurs de large ; front de quai continu ; 15/15 blocs de 5 × 5 cases libres ; aucun décor sur une case constructible ; cases constructibles ≥ avant ;
//  2. survol : « Terrain portuaire · subvention X % » (taux réel), le quai « Parc à conteneurs » ; construire dans un bloc libre, dans l'ancienne colonne de bande, dans
//     l'ancien bloc des hangars et sur l'ancienne bande du dépôt pétrolier fonctionne ; un port sur le quai ; décor non sauvegardé ;
//  3. audit isométrique : cases du parc dessinées dans leur emprise entière (0 pixel hors de la colonne de la case, posées au sol), piles du poste d'escale entre les
//     rails des portiques et la voie des camions, pixels des avenues en bitume ;
//  4. navires selon l'activité ; escale animée : le pont se vide au déchargement et se remplit au chargement, de façon continue, proportionnellement aux échanges ;
//  5. images en cache borné, dessin du décor peu coûteux, 0 erreur ; déterminisme.
const AVANT = { buildable: 386, slots: 245 };   // mesuré avant la passe 4 (branche ccr-d9ba3623, 8cf71dc) : cases constructibles sans décor (x 66-88, y 54-88), conteneurs au sol
exports.name = 'Terminal portuaire';
exports.run = async (t, L) => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 1500 }); await L.setup(pg, { cash: 5e9 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  // ---- 1. agencement
  const a = await pg.evaluate(() => { const W = window.WSE, N = W.N, P = W.port, G = W.ground, Z = W.ZONE, K = {}, P0 = W.PORT; let asph = 0, term = 0, edge = {}, onRoad = 0, decorZ2 = 0;
    W.step(); P.act();
    for (let y = 0; y < N; y++) for (let x = 0; x < window.WSE.GX1; x++) { const z = Z[y * N + x]; if (z === 2 && !G.kind(x, y)[0].startsWith('route_')) { const n = G.kind(x, y)[0]; if (n === 'sol_terminal') term++; else if (n === 'sol_port_asphalte') asph++; }
      const k = P.kind(x, y); if (k) { K[k] = (K[k] || 0) + 1; if (z === 2 && G.kind(x, y)[0].startsWith('route_')) onRoad++; if (z !== 4) decorZ2++; } if (k === 'quai_bord') edge[y] = 1; }
    const rows = []; for (let y = P0.y0; y <= P0.y1; y++) rows.push(edge[y] ? 1 : 0);
    // parc à conteneurs du quai : chaque case du quai porte des conteneurs, sauf le phare et le bord de quai sous les portiques du poste d'escale
    const xq = P.coast(P0.y0) - 3, holes = [], across = {}; let slots = 0, apronEmpty = 0;
    for (let y = P0.y0; y <= P0.y1; y++) { let n = 0; for (let x = xq; x <= xq + 2; x++) { const Y = P.yard(x, y); if (P.kind(x, y) === 'phare') continue; if (!Y) { holes.push(x + ',' + y); continue; } slots += Y.n; if (P.kind(xq, y) === 'phare') n = -99;
      if (!Y.n) { if (Y.br && Y.col === 2) apronEmpty++; else holes.push(x + ',' + y); } else n += Y.n / 2; } across[y] = n; }
    const wide = Object.entries(across).filter(([y, n]) => +y < P.APRON[0] && n >= 0).map(([, n]) => n);
    // cases constructibles (x 66-88, y 54-88 : terre-plein, ancienne bande du dépôt pétrolier) libres de tout décor
    let buildable = 0, decorOnBuildable = 0; for (let y = 54; y <= 88; y++) for (let x = 66; x <= 88; x++) { const i = y * N + x, c = W.S.grid[i]; if (Z[i] === 3 || Z[i] === 4 || (c && c.t === 'road') || W.footprintError(x, y, 'wh')) continue; if (P.kind(x, y) || P.oilIn(x, y)) decorOnBuildable++; else buildable++; }
    const F = P.OIL_F; let oilLand = 0; for (let y = Math.floor(F.v0); y < F.v1; y++) for (let x = Math.floor(F.u0); x < F.u1; x++) if (P.zone(x, y) !== 3 && !(x + 1 <= F.u0 + 0.05 || y + 1 <= F.v0 + 0.05)) oilLand++;   // cases de terre sous le môle
    let det = true; for (let i = 0; i < 200; i++) { const x = 60 + (i * 7) % 30, y = 50 + (i * 13) % 38; if (P.kind(x, y) !== P.kind(x, y) || P.slots(x, y) !== P.slots(x, y)) det = false; }
    const bl = P.blocks(), free = bl.filter(q => q.free).length;
    return { asph, term, K, rows: rows.join(''), det, onRoad, decorZ2, nb: bl.length, free, full5: bl.every(q => q.nx === 5 && q.ny === 5), decorB: bl.filter(q => q.decor).map(q => q.bx + ',' + q.by),
      holes, apronEmpty, slots, wideMin: Math.min(...wide), wideMax: Math.max(...wide), buildable, decorOnBuildable, oilLand, nRows: Object.keys(across).length }; });
  t.info(JSON.stringify(a));
  t.check('terre-plein clair : la zone portuaire est en béton clair (sol_terminal), plus d\'asphalte sombre', a.term > 300 && a.asph === 0, `${a.term} cases claires · ${a.asph} sombres`);
  t.check('parc à conteneurs : AUCUNE case vide sur tout le quai de bout en bout (y 54 à 84, x 85-87), hors bord de quai sous les portiques du poste d\'escale et phare', a.holes.length === 0 && a.nRows === 31 && a.apronEmpty <= 9, `trous : ${a.holes.join(' ') || 'aucun'} · bord de quai dégagé sous les portiques : ${a.apronEmpty} cases`);
  t.check('parc à conteneurs : une vingtaine de conteneurs de large hors poste d\'escale (18 à 22), ≥ 3 × plus de conteneurs au sol qu\'avant', a.wideMin >= 18 && a.wideMax <= 22 && a.slots >= 3 * AVANT.slots, `${a.wideMin}-${a.wideMax} de large · ${a.slots} conteneurs au sol (avant ${AVANT.slots})`);
  t.check('front de quai continu (bord de quai sur toutes les rangées)', !/0/.test(a.rows.slice(1, -1)) && (a.K.quai_voie || 0) >= 25 && (a.K.quai_parc || 0) >= 25, a.rows);
  t.check('parcelles : les 15 blocs du terre-plein entiers (5 × 5 cases), sans décor et constructibles', a.free === a.nb && a.nb >= 15 && a.full5, `${a.free}/${a.nb} blocs libres, 5 × 5 : ${a.full5}, décor : ${a.decorB.join(' ') || 'aucun'}`);
  t.check('aucun décor sur une case constructible (terre-plein, ancienne bande du dépôt pétrolier) ; le môle pétrolier est en mer', a.decorZ2 === 0 && a.decorOnBuildable === 0 && a.oilLand === 0, JSON.stringify({ decorZ2: a.decorZ2, decorOnBuildable: a.decorOnBuildable, oilLand: a.oilLand }));
  t.check('cases constructibles libres de décor ≥ avant (et en hausse)', a.buildable > AVANT.buildable, `${a.buildable} (avant ${AVANT.buildable})`);
  t.check('aucun décor sur les avenues du port', a.onRoad === 0, a.onRoad);
  t.check('agencement déterministe', a.det);
  // ---- 2. survol : subvention de la parcelle
  const h = await pg.evaluate(() => { const W = window.WSE, l = W.mapLabel(75, 62), lb = W.mapLabel(85, 62), lr = W.mapLabel(84, 63), r = Math.round(W.zn.rate('indus') * 100);
    W.setTool('view'); W.zoomTo(0.8, innerWidth / 2, innerHeight / 2, { x: 76, y: 62 }); W.centerOn(76, 62); return { l, lb, lr, r }; });
  await pg.waitForTimeout(800);
  const sp = await pg.evaluate(() => window.WSE.tileToScreen(75, 62)); await pg.mouse.move(sp.x + 3, sp.y + 2); await pg.mouse.move(sp.x, sp.y); await pg.waitForTimeout(700);
  const tip = await pg.evaluate(() => { const e = document.getElementById('hovtip'); return e && !e.hidden ? e.textContent : ''; });
  const pop = await pg.evaluate(() => [...document.querySelectorAll('.modal:not([hidden]),#modal:not([hidden])')].filter(e => e.offsetParent).length);
  t.check('survol d\'une parcelle libre : « Terrain portuaire · subvention X % » (taux réel de la zone), dans l\'étiquette discrète, sans pop-up', h.l && h.l.t === `Terrain portuaire · subvention ${h.r} %` && /Parcelle libre/.test(h.l.s) && /Terrain portuaire · subvention \d+ %/.test(tip) && pop === 0, JSON.stringify({ l: h.l, tip, pop }));
  t.check('survol : le quai se dit « Parc à conteneurs », l\'avenue « Route »', /Parc à conteneurs/.test(h.lb.t) && h.lr.t === 'Route', JSON.stringify([h.lb, h.lr]));
  // ---- 3. audit isométrique (empreinte dessinée vs empreinte logique)
  const au = await pg.evaluate(() => { const W = window.WSE, P = W.port, o = {};
    const meas = (cv, ox, oy, k, F) => {   // cv dessiné avec l'origine iso(0, 0) en (ox, oy) px canevas, échelle k ; emprise F×F depuis (0, 0)
      const g = cv.getContext('2d'), d = g.getImageData(0, 0, cv.width, cv.height).data, H = F * 33, Wd = F * 66; let out = 0, opq = 0, maxY = -1e9, minX = 1e9, maxX = -1e9;
      for (let py = 0; py < cv.height; py++) for (let px = 0; px < cv.width; px++) { if (d[(py * cv.width + px) * 4 + 3] < 48) continue; opq++;
        const wx = (px + 0.5) / k - ox, wy = (py + 0.5) / k - oy; minX = Math.min(minX, wx); maxX = Math.max(maxX, wx); maxY = Math.max(maxY, wy);
        const be = 2 * H - Math.abs(wx) * 0.5; if (wx < -Wd - 1.5 || wx > Wd + 1.5 || wy > be + 1.5) out++; }
      return { out, pct: +(out / (Wd * H) * 100).toFixed(2), opq, minX: +minX.toFixed(1), maxX: +maxX.toFixed(1), gap: +(2 * H - maxY).toFixed(1) }; };
    o.parc = { out: 0, gap: 0, n: 0 }; ['Y0', 'Y1', 'Y2', 'Y0x', 'Y1x', 'Y2x', 'Y0b', 'Y1b', 'Y0bx', 'Y1bx'].forEach(kd => { for (let v = 0; v < P.VAR; v++) { const r = meas(P.tile(kd, v, 1), 72, 64, 1, 1); o.parc.out = Math.max(o.parc.out, r.out); o.parc.gap = Math.max(o.parc.gap, r.gap); o.parc.n++; } });
    const C = P.CRU, S = P.SH, xq = P.coast(W.PORT.y0) - 3; o.crane = { legsOnQuay: C.L - 0.07 >= 85 && C.S + 0.07 <= 88, boomOverShip: C.B1 > S.X1 && C.B1 < S.X1 + 1.2, laneBetweenLegs: C.LANE > C.L + 0.2 && C.LANE < C.S - 0.2 };
    o.ship = { inSea: S.X0 >= 88 && S.X1 <= 90, cellsInHull: P.cells.every(cl => cl.every(([b, r]) => { const [u, w] = P.cellUW(b, r); return u >= S.X0 && u + 0.34 <= S.X1 && w >= -S.L + 0.95 && w + 0.56 <= S.L - 1.0; })) };
    const B0 = P.YU_B[0][0], B1 = P.YU_B[1][0];   // piles du poste d'escale : entre le rail côté terre et la voie des camions, entre la voie et le rail côté mer
    o.yardInCell = P.YU.every(u => u[0][0] > 0 && u[0][1] < 1) && P.YW.every(w => w[0] > 0 && w[1] < 1) && xq + B0[0] > C.L + 0.07 && xq + B0[1] < C.LANE - 0.17 && xq + 1 + B1[0] > C.LANE + 0.17 && xq + 1 + B1[1] < C.S - 0.07 && P.YU_B[2] === null;
    return o; });
  t.info('audit isométrique : ' + JSON.stringify(au));
  t.check('audit isométrique : les cases du parc (10 sortes × 12 variantes) sont dessinées dans leur emprise entière (0 pixel hors de la colonne), posées au sol (écart ≤ 9 px monde : piles du poste d\'escale arrêtées au rail côté mer)', au.parc.out === 0 && au.parc.gap <= 9 && au.parc.n === 120, JSON.stringify(au.parc));
  t.check('portiques : jambes sur le quai, voie du quai entre les jambes, flèche au-dessus du navire ; navire en mer, conteneurs dans la cale ; piles dans leur case, celles du poste d\'escale entre les rails et la voie des camions', Object.values(au.crane).every(Boolean) && Object.values(au.ship).every(Boolean) && au.yardInCell, JSON.stringify([au.crane, au.ship, au.yardInCell]));
  // ---- 4. navires selon l'activité ; escale animée
  const s = await pg.evaluate(() => { const W = window.WSE, S = W.S, P = W.port, o = {};
    W.step(); o.n0 = P.berths().length; o.T0 = Math.round(P.act().T);
    const row = (imp, exp) => { const r = new Array(24).fill(0); r[3 + 1] = exp; r[3 + 9] = imp; return r; };   // ordre M30F : revRetail, revExport, …, imports (colonnes 3 + i)
    const keep = S.m30, sum = a => a.reduce((x, y) => x + y, 0);
    const PH = P.PH, deck = () => { const T = P.SH.P, s0 = P.cycle(0, 0).s, at = f => sum(P.cycle(0, ((f - s0 + 1) % 1) * T).cnt), U = [], Lo = [], st = 0.0015;   // passe 3 : phases de l'escale unique (P.PH)
      for (let f = PH.dechargement[0]; f <= PH.dechargement[1]; f += st) U.push(at(f)); for (let f = PH.chargement[0]; f <= PH.chargement[1]; f += st) Lo.push(at(f)); return { U, Lo, full: at(PH.accostage[0] + 0.001), out: at(PH.depart[0] + 0.001) }; };
    S.m30 = new Array(30).fill(0).map(() => row(500000, 200000)); S.day++; o.n1 = P.berths().length; o.T1 = Math.round(P.act().T); o.d1 = deck(); o.cargo1 = P.cargo();
    S.m30 = new Array(30).fill(0).map(() => row(15000, 10000)); S.day++; o.n2 = P.berths().length; o.d2 = deck();
    S.m30 = keep; S.day -= 2; P.act();
    const mono = (a, dir) => a.every((v, i) => !i || (dir < 0 ? v <= a[i - 1] : v >= a[i - 1])), jump = a => Math.max(0, ...a.map((v, i) => i ? Math.abs(v - a[i - 1]) : 0));
    o.chk = [o.d1, o.d2].map(d => ({ uDown: mono(d.U, -1) && d.U[0] > d.U[d.U.length - 1], lUp: mono(d.Lo, 1) && d.Lo[d.Lo.length - 1] > d.Lo[0], jump: Math.max(jump(d.U), jump(d.Lo)), full: d.full, out: d.out, u0: d.U[0], u1: d.U[d.U.length - 1], l0: d.Lo[0], l1: d.Lo[d.Lo.length - 1] }));
    delete o.d1; delete o.d2; return o; });
  t.info(JSON.stringify(s));
  t.check('passe 3 (Rémy : « fais charger UN SEUL cargo ») : un seul cargo en escale animée quelle que soit l\'activité (sa cargaison suit les échanges)', s.n0 === 1 && s.n1 === 1 && s.n2 === 1, JSON.stringify([s.n0, s.n1, s.n2]));
  t.check('escale : le nombre de conteneurs sur le pont décroît pendant le déchargement et croît pendant le chargement, sans saut (≤ 1 par portique entre deux instants proches)', s.chk.every(c => c.uDown && c.lUp && c.jump <= 3), JSON.stringify(s.chk.map(c => [c.uDown, c.lUp, c.jump, c.u0 + '→' + c.u1, c.l0 + '→' + c.l1])));
  t.check('cargaison proportionnelle aux échanges : navire plus chargé quand l\'import / export est élevé', s.chk[0].full + s.chk[0].out > s.chk[1].full + s.chk[1].out, JSON.stringify(s.chk.map(c => [c.full, c.out])));
  // ---- 5. rendu : trois zooms, cache borné, coût du décor, pixels des avenues
  await pg.mouse.move(5, 450); await pg.evaluate(() => { const e = document.getElementById('hovtip'); if (e) e.hidden = true; const P = window.WSE.port, s0 = P.cycle(0, 0).s, f = (P.PH.dechargement[0] + P.PH.dechargement[1]) / 2; P.setClock(((f - s0 + 1) % 1) * P.SH.P); });   // passe 3 : horloge figée en plein déchargement (flèches abaissées) ; les flèches relevées des manœuvres masquent légitimement l'avenue derrière elles
  const shots = []; let ms = [], road = [];
  for (const zz of [0.45, 0.8, 1.4]) { await pg.evaluate(zz => { const W = window.WSE; W.setTool('view'); W.zoomTo(zz, innerWidth / 2, innerHeight / 2, { x: 82, y: 66 }); W.centerOn(82, 66); }, zz); await pg.waitForTimeout(1500);
    ms.push(await pg.evaluate(async () => { const v = []; for (let i = 0; i < 20; i++) { await new Promise(r => requestAnimationFrame(r)); v.push(window.WSE.port.ms()); } v.sort((a, b) => a - b); return v[10]; }));
    const f = (process.env.WSE_SHOTS || '/tmp') + `/t119_port_z${zz}.png`; const buf = await pg.screenshot({ path: f }).catch(() => null); shots.push(f);
    if (zz === 0.8 && buf) { const px = await pg.evaluate(async b64 => { const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0);
        const W = window.WSE, o = []; for (let y = 56; y <= 76; y++) { if ((y - 54) % 6 === 0) continue; const p = W.tileToScreen(84, y); if (p.x < 80 || p.y < 0 || p.x > innerWidth - 260 || p.y > innerHeight - 200) continue; /* hors HUD et mini-carte */ const d = g.getImageData(Math.round(p.x * 2), Math.round(p.y * 2), 1, 1).data; o.push([y, d[0], d[1], d[2]]); } return o; }, buf.toString('base64'));
      road = px; } }
  const grey = road.filter(([, r, g, bb]) => Math.max(r, g, bb) - Math.min(r, g, bb) < 28 && (r + g + bb) / 3 < 150);
  t.check('avenue du quai dégagée : le centre de chaque case d\'avenue (x 84) est en bitume gris (pas de conteneur)', road.length >= 6 && grey.length >= road.length * 0.8, `${grey.length}/${road.length} ` + JSON.stringify(road.slice(0, 4)));
  const nt = await pg.evaluate(() => window.WSE.port.tiles());
  t.info('décor du port (médiane, ms par image, logiciel sans GPU) : ' + ms.map(x => x.toFixed(1)).join(' / ') + ' · images en cache : ' + nt + ' · captures : ' + shots.join(' '));
  t.check('décor pré-rendu : cache borné (≤ (10 sortes de cases du parc × 12 variantes + 7 angles de flèche + 2 ouvrages pétroliers) × 6 résolutions)', nt > 0 && nt <= (10 * 12 + 7 + 2) * 6, nt);
  t.check('dessin du décor portuaire < 40 ms par image en rendu logiciel (médiane, 3 zooms)', ms.every(x => x < 40), ms.map(x => x.toFixed(1)).join(' / '));
  // ---- 2 bis. construire : bloc libre, ancienne colonne de bande (x 83), ancien bloc des hangars, ancienne bande du dépôt pétrolier, quai ; décor non sauvegardé
  const p = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, P = W.port, o = {};
    const bl = P.blocks().find(q => q.free && !q.built); for (let y = bl.y0; y < bl.y0 + bl.ny && !o.f; y++) for (let x = bl.x0; x < bl.x0 + bl.nx && !o.f; x++) if (!W.footprintError(x, y, 'f1') && W.place(x, y, 'f1')) o.f = [x, y, S.grid[y * N + x].t, P.kind(x, y), W.zn.buildAid(x, y, 1000)];
    for (let y = 56; y < 84 && !o.b; y++) { const x = W.PORT.x1 - 1; if (!P.kind(x, y) && !W.footprintError(x, y, 'wh') && W.place(x, y, 'wh')) o.b = [x, y, S.grid[y * N + x].t]; }
    for (let y = 79; y < 84 && !o.k; y++) for (let x = 67; x < 72 && !o.k; x++) if (!P.kind(x, y) && !W.footprintError(x, y, 'wh') && W.place(x, y, 'wh')) o.k = [x, y, S.grid[y * N + x].t];
    for (let y = 85; y < 88 && !o.o; y++) for (let x = 76; x < 88 && !o.o; x++) if (!P.kind(x, y) && !P.oilIn(x, y) && !W.footprintError(x, y, 'wh') && W.place(x, y, 'wh')) o.o = [x, y, S.grid[y * N + x].t];
    for (let y = 56; y < 84 && !o.q; y++) for (let x = 85; x < 88 && !o.q; x++) if (/^quai/.test(P.kind(x, y)) && !W.footprintError(x, y, 'port') && W.place(x, y, 'port')) o.q = [x, y, S.grid[y * N + x].t];
    W.save(); const sv = localStorage.getItem('wse-city-v8') || ''; o.saved = /port_parc|sol_terminal|berths|"bande"|oil_depot/.test(sv); o.oilOn = P.oilOn(); return o; });
  t.check('construire : une usine dans un bloc libre (subventionnée), un entrepôt dans l\'ancienne colonne de bande, dans l\'ancien bloc des hangars et sur l\'ancienne bande du dépôt pétrolier, un port sur le quai ; le môle reste ; décor non sauvegardé', !!p.f && p.f[4] > 0 && !!p.b && !!p.k && !!p.o && !!p.q && p.oilOn && !p.saved, JSON.stringify(p));
  t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 2).join(' ; '));
  await ctx.close();
};
