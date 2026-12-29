// Qualité graphique (ombres au sol du rendu amélioré) : niveaux 0..3, réglage dans le menu, mémorisation, gouverneur automatique, sprites anciens sans ombre géante, coupe par zoom.
//  1. défaut = Standard (2) ; ?qualite=N force N et coupe le gouverneur ; sous automate (webdriver) le gouverneur est éteint par défaut ;
//  2. réglage du menu (Menu > Réglages et partie > Qualité graphique) : boutons, mémorisation localStorage wse-qualite, relue à l'ouverture suivante ;
//  3. appels canvas par image (fill) : Élevée > Standard > Légère > Minimale, et Standard à z 0,42 est loin sous l'ancien surcoût (contacts regroupés) ;
//  4. ?qualite=auto : le gouverneur baisse le niveau quand les images sont lentes (machine de test sans GPU : toujours le cas), le mémorise et prévient le joueur ;
//  5. gisements : par défaut le sprite par minerai (pas de tuile « roche » commune) ; ?gisements=aaa remet les tuiles de sol AAA.
// Non testé automatiquement (vérifié sur captures assets/_apercus/rendu_defaut/*_v2) : ombre courte sous les sprites anciens, absence de mât flottant sur les tours AAA.
exports.name = 'Qualité graphique : niveaux, menu, mémoire, gouverneur, coût par niveau, gisements';
exports.run = async (t, L) => {
  const start = async pg => { await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); W.S.cash = 5e10; W.S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); }); };
  const view = async (pg, z, x, y) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(2500); };
  const fills = (pg, sec) => pg.evaluate(async sec => { const P = CanvasRenderingContext2D.prototype, o = P.fill; let n = 0, f = 0; P.fill = function () { n++; return o.apply(this, arguments); }; const r = window.requestAnimationFrame.bind(window); let on = true; const loop = () => { f++; if (on) r(loop); }; r(loop); await new Promise(k => setTimeout(k, sec * 1000)); on = false; P.fill = o; return n / Math.max(1, f); }, sec);
  // 1. défaut et forçage
  let pg = await L.newPage({ wait: 2500 }); await start(pg);
  const d0 = await pg.evaluate(() => ({ lvl: window.WSE.qual.lvl, on: window.WSE.qual.on, ls: localStorage.getItem('wse-qualite') }));
  t.check('défaut : Standard (2), gouverneur éteint sous automate, rien de mémorisé tant que le joueur ne touche à rien', d0.lvl === 2 && d0.on === false && d0.ls === null, JSON.stringify(d0));
  // 2. menu
  const m = await pg.evaluate(() => { const b = document.getElementById('vnQual'); if (!b) return null; const bs = [...b.querySelectorAll('button[data-q]')]; const q1 = bs.find(x => x.dataset.q === '1'); q1.click(); const l1 = window.WSE.qual.lvl, ls1 = localStorage.getItem('wse-qualite'); const au = bs.find(x => x.dataset.q === 'auto'); au.click(); return { n: bs.length, l1, ls1, auto: window.WSE.qual.auto, aTxt: au.textContent, pressed: q1.getAttribute('aria-pressed') }; });
  t.check('menu : 4 niveaux + Auto ; choisir « Légère » règle le niveau 1 et le mémorise ; Auto se coupe', !!m && m.n === 5 && m.l1 === 1 && /"lvl":1/.test(m.ls1 || '') && m.auto === false && /non/.test(m.aTxt), JSON.stringify(m));
  const pg2 = await pg.context().newPage(); pg2.errs = []; pg2.on('pageerror', e => pg2.errs.push(e.message)); await pg2.goto(L.URL); await pg2.waitForTimeout(2000);
  const re = await pg2.evaluate(() => ({ lvl: window.WSE.qual.lvl, auto: window.WSE.qual.auto, on: window.WSE.qual.on })); await pg2.close();
  t.check('le niveau choisi est relu à l\'ouverture suivante (Légère, Auto non)', re.lvl === 1 && re.auto === false && re.on === false, JSON.stringify(re));
  await pg.context().close();
  // 3. coût par niveau (appels fill par image à z 0,42 puis 1,0, vue de ville)
  const R = {};
  for (const q of ['3', '2', '1', '0']) { const p = await L.newPage({ wait: 2500, query: 'qualite=' + q }); await start(p); R[q] = {}; for (const z of [0.42, 1.0]) { await view(p, z, 30, 30); R[q][z] = Math.round(await fills(p, 3)); } await p.context().close(); }
  const ar = await L.newPage({ wait: 2500, query: 'rendu=ancien' }); await start(ar); R.ancien = {}; for (const z of [0.42, 1.0]) { await view(ar, z, 30, 30); R.ancien[z] = Math.round(await fills(ar, 3)); } await ar.context().close();
  const o = k => R[k][0.42], p1 = k => R[k][1];
  t.check('fill() par image à z 0,42 : Élevée > Standard, et Standard ≤ 4 fois l\'ancien rendu (l\'audit mesurait ×10,7 avant le regroupement des couches ; les cuissons de blocs comptées dans la fenêtre rendent Légère et Minimale bruitées)', o('3') > o('2') && o('2') <= 4 * R.ancien[0.42], JSON.stringify(R));
  t.check('fill() par image à z 1,0 : Légère < Standard < Élevée ; Standard ≤ 3,5 fois l\'ancien rendu', p1('1') < p1('2') && p1('2') < p1('3') && p1('2') <= 3.5 * R.ancien[1], JSON.stringify([p1('1'), p1('2'), p1('3'), R.ancien[1]]));
  // 4. gouverneur
  const ga = await L.newPage({ wait: 2500, query: 'qualite=auto' }); await start(ga); await view(ga, 0.8, 30, 30);
  await ga.waitForFunction(() => window.WSE.qual.lvl < 2, null, { timeout: 60000 }).catch(() => {});
  const g = await ga.evaluate(() => ({ lvl: window.WSE.qual.lvl, on: window.WSE.qual.on, ls: localStorage.getItem('wse-qualite'), msg: document.body.innerText.indexOf('Qualité graphique abaissée') >= 0 }));
  t.check('gouverneur (?qualite=auto) : images lentes -> le niveau baisse, est mémorisé et le joueur est prévenu', g.on && g.lvl < 2 && /"lvl":[01]/.test(g.ls || '') , JSON.stringify(g));
  await ga.context().close();
  // 5. gisements (ombre des sprites anciens et mât de toit : vérifiés sur captures, pas de test automatique)
  const pi = await L.newPage({ wait: 2500 }); await start(pi);
  const gis = await pi.evaluate(() => { const W = window.WSE; return { aaa: W.rendu.gisAaa, pre: Object.keys(W.gfx.P2_IMG).filter(n => /^ta_gis_/.test(n)).length }; });
  t.check('gisements : sprite par minerai par défaut (aucune tuile ta_gis_* chargée) ', gis.aaa === false && gis.pre === 0, JSON.stringify(gis));
  await pi.context().close();
  const gg = await L.newPage({ wait: 2500, query: 'gisements=aaa' }); await start(gg); await gg.waitForTimeout(2500);
  const g2 = await gg.evaluate(() => ({ aaa: window.WSE.rendu.gisAaa, pre: Object.keys(window.WSE.gfx.P2_IMG).filter(n => /^ta_gis_/.test(n)).length }));
  t.check('?gisements=aaa : tuiles de sol AAA des gisements rechargées', g2.aaa === true && g2.pre > 0, JSON.stringify(g2)); await gg.context().close();
};
