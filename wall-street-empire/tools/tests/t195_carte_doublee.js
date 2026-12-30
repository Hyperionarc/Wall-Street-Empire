// Carte doublée (Rémy : « double la taille de la carte mais ne modifie pas l'emplacement de la ville et du port ») : la grille passe de 100 × 100 à 100 × 200, toute la nouvelle terre est au sud.
// Vérifie : une partie 100 × 100 se recharge sans qu'une seule case existante change ; la campagne du sud est remplie ; ville et port en place ; on peut y bâtir ; aller-retour de sauvegarde ; minicarte 1:2.
exports.name = 'Carte doublée 100 × 200 : anciennes parties intactes, campagne du sud';
exports.run = async (t, L) => {
  const snap = () => { const W = window.WSE, S = W.S, o = { day: S.day, cash: Math.round(S.cash), len: S.grid.length, dep: [], b: [], z: [], sud: {} };
    for (let i = 0; i < 10000; i++) { const d = S.dep[i], c = S.grid[i]; o.dep.push(d ? d.k + ':' + Math.round(d.r) : 0); o.z.push(W.ZONE[i]); if (c && c.t !== 'road' && c.t !== 'part') o.b.push([i, c.t, c.owner || '', c.lvl | 0].join('|')); }
    for (let i = 10000; i < S.grid.length; i++) if (S.dep[i]) o.sud[S.dep[i].k] = (o.sud[S.dep[i].k] || 0) + 1; return o; };
  const ctx = await (await L.browser()).newContext({ viewport: { width: 1280, height: 860 } });
  let pg = await L.newPage({ ctx, wait: 1500 }); await L.setup(pg, { cash: 5e9 });
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.S.noEv = true; W.S.unlockAll = true; for (const k of ['fwheat', 's2', 's1']) for (let i = 0, n = 0; i < 10000 && n < 3; i++) { const x = i % 100, y = i / 100 | 0; if (!W.footprintError(x, y, k) && W.place(x, y, k)) { n++; i += 900; } } for (let i = 0; i < 10; i++) W.step(); W.save(); });
  const A = await pg.evaluate(snap);
  // sauvegarde ramenée au format d'avant : seules les 100 premières lignes
  const raw = await pg.evaluate(() => { const d = JSON.parse(localStorage.getItem('wse-city-v8')); d.g = d.g.slice(0, 10000); const k = Object.keys(d).find(k => Array.isArray(d[k]) && d[k].length > 500 && Array.isArray(d[k][0]) && typeof d[k][0][1] === 'string' && k !== 'g'); if (k) d[k] = d[k].filter(q => q[0] < 10000); return JSON.stringify(d); });
  await ctx.close(); const c2 = await (await L.browser()).newContext({ viewport: { width: 1280, height: 860 } });
  await c2.addInitScript(j => { try { if (!localStorage.getItem('wse-city-v8')) localStorage.setItem('wse-city-v8', j); } catch (e) { } }, raw);
  pg = await c2.newPage(); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); await pg.goto(L.URL); await pg.evaluate(() => window.WSE.setSpeed(0)); await pg.waitForTimeout(1500);
  const B = await pg.evaluate(snap), df = (a, b) => a.filter((v, i) => v !== b[i]).length;
  t.check('partie 100 × 100 rechargée : même jour, même trésorerie, grille de 20 000 cases', B.day === A.day && B.cash === A.cash && B.len === 20000, `jour ${A.day}/${B.day} · ${A.cash}/${B.cash} · ${B.len}`);
  t.check('aucune case existante ne change : bâtiments, gisements, ville et port', df(A.b, B.b) === 0 && A.b.length === B.b.length && df(A.dep, B.dep) === 0 && df(A.z, B.z) === 0, `bâtiments ${A.b.length}/${B.b.length} · gisements changés ${df(A.dep, B.dep)} · zones changées ${df(A.z, B.z)}`);
  const crops = ['wheat', 'corn', 'rapeseed', 'cotton', 'sugar', 'grapes', 'rubber'].filter(k => B.sud[k] > 20).length, ore = ['iron', 'copper', 'coal', 'bauxite', 'limestone', 'clay', 'oil', 'gas'].filter(k => B.sud[k] > 20).length;
  t.check('campagne du sud ajoutée : au moins 6 cultures et 7 minerais, forêts comprises', crops >= 6 && ore >= 7 && B.sud.wood > 200, JSON.stringify(B.sud));
  const r = await pg.evaluate(() => { const W = window.WSE, S = W.S; S.cash = 5e9; S.unlockAll = true; let farm = 0, mine = 0; for (let i = 10000; i < 20000; i++) { const d = S.dep[i], x = i % 100, y = i / 100 | 0; if (!farm && d && d.k === 'wheat' && !W.footprintError(x, y, 'fwheat') && W.place(x, y, 'fwheat')) farm = i; } const cv = document.getElementById('mm'), b = cv.getBoundingClientRect(); for (let i = 0; i < 30; i++) W.step(); W.save();
    return { farm, port: Array.from({ length: 10000 }, (_, i) => W.ZONE[i + 10000]).filter(z => z === 1 || z === 2 || z === 4).length, mm: [cv.width, cv.height, Math.round(b.width), Math.round(b.height)], day: S.day, cash: S.cash }; });
  t.check('on peut bâtir au sud (ferme de blé), et ni ville ni port n\'y apparaissent', r.farm > 0 && r.port === 0, JSON.stringify(r));
  t.check('minicarte au format 1:2', Math.abs(r.mm[1] / r.mm[0] - 2) < 0.01, r.mm.join('×'));
  await pg.reload(); await pg.waitForTimeout(1200); const C = await pg.evaluate(f => { const S = window.WSE.S, c = S.grid[f]; let n = 0; for (let i = 10000; i < 20000; i++) if (S.dep[i]) n++; return { day: S.day, t: c && c.t, n, len: S.grid.length }; }, r.farm);
  t.check('aller-retour de sauvegarde : la ferme du sud et ses gisements reviennent, aucune erreur de page', C.t === 'fwheat' && C.len === 20000 && C.day >= r.day && C.n > 1500 && pg.errs.length === 0 && Number.isFinite(r.cash), JSON.stringify(C) + ' ' + pg.errs.slice(0, 2).join(' | '));
  await c2.close();
};
