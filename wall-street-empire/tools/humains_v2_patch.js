/* Essai (jamais par défaut) : remplace le dessin vectoriel person() par les sprites 3D de assets/humains_v2 (8 directions x poses).
   Injecté par humains_v2_test_build.py dans une COPIE de city.html ; les variables %%BASE%% et %%INDEX%% sont remplacées à l'injection. */
window.__H2 = (function () {
  const BASE = '%%BASE%%', IDX = %%INDEX%%;
  const imgs = {}, get = f => { if (!imgs[f]) { const i = new Image(); i.src = BASE + f; imgs[f] = i; } return imgs[f]; };
  const E = {}; IDX.entrees.forEach(e => { E[e.perso + '|' + e.pose] = e; });
  const DIRN = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO'], DIRS = IDX.directions;    // k = round(angle / 45°) : 0 S, 1 SE, 2 E, 3 NE, 4 N, 5 NO, 6 O, 7 SO
  const hash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; };
  const CROWD = ['client', 'cliente', 'vendeuse', 'cadre_costume', 'cadre_femme', 'caissier', 'client', 'cliente', 'cadre_femme', 'enfant'];
  const INDUS = ['ouvrier_usine', 'ouvriere_usine', 'ouvrier_usine'];
  function pick(o) {
    const h = hash(String(o.shirt) + String(o.skin) + String(o.hair));
    if (o.s != null && o.s < 0.45 && E['enfant|marche']) return 'enfant';
    if (o.hat) return INDUS[h % INDUS.length];
    return CROWD[h % CROWD.length];
  }
  function dirIndex(o) {
    let th = 0;
    if (o.moving && o.fs != null && o.fl != null) th = Math.atan2(o.fl, o.fs);
    else if (o.face === 'b') th = Math.PI;
    else if (o.face === 's') th = (o.dir || 1) > 0 ? Math.PI / 2 : -Math.PI / 2;
    else if (o.face === 'f') th = 0; else th = (o.dir || 1) > 0 ? Math.PI / 4 : -Math.PI / 4;
    const k = ((Math.round(th / (Math.PI / 4)) % 8) + 8) % 8;
    return DIRS.indexOf(DIRN[k]);
  }
  function draw(g, x, y, o) {
    const per = pick(o); let pose = o.seated ? 'assis' : o.moving ? 'marche' : (o.arm != null && o.arm >= 1.2 ? 'porte_caisse' : 'debout');
    let e = E[per + '|' + pose] || E[per + '|debout'] || E[per + '|marche']; if (!e) return null;
    const im = get(e.fichier_2x); if (!im.complete || !im.naturalWidth) return null;
    const so = get(e.ombre_2x), s = o.s || 1, k = s * 46 / 85;                   // 1,75 m = 85 px @2x = 46 px de la poupée de référence
    const W = e.cellule_2x[0], H = e.cellule_2x[1], n = e.frames, fr = Math.floor(((o.ph || 0) / (2 * Math.PI)) * n) % n, f = (fr + n) % n, d = dirIndex(o);
    const dx = x - e.ancrage_pieds_2x[0] * k, dy = y - e.ancrage_pieds_2x[1] * k;
    g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    if (so.complete && so.naturalWidth) { g.globalAlpha = 0.9; g.drawImage(so, f * W, d * H, W, H, dx, dy, W * k, H * k); g.globalAlpha = 1; }
    g.drawImage(im, f * W, d * H, W, H, dx, dy, W * k, H * k); g.restore();
    return [(o.dir || 1) * 9, -22];
  }
  return { draw, E, pick, dirIndex };
})();
