// Agriculture visible (docs/journal/agriculture_saisons.md). Rémy : « selon la saison, le champ a différentes formes » ; « proposer de planter EN AUTOMATIQUE selon la
// saisonnalité, et accorder les meilleurs rendements quand on a planté au bon moment et récolté au bon moment » ; « une moissonneuse-batteuse, un tracteur qui laboure ».
// Moteur : calendrier par culture (agStageAt), automatique par défaut (rendement 1 exactement : rien ne change pour les parties existantes), manuel avec rendement
// progressif selon l'écart au jour optimal de l'année, filet de sécurité, sauvegarde facultative ag. Visuels : état du champ sur la carte et dans la fenêtre intérieure.
exports.name = 'Agriculture visible : cycle des saisons, semis et moisson automatiques ou manuels, machines';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 1500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  const r = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, A = W.ag, o = {};
    const seq = g => { const q = []; let last = ''; for (let d = 0; d < 360; d++) { const s = A.stageAt(g, d, null); if (s.k !== last) { q.push([d, s.k]); last = s.k; } } return q; };
    o.seq = {}; ['wheat', 'corn', 'rapeseed', 'cotton', 'sugar', 'grapes', 'rubber'].forEach(g => { o.seq[g] = seq(g); });
    const at = (g, d) => A.stageAt(g, d, null).k;
    o.wheatJune = at('wheat', 168); o.wheatAug = at('wheat', 240); o.wheatOct = at('wheat', 272); o.wheatJan = at('wheat', 10);
    o.cornMar = at('corn', 90); o.cornApr = at('corn', 108); o.cornMay = at('corn', 125); o.cornOct = at('corn', 290);
    o.rapeMay = at('rapeseed', 110);
    // automatique : rendement 1, aucun champ sauvegardé
    const c = window.T.onDep('fwheat', 'wheat'); o.placed = !!c;
    o.autoY = A.yield(c); o.autoAg = c.ag === undefined || c.ag === null;
    // manuel : rendement d'une campagne selon l'écart (semis et moisson)
    const g = 'wheat', so = A.optAbs(g, 's', 255 + 360 * 3), ho = A.optAbs(g, 'h', 165 + 360 * 4);
    o.kPerfect = A.campaignK(g, so, ho);
    o.kS = [0, 7, 15, 30, 60].map(d => A.campaignK(g, so + d, ho)); o.kSe = [0, -7, -15, -30].map(d => A.campaignK(g, so + d, ho));
    o.kH = [0, 7, 15, 30].map(d => A.campaignK(g, so, ho + d)); o.kHe = [0, -5, -10, -20].map(d => A.campaignK(g, so, ho + d));
    // passage en manuel au milieu de la croissance : l'état visible ne saute pas
    S.day = 360 * 2 + 20; const before = A.stage(c, S.day).k; A.setAuto(c, false); o.manOn = !!(c.ag && c.ag.m); o.noJump = before === A.stage(c, S.day).k; o.jump = before + ' -> ' + A.stage(c, S.day).k;
    // moisson manuelle au jour optimal, puis semis au jour optimal ; la nouvelle récolte remplace l'ancienne à la fin de la moisson
    const hOpt = A.optAbs(g, 'h', S.day + 300); while (S.day < hOpt) { window.T.frz(); W.step(); }
    o.hv = A.harvest(c); o.hvStage = A.stage(c, S.day).k; for (let i = 0; i < 13; i++) { window.T.frz(); W.step(); }
    o.yAfterHv = A.yield(c); o.stubble = A.stage(c, S.day).k;
    const sOpt = A.optAbs(g, 's', S.day + 200); while (S.day < sOpt - 10) { window.T.frz(); W.step(); } o.plowBefore = A.stage(c, S.day).k;
    while (S.day < sOpt) { window.T.frz(); W.step(); } o.sow = A.sow(c); o.sowStage = A.stage(c, S.day).k; o.sowTwice = A.sow(c);
    // production : la ferme manuelle produit avec le facteur de sa dernière campagne
    o.outPos = c.out > 0;
    // filet de sécurité : une ferme manuelle jamais touchée est semée et moissonnée par le chef de culture, avec pénalité de retard (jamais zéro)
    const c2 = window.T.onDep('fwheat', 'wheat', 1); A.setAuto(c2, false); const d0 = S.day; let sown = null, hv = null, minY = 9;
    for (let i = 0; i < 760; i++) { window.T.frz(); W.step(); if (sown == null && c2.ag.s != null) sown = S.day - d0; if (hv == null && c2.ag.h != null) hv = S.day - d0; minY = Math.min(minY, A.yield(c2)); }
    o.safe = { sown, hv, y: A.yield(c2), minY };
    // sauvegarde : champ ag facultatif relu à l'identique ; une ferme automatique n'écrit rien
    const pk = JSON.stringify(A.pack(c)); W.save(); const raw = localStorage.getItem('wse-city-v8') || ''; let ok = false; try { ok = !!W.load(); } catch (e) { o.loadErr = String(e); }
    const c3 = W.S.grid[c.y * W.N + c.x]; o.saveOk = ok && !!c3 && JSON.stringify(A.pack(c3)) === pk; o.pk = pk;
    // fiche : bloc Saison (bouton automatique, fenêtres optimales, boutons manuels)
    o.html = A.html(c3).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    A.setAuto(c3, true); o.htmlAuto = A.html(c3).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '); o.backAuto = !A.plan(c3).man;
    o.nan = window.T.scan().length;
    return o;
  });
  const has = (q, k) => q.some(x => x[1] === k);
  const W = r.seq.wheat; t.check('blé : cycle complet sur l\'année (labour → semis → levée → croissance → maturation → moisson → chaume → prairie)', ['labour', 'semis', 'levee', 'croissance', 'maturation', 'recolte', 'chaume', 'vierge'].every(k => has(W, k)), W.map(x => x.join(':')).join(' '));
  t.check('blé d\'hiver : moisson fin juin, labour fin août, semis en septembre, vert en janvier', r.wheatJune === 'recolte' && r.wheatAug === 'labour' && r.wheatOct === 'levee' && r.wheatJan === 'croissance', [r.wheatJune, r.wheatAug, r.wheatOct, r.wheatJan].join(' '));
  t.check('maïs : labour au printemps (mars), semis en avril, levée en mai, moisson en octobre', r.cornMar === 'labour' && r.cornApr === 'semis' && r.cornMay === 'levee' && r.cornOct === 'recolte', [r.cornMar, r.cornApr, r.cornMay, r.cornOct].join(' '));
  t.check('colza : floraison jaune au printemps', r.rapeMay === 'fleur', r.rapeMay);
  t.check('vigne et hévéa (pérennes) : jamais labourés ni semés, repos d\'hiver et récolte', ['grapes', 'rubber'].every(g => !has(r.seq[g], 'labour') && !has(r.seq[g], 'semis') && has(r.seq[g], 'recolte') && has(r.seq[g], 'dormance')), '');
  t.check('automatique par défaut : rendement 1 exactement, rien de sauvegardé (parties existantes inchangées)', r.placed && r.autoY === 1 && r.autoAg, r.autoY);
  t.range('manuel au jour optimal de l\'année : meilleur rendement', r.kPerfect, 1.04, 1.05, '', 3);
  const dec = a => a.every((v, i) => !i || v < a[i - 1]);
  t.check('semis en retard ou en avance : pénalité progressive (strictement décroissante, jamais nulle)', dec(r.kS) && dec(r.kSe) && Math.min(...r.kS, ...r.kSe) > 0.4, r.kS.concat(r.kSe).map(v => v.toFixed(3)).join(' '));
  t.check('moisson en retard ou avant maturité : pénalité progressive (plus sévère avant maturité)', dec(r.kH) && dec(r.kHe) && r.kHe[2] < r.kH[1] && Math.min(...r.kH, ...r.kHe) > 0.3, r.kH.concat(r.kHe).map(v => v.toFixed(3)).join(' '));
  t.check('une semaine d\'écart coûte peu (< 3 %), un mois beaucoup (> 10 %)', r.kS[1] > r.kPerfect - 0.03 && r.kS[3] < r.kPerfect - 0.1, '');
  t.check('passage en manuel en cours de saison : le champ ne change pas d\'état', r.manOn && r.noJump, r.jump);
  t.check('moisson manuelle au jour optimal : moisson en cours, puis chaume et récolte à ~105 %', r.hv && r.hvStage === 'recolte' && r.stubble === 'chaume' && r.yAfterHv > 1.0, `${r.hv} ${r.hvStage} ${r.stubble} ${r.yAfterHv}`);
  t.check('avant le semis : sol labouré ; semis manuel une seule fois', r.plowBefore === 'labour' && r.sow && r.sowStage === 'semis' && !r.sowTwice, `${r.plowBefore} ${r.sow} ${r.sowStage} ${r.sowTwice}`);
  t.check('filet de sécurité : sans décision, semis et moisson faits par le chef de culture, rendement réduit mais jamais nul', r.safe.sown != null && r.safe.hv != null && r.safe.y > 0.5 && r.safe.y < 1 && r.safe.minY > 0.5, JSON.stringify(r.safe));
  t.check('sauvegarde wse-city-v8 : champ ag relu à l\'identique', r.saveOk, r.pk + (r.loadErr || ''));
  t.check('fiche : bloc Saison avec le réglage automatique, les dates optimales de l\'année et les boutons Semer / Moissonner', /Semis et récolte automatiques selon la saison : désactivés/.test(r.html) && /Semis optimal cette année/.test(r.html) && /Semer maintenant/.test(r.html) && /Moissonner maintenant/.test(r.html), r.html.slice(0, 300));
  t.check('retour en automatique', r.backAuto && /activés/.test(r.htmlAuto), r.htmlAuto.slice(0, 160));
  t.check('aucune valeur non finie dans l\'état', r.nan === 0, r.nan);
  t.check('aucune erreur de page', !pg.errs.length, pg.errs.slice(0, 3).join(' | '));
  await pg.context().close();
  // ---- visuels : la carte et la fenêtre intérieure montrent l'étape du cycle
  const pv = await L.newPage({ wait: 1500 }); await pv.addStyleTag({ content: '#modesel{display:none !important}' }); await L.setup(pv, { cash: 5e10 }); await L.inject(pv);
  const sp = await pv.evaluate(() => { const W = window.WSE, c = window.T.onDep('fwheat', 'wheat', 0); W.setSpeed(0); return c ? [c.x, c.y] : null; });
  const V = {};
  for (const [ph, d] of [['vierge', 720 + 215], ['labour', 720 + 248], ['semis', 720 + 260], ['croissance', 720 + 30], ['mur', 720 + 160], ['recolte', 720 + 171], ['chaume', 720 + 188]]) {
    await pv.evaluate(({ d, sp }) => { const W = window.WSE; W.S.day = d - 1; W.step(); W.S.day = d; const Z = W.zlv(); W.zoomTo(Z[0], 640, 450, { x: sp[0] + 1.5, y: sp[1] + 1.5 }); W.centerOn(sp[0] + 1, sp[1] + 1); }, { d, sp });
    await pv.waitForTimeout(450);
    V[ph] = await pv.evaluate(({ sp }) => { const W = window.WSE, cv = document.getElementById('view'), g = cv.getContext('2d'), r = cv.getBoundingClientRect(), k = cv.width / r.width, st = W.ag.stage(W.S.grid[sp[1] * W.N + sp[0]]);
      let R = 0, G = 0, B = 0, n = 0; [[0.7, 2.3], [0.9, 1.9], [1.3, 2.5], [0.6, 1.6]].forEach(q => { const s = W.tileToScreen(sp[0] + q[0], sp[1] + q[1]), x = Math.round((s.x - r.left) * k), y = Math.round((s.y - r.top) * k), D = g.getImageData(x - 3, y - 3, 6, 6).data; for (let i = 0; i < D.length; i += 4) { R += D[i]; G += D[i + 1]; B += D[i + 2]; n++; } });
      return { k: st.k, rgb: [R / n, G / n, B / n].map(Math.round) }; }, { sp });
    await pv.evaluate(({ sp }) => { window.WSE.openBuilding(sp[0], sp[1]); }, { sp }); await pv.waitForTimeout(700);
    V[ph].sc = await pv.evaluate(() => { const sc = window.WSE.scene; return sc ? { agc: !!sc.agc, m: (sc.agM || []).map(q => q[0]), vis: (sc.ws || []).filter(w => !w.hidden).length, rows: (sc.rows || []).length, st: sc.agSt && sc.agSt.k } : null; });
    await pv.evaluate(() => { window.WSE.closeBuilding && window.WSE.closeBuilding(); });
  }
  const C = V, gr = q => q.rgb[1] > q.rgb[0] + 8, gold = q => q.rgb[0] > q.rgb[2] + 60 && q.rgb[0] > 140, soil = q => q.rgb[0] > q.rgb[1] && q.rgb[0] < 150 && !gold(q);
  t.check('atlas des machines agricoles chargé', await pv.evaluate(() => window.WSE.ag.mach()), '');
  t.check('carte : prairie verte, sol labouré et semé brun, croissance verte, blé mûr doré, chaume paille (couleurs mesurées au centre du champ)', gr(C.vierge) && soil(C.semis) && gr(C.croissance) && gold(C.mur) && C.chaume.rgb[0] > 150, Object.keys(C).map(k => k + ':' + C[k].k + ' ' + C[k].rgb.join(',')).join(' | '));
  t.check('fenêtre intérieure : charrue au labour, semoir et 4 semeurs au semis, moissonneuse et benne à la moisson', C.labour.sc && C.labour.sc.agc && C.labour.sc.m.includes('labour') && C.semis.sc.m.includes('semoir') && C.semis.sc.vis === 4 && C.recolte.sc.m.includes('moissonneuse') && C.recolte.sc.m.includes('benne'), JSON.stringify([C.labour.sc, C.semis.sc, C.recolte.sc]));
  t.check('fenêtre intérieure : peu de monde hors semis (au plus 1 personne), plants debout en croissance et à maturité', ['vierge', 'croissance', 'mur', 'chaume', 'labour', 'recolte'].every(k => C[k].sc && C[k].sc.vis <= 1) && C.croissance.sc.rows === 8 && C.mur.sc.rows === 8, JSON.stringify(['vierge', 'croissance', 'mur', 'chaume'].map(k => C[k].sc)));
  t.check('aucune erreur de page (visuels)', !pv.errs.length, pv.errs.slice(0, 3).join(' | '));
  await pv.context().close();
};
