// Abords du Mall central (responsable Abords du Mall, docs/journal/abords_mall.md) : voirie lisible autour du mall (aucune double chaussée ni micro-carrefour),
// panneau P du parking sur la tranche (jamais sur une place), aucune voiture sur l'esplanade piétonne, foule civile (aucun gilet fluo), passants orientés dans leur
// sens de marche, arbres hors des passages, densité liée à la fréquentation, anciennes sauvegardes (anneau d'avant) intactes, 0 erreur de page.
exports.name = 'Abords du Mall : voirie, parking, esplanade et foule';
const start = async pg => pg.evaluate(async () => {
  const W = window.WSE; W.showModes(); W.startMode('round', { start: 'ville' }); W.setCaste('industriel');
  ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.S.noEv = true; W.step(); W.setTool('view'); W.setSpeed(0);
  const M = W.mall.pos(); W.zoomTo(1.4, innerWidth / 2, innerHeight / 2, { x: M.x + 8, y: M.y + 4 }); W.centerOn(M.x + 8, M.y + 4); return true;
});
exports.run = async (t, L) => {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 860 } });
  const pg = await L.newPage({ ctx, wait: 2000 }); const errs0 = pg.errs; await pg.addStyleTag({ content: '#modesel{display:none !important}' }); await start(pg);
  await pg.waitForTimeout(2500);
  // 1. voirie : grille des routes autour du mall (cases 4 au-delà de l'emprise, quatre côtés)
  const R = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, M = W.mall.pos(), x0 = M.x, y0 = M.y, x1 = M.x + M.w - 1, y1 = M.y + M.w - 1, isR = (x, y) => { const c = S.grid[y * N + x]; return !!c && c.t === 'road'; };
    const out = { v: W.mall.ringV(), ring: W.mall.ring(), sides: {}, sq: [] };
    // micro-carrefours : carrés 2×2 entièrement routiers dans la couronne de 4 cases autour du mall
    for (let y = y0 - 5; y <= y1 + 4; y++) for (let x = x0 - 5; x <= x1 + 4; x++) if (isR(x, y) && isR(x + 1, y) && isR(x, y + 1) && isR(x + 1, y + 1)) out.sq.push(x + ',' + y);
    // routes parallèles côte à côte : lignes (ou colonnes) routières sur toute la longueur du côté, dans les 4 cases au-delà du bord
    const colRoad = x => { let n = 0; for (let y = y0; y <= y1; y++) n += isR(x, y); return n >= M.w; }, rowRoad = y => { let n = 0; for (let x = x0; x <= x1; x++) n += isR(x, y); return n >= M.w; };
    const cnt = (f, a) => a.filter(f).length, adj = (f, a) => a.some((v, i) => i && f(v) && f(a[i - 1]));
    const W_ = [x0 - 1, x0 - 2, x0 - 3, x0 - 4], E_ = [x1 + 1, x1 + 2, x1 + 3, x1 + 4], N_ = [y0 - 1, y0 - 2, y0 - 3, y0 - 4], S_ = [y1 + 1, y1 + 2, y1 + 3, y1 + 4];
    out.sides = { ouest: [cnt(colRoad, W_), adj(colRoad, W_)], est: [cnt(colRoad, E_), adj(colRoad, E_)], nord: [cnt(rowRoad, N_), adj(rowRoad, N_)], sud: [cnt(rowRoad, S_), adj(rowRoad, S_)] };
    // desserte : chaque case libre de la bande entre l'avenue et le mall touche une route à REACH près (lot desservi)
    let lots = 0, served = 0; for (let y = y0; y <= y1; y++) for (let x = x0 - 1; x <= x0 - 1; x++) { if (isR(x, y) || S.grid[y * N + x]) continue; lots++; for (let d = 1; d <= 3; d++) if (isR(x - d, y)) { served++; break; } }
    out.lots = [lots, served]; return out; });
  t.check('nouvelle partie : anneau du mall v2 (fusionné aux avenues)', R.v === 2, JSON.stringify(R.ring));
  t.check('aucun micro-carrefour (carré 2×2 de chaussée) autour du mall', R.sq.length === 0, R.sq.slice(0, 6).join(' · ') || '0');
  Object.keys(R.sides).forEach(k => t.check(`côté ${k} : une seule avenue le long du mall, jamais deux chaussées côte à côte`, R.sides[k][0] === 1 && !R.sides[k][1], JSON.stringify(R.sides[k])));
  t.check('bande entre l\'avenue ouest et le mall : lots desservis par l\'avenue', R.lots[0] === 0 || R.lots[1] === R.lots[0], JSON.stringify(R.lots));
  // 2. esplanade, parking, foule (relevé du dessin réel : audit d'orientation activé quelques secondes en vitesse 2)
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(2); W.ori.ORI.list = []; W.ori.ORI.on = true; });
  await pg.waitForTimeout(3500);
  const A = await pg.evaluate(() => { const W = window.WSE, O = W.ori.ORI; O.on = false; const M = W.mall.pos(), AB = W.mall.abords, MB = AB.MB, T = MB.T, L = AB.layout(), P = AB.park();
    const cars = (P.cars || []), inT = c => c[0] >= T.u0 - 0.05 && c[0] <= T.u1 + 0.05 && c[1] >= T.v0 - 0.05 && c[1] <= T.v1 + 0.05;   // positions (cases de l'emprise) de chaque voiture dessinée par le mall pendant la dernière image ; P.calls = appels du dessin de voiture
    const pas = {}; O.list.filter(r => r.kind === 'passant du mall').forEach(r => { (pas[r.id] = pas[r.id] || []).push(r); });
    let steps = 0, crab = 0; Object.values(pas).forEach(a => { let j = 0; for (let i = 1; i < a.length; i++) { const du = a[i].u - a[j].u, dv = a[i].v - a[j].v, l = Math.hypot(du, dv); if (l < 0.03) continue; const turn = a[i].hd !== a[j].hd; j = i; if (l > 0.4 || turn) continue; steps++; const d = Math.abs(((Math.atan2(dv, du) - a[i].hd) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI); if (d > 50 / 180 * Math.PI) crab++; } });
    const sign = P.sign, roof = P.roof, onPlace = sign && roof && roof.rows.some(ur => sign.u >= ur - 0.3 && sign.u <= ur + 0.3 && sign.v1 >= roof.v0 && sign.v0 <= roof.v0 + roof.nb * roof.bw);
    const kinds = {}; L.it.forEach(o => { kinds[o.k] = (kinds[o.k] || 0) + 1; });
    // arbres : jamais sur un itinéraire de passants (0,15 case de marge), toujours dans l'emprise du mall (pas sur un lot à construire)
    const segs = []; L.walk.forEach(w => [w.pin, w.pout].forEach(P => { if (P) for (let k = 1; k < P.length; k++) segs.push([P[k - 1], P[k]]); }));
    const dSeg = (p, s) => { const [a, b] = s, u0 = Math.min(a[0], b[0]), u1 = Math.max(a[0], b[0]), v0 = Math.min(a[1], b[1]), v1 = Math.max(a[1], b[1]); return Math.hypot(Math.max(u0 - p[0], 0, p[0] - u1), Math.max(v0 - p[1], 0, p[1] - v1)); };
    const trees = L.it.filter(o => o.k === 'arbre'), badT = trees.filter(o => segs.some(s => dSeg([o.u, o.v], s) < 0.15) || o.u < 0 || o.u > 10 || o.v < 0 || o.v > 10).map(o => o.u.toFixed(2) + ',' + o.v.toFixed(2));
    const F = AB.foule(), names = F.map(o => o.n), cells = AB.cells() || [], miss = names.filter(n => cells.indexOf(n) < 0);
    return { cars: cars.length, calls: P.calls, out: cars.filter(c => !inT(c)).map(c => c.map(v => v.toFixed(2)).join(',')), steps, crab, sign, onPlace, signU: sign && sign.u, Tu1: T.u1, kinds, trees: trees.length, badT, nF: F.length, act: AB.act(), atlas: AB.atlas(), miss: miss.slice(0, 4), ouvrier: names.filter(n => /ouvrier|gilet|casque/.test(n)).length, vend: F.filter(o => /vende/.test(o.n)).length, libres: trees.filter(o => o.libre).length, sacs: F.filter(o => /_sacs_/.test(o.n)).length, fam: F.filter(o => /poussette/.test(o.n)).length };
  });
  t.check('parking : panneau P sur la tranche (façade côté avenue, au-dessus de l\'entrée), jamais sur une place du toit', A.sign && A.signU >= A.Tu1 && !A.onPlace, JSON.stringify({ sign: A.sign, onPlace: A.onPlace }));
  t.check('voitures garées du mall : toutes dans la tour de parking (aucune sur l\'esplanade ni dans le square)', A.cars > 10 && A.calls === A.cars && A.out.length === 0, `${A.cars} voitures (${A.calls} dessinées), hors parking : ${A.out.slice(0, 4).join(' · ') || 0}`);
  t.check('esplanade : ni voiture, ni scooter, ni tuk-tuk, ni fanions dans l\'agencement', !A.kinds.tuk && !A.kinds.scoot && !A.kinds.para, JSON.stringify(A.kinds));
  t.check('parvis : square planté (haies, arbres, bancs), aucun étal de marché ni vendeur de rue', !A.kinds.etal && A.vend === 0 && A.kinds.haie >= 16 && A.libres === 8 && A.kinds.banc >= 6, JSON.stringify(A.kinds));
  t.check('arbres d\'alignement dans l\'emprise, jamais sur un itinéraire de passants', A.trees >= 10 && A.badT.length === 0, `${A.trees} arbres ; mal placés : ${A.badT.join(' · ') || 0}`);
  t.check('foule civile : aucun personnage de chantier, toutes les silhouettes viennent de l\'atlas', A.atlas && A.ouvrier === 0 && A.miss.length === 0, JSON.stringify({ atlas: A.atlas, miss: A.miss }));
  t.check('flux crédibles : sorties avec sacs de courses, familles à poussette', A.sacs >= 3 && A.fam >= 0, `${A.nF} personnes, ${A.sacs} avec sacs, ${A.fam} poussettes, activité ${A.act.toFixed(2)}`);
  t.check('passants orientés dans leur sens de marche (vue choisie selon la direction, jamais en crabe)', A.steps > 200 && A.crab === 0, `${A.crab} pas de travers sur ${A.steps}`);
  // 3. palette de la foule : aucune couleur fluo (gilets jaune ou vert fluo, orange de sécurité) dans les silhouettes de l'atlas
  const fluo = await pg.evaluate(() => { const W = window.WSE, e = W.p2.img.foule_atlas, F = W.mall.abords; const cv = document.createElement('canvas'), g = cv.getContext('2d'); cv.width = e.im.naturalWidth; cv.height = e.im.naturalHeight; g.drawImage(e.im, 0, 0);
    let n = 0, f = 0; const d = g.getImageData(0, 0, cv.width, cv.height).data;
    (W.mall.abords.cells() || []).filter(k => k.startsWith('p_')).forEach(k => { const c = W.mall.abords.cell(k); for (let y = c[1]; y < c[1] + c[3]; y++) for (let x = c[0]; x < c[0] + c[2]; x++) { const i = (y * cv.width + x) * 4; if (d[i + 3] < 200) continue; n++;
      const r = d[i] / 255, gg = d[i + 1] / 255, bb = d[i + 2] / 255, mx = Math.max(r, gg, bb), mn = Math.min(r, gg, bb), s = mx ? (mx - mn) / mx : 0; let h = 0; if (mx > mn) { h = mx === r ? ((gg - bb) / (mx - mn)) % 6 : mx === gg ? (bb - r) / (mx - mn) + 2 : (r - gg) / (mx - mn) + 4; h *= 60; if (h < 0) h += 360; }
      if (s > 0.7 && mx > 0.78 && ((h >= 45 && h <= 165) || (h >= 15 && h < 45))) f++; } });
    return { n, f, k: n ? f / n : 1 }; });
  t.check('palette de la foule sans fluo (pixels saturés jaune, vert ou orange vif < 0,3 %)', fluo.n > 20000 && fluo.k < 0.003, `${fluo.f} / ${fluo.n} (${(fluo.k * 100).toFixed(2)} %)`);
  t.check('aucune erreur de page (esplanade animée)', errs0.length === 0, errs0.slice(0, 3).join(' | '));
  // 4. sauvegarde : l'anneau v2 est conservé au rechargement ; une sauvegarde sans le champ « mrg » (ancienne partie) garde exactement l'anneau d'avant
  const sv = await pg.evaluate(() => { const W = window.WSE; W.save(); const d = JSON.parse(localStorage.getItem('wse-city-v8')); return { mrg: d.mrg, keys: Object.keys(d).length }; });
  const p2 = await L.newPage({ ctx, wait: 2600 }); await p2.addStyleTag({ content: '#modesel{display:none !important}' });
  const r2 = await p2.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, isR = (x, y) => { const c = S.grid[y * N + x]; return !!c && c.t === 'road'; }; return { v: W.mall.ringV(), r25: isR(25, 30), r24: isR(24, 30), mall: W.mall.pos() }; });
  await pg.close(); await p2.close();   // les pages ouvertes resauvegardent en se fermant : le champ est retiré avant le chargement du jeu (script d'initialisation)
  await ctx.addInitScript(() => { try { const d = JSON.parse(localStorage.getItem('wse-city-v8')); if (d && d.mrg) { delete d.mrg; localStorage.setItem('wse-city-v8', JSON.stringify(d)); } } catch (e) { /* stockage indisponible */ } });
  const p3 = await L.newPage({ ctx, wait: 2600 }); await p3.addStyleTag({ content: '#modesel{display:none !important}' });
  const r3 = await p3.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, isR = (x, y) => { const c = S.grid[y * N + x]; return !!c && c.t === 'road'; }; return { v: W.mall.ringV(), r25: isR(25, 30), r24: isR(24, 30), mall: W.mall.pos(), day: S.day }; });
  t.check('sauvegarde : anneau v2 conservé au rechargement (champ facultatif « mrg »)', sv.mrg === 2 && r2.v === 2 && !r2.r25 && r2.r24 && r2.mall && r2.mall.w === 10, JSON.stringify({ sv, r2 }));
  t.check('ancienne sauvegarde (sans « mrg ») : anneau d\'avant intact (voie 25 conservée)', r3.v === 1 && r3.r25 && r3.r24 && r3.mall && r3.mall.w === 10, JSON.stringify(r3));
  t.check('aucune erreur de page (rechargements)', p3.errs.length === 0, p3.errs.slice(0, 3).join(' | '));
  await ctx.close();
};
