// Responsable Marina et front de mer (demande de Rémy) : « une PLAGE plutôt que 2 arbres sur une bande sablée, avec des gens qui bronzent », « une ZONE OÙ ON PUISSE
// CONSTRUIRE, qu'on voie bien — laisse-la en JAUNE », « des R+2 auraient été largement suffisants », « un HÔTEL DU PORT, un peu plus large, avec dessus une PISCINE »,
// « je ne vois pas le CHANTIER NAVAL » (docs/journal/marina_plage.md).
// Vérifie : plage publique sur la rive nord de la baie (sable, ni gisement ni arbre, pose refusée avec un message, baigneurs selon la saison, eau du bord) ; lots jaunes
// autour de la marina desservis par le boulevard de la plage ; gabarits (R+2, hôtel R+3 sur 1 × 2 cases) ; zone du chantier naval (lots libres, chantier du joueur posé
// avec l'aide de la zone portuaire, rien d'interdit ailleurs) ; chantier de la ville qui avance (cale, mise à l'eau, livraison) ; clientèle de la plage dans le pôle
// nautique (saison) ; sauvegarde ; ancienne partie : quartier ajouté sans toucher au bâtiment du joueur ; 0 erreur de page.
const fs = require('fs'), path = require('path');
exports.name = 'Marina et plage : plage, lots jaunes, Hôtel du Port, zone et chantier naval';
exports.run = async (t, L) => {
  const meta = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'sprites_procedural', 'meta.json'), 'utf8'));
  const pg = await L.newPage({ wait: 2000 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  const a = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, P = W.mpq, F = W.fdm, o = {}; S.noEv = true;
    const beach = [], sz = [], yard = [], bath = []; for (let i = 0; i < N * N; i++) { const v = P.MPC[i]; if (v === 3) beach.push(i); else if (v === 5) sz.push(i); else if (v === 6) yard.push(i); else if (v === 7) bath.push(i); }
    o.beach = { n: beach.length, free: beach.every(i => !S.grid[i] && !S.dep[i]), sea: bath.length, err: W.footprintError(80, 17, 's1'), lab: W.mapLabel(80, 17).t };
    let lots = 0, lotsFree = 0, npc = []; for (let i = 0; i < N * N; i++) if (F.FDM_C[i] === 2) { lots++; const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'fdm') npc.push(F.kind(c) + ':' + c.floors); else if (!c && !S.dep[i] && !W.footprintError(window.WSE.iX(i), window.WSE.iY(i), 'slux')) lotsFree++; }
    const road = (x, y) => !!(S.grid[y * N + x] && S.grid[y * N + x].t === 'road');
    o.lots = { n: lots, free: lotsFree, npc, blvd: [75, 79, 83].every(x => road(x, 14)) && [14, 16, 18].every(y => road(74, y)), yardRoad: [73, 78, 83].every(x => road(x, 30)) };
    o.hotel = { pair: P.pair(S.grid[19 * N + 75]) && P.pair(S.grid[20 * N + 75]), lab: W.mapLabel(75, 19).t, fl: S.grid[19 * N + 75].floors };
    // zone du chantier : lots libres ; un chantier du joueur posé dans la zone touche l'aide de la zone portuaire ; ailleurs, la pose reste libre (sans cette aide)
    o.sz = { n: sz.length, yard: yard.length, free: sz.filter(i => !S.grid[i] && !S.dep[i]).length, lab: W.mapLabel(86, 29).t, yardErr: W.footprintError(84, 32, 'shipyd'), yardLab: W.mapLabel(85, 33) };
    o.aid = { zone: W.zn.buildAid(86, 27, 7.5e6, 'shipyd'), shop: W.zn.buildAid(86, 27, 7.5e6, 'slux') };
    let elsewhere = null; for (let y = 2; y < 15 && !elsewhere; y++) for (let x = 80; x < 92; x++) if (!W.footprintError(x, y, 'shipyd')) { elsewhere = [x, y]; break; }
    o.aid.out = elsewhere ? W.zn.buildAid(elsewhere[0], elsewhere[1], 7.5e6, 'shipyd') : -1; o.elsewhere = elsewhere;
    const c0 = S.cash; o.place = !W.footprintError(86, 27, 'shipyd') && !!W.place(86, 27, 'shipyd'); o.paid = c0 - S.cash;
    const Y = S.grid[27 * N + 86]; o.zcard = Y ? W.zn.card(Y) : '';
    // chantier de la ville : la coque avance sur la cale, est mise à l'eau (60 %), armée à quai puis livrée
    const seq = []; for (let d = 0; d < 160; d += 2) { const st = P.yard(d); seq.push(st.slip.map(q => q.k + ':' + q.pr.toFixed(2)).join(',') + '|' + st.afloat.map(q => q.k).join(',') + '|' + (st.done ? st.done.k : '')); }
    const h = (d, w) => { const st = P.yard(d), q = (w === 'done' ? (st.done ? [st.done] : []) : st[w]).find(x => x.id === 7000); return q ? q.pr : null; };   // première coque (id 7000)
    o.ycyc = { slip0: h(2, 'slip'), slip1: h(18, 'slip'), afloat: h(32, 'afloat'), done: h(50, 'done'), kinds: [...new Set(seq.join('|').match(/[a-z]+(?=:)/g))] };
    // saisons : la plage se remplit l'été, se vide l'hiver ; la plage entre dans le pôle nautique (source 'p') et dans les dépenses des visiteurs
    const day0 = S.day, bs = []; for (let d = 0; d < 120; d += 10) { S.day = d; bs.push(P.bathers()); } S.day = day0; o.bathers = { max: Math.max(...bs), min: Math.min(...bs) };
    for (let d = 0; d < 40; d++) W.step(); o.V = F.V(); o.pP = S.fdmP && S.fdmP.p; o.src = F.src().map(s => s.k);
    o.lot = { beachFront: F.pole(78, 15), trf: Math.round(100 * F.trf(78, 15)) };
    o.scan = window.T.scan().slice(0, 5);
    W.save(); o.sv = { v: S.mpV, yard: !!(S.grid[27 * N + 86] && S.grid[27 * N + 86].t === 'shipyd'), beach: beach.length, roads: o.lots.blvd };
    return o;
  });
  t.info(JSON.stringify({ beach: a.beach, lots: a.lots, hotel: a.hotel, sz: a.sz, aid: a.aid, ycyc: a.ycyc, bathers: a.bathers, V: a.V, pP: a.pP, lot: a.lot }).slice(0, 1800));
  t.check('plage publique sur la rive nord de la baie : sable sans gisement ni bâtiment, eau du bord, pose refusée (plage publique), survol « Plage de la baie »',
    a.beach.n >= 20 && a.beach.free && a.beach.sea >= 6 && /Plage publique/.test(a.beach.err) && /Plage de la baie/.test(a.beach.lab), JSON.stringify(a.beach));
  t.check('plage vivante selon la saison : beaucoup de baigneurs l\'été, peu l\'hiver', a.bathers.max > 400 && a.bathers.min < 0.4 * a.bathers.max, JSON.stringify(a.bathers));
  t.check('zone constructible autour de la marina : au moins 30 lots jaunes, plus de 20 libres pour le joueur, boulevard de la plage et rue du quai desservis', a.lots.n >= 30 && a.lots.free >= 20 && a.lots.blvd, JSON.stringify(a.lots));
  t.check('gabarits : commerces de la ville en R+2 (3 niveaux), Hôtel du Port en R+3 sur deux cases', a.lots.npc.every(s => /^hotel:4$|:3$/.test(s)) && a.hotel.pair && a.hotel.fl === 4 && /Hôtel du Port/.test(a.hotel.lab), JSON.stringify(a.hotel) + ' ' + a.lots.npc.join(' '));
  const H = meta.fdm_hotel, C = meta.fdm_facade_cafe, B = meta.fdm_facade_boutique;
  t.check('sprites : hôtel sur 1 × 2 cases, façades du quai plus basses (R+2 : image ≤ 560 px de haut pour 408 de large)', H.cases[0] === 1 && H.cases[1] === 2 && C.h <= 560 && B.h <= 560 && ['plage_parasols', 'plage_bain', 'plage_poste'].every(n => meta[n]), `hôtel ${H.cases} ${H.w}×${H.h} · café ${C.h} · boutique ${B.h}`);
  t.check('zone du chantier naval visible : bande côtière de lots libres, chantier de la ville sur 3 × 3 cases (refus de pose clair), route depuis la départementale',
    a.sz.n >= 20 && a.sz.free === a.sz.n && a.sz.yard === 9 && /Chantier naval de la ville/.test(a.sz.yardErr) && /Zone du chantier naval/.test(a.sz.lab) && a.lots.yardRoad, JSON.stringify(a.sz));
  t.check('incitation, pas obligation : ton chantier dans la zone touche l\'aide de la zone portuaire ; ailleurs sur la côte il reste posable, sans cette aide ; un commerce n\'y a aucune aide',
    a.place && a.aid.zone > 0 && a.aid.shop === 0 && !!a.elsewhere && a.aid.out === 0 && /Zone portuaire/.test(a.zcard), JSON.stringify(a.aid) + ' ' + JSON.stringify(a.elsewhere) + ' ' + (a.zcard || '').slice(0, 80));
  t.check('le chantier de la ville travaille : coque qui avance sur la cale, mise à l\'eau, armement à quai, livraison ; plusieurs types de navires',
    a.ycyc.slip1 > a.ycyc.slip0 && a.ycyc.afloat >= 0.6 && a.ycyc.afloat < 1 && a.ycyc.done === 1 && a.ycyc.kinds.length >= 3 && /en construction|livré/.test(a.sz.yardLab.s), JSON.stringify(a.ycyc) + ' ' + a.sz.yardLab.s);
  t.check('marché de la plage : source « plage » du pôle nautique, touristes de l\'été dans les dépenses des visiteurs, lots du bord de plage fréquentés',
    a.src.includes('p') && a.pP > 0 && a.V.beach >= 0 && a.V.sp > 0 && a.lot.beachFront > 0.2, JSON.stringify({ src: a.src, pP: a.pP, V: a.V, lot: a.lot }));
  t.check('aucune valeur non finie dans l\'état', !a.scan.length, a.scan.join(' '));
  // sauvegarde et rechargement
  const p2 = await pg.context().newPage(); p2.errs = []; p2.on('pageerror', x => p2.errs.push(x.message)); await p2.goto(L.URL); await p2.waitForTimeout(1800);
  const re = await p2.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, P = W.mpq; W.setSpeed(0); let b = 0; for (let i = 0; i < N * N; i++) if (P.MPC[i] === 3) b++;
    const road = (x, y) => !!(S.grid[y * N + x] && S.grid[y * N + x].t === 'road'); const o = { v: S.mpV, yard: !!(S.grid[27 * N + 86] && S.grid[27 * N + 86].t === 'shipyd'), beach: b, roads: [75, 79, 83].every(x => road(x, 14)) && [14, 16, 18].every(y => road(74, y)), pair: P.pair(S.grid[19 * N + 75]) };
    // ancienne partie simulée : un bâtiment du joueur sur une case de plage (posée avant la plage), puis la sauvegarde perd mpV, fdmV et les commerces du quai
    P.MPC[17 * N + 80] = 0; o.shop = !W.footprintError(80, 17, 's1') && !!W.place(80, 17, 's1'); P.MPC[17 * N + 80] = 3; W.save();
    const k = 'wse-city-v8', d = JSON.parse(localStorage.getItem(k)); delete d.mpV; delete d.fdmV; delete d.fdmP; d.cty = (d.cty || []).filter(q => q[2] !== 'fdm'); localStorage.setItem(k, JSON.stringify(d));
    const set0 = Storage.prototype.setItem; Storage.prototype.setItem = function (kk, v) { if (kk !== k) set0.call(this, kk, v); };   // cette page ne réécrit plus la sauvegarde modifiée
    return o; });
  t.check('sauvegarde wse-city-v8 : plage, routes, Hôtel du Port et ton chantier relus à l\'identique', re.v === 1 && re.yard && re.beach === a.sv.beach && re.roads && re.pair, JSON.stringify(re));
  const p3 = await pg.context().newPage(); p3.errs = []; p3.on('pageerror', x => p3.errs.push(x.message)); await p3.goto(L.URL); await p3.waitForTimeout(1800);
  const old = await p3.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, P = W.mpq, F = W.fdm; W.setSpeed(0); let npc = 0, lots = 0; for (let i = 0; i < N * N; i++) { if (F.FDM_C[i] === 2) lots++; const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'fdm' && c.x === window.WSE.iX(i) && c.y === (window.WSE.iY(i))) npc++; }
    const c = S.grid[17 * N + 80], o = { v: S.mpV, fdm: S.fdmV, npc, lots, shop: !!(c && c.t === 's1'), mig: S.mig && S.mig.mp, beachDraw: P.MPC[18 * N + 79] === 3, road: !!(S.grid[14 * N + 79] && S.grid[14 * N + 79].t === 'road') };
    for (let d = 0; d < 3; d++) W.step(); o.ok = true; return o; });
  t.check('ancienne partie (sans mpV ni fdmV) : plage, lots, routes et commerces de la ville ajoutés, ton bâtiment posé sur la plage reste à toi, la partie continue',
    re.shop && old.v === 1 && old.fdm === 1 && old.npc >= 6 && old.lots >= 30 && old.shop && old.beachDraw && old.road && old.mig && old.mig.kept >= 1 && old.ok, JSON.stringify(old));
  t.check('0 erreur de page', pg.errs.length === 0 && p2.errs.length === 0 && p3.errs.length === 0, pg.errs.concat(p2.errs, p3.errs).slice(0, 3).join(' ; '));
  await pg.context().close();
};
