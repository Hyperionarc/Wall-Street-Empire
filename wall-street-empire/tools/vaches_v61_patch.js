/* Essai (jamais par défaut) : remplace le dessin vectoriel lvCow() par les sprites 3D de assets/vaches_v61 (vache Holstein/Montbéliarde, 12 robes = 12 corps légèrement différents sur 4 gabarits, poses animées).
   v4 : sprites rendus nativement en @4x (fichier_4x, 576 x 448 par cellule) et dessinés réduits à l'échelle du jeu : aucun agrandissement, donc net même en zoom ; l'ombre reste en @2x (douce).
   Injecté par vaches_v61_test_build.py dans une COPIE de city.html ; les variables %%BASE%% et %%INDEX%% sont remplacées à l'injection.
   v3 : la vache est ORIENTÉE selon son axe de marche (8 directions iso, o.hx/o.hy = déplacement en cases u,v injecté dans la copie) ; au repos elle regarde à droite/gauche (E/O) comme le dessin vectoriel,
   la vache couchée est vue de profil (E/O) et non en diagonale, tête en bas. A l'échelle carte (FARM_M ~ 8,5 px/m) une vache ne fait que ~19 px de long : ce détail n'est lisible qu'en vue intérieure / zoom maximal. */
window.__V611 = (function () {
  const BASE = '%%BASE%%', IDX = %%INDEX%%;
  const imgs = {}, get = f => { if (!imgs[f]) { const i = new Image(); i.src = BASE + f; imgs[f] = i; } return imgs[f]; };
  const E = {}; IDX.entrees.forEach(e => { (e.robes || [null]).forEach(r => { E[e.espece + '|' + e.pose + '|' + r] = e; }); });   // une entrée par (espèce, pose, robe) : la robe fixe le corps de la vache
  const ROBES = IDX.robes.map(r => r.id), PX_M = IDX.echelle.px_par_m_sol_2x, ROBES_VEAU = IDX.entrees.filter(e => e.espece === 'veau' && e.pose === 'debout').map(e => e.robes[0]);
  const hash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; };
  // direction d'un sprite -> vecteur écran unitaire (même projection que le rendu : E vers la droite, S vers le bas, diagonales à pente 1/2)
  const SCR = { E: [1, 0], O: [-1, 0], S: [0, 1], N: [0, -1], NE: [0.894, -0.447], SE: [0.894, 0.447], SO: [-0.894, 0.447], NO: [-0.894, -0.447] };
  // déplacement en cases (u,v) -> vecteur écran : x = u - v, y = (u + v) / 2
  function dirFromHeading(hx, hy, dirs) {
    const sx = hx - hy, sy = (hx + hy) / 2, n = Math.hypot(sx, sy); if (n < 1e-6) return null;
    let best = null, bd = -2; for (const d of dirs) { const v = SCR[d]; if (!v) continue; const dp = (sx * v[0] + sy * v[1]) / n; if (dp > bd) { bd = dp; best = d; } } return best;
  }
  const POSE = { stand: 'debout', graze: 'mange', walk: 'marche', lie: 'couchee', ruminate: 'rumine', drink: 'boit', back: 'recule', milk: 'traite', lick: 'leche' };
  // lvCow(g, x, y, m, o) : m = px écran par « mètre » du dessin vectoriel (corps de 2,2 m) ; o.pose stand | graze | walk | lie ; o.f = +1 regarde à droite ; o.ph = phase (rad) ; o.hx/o.hy = déplacement (cases u,v)
  function draw(g, x, y, m, o, espece) {
    espece = espece || 'vache'; const pose = o.pv1 || POSE[o.pose || 'stand'] || 'debout';
    const hh = hash(String(o.sd || 1) + '|' + String(o.br || 0)), robe = o.robe || (espece === 'veau' ? ROBES_VEAU[hh % ROBES_VEAU.length] : (o.br ? ROBES[8 + hh % 4] : ROBES[hh % 8]));   // br 1 : rouges / Montbéliardes (r09-r12), sinon noir et blanc (r01-r08)
    const e = E[espece + '|' + pose + '|' + robe] || E[espece + '|debout|' + robe]; if (!e) return false;
    const im = get((e.fichier_4x || e.fichier_2x).replace('{robe}', robe)), nat = e.fichier_4x ? 2 : 1; if (!im.complete || !im.naturalWidth) return false;
    const so = get(e.ombre_2x.replace('{robe}', robe)), W = e.cellule_2x[0], H = e.cellule_2x[1], n = e.frames, fr = Math.floor(((o.ph || 0) / (2 * Math.PI)) * n * (e.pose === 'marche' ? 1 : 0.5)) % n, f = (fr + n) % n;
    let dir = null;
    if (e.pose === 'marche' || e.pose === 'recule') dir = dirFromHeading(o.hx || 0, o.hy || 0, e.directions);              // la vache regarde où elle va
    if (!dir) { const cote = (o.f || 1) > 0 ? ['E', 'SE', 'NE'] : ['O', 'SO', 'NO']; dir = cote.find(d => e.directions.indexOf(d) >= 0) || e.directions[0]; }   // au repos : profil à droite / à gauche (E/O), sinon la diagonale la plus proche
    const d = Math.max(0, e.directions.indexOf(dir));
    const sz = (o.fx && o.fx >= 0.85) ? o.fx : 1, k = (2.2 * m) / (2.4 * PX_M) * sz;   // 2,4 m du sprite = 2,2 unités du dessin vectoriel (fx < 0,85 = écrasement horizontal du dessin plat : sans objet pour un sprite orienté)
    const dx = x - e.ancrage_pieds_2x[0] * k, dy = y - e.ancrage_pieds_2x[1] * k;
    g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    if (!o.noSh && so.complete && so.naturalWidth) { g.globalAlpha = 0.9; g.drawImage(so, f * W, d * H, W, H, dx, dy, W * k, H * k); g.globalAlpha = 1; }
    g.drawImage(im, f * W * nat, d * H * nat, W * nat, H * nat, dx, dy, W * k, H * k); g.restore(); return true;
  }
  return { draw, dirFromHeading, E, ROBES, IDX };
})();
