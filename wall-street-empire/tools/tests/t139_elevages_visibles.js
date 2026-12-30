// Élevages visibles (docs/journal/elevages.md). Rémy, devant la fenêtre intérieure d'un élevage de poulets : « tes poules sont trop grosses par rapport aux voitures…
// plus grosses que le tracteur » ; « améliore l'esthétique : récolte d'œufs et poules en train de COUVER, ou coq en train de MANGER ».
// Vérifie : scène dédiée par élevage (œufs, lait, porc, laine) ; tailles relatives (poule ≪ tracteur, vache ≈ petite voiture, ouvrier de référence) dans la scène et sur la carte ;
// activité (poules qui picorent et se déplacent, couveuses, coq qui mange puis chante, tapis d'œufs, alvéoles, palettes ; traite ; porcelets ; tonte au printemps) ;
// ferme rivale ouverte en lecture seule ; dessin de la carte sans valeur non finie et dans l'emprise ; la scène ne touche ni la trésorerie ni la production.
exports.name = 'Élevages visibles : scènes à l\'échelle, couvaison, ramassage des œufs, traite, tonte';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 1500 }); await pg.addStyleTag({ content: '#modesel{display:none !important}' }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  const sp = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, o = {}; W.setSpeed(0);
    const room = (x0, y0, m) => { for (let y = y0; y < y0 + m; y++) for (let x = x0; x < x0 + m; x++) { if (x >= window.WSE.GX1 || y >= N) return false; const j = y * N + x, d = S.dep[j]; if (W.ZONE[j] !== 0 || S.grid[j] || (d && !W.CROPS[d.k]) || (S.npcFarm && S.npcFarm[j])) return false; } return true; };
    ['fchicken', 'fcattle', 'fpig', 'fsheep'].forEach(k => { let best = null; for (let i = 0; i < N * N; i++) { const x = window.WSE.iX(i), y = window.WSE.iY(i); if (x < 0) continue; if (!room(x, y, 4) || W.footprintError(x, y, k)) continue; const d = Math.abs(x - 75) + Math.abs(y - 69); if (!best || d < best[0]) best = [d, x, y]; }
      if (best && W.place(best[1], best[2], k)) { const c = S.grid[best[2] * N + best[1]]; c.util = 1; o[k] = [c.x, c.y]; } }); return o; });
  t.check('quatre élevages posés (œufs, lait, porc, laine)', Object.keys(sp).length === 4, JSON.stringify(sp));
  const R = {};
  for (const k of Object.keys(sp)) {
    R[k] = await pg.evaluate(async ({ p }) => { const W = window.WSE, S = W.S, c = S.grid[p[1] * W.N + p[0]], cash0 = S.cash, out0 = c.out; W.openBuilding(p[0], p[1]);
      const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); await new Promise(r => setTimeout(r, 300)); c.util = 1;
      const sc = W.scene; if (!sc) return null; const snap = () => JSON.stringify((sc.hens || sc.cows || sc.pigs || sc.sheep || []).map(a => [a.x.toFixed(2), a.y.toFixed(2)]));
      const s0 = snap(), ck0 = sc.cock ? sc.cock.st : null, ckSeen = new Set(), tray0 = (sc.pal || 0) * 30 + (sc.tray || 0), mkS = new Set();
      for (let i = 0; i < 900; i++) { W.sceneFrame(1 / 30); if (sc.cock) ckSeen.add(sc.cock.st); if (sc.mk) mkS.add(sc.mk.in); }   // 30 s de scène
      const tw = sc.tw, m = sc.m, man = 42 * tw / 52, KM = window.WSE.ag.machMeta(), trac = KM && KM.frames && KM.frames.tracteur_SE ? KM.frames.tracteur_SE[2] * (tw / 22) / KM.s : null;
      return { lv: sc.lv, GW: sc.GW, vis: sc.ws.filter(w => !w.hidden).length, moved: snap() !== s0, ckSeen: [...ckSeen], ck0,
        n: { hens: (sc.hens || []).length, nests: (sc.nests || []).filter(n => n.hen >= 0).length, cows: (sc.cows || []).length, pigs: (sc.pigs || []).length, piglets: (sc.piglets || []).length, sheep: (sc.sheep || []).length, dog: !!sc.dog },
        trays: (sc.pal || 0) * 30 + (sc.tray || 0) - tray0 + (sc.pile || 0) * 120, belt: (sc.belt || []).length + (sc.tbl || 0), mk: sc.mk ? mkS.size >= 3 : null,
        sz: { hen: 0.45 * m / man, cow: 1.45 * m / man, cowL: 2.4 * m * 1.55 / man, henL: 0.5 * m, trac }, cash: S.cash === cash0, out: c.out === out0 }; }, { p: sp[k] });
    await pg.evaluate(() => { window.WSE.closeBuilding(); });
  }
  const E = R.fchicken, M = R.fcattle, P = R.fpig, Wo = R.fsheep;
  t.check('scène dédiée à chaque élevage (14 × 9 cases, plus de rangées de « poules-plantes » fauchées par une moissonneuse)', E && E.lv === 'egg' && M && M.lv === 'milk' && P && P.lv === 'pork' && Wo && Wo.lv === 'wool' && [E, M, P, Wo].every(r => r.GW === 14), JSON.stringify([E, M, P, Wo].map(r => r && [r.lv, r.GW])));
  t.check('échelle : poule ≈ 0,26 ouvrier de haut (0,45 m pour 1,75 m), vache ≈ 0,83 ouvrier au garrot', E.sz.hen > 0.2 && E.sz.hen < 0.32 && M.sz.cow > 0.7 && M.sz.cow < 0.95, JSON.stringify([E.sz, M.sz]));
  t.check('échelle : le tracteur 3D de la scène fait au moins 7 poules de long', E.sz.trac == null || E.sz.trac / E.sz.henL >= 7, JSON.stringify(E.sz));
  t.check('poulailler : 40 poules au parcours au moins, couveuses dans les nids, deux ouvriers seulement', E.n.hens >= 40 && E.n.nests >= 6 && E.vis === 2, JSON.stringify([E.n, E.vis]));
  t.check('poulailler vivant : les poules bougent, le coq mange puis monte au perchoir et chante, les œufs avancent sur le tapis et remplissent les alvéoles', E.moved && E.ckSeen.includes('eat') && E.ckSeen.includes('crow') && E.trays > 0, JSON.stringify([E.moved, E.ckSeen, E.trays, E.belt]));
  t.check('lait : troupeau (cornadis, pâturage), les vaches passent l\'une après l\'autre en salle de traite (3 au moins en 30 s)', M.n.cows >= 10 && M.moved && M.mk === true && M.vis === 2, JSON.stringify([M.n, M.mk, M.vis]));
  t.check('porc : truies et porcelets qui suivent leur mère', P.n.pigs >= 10 && P.n.piglets >= 5 && P.moved, JSON.stringify(P.n));
  t.check('laine : troupeau au pâturage et chien de berger', Wo.n.sheep >= 18 && Wo.n.dog && Wo.moved, JSON.stringify(Wo.n));
  t.check('la scène ne touche ni la trésorerie ni la production (jeu en pause)', [E, M, P, Wo].every(r => r.cash && r.out), JSON.stringify([E, M, P, Wo].map(r => [r.cash, r.out])));
  // tonte au printemps : tondeur et brebis assise ; hors saison, personne au plancher
  const ton = await pg.evaluate(async ({ p }) => { const W = window.WSE, S = W.S, o = {}; for (const d of [720 + 130, 720 + 300]) { S.day = d; W.openBuilding(p[0], p[1]); await new Promise(r => setTimeout(r, 200)); const sc = W.scene; for (let i = 0; i < 60; i++) W.sceneFrame(1 / 30);
      o[d - 720] = { vis: sc.ws.filter(w => !w.hidden).length, shorn: sc.sheep.filter(a => a.sh).length }; W.closeBuilding(); } return o; }, { p: sp.fsheep });
  t.check('tonte au printemps (tondeur au travail, brebis tondues), aucune tonte en automne', ton[130].vis === 2 && ton[300].vis === 1 && ton[130].shorn > 0, JSON.stringify(ton));
  // carte : bêtes à l'échelle de la voiture, dessin dans l'emprise et sans valeur non finie
  const mp = await pg.evaluate(({ sp }) => { const W = window.WSE, F = W.farmFx, S = W.S, o = { H: F.HERD };
    o.probe = Object.keys(sp).map(k => { const c = S.grid[sp[k][1] * W.N + sp[k][0]], pr = F.probe(c, 1000, 1.3), iso = W.gfx.iso, L0 = iso(c.x, c.y + c.h).x, R0 = iso(c.x + c.w, c.y).x, B0 = iso(c.x + c.w, c.y + c.h).y; return [k, pr.bad, pr.box[0] >= L0 - 20 && pr.box[2] <= R0 + 20 && pr.box[3] <= B0 + 20, F.herd(c, 0).length]; });
    o.p2 = ['fchicken', 'fcattle', 'fpig', 'fsheep'].map(n => W.vv.ok(n)); o.old = ['animal_poule', 'animal_vache'].map(n => W.vv.ok(n)); return o; }, { sp });
  const Hh = mp.H, car = 34;
  t.check('carte : poule 4,3 px, mouton 12, cochon 13, vache 20 pour une voiture de 34 px (poule ≤ 1/7 de voiture, vache ≈ 0,6 voiture)', Hh.fchicken[1] <= car / 7 && Hh.fcattle[1] / car > 0.5 && Hh.fcattle[1] / car < 0.7 && Hh.fsheep[1] < Hh.fcattle[1] && Hh.fpig[1] < Hh.fcattle[1], JSON.stringify(Hh));
  t.check('carte : troupeaux dessinés dans l\'emprise, aucune valeur non finie ; sprites 3D des élevages chargés, anciens sprites d\'animaux non embarqués', mp.probe.every(q => q[1] === 0 && q[2] && q[3] >= 4) && mp.p2.every(Boolean) && !mp.old.some(Boolean), JSON.stringify(mp.probe) + ' ' + JSON.stringify([mp.p2, mp.old]));
  // ferme rivale (rvb) : même scène, en lecture seule, sans donnée propre au joueur
  const rv = await pg.evaluate(async () => { const W = window.WSE; W.rvis.live('egg'); const c = W.rvis.of('lc:egg')[0]; if (!c) return null; W.openBuilding(c.x, c.y); await new Promise(r => setTimeout(r, 300)); const sc = W.scene; for (let i = 0; i < 120; i++) W.sceneFrame(1 / 30);
    const o = { owner: c.owner, lv: sc && sc.lv, hens: sc && sc.hens && sc.hens.length }; W.closeBuilding(); return o; });
  t.check('élevage rival (lecture seule) : même scène de poulailler', rv && rv.lv === 'egg' && rv.hens >= 40, JSON.stringify(rv));
  t.check('aucune erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' ; '));
};
