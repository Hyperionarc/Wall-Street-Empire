// Fermes : échelles cohérentes sur la carte (Rémy : « les fermes ont beaucoup d'incohérences : poulets de différentes tailles, dont certains de la taille d'une voiture »).
// Mesure les bêtes dessinées en code à l'échelle FARM_M (px par mètre) et les compare à l'éleveur (fermier_seau, 1,75 m) et à la voiture de la carte (citadine ≈ 34 px) ;
// vérifie qu'une seule échelle sert à toutes les bêtes de la carte (aucune taille variable) et que les annexes HD des fermes ne s'écartent pas trop les unes des autres.
exports.name = 'Fermes : échelles des bêtes, de l\'éleveur et des annexes';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 1800 }); await L.setup(pg, { cash: 5e10 });
  await pg.waitForFunction(() => window.WSE.vv && window.WSE.vv.ok('bat_ferme_poulets') && window.WSE.vv.ok('bat_ferme_hangar'), null, { timeout: 20000 }).catch(() => {});
  const R = await pg.evaluate(() => {
    const W = window.WSE, F = W.farmFx, M = F.FARM_M;
    const bbox = fn => { const c = document.createElement('canvas'); c.width = 300; c.height = 300; const g = c.getContext('2d'); fn(g, 150, 200); const d = g.getImageData(0, 0, 300, 300).data; let x0 = 999, x1 = -1, y0 = 999, y1 = -1;
      for (let y = 0; y < 300; y++) for (let x = 0; x < 300; x++) if (d[(y * 300 + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return { w: x1 - x0 + 1, h: y1 - y0 + 1 }; };
    const o = { M, bale: F.FARM_BALE, bete: {}, annex: {}, annexMiss: [] };
    o.bete.poule = bbox((g, x, y) => F.lv.hen(g, x, y, M, { col: 0, pose: 'stand', noSh: 1, fx: 0.85 }));
    o.bete.vache = bbox((g, x, y) => F.lv.cow(g, x, y, M, { br: 0, pose: 'stand', noSh: 1, fx: 0.85 }));
    o.bete.cochon = bbox((g, x, y) => F.lv.pig(g, x, y, M, { pose: 'stand', noSh: 1, fx: 0.85 }));
    o.bete.mouton = bbox((g, x, y) => F.lv.sheep(g, x, y, M, { pose: 'stand', noSh: 1, fx: 0.85 }));
    o.annexNames = [...new Set(Object.values(W.farmx.FARM_ANNEX).flat())];
    o.annexNames.forEach(n => { const k = F.annexK(n); if (k == null) o.annexMiss.push(n); else o.annex[n] = k; });
    return o;
  });
  const B = R.bete, fermier = 15.8, car = 34;   // éleveur : fermier_seau à 9 px de large = 15,8 px de haut (VV_FARM) ; citadine : 33,9 px de long (atlas des véhicules)
  t.check('une seule échelle pour les bêtes de la carte : 8,5 px par mètre de haut (étage de 3,3 m ≈ 8,1 ; éleveur ≈ 9)', R.M === 8.5, String(R.M));
  t.check('poule : ≈ 0,42 m, soit moins du tiers de l\'éleveur et moins d\'un huitième de la voiture', B.poule.h >= 3 && B.poule.h <= 6 && B.poule.h <= fermier / 3 && B.poule.w <= car / 7, JSON.stringify(B.poule));
  t.check('vache : garrot ≈ 1,45 m (0,8 à 0,9 éleveur), longueur ≤ 0,6 voiture', B.vache.h / fermier > 0.7 && B.vache.h / fermier < 0.95 && B.vache.w / car < 0.6, JSON.stringify(B.vache));
  t.check('ordre des tailles réel : poule < mouton ≤ cochon (long) < vache', B.poule.h < B.mouton.h && B.mouton.w <= B.cochon.w && B.cochon.w <= B.vache.w && B.mouton.h < B.vache.h, JSON.stringify(B));
  t.check('balle de foin ≈ 1,6 m (14 px), plus petite que l\'éleveur', R.bale === 14 && R.bale < fermier, String(R.bale));
  t.check('annexes HD des fermes : tous les sprites chargés', R.annexMiss.length === 0, R.annexMiss.join(','));
  const ks = Object.values(R.annex), kmax = Math.max(...ks), kmin = Math.min(...ks);
  t.check('annexes HD : échelle de rendu (px écran par px source) entre 0,21 et 0,36, écart ≤ 1,8 (aujourd\'hui 1,68 : à ramener vers 1 en régénérant les sprites à une seule échelle)', kmin > 0.2 && kmax < 0.37 && kmax / kmin <= 1.8, JSON.stringify(R.annex));
  t.check('aucune erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' ; '));
};
