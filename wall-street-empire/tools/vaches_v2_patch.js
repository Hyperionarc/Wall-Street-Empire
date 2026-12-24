/* Essai (jamais par défaut) : remplace le dessin vectoriel lvCow() par les sprites 3D de assets/vaches_v2 (vache Holstein/Montbéliarde, 12 robes sur 4 gabarits, poses animées).
   Injecté par vaches_v2_test_build.py dans une COPIE de city.html ; les variables %%BASE%% et %%INDEX%% sont remplacées à l'injection. */
window.__V2 = (function () {
  const BASE = '%%BASE%%', IDX = %%INDEX%%;
  const imgs = {}, get = f => { if (!imgs[f]) { const i = new Image(); i.src = BASE + f; imgs[f] = i; } return imgs[f]; };
  const E = {}; IDX.entrees.forEach(e => { (e.robes || [null]).forEach(r => { E[e.espece + '|' + e.pose + '|' + r] = e; }); });   // une entrée par (espèce, pose, robe) : la robe fixe le gabarit de la vache
  const ROBES = IDX.robes.map(r => r.id), PX_M = IDX.echelle.px_par_m_sol_2x;
  const hash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; };
  // lvCow(g, x, y, m, o) : m = px écran par « mètre » du dessin vectoriel (corps de 2,2 m) ; o.pose stand | graze | walk | lie ; o.f = +1 regarde à droite ; o.ph = phase (rad)
  const POSE = { stand: 'debout', graze: 'mange', walk: 'marche', lie: 'couchee', ruminate: 'rumine', drink: 'boit', back: 'recule', milk: 'traite', lick: 'leche' };
  function draw(g, x, y, m, o, espece) {
    espece = espece || 'vache'; const pose = o.pv1 || POSE[o.pose || 'stand'] || 'debout';
    const hh = hash(String(o.sd || 1) + '|' + String(o.br || 0)), robe = o.robe || (espece === 'veau' ? ROBES[hh % 12] : (o.br ? ROBES[8 + hh % 4] : ROBES[hh % 8]));   // br 1 : rouges / Montbéliardes (r09-r12), sinon noir et blanc (r01-r08)
    const e = E[espece + '|' + pose + '|' + robe] || E[espece + '|debout|' + robe]; if (!e) return false;
    const im = get(e.fichier_2x.replace('{robe}', robe)); if (!im.complete || !im.naturalWidth) return false;
    const so = get(e.ombre_2x), W = e.cellule_2x[0], H = e.cellule_2x[1], n = e.frames, fr = Math.floor(((o.ph || 0) / (2 * Math.PI)) * n * (e.pose === 'marche' ? 1 : 0.5)) % n, f = (fr + n) % n;
    const grid = e.directions.indexOf('E') < 0, dir = (o.f || 1) > 0 ? (grid ? 'SE' : 'E') : (grid ? 'SO' : 'O'), d = Math.max(0, e.directions.indexOf(dir));
    const k = (2.2 * m) / (2.4 * PX_M) * (espece === 'veau' ? 1 : 1) * (o.fx || 1);   // 2,4 m du sprite = 2,2 unités du dessin vectoriel
    const dx = x - e.ancrage_pieds_2x[0] * k, dy = y - e.ancrage_pieds_2x[1] * k;
    g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    if (!o.noSh && so.complete && so.naturalWidth) { g.globalAlpha = 0.9; g.drawImage(so, f * W, d * H, W, H, dx, dy, W * k, H * k); g.globalAlpha = 1; }
    g.drawImage(im, f * W, d * H, W, H, dx, dy, W * k, H * k); g.restore(); return true;
  }
  return { draw, E, ROBES, IDX };
})();
