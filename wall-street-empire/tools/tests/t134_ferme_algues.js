// Ferme d'algues high-tech (docs/journal/algues.md) : bâtiment débloqué par la R&D, constructible par TOUTES les castes (avantage mesurable à l'exploitant agricole),
// récolte constante (aucune saison), bioraffinerie à valorisations (bio-pétrole, bioplastique, chimie et pharma, biomasse) qui sort des biens EXISTANTS (substituts, recettes
// inchangées), accélération mesurée du développement des médicaments, rivaux IA qui en exploitent (visibles, lecture seule, fournisseurs), sauvegarde rétro-compatible,
// scène intérieure, fiches du Guide ; 0 erreur de page. Captures (deviceScaleFactor 2) si WSE_SHOTS est défini.
exports.name = 'Ferme d\'algues : R&D, castes, récolte constante, bioraffinerie, rivaux';
const OUT = process.env.WSE_SHOTS || '';
exports.run = async (t, L) => {
  if (OUT) require('fs').mkdirSync(OUT, { recursive: true });
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: OUT ? 2 : 1 });
  const shot = async (pg, n) => { if (OUT) await pg.screenshot({ path: OUT + '/algues_' + n + '.jpg', type: 'jpeg', quality: 72 }); };
  const pg = await L.newPage({ ctx, wait: 900 }); await L.setup(pg, { cash: 5e9 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  await pg.evaluate(() => { window.__spot = () => { const W = window.WSE, N = W.N; for (let y = 32; y < 70; y++) for (let x = 60; x < window.WSE.GX1 - 4; x++) if (!W.footprintError(x, y, 'falgae')) return [x, y]; return null; }; });
  // ---- 1. Recherche et recettes existantes
  const r0 = await pg.evaluate(() => { const W = window.WSE, S = W.S; S.unlockAll = false; S.tech = {}; const e = W.footprintError(70, 40, 'falgae'); const T = W.TECHS.find(x => x.id === 'algae'), T2 = W.TECHS.find(x => x.id === 'algae2');
    return { e, T: !!T, T2: T2 && T2.req.join(','), rec: JSON.stringify(['chem', 'plastic', 'api', 'circuit', 'tfabric'].map(k => { const i = W.RECIPES[k].in, k0 = Object.values(i)[0]; const o = {}; Object.keys(i).forEach(g => { o[g] = +(i[g] / k0).toFixed(4); }); return o; })), good: W.GOODS.algae && W.GOODS.algae.grp, menu: W.FAMS.agri.some(f => f[1].indexOf('falgae') >= 0) }; });
  t.check('ferme d\'algues débloquée par la R&D (« Biotechnologie des microalgues », puis « Biomolécules marines »), dans le menu Agriculture', /Recherche requise : Biotechnologie des microalgues/.test(r0.e) && r0.T && r0.T2 === 'algae' && r0.menu && r0.good === 'raw', r0.e);
  t.check('recettes existantes inchangées (produits chimiques, plastique, principes actifs, cartes électroniques, textiles techniques)', r0.rec === JSON.stringify([{ oil: 1, salt: 0.8333, sulfur: 0.3333 }, { oil: 1 }, { chem: 1, sugar: 0.3333, phosphate: 0.1667 }, { wire: 1, plastic: 0.6667, silicon: 0.3333, ingot: 0.1333 }, { fabric: 1, plastic: 1 }]), r0.rec);
  // ---- 2. Toutes les castes construisent ; avantage mesurable de l'exploitant agricole
  const cs = await pg.evaluate(() => { const W = window.WSE, S = W.S, out = {}; S.tech = { algae: 1 };
    ['industriel', 'promoteur', 'banquier', 'negociant', 'agriculteur', 'innovateur'].forEach(k => { W.setCaste(k); const sp = window.__spot(), e = W.footprintError(sp[0], sp[1], 'falgae'), c0 = S.cash, ok = W.place(sp[0], sp[1], 'falgae'), paid = c0 - S.cash, c = S.grid[sp[1] * W.N + sp[0]];
      out[k] = { e, ok: !!ok, paid }; if (c && c.t === 'falgae') { W.S.grid[sp[1] * W.N + sp[0]] = null; for (let oy = 0; oy < 3; oy++) for (let ox = 0; ox < 3; ox++) { const i = (sp[1] + oy) * W.N + sp[0] + ox; if (S.grid[i] && S.grid[i].t === 'part') S.grid[i] = null; } } });
    return out; });
  const all = Object.keys(cs).every(k => cs[k].ok && !cs[k].e), agri = cs.agriculteur.paid / cs.banquier.paid;
  t.check('les six castes peuvent construire une ferme d\'algues (aucune interdiction)', all, Object.keys(cs).map(k => k + ' ' + (cs[k].ok ? Math.round(cs[k].paid / 1e5) / 10 + ' M$' : 'refus ' + cs[k].e)).join(' · '));
  t.range('exploitant agricole : ferme d\'algues payée moins cher (rapport au prix payé par le banquier)', agri, 0.6, 0.85, '', 2);
  // ---- 3. Récolte constante toute l'année, valorisations, substituts dans les stocks existants
  const pr = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N; W.setCaste('industriel'); const sp = window.__spot(); W.place(sp[0], sp[1], 'falgae'); try { W.autoConnect(sp[0], sp[1]); } catch (e) {}
    const c = S.grid[sp[1] * N + sp[0]]; c.crew = 1; const H = [], mon = []; for (let d = 0; d < 200; d++) { window.T.frz(); W.step(); if (d > 20 && d % 15 === 0 && !(S.day <= (c.alertUntil || 0))) { H.push(c._ah); mon.push(S.day % 360); } }
    const modes = {}; ['fuel', 'plast', 'chem', 'bio'].forEach(m => { c.am = m; const st0 = {}; ['oil', 'plastic', 'chem', 'api', 'algae'].forEach(g => { st0[g] = S.stock[g] || 0; }); W.step(); modes[m] = { ak: c._ak, cq: Object.assign({}, c._cq), out: c.out, H: c._ah, inC: c.inCost }; });
    delete c.am; W.step(); const best = W.alg.best(); const auto = c._ak;
    return { x: c.x, y: c.y, H, mon, modes, best, auto, phk0: W.alg.phK() }; });
  const hmin = Math.min(...pr.H), hmax = Math.max(...pr.H);
  t.check('récolte constante sur l\'année (aucune saison) : écart max/min de la biomasse ≤ 3 %', pr.H.length >= 8 && hmax / hmin <= 1.03 && hmin > 0, `${pr.H.length} relevés (jours de l'année ${pr.mon[0]} à ${pr.mon[pr.mon.length - 1]}) · ${Math.round(hmin)} à ${Math.round(hmax)} u/j`);
  const M = pr.modes, rr = (m, g) => (M[m].cq[g] || 0) / M[m].H;
  t.check('valorisations : bio-pétrole → pétrole, bioplastique → plastique, chimie → produits chimiques, biomasse → biomasse séchée (+ tourteau vendu)', Math.abs(rr('fuel', 'oil') - 0.42) < 1e-6 && Math.abs(rr('plast', 'plastic') - 0.85) < 1e-6 && Math.abs(rr('chem', 'chem') - 0.62) < 1e-6 && M.bio.out > 0 && !Object.keys(M.bio.cq).length && M.fuel.out > 0 && M.fuel.inC > M.bio.inC,
    JSON.stringify(Object.keys(M).map(m => m + ':' + Object.keys(M[m].cq).map(g => g + ' ' + (M[m].cq[g] / M[m].H).toFixed(3)).join('+') + ' tourteau ' + (M[m].out / M[m].H).toFixed(2))));
  t.check('mode automatique : la valorisation la plus rentable au cours du jour', pr.auto === pr.best && ['fuel', 'plast', 'chem', 'bio'].indexOf(pr.auto) >= 0, pr.auto + ' / ' + pr.best);
  // ---- 4. R&D biomédicale : principes actifs et accélération mesurée des médicaments
  const ph = await pg.evaluate(p => { const W = window.WSE, S = W.S, c = S.grid[p.y * W.N + p.x]; S.tech.algae2 = 1; c.am = 'chem'; W.step(); const k1 = W.alg.phK(), api = (c._cq || {}).api || 0;
    const pk = W.PKEYS.find(k => W.PRODUCTS[k].pharma); const ps = S.prod[pk]; const st = ps.st, rnd0 = ps.rnd; ps.st = 'rnd'; ps.rnd = 1000; W.step(); const dA = 1000 - ps.rnd; c.am = 'fuel'; W.step(); ps.rnd = 1000; W.step(); const dB = 1000 - ps.rnd; ps.st = st; ps.rnd = rnd0; return { k1, api, dA, dB, pk }; }, pr);
  t.check('sans « Biomolécules marines » aucun effet ; avec, une ferme en chimie et pharma extrait des principes actifs et accélère le développement des médicaments de 6 %', pr.phk0 === 1 && Math.abs(ph.k1 - 1.06) < 1e-9 && ph.api > 0 && Math.abs(ph.dA / ph.dB - 1.06) < 0.002, `facteur ${pr.phk0} → ${ph.k1} · principes actifs ${Math.round(ph.api)} u/j · avancement ${ph.pk} ${ph.dA.toFixed(3)} contre ${ph.dB.toFixed(3)} par jour`);
  // ---- 5. Fiche, scène intérieure animée et valorisation au clic
  await pg.evaluate(p => { const W = window.WSE; W.centerOn(p.x + 1, p.y + 1); W.openBuilding(p.x, p.y); }, pr); await pg.waitForTimeout(1600);
  const fi = await pg.evaluate(p => { const W = window.WSE, bv = document.getElementById('bview'), txt = bv.innerText, cap = (document.getElementById('bcap') || {}).textContent || ''; const btn = bv.querySelector('[data-act="am:plast"]'); if (btn) btn.click(); const c = W.S.grid[p.y * W.N + p.x];
    return { txt: txt.replace(/\s+/g, ' '), cap, sk: W.scene && W.scene.sk, am: c.am, btn: !!btn }; }, pr);
  t.check('fiche : eau, nutriments et CO₂, biomasse, valorisations comparées ; scène « algae » et légende', /Nutriments et CO₂/.test(fi.txt) && /Biomasse récoltée/.test(fi.txt) && /Bioraffinerie · valorisation/i.test(fi.txt) && /Bio-pétrole/.test(fi.txt) && fi.sk === 'algae' && /Biomasse .* u\/jour/.test(fi.cap), fi.cap + ' | ' + fi.sk);
  t.check('choisir une valorisation dans la fiche (clic, sans pop-up)', fi.btn && fi.am === 'plast', fi.am);
  await shot(pg, '2_interieur');
  await pg.evaluate(() => window.WSE.closeBuilding()); await pg.waitForTimeout(600); await shot(pg, '1_carte');
  // ---- 6. Rivaux : un agriculteur IA ouvre une ferme d'algues (décision de caste), visible, en lecture seule, fournisseur
  const rv = await pg.evaluate(() => { const W = window.WSE, S = W.S, r = S.rivals.find(x => x.caste === 'agriculteur'); const d0 = S.day; S.day = Math.max(S.day, W.alg.K.ALG_RIV_D);
    let c = null; for (let i = 0; i < 8 && !c; i++) { r.cash = Math.max(r.cash, 2e8); r.acts = 1 + 4 * i; W.riv.casteAct(r); c = W.rvis.all().find(q => q.t === 'falgae' && q.owner === r.id); }
    S.day = d0; W.step(); if (!c) return { ok: false };
    const sups = ['oil', 'plastic', 'chem'].map(g => W.rvis.sups(g).filter(s => /Bioraffinerie/.test(s.name)).length);
    return { ok: true, x: c.x, y: c.y, owner: c.owner, rid: r.id, out: c.out, cq: c._cq, pRev: c.pRev, lab: W.mapLabel(c.x, c.y), sups, mine: window.T.owned().some(q => q === c), log: (r.log || []).slice(-2) }; });
  t.check('un rival agriculteur IA ouvre une ferme d\'algues (vrai bâtiment avec propriétaire) qui produit', rv.ok && rv.owner === rv.rid && rv.pRev > 0 && Object.keys(rv.cq || {}).length >= 1 && !rv.mine, JSON.stringify(rv).slice(0, 300));
  if (rv.ok) {
    t.check('sa production est en vente (fournisseur « Bioraffinerie d\'algues de X »)', rv.sups.some(n => n > 0), rv.sups.join(','));
    await pg.evaluate(p => { window.WSE.rvis.open(p.x, p.y); }, rv); await pg.waitForTimeout(900);
    const ro = await pg.evaluate(() => { const bv = document.getElementById('bview'); return { ro: bv.classList.contains('rvro'), sub: document.getElementById('bsub').textContent, txt: bv.innerText.replace(/\s+/g, ' '), sk: window.WSE.scene && window.WSE.scene.sk }; });
    t.check('ferme d\'algues rivale ouvrable en lecture seule (scène, bassins, propriétaire)', ro.ro && /Rival IA · lecture seule/.test(ro.sub) && /Bassins et photobioréacteurs/.test(ro.txt) && ro.sk === 'algae', ro.sub + ' | ' + ro.txt.slice(0, 400));
    await shot(pg, '3_rival'); await pg.evaluate(() => window.WSE.closeBuilding());
  }
  // ---- 7. Guide de l'agriculteur : fiche de la ferme d'algues ; Guide du fabricant : source additionnelle
  const gd = await pg.evaluate(async () => { const W = window.WSE; W.openGuide('plastic'); await new Promise(r => setTimeout(r, 200)); const a = document.getElementById('gview').innerText;
    document.querySelector('#gview [data-g="farm"]').click(); await new Promise(r => setTimeout(r, 150)); const bt = document.querySelector('#gview [data-g="fsel:algae"]'); if (bt) bt.click(); await new Promise(r => setTimeout(r, 200));
    const b = document.getElementById('gview').innerText; return { a: a.replace(/\s+/g, ' '), b: b.replace(/\s+/g, ' '), bt: !!bt }; });
  t.check('Guide du fabricant (plastique) : la ferme d\'algues est une source additionnelle ; Guide de l\'agriculteur : fiche complète', /Source additionnelle : la ferme d'algues/.test(gd.a) && gd.bt && /Bioraffinerie : valorisations/.test(gd.b) && /constante toute l'année/.test(gd.b), gd.b.slice(0, 200));
  await shot(pg, '4_guide'); await pg.evaluate(() => { document.getElementById('gview').hidden = true; });
  // ---- 8. Sauvegarde et rechargement : valorisation et ferme rivale gardées ; ancienne sauvegarde sans ces champs intacte
  const sv = await pg.evaluate(p => { const W = window.WSE; W.save(); const d = JSON.parse(localStorage.getItem('wse-city-v8')); const c = W.S.grid[p.y * W.N + p.x]; return { am: c.am, rvb: (d.rvb || []).filter(q => q[2] === 'falgae').length, n: window.T.owned().length }; }, pr);
  await pg.reload(); await pg.waitForTimeout(1200); await L.inject(pg); await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  const rl = await pg.evaluate(p => { const W = window.WSE; W.setSpeed(0); const c = W.S.grid[p.y * W.N + p.x]; W.step(); return { t: c && c.t, am: c && c.am, rvb: W.rvis.all().filter(q => q.t === 'falgae').length, n: window.T.owned().length, h: c && c._ah, nan: window.T.scan().length }; }, pr);
  t.check('sauvegarde : valorisation choisie et ferme d\'algues rivale (rvb) rechargées, production reprise', rl.t === 'falgae' && rl.am === sv.am && rl.rvb === sv.rvb && rl.n === sv.n && rl.h > 0 && rl.nan === 0, JSON.stringify({ sv, rl }));
  const old = await pg.evaluate(() => { const W = window.WSE; W.save(); const d = JSON.parse(localStorage.getItem('wse-city-v8')); (d.g || []).forEach(r => { if (Array.isArray(r) && r[20] && typeof r[20] === 'object') delete r[20].am; }); d.rvb = (d.rvb || []).filter(q => q[2] !== 'falgae'); localStorage.setItem('wse-city-v8', JSON.stringify(d)); Storage.prototype.setItem = function () {}; return true; });
  await pg.reload(); await pg.waitForTimeout(1200); await L.inject(pg);
  const ol = await pg.evaluate(p => { const W = window.WSE; W.setSpeed(0); const c = W.S.grid[p.y * W.N + p.x]; for (let i = 0; i < 2; i++) W.step(); return { t: c && c.t, am: c && c.am, h: c && c._ah, nan: window.T.scan().length }; }, pr);
  t.check('sauvegarde sans les champs facultatifs : rechargée, valorisation automatique, aucune valeur invalide', old && ol.t === 'falgae' && !ol.am && ol.h > 0 && ol.nan === 0, JSON.stringify(ol));
  t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' | '));
  await ctx.close();
};
