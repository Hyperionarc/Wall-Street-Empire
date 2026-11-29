// Définitions des bâtiments rendus par lib3d.js (style européen réaliste, aucun texte : les enseignes sont peintes par le jeu sur les bandeaux `B.sign`).
// Repère : X = axe x de la grille (face +X = « R », avant-droite, à l'ombre), Z = axe y (face +Z = « L », avant-gauche, éclairée), mètres, case = 10 m.
// Étage courant 3,3 à 3,6 m (≈ 0,35 case, comme les immeubles HD de la ville), fenêtres 1,2-1,6 m × 1,6-2,0 m, allège 0,9 m.
import * as THREE from 'three';
import { NAVIRES } from './navires.js';
import { CHANTIER } from './chantier.js';
import { T, M, renderSprite, windowAt, windowRow, door, roofGable, roofHip, roofFlat, tree, bush, fence, lowWall, slab, ground, courtTex, texturedGround, flag, bench, rng, mat } from './lib3d.js';

const CREAM = '#e7dcc4', STONE = '#d8cfbd', BASE = '#b9b3a8', TILE = '#bf7b54', SLATE = '#717a83', ZINC = '#8b949b', BRICK = '#9d5f47', MORTAR = '#cdbfac';

function plinth(B, x0, z0, x1, z1, h = 0.55) { B.box(M.stone(BASE), x0 - 0.05, 0, z0 - 0.05, x1 + 0.05, h, z1 + 0.05); }   // soubassement de pierre grise
function volume(B, m, x0, z0, x1, z1, h, o = {}) { B.box(m, x0, 0, z0, x1, h, z1); if (o.plinth !== false) plinth(B, x0, z0, x1, z1, o.ph || 0.55); }
function band(B, x0, z0, x1, z1, y, h = 0.22, d = 0.07, c = STONE) { B.box(M.stone(c), x0 - d, y, z0 - d, x1 + d, y + h, z1 + d); }   // cordon d'étage
function signBand(B, face, a0, a1, y0, y1, c, col = '#f3efe6') {   // bandeau d'enseigne vierge : façade +Z (face 'L', a = x) ou +X (face 'R', a = z), au plan c
  const m = M.plain(col, 0.75);
  if (face === 'L') { B.box(m, a0, y0, c - 0.02, a1, y1, c + 0.09); B.sign('L', a0, y0, c + 0.09, a1, y1, c + 0.09); }
  else { B.box(m, c - 0.02, y0, a0, c + 0.09, y1, a1); B.sign('R', c + 0.09, y0, a0, c + 0.09, y1, a1); }
}
function chain(B, m, x, z, h, sx = -1, sz = -1, s = 0.55) {   // chaînage d'angle en pierre (harpes alternées) sur l'arête (x, z) ; sx, sz : côté du mur
  for (let y = 0.55, i = 0; y < h - 0.05; y += s, i++) { const w = i % 2 ? 0.45 : 0.75, t = Math.min(s - 0.04, h - y);
    B.box(m, Math.min(x, x + sx * w), y, z - 0.05, Math.max(x, x + sx * w), y + t, z + 0.05); B.box(m, x - 0.05, y, Math.min(z, z + sz * w), x + 0.05, y + t, Math.max(z, z + sz * w)); }
}
function railing(B, face, c, a0, a1, y, h = 0.95, col = '#2f3337', d = 0.5) {   // balcon filant à garde-corps en fer forgé
  const m = M.plain(col, 0.5, 0.5), sl = M.stone('#d6cdba');
  if (face === 'Z') { B.box(sl, a0, y - 0.16, c, a1, y, c + d); B.box(m, a0, y + h - 0.05, c + d - 0.05, a1, y + h, c + d); for (let x = a0; x <= a1 + 1e-6; x += 0.13) B.box(m, x - 0.015, y, c + d - 0.04, x + 0.015, y + h, c + d - 0.01); }
  else { B.box(sl, c, y - 0.16, a0, c + d, y, a1); B.box(m, c + d - 0.05, y + h - 0.05, a0, c + d, y + h, a1); for (let z = a0; z <= a1 + 1e-6; z += 0.13) B.box(m, c + d - 0.04, y, z - 0.015, c + d - 0.01, y + h, z + 0.015); }
}
function rot(B, m, cx, cy, cz, sx, sy, sz, rz) { const g = new THREE.BoxGeometry(sx, sy, sz); g.rotateZ(rz); g.translate(cx, cy, cz); B.add(m, g); }
function pediment(B, x0, x1, z, y, h) {   // fronton triangulaire en pierre sur la façade +Z (plan z), corniche horizontale et rampants
  const m = M.stone('#ddd4c2'), c = M.stone('#e6dfcf'); B.tri(m, [x0, y, z + 0.3], [x1, y, z + 0.3], [(x0 + x1) / 2, y + h, z + 0.3]); B.tri(m, [x0, y, z], [(x0 + x1) / 2, y + h, z], [x1, y, z]);
  B.box(c, x0 - 0.35, y - 0.35, z - 0.05, x1 + 0.35, y, z + 0.55); const L = Math.hypot((x1 - x0) / 2, h) + 0.45, a = Math.atan2(h, (x1 - x0) / 2);
  rot(B, c, (3 * x0 + x1) / 4, y + h / 2 + 0.1, z + 0.25, L, 0.3, 0.6, a); rot(B, c, (x0 + 3 * x1) / 4, y + h / 2 + 0.1, z + 0.25, L, 0.3, 0.6, -a);
}
function clock(B, x, y, z, r = 0.7) {   // horloge sans chiffres (façade +Z) : cadran clair, cerclage sombre, index et deux aiguilles
  const disc = (rr, d, col, dz) => { const g = new THREE.CylinderGeometry(rr, rr, d, 40); g.rotateX(Math.PI / 2); g.translate(x, y, z + dz); B.add(M.plain(col, 0.5, 0.2), g); };
  disc(r + 0.1, 0.12, '#3b3f43', 0.06); disc(r, 0.14, '#f1ede2', 0.08); const h = M.plain('#25282b', 0.5);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; rot(B, h, x + Math.sin(a) * r * 0.82, y + Math.cos(a) * r * 0.82, z + 0.17, 0.05, i % 3 ? 0.1 : 0.2, 0.03, -a); }
  rot(B, h, x + 0.22, y + 0.12, z + 0.18, 0.07, r * 0.55, 0.03, -1.05); rot(B, h, x - 0.05, y + 0.28, z + 0.19, 0.05, r * 0.72, 0.03, 0.18);
}
function sandpit(B, x0, z0, x1, z1) { const w = M.wood('#8d6c4c'); B.box(w, x0, 0, z0, x1, 0.25, z0 + 0.12); B.box(w, x0, 0, z1 - 0.12, x1, 0.25, z1); B.box(w, x0, 0, z0, x0 + 0.12, 0.25, z1); B.box(w, x1 - 0.12, 0, z0, x1, 0.25, z1); B.box(M.sand(), x0 + 0.12, 0, z0 + 0.12, x1 - 0.12, 0.17, z1 - 0.12); }
function playHouse(B, x, z) {   // petite structure de jeux en bois (plateforme couverte + toboggan inox), couleurs sobres
  const w = M.wood('#9a7652'), p = M.plain('#6f7a6a', 0.7), s = M.plain('#a7adb0', 0.35, 0.6);
  [[0, 0], [1.4, 0], [0, 1.4], [1.4, 1.4]].forEach(([a, b]) => B.box(w, x + a, 0, z + b, x + a + 0.12, 2.3, z + b + 0.12));
  B.box(w, x, 1.0, z, x + 1.52, 1.12, z + 1.52); B.box(p, x - 0.1, 2.3, z - 0.1, x + 1.62, 2.4, z + 1.62);
  B.quad(s, [x + 1.52, 1.1, z + 0.3], [x + 1.52, 1.1, z + 1.2], [x + 3.3, 0.15, z + 1.2], [x + 3.3, 0.15, z + 0.3]);
}
function swing(B, x, z) { const m = M.plain('#5d6a72', 0.5, 0.4); B.box(m, x, 0, z, x + 0.1, 2.2, z + 0.1); B.box(m, x, 0, z + 2.4, x + 0.1, 2.2, z + 2.5); B.box(m, x - 0.02, 2.2, z, x + 0.12, 2.3, z + 2.5);
  [0.7, 1.7].forEach(t => { B.box(M.plain('#2f3338', 0.6), x + 0.03, 0.5, z + t, x + 0.07, 2.2, z + t + 0.03); B.box(M.wood('#7d5e40'), x - 0.15, 0.45, z + t - 0.25, x + 0.25, 0.52, z + t + 0.28); }); }
function gatePillars(B, x0, x1, z, h = 2.2) { const m = M.stone('#d9d0bd'), c = M.stone('#e8e1d1'); [x0, x1].forEach(x => { B.box(m, x - 0.3, 0, z - 0.3, x + 0.3, h, z + 0.3); B.box(c, x - 0.38, h, z - 0.38, x + 0.38, h + 0.18, z + 0.38); }); }
function bikeShed(B, x0, z0, x1, z1) { const m = M.plain('#6a737a', 0.5, 0.4); [[x0, z0], [x1, z0], [x0, z1], [x1, z1]].forEach(([x, z]) => B.box(m, x - 0.05, 0, z - 0.05, x + 0.05, 2.2, z + 0.05)); B.box(M.zinc('#9aa3a9'), x0 - 0.2, 2.2, z0 - 0.3, x1 + 0.2, 2.3, z1 + 0.3);
  for (let x = x0 + 0.4; x < x1 - 0.2; x += 0.7) B.box(M.plain('#3a3f44', 0.6, 0.3), x - 0.02, 0, (z0 + z1) / 2 - 0.6, x + 0.02, 0.9, (z0 + z1) / 2 + 0.6); }

export const SPRITES = {
  // Élevages (2×2, 20 m × 20 m ; docs/journal/elevages.md) : bâtiments et équipements à l'échelle, SANS bêtes (le jeu les dessine vivantes et à l'échelle : poules, vaches,
  // cochons, moutons). Bâti dans la bande arrière et le coin nord-est (zones FARM_ZONE du jeu) ; parcours ou pâturage dans le reste. Aucun texte, aucune marque.
  fchicken: { cases: [2, 2], seed: 81, opts: { ao: false }, build(B) {   // sans GTAO : l'occlusion fait transparaître les sols sous les toits ouverts
    slab(B, 20, 20, M.grass('#6f8f4a'));
    const gravel = M.plain('#a39b88', 0.95), dirt = M.plain('#8a7456', 0.97), W = M.render('#ebe7dc', 'w'), roof = M.zinc('#b3b9bc'), dark = M.plain('#39444c', 0.4, 0.2), steel = M.plain('#a3abaf', 0.4, 0.5), green = M.plain('#5d7151', 0.8);
    ground(B, gravel, 9.7, 5.9, 19.8, 10.9); ground(B, gravel, 0.2, 0.2, 19.8, 0.9); ground(B, dirt, 0.6, 5.7, 9.6, 7.2, 0.035);
    [[3.2, 10.5, 1.6], [6.8, 13.6, 1.4], [13.6, 15.2, 1.7], [4.0, 16.4, 1.3]].forEach(([x, z, r]) => { const g = new THREE.CircleGeometry(r, 20); g.rotateX(-Math.PI / 2); g.translate(x, 0.04, z); B.add(dirt, g, true); });
    // poulailler de ponte : 17,5 m × 4,2 m, murs 2,4 m, toit de tôle, ventilations hautes, bloc de nids sur la façade avant, trappes, extracteurs de faîtage
    volume(B, W, 1.0, 1.0, 18.6, 5.2, 2.4, { ph: 0.35 }); roofGable(B, roof, 1.0, 1.0, 18.6, 5.2, 2.4, 1.3, 'x', 0.3, W);
    for (let x = 1.8; x < 18; x += 1.6) B.box(dark, x, 1.75, 5.2, x + 0.9, 2.15, 5.25);
    B.box(M.wood('#8a6a46'), 1.6, 0.55, 5.2, 16.6, 1.25, 5.75); B.box(green, 1.5, 1.25, 5.15, 16.7, 1.38, 5.85);
    for (let x = 2.2; x < 16.6; x += 2.4) B.box(M.plain('#2a2016', 0.9), x, 0, 5.2, x + 0.45, 0.45, 5.24);
    B.box(steel, 16.6, 0.45, 5.4, 19.0, 0.55, 5.7);   // tapis d'œufs vers la salle de tri
    [4.5, 9.5, 14.5].forEach(x => B.cyl(steel, x, 3.6, 3.1, 0.3, 0.6, 12));
    // salle des œufs et quai, silo d'aliment sur pieds
    volume(B, M.render('#d6dbd3', 'w'), 11.0, 6.4, 15.6, 10.0, 2.8, { ph: 0.3 }); roofGable(B, roof, 11.0, 6.4, 15.6, 10.0, 2.8, 0.8, 'z', 0.25, M.render('#d6dbd3', 'w'));
    B.box(dark, 11.6, 0, 10.0, 13.2, 2.2, 10.05); B.box(steel, 11.3, 2.3, 10.0, 14.6, 2.38, 11.0);
    const sx = 17.6, sz = 8.0; [[-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7], [0.7, 0.7]].forEach(([a, b]) => B.box(steel, sx + a - 0.07, 0, sz + b - 0.07, sx + a + 0.07, 2.4, sz + b + 0.07));
    B.cyl(steel, sx, 1.6, sz, 1.1, 1.0, 20, { r2: 1.1 }); B.cyl(M.plain('#c2c9cc', 0.4, 0.5), sx, 2.4, sz, 1.1, 5.0, 24); B.cyl(M.plain('#cdd3d6', 0.4, 0.5), sx, 7.4, sz, 0.05, 1.1, 24, { r2: 1.1 });
    { const g = new THREE.CylinderGeometry(0.12, 0.12, 4.6, 8); g.rotateZ(Math.PI / 2); g.translate(sx - 2.4, 2.7, sz); B.add(steel, g); }
    // parcours : grillage, mangeoires, abreuvoirs, perchoir, arbres
    const post = M.plain('#56605a', 0.6, 0.3), wire = M.plain('#7c8580', 0.6, 0.3), run = [[0.3, 5.6], [0.3, 19.7], [19.7, 19.7], [19.7, 11.1], [9.6, 11.1], [9.6, 5.6]];
    for (let i = 0; i + 1 < run.length; i++) { const [x0, z0] = run[i], [x1, z1] = run[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 2.2);
      for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n; B.box(post, x - 0.06, 0, z - 0.06, x + 0.06, 1.5, z + 0.06); }
      [0.5, 1.0, 1.45].forEach(y => B.box(wire, Math.min(x0, x1) - 0.02, y, Math.min(z0, z1) - 0.02, Math.max(x0, x1) + 0.02, y + 0.03, Math.max(z0, z1) + 0.02)); }
    [[4.2, 9.2], [7.4, 12.4], [12.5, 14.2], [16.6, 16.8]].forEach(([x, z]) => { B.cyl(steel, x, 0, z, 0.45, 0.08, 16); B.cyl(steel, x, 0.08, z, 0.16, 0.7, 10); });
    [[5.6, 7.8], [3.0, 13.8], [15.0, 13.0]].forEach(([x, z]) => { B.cyl(M.plain('#b8322a', 0.6), x, 0, z, 0.32, 0.12, 14); B.cyl(M.plain('#d2483a', 0.6), x, 0.12, z, 0.06, 0.45, 10, { r2: 0.3 }); });
    { const w = M.wood('#8a6a46'); [10.2, 12.6].forEach(x => { B.box(w, x - 0.06, 0, 17.2, x + 0.06, 1.0, 17.3); B.box(w, x - 0.06, 0, 17.8, x + 0.06, 1.0, 17.9); }); [0.45, 0.75, 1.0].forEach(y => B.box(w, 10.2, y, 17.5, 12.6, y + 0.07, 17.6)); }
    tree(B, 2.2, 17.4, 1.1, 5); tree(B, 17.6, 18.2, 1.0, 6); tree(B, 1.6, 8.4, 0.9, 7);
  } },
  fcattle: { cases: [2, 2], seed: 82, opts: { ao: false }, build(B) {   // sans GTAO : l'occlusion fait transparaître les sols sous les toits ouverts
    slab(B, 20, 20, M.grass('#6a8c46'));
    const conc = M.plain('#b1ada3', 0.92), roof = M.zinc('#aeb5b8'), steel = M.plain('#a3abaf', 0.4, 0.5), W = M.render('#e9e5dc', 'w'), straw = M.plain('#c9ab62', 0.98), wood = M.wood('#8a6a46');
    ground(B, conc, 0.2, 0.2, 19.8, 2.9); ground(B, conc, 9.8, 0.2, 19.8, 10.0);
    // stabulation libre ouverte (9 m × 9 m) : poteaux, aire paillée, cornadis côté couloir, toit de tôle
    ground(B, straw, 10.6, 0.8, 19.2, 7.4, 0.05); for (let x = 10.6; x <= 19.3; x += 2.15) for (const z of [0.8, 7.4]) B.box(steel, x - 0.1, 0, z - 0.1, x + 0.1, 4.0, z + 0.1);
    B.box(M.stone('#b9b3a8'), 10.5, 0, 0.6, 19.3, 1.3, 0.8); B.box(wood, 10.5, 1.3, 0.6, 19.3, 3.9, 0.75);
    for (let x = 10.7; x < 19.2; x += 0.35) B.box(steel, x - 0.025, 0.5, 7.55, x + 0.025, 1.3, 7.6); B.box(steel, 10.6, 1.25, 7.5, 19.2, 1.33, 7.65); B.box(steel, 10.6, 0.48, 7.5, 19.2, 0.55, 7.65);
    ground(B, M.plain('#7d8a4a', 0.97), 10.6, 7.8, 19.2, 8.4, 0.12);   // andain d'ensilage dans le couloir
    roofGable(B, roof, 10.4, 0.6, 19.4, 7.6, 4.0, 1.6, 'x', 0.4);
    // salle de traite et laiterie (bande arrière), tank à lait
    volume(B, W, 1.0, 0.4, 8.6, 2.8, 2.8, { ph: 0.3 }); roofGable(B, roof, 1.0, 0.4, 8.6, 2.8, 2.8, 0.7, 'x', 0.25, W);
    B.box(M.plain('#3a4246', 0.5), 3.0, 0, 2.8, 5.0, 2.3, 2.85); for (let x = 5.8; x < 8.4; x += 1.2) B.box(M.plain('#39444c', 0.4, 0.2), x, 1.5, 2.8, x + 0.7, 2.1, 2.85);
    B.cyl(M.plain('#d3d8db', 0.35, 0.6), 9.0, 0.4, 1.5, 0.9, 2.2, 24); B.cyl(M.plain('#e0e4e6', 0.35, 0.6), 9.0, 2.6, 1.5, 0.05, 0.3, 24, { r2: 0.9 });
    // aire d'attente en béton, barrières, pâturage, abreuvoir, râtelier rond, arbres
    ground(B, conc, 1.0, 2.9, 8.6, 4.6, 0.04); const pz = [[0.3, 4.8], [0.3, 19.7], [19.7, 19.7], [19.7, 10.3], [10.0, 10.3], [10.0, 4.8], [0.3, 4.8]];
    for (let i = 0; i + 1 < pz.length; i++) { const [x0, z0] = pz[i], [x1, z1] = pz[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 2.5); for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n; B.box(wood, x - 0.09, 0, z - 0.09, x + 0.09, 1.3, z + 0.09); }
      [0.6, 1.15].forEach(y => B.box(wood, Math.min(x0, x1) - 0.04, y, Math.min(z0, z1) - 0.04, Math.max(x0, x1) + 0.04, y + 0.09, Math.max(z0, z1) + 0.04)); }
    B.box(M.plain('#9aa2a6', 0.5, 0.4), 6.0, 0, 12.0, 8.4, 0.6, 12.7); B.box(M.plain('#5f8aa0', 0.2), 6.1, 0.5, 12.1, 8.3, 0.55, 12.6);
    { const g = new THREE.CylinderGeometry(1.0, 1.0, 1.0, 20, 1, true); g.translate(4.0, 0.5, 15.6); B.add(steel, g); B.cyl(M.plain('#c6ab5c', 0.98), 4.0, 0, 15.6, 0.9, 1.15, 16); }
    tree(B, 15.6, 16.6, 1.25, 11); tree(B, 2.0, 7.2, 1.0, 12);
  } },
  fpig: { cases: [2, 2], seed: 83, opts: { ao: false }, build(B) {   // sans GTAO : l'occlusion fait transparaître les sols sous les toits ouverts
    slab(B, 20, 20, M.grass('#6d8b48'));
    const conc = M.plain('#b1ada3', 0.92), roof = M.zinc('#aeb5b8'), steel = M.plain('#a3abaf', 0.4, 0.5), brick = M.brick('#9d5f47', MORTAR), mud = M.plain('#6e5238', 0.55), mud2 = M.plain('#5a4330', 0.3), straw = M.plain('#d1b46a', 0.98);
    ground(B, conc, 0.2, 0.2, 19.8, 6.5); ground(B, conc, 9.3, 6.5, 19.8, 11.4);
    // porcherie sur paille : soubassement en brique, bardage, toit de tôle, cheminées d'extraction
    volume(B, brick, 1.0, 0.8, 18.4, 5.6, 1.2, { plinth: false }); B.box(M.plain('#b7a993', 0.8), 1.0, 1.2, 0.8, 18.4, 2.6, 5.6); for (let x = 1.6; x < 18; x += 1.7) B.box(M.plain('#2b2f2c', 0.6), x, 1.45, 5.6, x + 1.1, 2.3, 5.65);
    roofGable(B, roof, 1.0, 0.8, 18.4, 5.6, 2.6, 1.4, 'x', 0.3, M.plain('#b7a993', 0.8)); [4, 9, 14].forEach(x => B.cyl(M.plain('#8f979b', 0.5, 0.5), x, 3.5, 3.2, 0.28, 0.9, 12));
    [[16.6, 8.0], [18.4, 9.6]].forEach(([sx, sz]) => { [[-0.55, -0.55], [0.55, -0.55], [-0.55, 0.55], [0.55, 0.55]].forEach(([a, b]) => B.box(steel, sx + a - 0.06, 0, sz + b - 0.06, sx + a + 0.06, 2.0, sz + b + 0.06)); B.cyl(M.plain('#c2c9cc', 0.4, 0.5), sx, 2.0, sz, 0.85, 4.2, 22); B.cyl(M.plain('#cdd3d6', 0.4, 0.5), sx, 6.2, sz, 0.05, 0.9, 22, { r2: 0.85 }); });
    for (let i = 0; i < 6; i++) B.box(straw, 11.0 + (i % 3) * 1.25, Math.floor(i / 3) * 0.7, 8.0, 12.2 + (i % 3) * 1.25, 0.7 + Math.floor(i / 3) * 0.7, 9.2);
    // parcours plein air : boue, bauge, cabanes en tôle, auge ronde, clôture électrique
    ground(B, mud, 0.6, 6.8, 9.2, 19.4, 0.035); ground(B, mud, 9.2, 11.8, 19.4, 19.4, 0.035);
    { const g = new THREE.CircleGeometry(2.0, 24); g.scale(1, 0.7, 1); g.rotateX(-Math.PI / 2); g.translate(5.0, 0.05, 13.0); B.add(mud2, g, true); }
    [[1.6, 9.6], [13.0, 14.0], [15.6, 17.4]].forEach(([x, z]) => { const g = new THREE.CylinderGeometry(1.1, 1.1, 2.6, 18, 1, true, 0, Math.PI); g.rotateZ(Math.PI / 2); g.rotateY(Math.PI / 2); g.translate(x + 1.3, 0, z); B.add(M.zinc('#a9b0b4'), g); B.box(M.plain('#6f5a3f', 0.8), x, 0, z - 1.1, x + 0.05, 1.1, z + 1.1); });
    B.cyl(M.plain('#8d969a', 0.5, 0.4), 7.0, 0, 16.4, 0.8, 0.35, 18);
    const post = M.plain('#e8e4d8', 0.7), tape = M.plain('#f1efe8', 0.6), pz = [[0.4, 6.7], [0.4, 19.6], [19.6, 19.6], [19.6, 11.6], [9.3, 11.6], [9.3, 6.7], [0.4, 6.7]];
    for (let i = 0; i + 1 < pz.length; i++) { const [x0, z0] = pz[i], [x1, z1] = pz[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 3); for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n; B.box(post, x - 0.04, 0, z - 0.04, x + 0.04, 0.9, z + 0.04); }
      [0.35, 0.8].forEach(y => B.box(tape, Math.min(x0, x1) - 0.02, y, Math.min(z0, z1) - 0.02, Math.max(x0, x1) + 0.02, y + 0.04, Math.max(z0, z1) + 0.02)); }
    tree(B, 18.2, 18.0, 1.0, 21);
  } },
  fsheep: { cases: [2, 2], seed: 84, opts: { ao: false }, build(B) {   // sans GTAO : l'occlusion fait transparaître les sols sous les toits ouverts
    slab(B, 20, 20, M.grass('#6f9049'));
    const wood = M.wood('#7d6046'), roof = M.zinc('#9d9283'), steel = M.plain('#a3abaf', 0.4, 0.5), straw = M.plain('#c9ab62', 0.98), gravel = M.plain('#a39b88', 0.95);
    ground(B, gravel, 0.2, 0.2, 19.8, 6.4); ground(B, gravel, 8.8, 6.4, 19.8, 12.2);
    // bergerie : bardage bois, avant ouvert sur aire paillée, râtelier, toit de tôle
    B.box(wood, 1.0, 0, 0.8, 13.0, 3.0, 1.0); B.box(wood, 12.8, 0, 0.8, 13.0, 3.0, 5.8); B.box(wood, 1.0, 0, 0.8, 1.2, 3.0, 5.8); ground(B, straw, 1.2, 1.0, 12.8, 5.8, 0.05);
    for (let x = 1.1; x <= 13; x += 2.0) B.box(wood, x - 0.1, 0, 5.7, x + 0.1, 3.0, 5.9); B.box(M.wood('#8a6a46'), 1.2, 0.4, 5.5, 12.8, 1.0, 5.7);
    roofGable(B, roof, 1.0, 0.8, 13.0, 5.8, 3.0, 1.5, 'x', 0.35, wood);
    // abri de tonte et balles de laine, foin
    for (const [x, z] of [[14.0, 7.0], [18.6, 7.0], [14.0, 11.0], [18.6, 11.0]]) B.box(wood, x - 0.1, 0, z - 0.1, x + 0.1, 2.8, z + 0.1); ground(B, M.wood('#9b7a52'), 14.0, 7.0, 18.6, 11.0, 0.18);
    roofGable(B, roof, 14.0, 7.0, 18.6, 11.0, 2.8, 0.9, 'z', 0.3);
    for (let i = 0; i < 5; i++) B.cyl(M.plain('#efece4', 0.9), 15.0 + (i % 3) * 1.3, 0.18, 8.0 + Math.floor(i / 3) * 1.3, 0.55, 1.4, 14);
    for (let i = 0; i < 4; i++) B.box(straw, 9.6 + (i % 2) * 1.25, Math.floor(i / 2) * 0.7, 7.2, 10.8 + (i % 2) * 1.25, 0.7 + Math.floor(i / 2) * 0.7, 8.4);
    // pâturage : clôture bois, râtelier à foin, abreuvoir, arbres, haie
    const pz = [[0.3, 6.6], [0.3, 19.7], [19.7, 19.7], [19.7, 12.4], [8.8, 12.4], [8.8, 6.6], [0.3, 6.6]];
    for (let i = 0; i + 1 < pz.length; i++) { const [x0, z0] = pz[i], [x1, z1] = pz[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 2.5); for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n; B.box(wood, x - 0.08, 0, z - 0.08, x + 0.08, 1.1, z + 0.08); }
      [0.45, 0.95].forEach(y => B.box(wood, Math.min(x0, x1) - 0.04, y, Math.min(z0, z1) - 0.04, Math.max(x0, x1) + 0.04, y + 0.08, Math.max(z0, z1) + 0.04)); }
    B.box(wood, 4.0, 0.3, 11.0, 6.2, 1.1, 11.6); B.box(straw, 4.1, 0.6, 11.1, 6.1, 1.0, 11.5); B.box(M.plain('#9aa2a6', 0.5, 0.4), 12.0, 0, 15.6, 14.0, 0.5, 16.1);
    tree(B, 3.0, 17.0, 1.2, 31); tree(B, 16.8, 17.6, 1.1, 32); for (let x = 1.5; x < 8; x += 1.4) bush(B, x, 19.2, 0.7, 40 + x);
  } },
  // Ferme d'algues high-tech (3×3, 30 m × 30 m) : deux bassins « raceway » à roue à aubes (eau verte de microalgues), champ de photobioréacteurs en tubes de verre éclairés,
  // hall technique (récolte, séchage, extraction) en bardage métallique gris, cuves inox de la bioraffinerie, réservoir de CO₂, conduites ; aucun texte, aucune marque
  ferme_algues: { cases: [3, 3], seed: 71, opts: { aoR: 0.9 }, build(B) {
    slab(B, 30, 30, M.paving('#c9c5ba'));
    const rim = M.plain('#c3beb2', 0.85), steel = M.plain('#a9b0b5', 0.35, 0.65), inox = M.plain('#cdd3d7', 0.42, 0.18), dark = M.plain('#4a5056', 0.6, 0.3), pipe = M.plain('#d7dadb', 0.4, 0.2), galva = M.plain('#9ea6ab', 0.45, 0.25);
    const wtex = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = '#3d7b45'; g.fillRect(0, 0, 256, 256); const R = rng(71);
      for (let i = 0; i < 900; i++) { const x = R() * 256, y = R() * 256, l = 8 + R() * 30; g.strokeStyle = R() < 0.5 ? 'rgba(120,170,90,.22)' : 'rgba(20,60,30,.22)'; g.lineWidth = 1 + R() * 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (R() - 0.5) * 3); g.stroke(); }
      const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.userData.m = 7; return t; })();
    const water = mat('algaewater', { map: wtex, roughness: 0.18, metalness: 0.05 });
    const stad = (x0, z0, x1, z1) => { const r = (z1 - z0) / 2, s = new THREE.Shape(); s.moveTo(x0 + r, z0); s.lineTo(x1 - r, z0); s.absarc(x1 - r, z0 + r, r, -Math.PI / 2, Math.PI / 2, false); s.lineTo(x0 + r, z1); s.absarc(x0 + r, z0 + r, r, Math.PI / 2, Math.PI * 1.5, false); return s; };
    const flat = (shape, y, m, depth) => { const g = depth ? new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: 18 }) : new THREE.ShapeGeometry(shape, 18); g.rotateX(Math.PI / 2); g.translate(0, y + (depth || 0), 0); B.add(m, g); };
    // bassins raceway : margelle en béton, eau verte, voile central, roue à aubes en acier galvanisé sur son palier
    [[1.6, 16.6, 18.4, 22.6], [1.6, 23.6, 18.4, 29.4]].forEach(([x0, z0, x1, z1], k) => {
      const outer = stad(x0, z0, x1, z1), hole = stad(x0 + 0.35, z0 + 0.35, x1 - 0.35, z1 - 0.35); outer.holes.push(hole); flat(outer, 0, rim, 0.55);
      flat(stad(x0 + 0.35, z0 + 0.35, x1 - 0.35, z1 - 0.35), 0.38, water);
      const zm = (z0 + z1) / 2; B.box(rim, x0 + 3.0, 0, zm - 0.12, x1 - 3.0, 0.6, zm + 0.12);
      const wx = x0 + 5.2 + k * 2.5, zc = (z0 + 0.35 + zm - 0.12) / 2, half = (zm - 0.12 - z0 - 0.35) / 2 - 0.1;
      B.box(rim, wx - 0.12, 0.4, zm - 0.2, wx + 0.12, 1.2, zm + 0.2); B.box(rim, wx - 0.12, 0.4, z0 + 0.1, wx + 0.12, 1.2, z0 + 0.5);
      { const g = new THREE.CylinderGeometry(0.07, 0.07, half * 2 + 0.6, 10); g.rotateX(Math.PI / 2); g.translate(wx, 1.15, zc); B.add(galva, g); }
      for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, g = new THREE.BoxGeometry(0.05, 0.75, half * 2); g.translate(0, 0.42, 0); g.rotateZ(a); g.translate(wx, 1.15, zc); B.add(galva, g); }
      B.box(M.plain('#6f7b84', 0.5, 0.2), wx - 0.35, 1.2, zm - 0.55, wx + 0.35, 1.6, zm - 0.15);   // moto-réducteur
      // écrémeuse de récolte : passerelle et filtre au bout du bassin
      B.box(galva, x1 - 2.8, 0.55, z0 + 0.1, x1 - 2.6, 0.95, z1 - 0.1); B.box(M.plain('#b9c0c4', 0.5, 0.2), x1 - 3.2, 0.7, zm - 0.5, x1 - 2.2, 1.4, zm + 0.5);
    });
    // champ de photobioréacteurs : rangées de tubes de verre horizontaux remplis de culture verte, éclairés, sur cadres en acier ; collecteurs et coudes
    const tube = mat('pbrtube', { color: '#6fbf78', roughness: 0.15, metalness: 0.05, emissive: '#3f9a4c', emissiveIntensity: 0.55 });
    const X0 = 20.0, X1 = 29.2;
    for (let r = 0; r < 5; r++) { const z = 15.6 + r * 2.9;
      for (let i = 0; i < 6; i++) { const y = 0.55 + i * 0.5, g = new THREE.CylinderGeometry(0.15, 0.15, X1 - X0, 12); g.rotateZ(Math.PI / 2); g.translate((X0 + X1) / 2, y, z); B.add(tube, g); }
      for (let x = X0; x <= X1 + 1e-6; x += (X1 - X0) / 3) { B.box(steel, x - 0.05, 0, z - 0.3, x + 0.05, 3.4, z - 0.22); B.box(steel, x - 0.05, 0, z + 0.22, x + 0.05, 3.4, z + 0.3); }
      B.box(pipe, X0 - 0.45, 0.3, z - 0.18, X0 - 0.15, 3.3, z + 0.18); B.box(pipe, X1 + 0.15, 0.3, z - 0.18, X1 + 0.45, 3.3, z + 0.18);
    }
    { const g = new THREE.CylinderGeometry(0.22, 0.22, 13.0, 12); g.rotateX(Math.PI / 2); g.translate(X0 - 0.9, 0.35, 21.4); B.add(pipe, g); }
    // hall technique : récolte (centrifugeuses), séchage, extraction ; bardage métallique gris clair, bandeau vitré, acrotère, groupes de ventilation
    const clad = mat('cladalg', { map: T.zinc('#c3c8cb'), roughness: 0.6, metalness: 0.2 });
    B.box(clad, 1.4, 0, 1.6, 13.6, 7.2, 11.8); B.box(M.stone('#b9b3a8'), 1.35, 0, 1.55, 13.65, 0.5, 11.85);
    roofFlat(B, 1.4, 1.6, 13.6, 11.8, 7.2, { cap: '#d4d7d8', memb: '#9a9c9a', par: 0.4 });
    { const G = M.glass(); B.quad(G, [1.9, 3.6, 11.82], [13.1, 3.6, 11.82], [13.1, 5.6, 11.82], [1.9, 5.6, 11.82], [[0, 0], [5, 0], [5, 1], [0, 1]]); B.quad(G, [13.62, 3.6, 11.3], [13.62, 3.6, 2.1], [13.62, 5.6, 2.1], [13.62, 5.6, 11.3], [[0, 0], [4, 0], [4, 1], [0, 1]]);
      for (let x = 1.9; x <= 13.1 + 1e-6; x += 1.6) B.box(dark, x - 0.04, 3.6, 11.8, x + 0.04, 5.6, 11.9); for (let z = 2.1; z <= 11.3 + 1e-6; z += 1.53) B.box(dark, 13.6, 3.6, z - 0.04, 13.7, 5.6, z + 0.04); }
    B.box(M.plain('#8e959a', 0.5, 0.4), 4.0, 0, 11.8, 7.6, 4.2, 11.95); B.box(dark, 4.0, 4.2, 11.8, 7.6, 4.35, 12.4);   // porte sectionnelle de quai
    B.box(M.plain('#dfe2e3', 0.5, 0.3), 3.0, 7.5, 3.0, 6.0, 8.6, 5.0); B.box(M.plain('#dfe2e3', 0.5, 0.3), 8.0, 7.5, 3.0, 11.0, 8.6, 5.0); B.box(dark, 3.2, 8.6, 3.2, 5.8, 8.7, 4.8); B.box(dark, 8.2, 8.6, 3.2, 10.8, 8.7, 4.8);
    B.cyl(steel, 11.6, 7.5, 9.6, 0.35, 3.4, 14);   // cheminée du sécheur
    // bioraffinerie : cuves inox (fermentation, extraction, stockage), passerelle, conduites ; réservoir de CO₂ horizontal sur berceaux
    [[17.6, 4.4, 1.55, 8.6], [21.6, 4.4, 1.55, 8.6], [25.6, 4.4, 1.55, 8.6], [18.6, 9.6, 1.05, 5.2], [22.4, 9.6, 1.05, 5.2]].forEach(([x, z, r, h]) => { B.cyl(inox, x, 0.3, z, r, h - 0.3, 28); B.cyl(dark, x, 0, z, r * 0.9, 0.3, 20); const g = new THREE.SphereGeometry(r, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(1, 0.3, 1); g.translate(x, h, z); B.add(inox, g); B.cyl(pipe, x, h + 0.2, z, r * 0.14, 0.5, 14); [0.33, 0.66].forEach(f => B.cyl(galva, x, h * f, z, r + 0.04, 0.12, 28)); });
    B.box(dark, 16.0, 8.6, 2.6, 27.2, 8.72, 3.3); [16.0, 27.2].forEach(x => B.box(dark, x - 0.06, 0, 2.6, x + 0.06, 8.6, 2.7));
    { const g = new THREE.CylinderGeometry(0.18, 0.18, 12.0, 10); g.rotateZ(Math.PI / 2); g.translate(19.8, 6.2, 6.4); B.add(pipe, g); const g2 = new THREE.CylinderGeometry(0.18, 0.18, 9.0, 10); g2.rotateX(Math.PI / 2); g2.translate(14.4, 2.4, 10.2); B.add(pipe, g2); const g3 = new THREE.CylinderGeometry(0.16, 0.16, 6.0, 10); g3.rotateZ(Math.PI / 2); g3.translate(16.6, 2.4, 14.8); B.add(pipe, g3); }
    { const w = M.plain('#eceeed', 0.4, 0.2), g = new THREE.CylinderGeometry(0.95, 0.95, 5.2, 22); g.rotateZ(Math.PI / 2); g.translate(26.4, 1.45, 11.7); B.add(w, g); [24.6, 28.2].forEach(x => B.box(dark, x - 0.2, 0, 11.0, x + 0.2, 0.7, 12.4)); }
    // abords : bande engazonnée et haie basse côté rue
    ground(B, M.grass('#6a8a48'), 0.2, 0.2, 1.2, 15.6); ground(B, M.grass('#6a8a48'), 14.4, 13.4, 19.0, 15.6);
    for (let z = 2; z < 15; z += 1.6) bush(B, 0.7, z, 0.45, 70 + z);
  } },
  // École maternelle (1 case) : bâtiment bas en L de plain-pied, enduit clair sur soubassement de pierre, toit de tuiles à pente douce, préau en zinc,
  // cour (marelle) avec bac à sable et petite structure de jeux en bois, grille basse et muret
  ecole_maternelle: { cases: [1, 1], seed: 3, build(B) {
    slab(B, 10, 10, M.paving('#cdc8bb'));
    texturedGround(B, courtTex('mat', 5.2, 4.8, 'jeu'), 4.6, 5.0, 9.6, 9.6);
    ground(B, M.grass('#6f8c4c'), 0.3, 8.2, 4.2, 9.7); ground(B, M.grass('#6f8c4c'), 8.0, 0.3, 9.7, 4.6);
    const W = M.render(CREAM), roof = M.tiles(TILE);
    volume(B, W, 0.8, 0.9, 7.6, 4.6, 3.3); roofGable(B, roof, 0.8, 0.9, 7.6, 4.6, 3.3, 1.25, 'x', 0.45, W);
    volume(B, W, 0.8, 4.6, 4.2, 7.9, 3.3); roofGable(B, roof, 0.8, 4.6, 4.2, 7.9, 3.3, 1.05, 'z', 0.45, W);
    windowRow(B, { face: 'Z', c: 4.6, u0: 4.3, u1: 7.6, n: 2, ys: [0.85], w: 1.35, h: 1.6 });
    windowRow(B, { face: 'X', c: 7.6, u0: 0.9, u1: 4.6, n: 2, ys: [0.85], w: 1.3, h: 1.6 });
    windowRow(B, { face: 'X', c: 4.2, u0: 4.6, u1: 7.9, n: 2, ys: [0.85], w: 1.2, h: 1.6 });
    windowAt(B, { face: 'Z', c: 7.9, u: 1.5, y: 0.85, w: 0.9, h: 1.6 });
    door(B, { face: 'Z', c: 7.9, u: 3.0, w: 1.5, h: 2.3, frame: '#4a5560', canopy: 0.9 });
    signBand(B, 'L', 0.95, 4.05, 2.55, 3.0, 7.9);
    const post = M.plain('#e4e1da', 0.6); [[7.4, 6.4], [5.9, 6.4], [4.45, 6.4]].forEach(([x, z]) => B.box(post, x - 0.09, 0, z - 0.09, x + 0.09, 2.7, z + 0.09));
    B.box(M.zinc(ZINC), 4.2, 2.7, 4.6, 7.75, 2.9, 6.6); B.box(M.plain('#e8e4dc', 0.7), 4.2, 2.62, 6.5, 7.75, 2.9, 6.62);
    sandpit(B, 5.0, 7.2, 6.9, 8.9); playHouse(B, 7.3, 7.2); bench(B, 5.3, 9.0);
    fence(B, 4.4, 9.85, 9.85, 9.85, 1.1, 0.2, '#66706a'); fence(B, 9.85, 4.7, 9.85, 9.85, 1.1, 0.2, '#66706a'); lowWall(B, 0.15, 9.85, 3.0, 9.85, 0.5);
    tree(B, 9.0, 1.6, 0.8, 5); tree(B, 1.4, 9.0, 0.6, 6); bush(B, 8.6, 3.9, 0.6, 7); bush(B, 2.4, 9.1, 0.5, 8); bush(B, 3.7, 9.2, 0.45, 9);
  } },
  // Crèche (1 case) : deux volumes bas décalés à toits monopentes en zinc, bardage bois et enduit blanc, grandes baies, jardin, portique, haie
  creche: { cases: [1, 1], seed: 4, build(B) {
    slab(B, 10, 10, M.paving('#cbc6ba'));
    ground(B, M.grass('#71904d'), 4.8, 4.9, 9.7, 9.7); ground(B, M.grass('#71904d'), 0.3, 8.6, 4.8, 9.7);
    const Wd = M.wood('#a0815e'), Wr = M.render('#eeebe4', 'w');
    volume(B, Wr, 0.9, 0.9, 6.2, 4.9, 3.6); volume(B, Wd, 0.9, 4.9, 4.6, 8.3, 3.0);
    const zr = M.zinc('#8e979d');   // monopentes : arêtes hautes vers le fond
    B.roofPlane(zr, [6.5, 3.6, 5.2], [0.6, 3.6, 5.2], [0.6, 4.5, 0.6], [6.5, 4.5, 0.6]); B.box(M.plain('#e3e0d9', 0.7), 0.6, 3.45, 5.15, 6.5, 3.65, 5.25);
    B.tri(Wr, [6.2, 3.6, 4.9], [6.2, 3.6, 0.9], [6.2, 4.43, 0.9]); B.tri(Wr, [0.9, 3.6, 4.9], [0.9, 3.6, 0.9], [0.9, 4.43, 0.9]);
    B.roofPlane(zr, [4.9, 3.0, 8.6], [0.6, 3.0, 8.6], [0.6, 3.75, 4.9], [4.9, 3.75, 4.9]); B.box(M.plain('#e3e0d9', 0.7), 0.6, 2.86, 8.55, 4.9, 3.05, 8.65);
    B.tri(Wd, [4.6, 3.0, 8.3], [4.6, 3.0, 4.9], [4.6, 3.7, 4.9]);
    windowRow(B, { face: 'X', c: 6.2, u0: 1.0, u1: 4.8, n: 2, ys: [0.6], w: 1.5, h: 2.1, frame: '#4b5157', transom: false });
    windowRow(B, { face: 'Z', c: 4.9, u0: 4.6, u1: 6.2, n: 1, ys: [0.6], w: 1.1, h: 2.1, frame: '#4b5157', transom: false });
    windowRow(B, { face: 'X', c: 4.6, u0: 5.1, u1: 8.2, n: 2, ys: [0.5], w: 1.2, h: 1.9, frame: '#4b5157', transom: false });
    door(B, { face: 'Z', c: 8.3, u: 1.9, w: 1.4, h: 2.2, frame: '#4b5157', canopy: 0.8 }); windowAt(B, { face: 'Z', c: 8.3, u: 3.6, y: 0.5, w: 1.3, h: 1.9, frame: '#4b5157', transom: false });
    signBand(B, 'L', 0.95, 4.55, 2.45, 2.85, 8.3, '#f1ede4');
    swing(B, 7.6, 6.0); sandpit(B, 5.4, 7.6, 7.0, 9.2); bench(B, 8.6, 9.2);
    fence(B, 4.9, 9.85, 9.85, 9.85, 1.0, 0.18, '#6b746d'); fence(B, 9.85, 5.0, 9.85, 9.85, 1.0, 0.18, '#6b746d');
    for (let x = 0.5; x < 4.7; x += 0.55) bush(B, x, 9.3, 0.42, 20 + Math.round(x * 10));
    tree(B, 8.7, 1.8, 0.85, 31); tree(B, 6.4, 8.6, 0.55, 32); bush(B, 7.6, 4.4, 0.55, 33);
  } },
  // Collège (2 × 2 cases) : bâtiment en L de brique à cordons et chaînages de pierre, toits d'ardoise en croupe ; aile de 2 niveaux, corps principal de 3 niveaux
  // à avant-corps d'entrée enduit ; préau sur poteaux, cour avec terrain de sport tracé, platanes, grille sur muret et portail entre piliers
  college: { cases: [2, 2], seed: 5, build(B) {
    slab(B, 20, 20, M.paving('#cbc6b9'));
    texturedGround(B, courtTex('col', 11.2, 9.6, 'cour'), 8.6, 9.6, 19.7, 19.4); texturedGround(B, courtTex('colsp', 7.2, 5.0, 'sport'), 11.8, 13.4, 19.0, 18.4, 0.045);
    const Br = M.brick(BRICK, MORTAR), St = M.stone(STONE), sl = M.slate(SLATE), H1 = 3.6, H2 = 3.4;
    // corps principal (fond), 3 niveaux
    volume(B, Br, 1.2, 1.2, 18.8, 8.4, H1 + 2 * H2);
    [H1, H1 + H2].forEach(y => band(B, 1.2, 1.2, 18.8, 8.4, y - 0.1)); band(B, 1.2, 1.2, 18.8, 8.4, H1 + 2 * H2 - 0.3, 0.42, 0.18, '#e2dacb');
    roofHip(B, sl, 1.2, 1.2, 18.8, 8.4, H1 + 2 * H2 + 0.1, 3.0, 0.45);
    chain(B, St, 18.8, 8.4, H1 + 2 * H2 - 0.3, -1, -1);
    // avant-corps d'entrée enduit, 3 niveaux
    volume(B, M.render('#e4dbc8', 'ac'), 11.2, 8.4, 15.2, 9.3, H1 + 2 * H2 + 0.6, { plinth: false }); B.box(M.stone(BASE), 11.15, 0, 8.4, 15.25, 0.55, 9.35);
    B.box(M.stone('#e2dacb'), 11.0, H1 + 2 * H2 + 0.3, 8.3, 15.4, H1 + 2 * H2 + 0.75, 9.5);
    // fenêtres
    const fz = { face: 'Z', c: 8.4, w: 1.35, h: 1.85, lintel: STONE };
    windowRow(B, Object.assign({}, fz, { u0: 8.2, u1: 11.2, n: 2, ys: [H1 + 0.9, H1 + H2 + 0.9] })); windowRow(B, Object.assign({}, fz, { u0: 15.2, u1: 18.8, n: 2, ys: [0.95, H1 + 0.9, H1 + H2 + 0.9] }));
    windowRow(B, Object.assign({}, fz, { c: 9.3, u0: 11.2, u1: 15.2, n: 2, ys: [H1 + 0.9, H1 + H2 + 0.9], lintel: null }));
    door(B, { face: 'Z', c: 9.3, u: 13.2, w: 2.2, h: 2.7, frame: '#3f474f', canopy: 1.1 }); signBand(B, 'L', 11.6, 14.8, H1 - 0.45, H1 - 0.02, 9.3);
    windowRow(B, { face: 'X', c: 18.8, u0: 1.2, u1: 8.4, n: 3, ys: [0.95, H1 + 0.9, H1 + H2 + 0.9], w: 1.3, h: 1.85, lintel: STONE });
    // aile (gauche), 2 niveaux
    volume(B, Br, 1.2, 8.4, 7.6, 18.6, H1 + H2); band(B, 1.2, 8.4, 7.6, 18.6, H1 - 0.1); band(B, 1.2, 8.4, 7.6, 18.6, H1 + H2 - 0.3, 0.38, 0.16, '#e2dacb');
    roofHip(B, sl, 1.2, 8.4, 7.6, 18.6, H1 + H2 + 0.08, 2.6, 0.45); chain(B, St, 7.6, 18.6, H1 + H2 - 0.3, -1, -1);
    windowRow(B, { face: 'X', c: 7.6, u0: 8.6, u1: 18.6, n: 4, ys: [0.95, H1 + 0.9], w: 1.3, h: 1.85, lintel: STONE });
    windowRow(B, { face: 'Z', c: 18.6, u0: 1.2, u1: 7.6, n: 2, ys: [0.95, H1 + 0.9], w: 1.3, h: 1.85, lintel: STONE });
    // préau le long de l'aile
    const post = M.plain('#dedad2', 0.6); for (let z = 10.0; z <= 17.6; z += 2.5) B.box(post, 10.15, 0, z - 0.12, 10.4, 3.0, z + 0.12);
    B.box(M.zinc(ZINC), 7.6, 3.0, 9.6, 10.7, 3.2, 18.0); B.box(M.plain('#e6e2da', 0.7), 10.5, 2.85, 9.6, 10.7, 3.2, 18.0);
    // cour : platanes, bancs, grille sur muret, portail
    [[16.8, 10.6], [12.2, 11.0], [19.0, 12.4]].forEach((p, i) => tree(B, p[0], p[1], 1.05, 40 + i)); bench(B, 14.3, 11.0); bench(B, 9.4, 12.5, 'z');
    const fc = '#4a5157'; lowWall(B, 8.0, 19.75, 10.3, 19.75, 0.55); lowWall(B, 13.9, 19.75, 19.75, 19.75, 0.55); lowWall(B, 19.75, 9.0, 19.75, 19.75, 0.55);
    fence(B, 13.9, 19.75, 19.75, 19.75, 1.7, 0.16, fc); fence(B, 19.75, 9.0, 19.75, 19.75, 1.7, 0.16, fc); gatePillars(B, 10.5, 13.7, 19.75);
    lowWall(B, 0.3, 19.75, 7.6, 19.75, 0.55); ground(B, M.grass('#6d8a4b'), 0.3, 18.8, 7.9, 19.6); for (let x = 1.0; x < 7.5; x += 1.3) bush(B, x, 19.2, 0.5, 50 + x * 3);
    ground(B, M.grass('#6d8a4b'), 18.9, 0.4, 19.7, 8.6); bush(B, 19.3, 2.0, 0.5, 61); bush(B, 19.3, 5.0, 0.5, 62);
    flag(B, 15.6, 9.7, 5.8);
  } },
  // Lycée (3 × 2 cases) : grand corps principal en pierre et enduit de 3 niveaux sous toit d'ardoise, avant-corps central à fronton et horloge, aile en retour à droite (brique),
  // cour d'honneur plantée, terrain de sport, abri à vélos, grille haute sur muret et portail monumental
  lycee: { cases: [3, 2], seed: 6, build(B) {
    slab(B, 30, 20, M.paving('#cdc8bb'));
    texturedGround(B, courtTex('lyc', 21, 9.4, 'cour'), 8.4, 10.2, 29.4, 19.4); texturedGround(B, courtTex('lycsp', 9.0, 5.4, 'sport'), 12.0, 13.0, 21.0, 18.4, 0.045);
    const En = M.render('#e5dcc8', 'lyc'), St = M.stone('#d6ccb8'), Br = M.brick('#a0654c', MORTAR), sl = M.slate(SLATE), H1 = 3.8, H2 = 3.5, HT = H1 + 2 * H2;
    // corps principal
    volume(B, En, 1.0, 1.0, 29.0, 8.6, HT, { ph: 0.7 }); B.box(St, 0.98, 0, 0.98, 29.02, H1, 8.62);   // rez-de-chaussée en pierre de taille
    band(B, 1.0, 1.0, 29.0, 8.6, H1 - 0.05, 0.25); band(B, 1.0, 1.0, 29.0, 8.6, H1 + H2 - 0.1); band(B, 1.0, 1.0, 29.0, 8.6, HT - 0.35, 0.5, 0.22, '#e6dfcf');
    roofHip(B, sl, 1.0, 1.0, 29.0, 8.6, HT + 0.15, 3.6, 0.5);
    for (const x of [6.0, 11.0, 19.0, 24.0]) { B.box(M.slate(SLATE), x - 0.7, HT + 0.4, 7.4, x + 0.7, HT + 2.0, 8.3); B.box(M.plain('#e7e3da', 0.6), x - 0.8, HT + 2.0, 7.3, x + 0.8, HT + 2.25, 8.4); windowAt(B, { face: 'Z', c: 8.3, u: x, y: HT + 0.55, w: 0.9, h: 1.15, transom: false }); }   // lucarnes
    // avant-corps central à fronton
    volume(B, St, 12.0, 8.6, 18.0, 9.8, HT, { plinth: false }); B.box(M.stone('#e6dfcf'), 11.8, HT - 0.35, 8.5, 18.2, HT + 0.15, 10.0);
    pediment(B, 12.0, 18.0, 9.6, HT + 0.15, 2.6); clock(B, 15.0, HT + 1.05, 9.85, 0.62);
    B.box(sl, 11.6, HT + 0.15, 7.0, 18.4, HT + 2.6, 9.6, {});
    const fz = { face: 'Z', c: 8.6, w: 1.3, h: 2.0, frame: '#ece9e2', lintel: '#e3dccc' };
    windowRow(B, Object.assign({}, fz, { u0: 8.0, u1: 12.0, n: 2, ys: [0.95, H1 + 0.8, H1 + H2 + 0.8] })); windowRow(B, Object.assign({}, fz, { u0: 18.0, u1: 29.0, n: 5, ys: [0.95, H1 + 0.8, H1 + H2 + 0.8] }));
    windowRow(B, Object.assign({}, fz, { c: 9.8, u0: 12.0, u1: 18.0, n: 3, ys: [H1 + 0.8, H1 + H2 + 0.8], skip: () => false }));
    railing(B, 'Z', 9.8, 13.0, 17.0, H1 + 0.6);
    door(B, { face: 'Z', c: 9.8, u: 15.0, w: 2.4, h: 3.0, frame: '#39414a' }); windowAt(B, { face: 'Z', c: 9.8, u: 12.95, y: 0.95, w: 1.1, h: 2.0, frame: '#ece9e2' }); windowAt(B, { face: 'Z', c: 9.8, u: 17.05, y: 0.95, w: 1.1, h: 2.0, frame: '#ece9e2' });
    signBand(B, 'L', 12.9, 17.1, H1 - 0.6, H1 - 0.12, 9.8);
    B.box(M.stone('#cfc6b3'), 13.2, 0, 9.8, 16.8, 0.18, 10.9); B.box(M.stone('#cfc6b3'), 13.5, 0, 9.8, 16.5, 0.34, 10.4);   // perron
    // aile en retour (gauche), brique, 3 niveaux : elle ne masque pas la façade principale
    volume(B, Br, 1.0, 8.6, 8.0, 18.6, HT); band(B, 1.0, 8.6, 8.0, 18.6, H1 - 0.1); band(B, 1.0, 8.6, 8.0, 18.6, H1 + H2 - 0.1); band(B, 1.0, 8.6, 8.0, 18.6, HT - 0.35, 0.5, 0.22, '#e6dfcf');
    roofHip(B, sl, 1.0, 8.6, 8.0, 18.6, HT + 0.15, 3.2, 0.5); chain(B, St, 8.0, 18.6, HT - 0.35, -1, -1);
    windowRow(B, { face: 'Z', c: 18.6, u0: 1.0, u1: 8.0, n: 2, ys: [0.95, H1 + 0.8, H1 + H2 + 0.8], w: 1.3, h: 2.0, lintel: STONE });
    windowRow(B, { face: 'X', c: 8.0, u0: 8.6, u1: 18.6, n: 4, ys: [0.95, H1 + 0.8, H1 + H2 + 0.8], w: 1.3, h: 2.0, lintel: STONE });
    windowRow(B, { face: 'X', c: 29.0, u0: 1.0, u1: 8.6, n: 3, ys: [0.95, H1 + 0.8, H1 + H2 + 0.8], w: 1.3, h: 2.0, lintel: '#e3dccc' });
    // cour d'honneur : platanes, bancs, abri à vélos, terrain de sport, grille haute sur muret, portail entre piliers, drapeaux
    [[10.6, 11.6], [21.4, 11.6], [25.6, 11.8], [27.8, 15.4], [9.8, 17.6]].forEach((p, i) => tree(B, p[0], p[1], 1.1, 70 + i));
    bench(B, 19.6, 11.4); bench(B, 23.6, 11.6); bikeShed(B, 22.4, 16.6, 27.0, 18.6);
    const fc = '#40474d'; lowWall(B, 0.3, 19.75, 12.8, 19.75, 0.6); lowWall(B, 17.2, 19.75, 29.75, 19.75, 0.6); lowWall(B, 29.75, 9.2, 29.75, 19.75, 0.6);
    fence(B, 8.4, 19.75, 12.8, 19.75, 2.0, 0.17, fc); fence(B, 17.2, 19.75, 29.75, 19.75, 2.0, 0.17, fc); fence(B, 29.75, 9.2, 29.75, 19.75, 2.0, 0.17, fc); gatePillars(B, 13.1, 16.9, 19.75, 2.8);
    ground(B, M.grass('#6d8a4b'), 0.4, 18.9, 8.0, 19.6); for (let x = 0.9; x < 7.8; x += 1.2) bush(B, x, 19.2, 0.5, 90 + x * 2);
    ground(B, M.grass('#6d8a4b'), 29.2, 0.4, 29.7, 8.8); flag(B, 11.6, 10.3, 7.0); flag(B, 18.4, 10.3, 7.0, ['#2f4a86', '#2f4a86', '#2f4a86']);
  } },
  // Pharmacie (1 case) : immeuble urbain de 3 niveaux et combles (enduit, pierre, balcons en fer forgé, ardoise), rez-de-chaussée en vitrines sous bandeau d'enseigne vierge,
  // croix verte de pharmacie à bras égaux sur potence (enseigne lumineuse caractéristique, aucune croix latine), jardinières
  pharmacie_quartier: { cases: [1, 1], seed: 7, build(B) {
    slab(B, 10, 10, M.paving('#cfcabe'));
    const En = M.render('#e9e0cc', 'ph'), St = M.stone('#d8cfbc'), H1 = 4.0, H2 = 3.3, HT = H1 + 2 * H2, x0 = 0.8, z0 = 1.2, x1 = 8.9, z1 = 8.6;
    volume(B, En, x0, z0, x1, z1, HT, { plinth: false }); B.box(M.plain('#4c5a52', 0.6, 0.1), x0 - 0.005, 0, z0 - 0.005, x1 + 0.005, H1, z1 + 0.005);   // devanture peinte (vert de gris)
    band(B, x0, z0, x1, z1, H1 - 0.05, 0.3, 0.12); band(B, x0, z0, x1, z1, H1 + H2 - 0.1); B.box(M.stone('#e6dfcf'), x0 - 0.3, HT - 0.1, z0 - 0.3, x1 + 0.3, HT + 0.35, z1 + 0.3);
    roofHip(B, M.slate(SLATE), x0, z0, x1, z1, HT + 0.35, 1.9, 0.2); B.box(M.brick('#9a6550', MORTAR), 2.4, HT + 1.0, 2.4, 3.2, HT + 2.5, 3.0);
    chain(B, St, x1, z1, HT - 0.1, -1, -1);
    // vitrines (deux faces), porte d'angle sur la face L
    windowRow(B, { face: 'Z', c: z1, u0: x0 + 0.2, u1: x1 - 0.2, n: 3, ys: [0.45], w: 2.0, h: 2.75, frame: '#e8e6e0', sill: '#b9b3a8', mullion: false, transom: false, shop: true, skip: i => i === 2 });
    door(B, { face: 'Z', c: z1, u: 7.25, w: 1.7, h: 2.75, frame: '#e8e6e0' });
    windowRow(B, { face: 'X', c: x1, u0: z0 + 0.2, u1: z1 - 0.2, n: 3, ys: [0.45], w: 2.0, h: 2.75, frame: '#e8e6e0', sill: '#b9b3a8', mullion: false, transom: false, shop: true });
    signBand(B, 'L', x0 + 0.1, x1 - 0.1, H1 - 0.78, H1 - 0.22, z1 + 0.02, '#eef0ea'); signBand(B, 'R', z0 + 0.3, z1 - 0.3, H1 - 0.78, H1 - 0.22, x1 + 0.02, '#eef0ea');
    B.box(M.plain('#4f9e6a', 0.6), x0 + 0.3, H1 - 0.24, z1 + 0.11, x1 - 0.3, H1 - 0.18, z1 + 0.13); B.box(M.plain('#4f9e6a', 0.6), x1 + 0.11, H1 - 0.24, z0 + 0.3, x1 + 0.13, H1 - 0.18, z1 - 0.3);   // filet vert sous le bandeau
    // étages : fenêtres hautes à la française, balcons filants au 1er
    const fo = { w: 1.15, h: 2.05, frame: '#efece5', lintel: '#e1d9c8' };
    windowRow(B, Object.assign({ face: 'Z', c: z1, u0: x0, u1: x1, n: 3, ys: [H1 + 0.55, H1 + H2 + 0.55] }, fo)); windowRow(B, Object.assign({ face: 'X', c: x1, u0: z0, u1: z1, n: 3, ys: [H1 + 0.55, H1 + H2 + 0.55] }, fo));
    railing(B, 'Z', z1, x0 + 0.4, x1 - 0.4, H1 + 0.45); railing(B, 'X', x1, z0 + 0.4, z1 - 0.4, H1 + 0.45);
    for (const x of [3.0, 6.8]) { B.box(M.slate(SLATE), x - 0.55, HT + 0.45, 7.7, x + 0.55, HT + 1.6, 8.45); windowAt(B, { face: 'Z', c: 8.45, u: x, y: HT + 0.6, w: 0.7, h: 0.8, transom: false }); }   // lucarnes
    // croix verte de pharmacie (bras égaux) dans un caisson carré sur potence, perpendiculaire à la façade L, près de l'angle
    const cxs = 8.0, cy = H1 + 0.15 + 1.1, cz = z1 + 1.25, k = M.plain('#33383d', 0.5, 0.4), gC = new THREE.MeshStandardMaterial({ color: '#3fa456', emissive: '#2f9a4a', emissiveIntensity: 0.55, roughness: 0.4, side: THREE.DoubleSide });
    gC.userData.uv = 1; gC.userData.uvMode = 'world';
    B.box(k, cxs - 0.04, cy - 0.06, z1, cxs + 0.04, cy + 0.06, cz - 0.75); B.box(k, cxs - 0.1, cy - 0.82, cz - 0.82, cxs + 0.1, cy + 0.82, cz + 0.82);
    B.box(M.plain('#f3f3ef', 0.6), cxs - 0.11, cy - 0.76, cz - 0.76, cxs + 0.11, cy + 0.76, cz + 0.76);
    B.box(gC, cxs - 0.16, cy - 0.64, cz - 0.21, cxs + 0.16, cy + 0.64, cz + 0.21); B.box(gC, cxs - 0.16, cy - 0.21, cz - 0.64, cxs + 0.16, cy + 0.21, cz + 0.64);
    // trottoir : jardinières, potelets
    [[1.6, 9.3], [9.3, 2.2]].forEach(([x, z], i) => { B.box(M.plain('#6a6f72', 0.7), x - 0.45, 0, z - 0.3, x + 0.45, 0.5, z + 0.3); bush(B, x, z, 0.4, 100 + i); });
    for (let x = 2.5; x < 6.5; x += 1.3) B.cyl(M.plain('#3d4247', 0.5, 0.4), x, 0, 9.55, 0.06, 0.8, 8);
  } },
  // Commerces de quartier (1 case) : immeuble de ville à rez-de-chaussée commercial (vitrines, store banne sobre, bandeau d'enseigne vierge), étages d'habitation.
  // Remplacent les petits cubes à pictogramme géant sur le toit (tasse, couverts, baguette, cintre) : la fonction se lit à la devanture, le nom est peint par le jeu.
  cafe_quartier: { cases: [1, 1], seed: 11, build(B) { shopBuilding(B, { wall: '#e8dfca', front: '#2f4a3f', awn: ['#2f5a48', '#efe9dc'], roof: 'zinc', floors: 2, terrace: 'cafe' }); } },
  restaurant_quartier: { cases: [1, 1], seed: 12, build(B) { shopBuilding(B, { wall: '#d9c7ad', brick: true, front: '#5a2b2b', awn: ['#6d2f2f', '#ece4d4'], roof: 'slate', floors: 2, terrace: 'resto' }); } },
  boulangerie_quartier: { cases: [1, 1], seed: 13, build(B) { shopBuilding(B, { wall: '#eadfc8', front: '#7a5a3a', awn: ['#8a6a44', '#f0e8d6'], roof: 'tiles', floors: 2, terrace: 'bancs' }); } },
  boutique_quartier: { cases: [1, 1], seed: 14, build(B) { shopBuilding(B, { wall: '#e4e1da', front: '#2e3138', awn: null, roof: 'slate', floors: 3, terrace: 'plantes' }); } },
  // Hôtel de ville (2 × 2) : pierre de taille, deux grands niveaux, avant-corps à fronton et horloge, campanile, toit d'ardoise, parvis à degrés, drapeaux, pelouses
  hotel_de_ville: { cases: [2, 2], seed: 15, build(B) {
    slab(B, 20, 20, M.paving('#d3cec2'));
    ground(B, M.grass('#6d8a4b'), 0.4, 13.0, 8.4, 19.6); ground(B, M.grass('#6d8a4b'), 13.6, 13.0, 19.6, 19.6); ground(B, M.grass('#6d8a4b'), 18.6, 0.4, 19.6, 12.4);
    const St = M.stone('#ddd3bf'), sl = M.slate(SLATE), H1 = 4.6, H2 = 4.2, HT = H1 + H2;
    volume(B, St, 1.6, 2.2, 18.4, 10.6, HT, { ph: 0.8 }); band(B, 1.6, 2.2, 18.4, 10.6, H1 - 0.1, 0.3, 0.1, '#e7e0d0'); B.box(M.stone('#e8e1d1'), 1.3, HT - 0.2, 1.9, 18.7, HT + 0.35, 10.9);
    roofHip(B, sl, 1.6, 2.2, 18.4, 10.6, HT + 0.35, 3.4, 0.35);
    for (const x of [4.2, 7.0, 13.0, 15.8]) { B.box(sl, x - 0.6, HT + 0.6, 9.5, x + 0.6, HT + 2.1, 10.3); windowAt(B, { face: 'Z', c: 10.3, u: x, y: HT + 0.75, w: 0.75, h: 1.0, transom: false }); }
    chain(B, St, 18.4, 10.6, HT - 0.2, -1, -1); chain(B, St, 1.6, 10.6, HT - 0.2, 1, -1);
    const fo = { face: 'Z', c: 10.6, w: 1.3, h: 2.5, frame: '#efece5', lintel: '#e9e2d2' };
    windowRow(B, Object.assign({}, fo, { u0: 1.6, u1: 7.6, n: 3, ys: [1.2, H1 + 0.8] })); windowRow(B, Object.assign({}, fo, { u0: 12.4, u1: 18.4, n: 3, ys: [1.2, H1 + 0.8] }));
    windowRow(B, { face: 'X', c: 18.4, u0: 2.2, u1: 10.6, n: 3, ys: [1.2, H1 + 0.8], w: 1.3, h: 2.5, frame: '#efece5', lintel: '#e9e2d2' });
    // avant-corps central
    volume(B, M.stone('#e2d9c6'), 7.6, 10.6, 12.4, 11.8, HT + 0.4, { plinth: false }); pediment(B, 7.6, 12.4, 11.6, HT + 0.4, 2.0); clock(B, 10.0, HT + 1.15, 11.85, 0.55);
    B.box(sl, 7.2, HT + 0.4, 9.0, 12.8, HT + 2.1, 11.6);
    door(B, { face: 'Z', c: 11.8, u: 10.0, w: 2.2, h: 3.2, frame: '#3b3328' }); windowRow(B, { face: 'Z', c: 11.8, u0: 7.6, u1: 12.4, n: 2, ys: [H1 + 0.8], w: 1.3, h: 2.5, frame: '#efece5' });
    railing(B, 'Z', 11.8, 8.0, 12.0, H1 + 0.6); signBand(B, 'L', 8.3, 11.7, H1 - 0.95, H1 - 0.35, 11.8);
    for (let i = 0; i < 4; i++) B.box(M.stone('#cfc6b3'), 7.4 - i * 0.4, 0, 11.8, 12.6 + i * 0.4, 0.6 - i * 0.15, 12.4 + i * 0.45);   // degrés du perron
    // campanile sur le faîtage
    const cx = 10.0, cz = 6.4, yb = HT + 3.0; B.box(St, cx - 1.3, HT + 1.0, cz - 1.3, cx + 1.3, yb + 3.0, cz + 1.3);
    [[0, 1], [1, 0]].forEach(([a, b]) => { for (const s of [-1, 1]) { const P = b ? [cx - 0.45, yb + 0.7, cz + s * 1.31, cx + 0.45, yb + 2.4, cz + s * 1.32] : [cx + s * 1.31, yb + 0.7, cz - 0.45, cx + s * 1.32, yb + 2.4, cz + 0.45]; B.box(M.plain('#2e3236', 0.8), Math.min(P[0], P[3]), P[1], Math.min(P[2], P[5]), Math.max(P[0], P[3]), P[4], Math.max(P[2], P[5])); } });
    B.box(M.stone('#e8e1d1'), cx - 1.5, yb + 3.0, cz - 1.5, cx + 1.5, yb + 3.3, cz + 1.5); const zr = M.zinc('#7d878e');
    B.roofTri(zr, [cx + 1.5, yb + 3.3, cz + 1.5], [cx - 1.5, yb + 3.3, cz + 1.5], [cx, yb + 5.6, cz]); B.roofTri(zr, [cx + 1.5, yb + 3.3, cz - 1.5], [cx + 1.5, yb + 3.3, cz + 1.5], [cx, yb + 5.6, cz]);
    B.roofTri(zr, [cx - 1.5, yb + 3.3, cz + 1.5], [cx - 1.5, yb + 3.3, cz - 1.5], [cx, yb + 5.6, cz]); B.roofTri(zr, [cx - 1.5, yb + 3.3, cz - 1.5], [cx + 1.5, yb + 3.3, cz - 1.5], [cx, yb + 5.6, cz]);
    B.cyl(M.plain('#6c7378', 0.4, 0.6), cx, yb + 5.6, cz, 0.04, 1.2, 6);
    flag(B, 6.4, 12.6, 6.5); flag(B, 13.6, 12.6, 6.5, ['#2f4a86', '#2f4a86', '#2f4a86']);
    [[2.2, 15.6], [5.6, 17.6], [16.6, 15.4], [18.8, 4.0]].forEach((p, i) => tree(B, p[0], p[1], 1.0, 130 + i));
    for (let x = 1.0; x < 8.2; x += 1.1) bush(B, x, 13.4, 0.45, 140 + x * 3); for (let x = 13.9; x < 19.4; x += 1.1) bush(B, x, 13.4, 0.45, 150 + x * 3);
    for (const x of [8.6, 11.4]) { B.box(M.stone('#cdc4b1'), x - 0.4, 0, 16.0, x + 0.4, 0.5, 16.8); bush(B, x, 16.4, 0.4, 160 + x); }
  } },
  // Commissariat (1 case) : bâtiment institutionnel de 2 niveaux, enduit clair sur soubassement de pierre, bandeau bleu ardoise, auvent d'entrée, toit-terrasse,
  // drapeau, parking tracé (voitures posées par le jeu) ; remplace commissariat.png dont la dalle partielle laissait le bâtiment flotter 0,4 TH au-dessus de sa case
  commissariat_ville: { cases: [1, 1], seed: 17, build(B) {
    slab(B, 10, 10, M.paving('#cdc9be')); ground(B, M.asphalt('#828280'), 6.3, 0.4, 9.7, 9.7); for (let z = 1.2; z < 9.5; z += 2.6) B.box(M.plain('#efefea', 0.8), 6.5, 0, z, 9.5, 0.05, z + 0.08, { ns: true });
    const En = M.render('#e3e0d8', 'pol'), x0 = 0.9, z0 = 0.9, x1 = 6.0, z1 = 7.6, H1 = 3.8, H2 = 3.4;
    volume(B, En, x0, z0, x1, z1, H1 + H2, { ph: 0.6 }); B.box(M.plain('#4f5f73', 0.7), x0 - 0.06, H1 - 0.2, z0 - 0.06, x1 + 0.06, H1 + 0.15, z1 + 0.06);
    roofFlat(B, x0, z0, x1, z1, H1 + H2, { boxes: [[1.6, 1.4, 3.2, 2.6, 1.0]] });
    windowRow(B, { face: 'Z', c: z1, u0: x0, u1: x1, n: 3, ys: [H1 + 0.6], w: 1.2, h: 1.8 }); windowRow(B, { face: 'Z', c: z1, u0: 3.0, u1: x1, n: 1, ys: [0.9], w: 1.6, h: 1.8 });
    windowRow(B, { face: 'X', c: x1, u0: z0, u1: z1, n: 3, ys: [0.9, H1 + 0.6], w: 1.2, h: 1.8 });
    door(B, { face: 'Z', c: z1, u: 2.0, w: 1.6, h: 2.5, frame: '#3c4652' }); B.box(M.plain('#e9e8e3', 0.6), 0.9, 2.9, z1, 3.4, 3.15, z1 + 1.3); B.box(M.plain('#c9ccce', 0.4, 0.5), 3.2, 0, z1 + 1.15, 3.3, 2.9, z1 + 1.25);
    signBand(B, 'L', x0 + 0.3, x1 - 0.3, H1 - 0.95, H1 - 0.45, z1, '#f2f1ec');
    flag(B, 0.6, 8.9, 5.5); for (let x = 1.5; x < 6; x += 1.6) bush(B, x, 9.2, 0.45, 200 + x * 3);
  } },
  // Hôpital (3 × 3) : ensemble hospitalier contemporain européen (pas de texte ni d'emblème de la Croix-Rouge) : barre de 5 niveaux à bandeaux vitrés, deux ailes en peigne,
  // hall vitré d'accueil, auvent des urgences, parking (voitures posées par le jeu), toitures techniques, arbres
  hopital_ville: { cases: [3, 3], seed: 16, build(B) {
    slab(B, 30, 30, M.paving('#cfcbc2'));
    ground(B, M.asphalt('#7f7f7c'), 19.6, 24.6, 29.6, 29.6); for (let x = 20.4; x < 29.4; x += 1.25) B.box(M.plain('#eeeeea', 0.8), x, 0, 25.0, x + 0.08, 0.05, 27.0, { ns: true });
    ground(B, M.grass('#6d8a4b'), 0.4, 24.8, 11.6, 29.6); ground(B, M.grass('#6d8a4b'), 27.6, 0.4, 29.6, 23.6);
    const Cl = M.render('#e9e7e1', 'hop'), Bk = M.brick('#a87a62', MORTAR), H = 3.6;
    const block = (x0, z0, x1, z1, n) => { volume(B, Cl, x0, z0, x1, z1, n * H, { plinth: false }); B.box(Bk, x0 - 0.02, 0, z0 - 0.02, x1 + 0.02, H, z1 + 0.02);
      for (let f = 1; f < n; f++) { ribbon(B, 'Z', z1, x0 + 0.4, x1 - 0.4, f * H + 0.9, 1.6); ribbon(B, 'X', x1, z0 + 0.4, z1 - 0.4, f * H + 0.9, 1.6); }
      roofFlat(B, x0, z0, x1, z1, n * H, { boxes: [[x0 + 1.5, z0 + 1.2, x0 + 4.0, z0 + 3.2, 1.6], [x1 - 4.5, z0 + 1.5, x1 - 1.5, z0 + 3.0, 1.2]] }); };
    block(3.0, 3.0, 27.0, 11.0, 5); block(3.0, 11.0, 10.0, 23.0, 4); block(20.0, 11.0, 27.0, 21.0, 3);
    windowRow(B, { face: 'Z', c: 23.0, u0: 3.0, u1: 10.0, n: 3, ys: [1.0], w: 1.6, h: 1.8, frame: '#d9d9d6' }); windowRow(B, { face: 'X', c: 10.0, u0: 11.5, u1: 23.0, n: 4, ys: [1.0], w: 1.6, h: 1.8, frame: '#d9d9d6' });
    windowRow(B, { face: 'Z', c: 21.0, u0: 20.0, u1: 27.0, n: 3, ys: [1.0], w: 1.6, h: 1.8, frame: '#d9d9d6' }); windowRow(B, { face: 'X', c: 27.0, u0: 3.5, u1: 21.0, n: 6, ys: [1.0], w: 1.6, h: 1.8, frame: '#d9d9d6' });
    // hall d'accueil vitré entre les ailes, auvent des urgences
    B.box(M.plain('#d9dcdc', 0.6), 10.0, 0, 11.0, 20.0, 0.3, 16.0); ribbon(B, 'Z', 16.0, 10.2, 19.8, 0.3, 3.6, true); B.box(M.plain('#e8e8e4', 0.6), 9.8, 4.0, 10.8, 20.2, 4.5, 16.4);
    roofFlat(B, 10.0, 11.0, 20.0, 16.0, 4.5, { par: 0.3 }); signBand(B, 'L', 11.0, 19.0, 3.35, 3.9, 16.0, '#f4f4f1');
    const post = M.plain('#dcdcd8', 0.5, 0.2); for (const x of [21.0, 26.0]) B.box(post, x - 0.15, 0, 23.8 - 0.15, x + 0.15, 3.6, 23.8 + 0.15); B.box(M.plain('#ecece8', 0.6), 20.0, 3.6, 21.0, 27.4, 4.0, 24.4);
    bush(B, 21.6, 28.8, 0.5, 190); bush(B, 25.6, 28.8, 0.5, 191);   // parking vide : le jeu y pose ses voitures HD
    [[2.0, 26.6], [6.0, 28.2], [10.0, 26.4], [28.6, 4.0], [28.6, 12.0], [28.6, 19.6], [14.0, 19.0]].forEach((p, i) => tree(B, p[0], p[1], 1.0, 170 + i));
    for (let x = 12.0; x < 18.5; x += 1.3) bush(B, x, 17.2, 0.45, 180 + x * 3);
  } },
};
function ribbon(B, face, c, a0, a1, y, h, hall) {   // bandeau vitré continu, montants tous les 1,5 m, appui filant
  const G = hall ? M.shop() : M.glass(), F = M.plain('#b8bcbf', 0.5, 0.3), L = a1 - a0;
  if (face === 'Z') { B.quad(G, [a0, y, c + 0.02], [a1, y, c + 0.02], [a1, y + h, c + 0.02], [a0, y + h, c + 0.02], [[0, 0], [L / 2, 0], [L / 2, 1], [0, 1]]); for (let x = a0; x <= a1 + 1e-6; x += 1.5) B.box(F, x - 0.04, y, c, x + 0.04, y + h, c + 0.1); B.box(F, a0, y - 0.12, c, a1, y, c + 0.18); B.box(F, a0, y + h, c, a1, y + h + 0.08, c + 0.1); }
  else { B.quad(G, [c + 0.02, y, a1], [c + 0.02, y, a0], [c + 0.02, y + h, a0], [c + 0.02, y + h, a1], [[0, 0], [L / 2, 0], [L / 2, 1], [0, 1]]); for (let z = a0; z <= a1 + 1e-6; z += 1.5) B.box(F, c, y, z - 0.04, c + 0.1, y + h, z + 0.04); B.box(F, c, y - 0.12, a0, c + 0.18, y, a1); B.box(F, c, y + h, a0, c + 0.1, y + h + 0.08, a1); }
}
// Immeuble de ville à commerce en rez-de-chaussée (1 case). o : wall (enduit), brick, front (devanture), awn ([bande, fond] ou null), roof (zinc | slate | tiles), floors (étages au-dessus du commerce), terrace
function shopBuilding(B, o) {
  slab(B, 10, 10, M.paving('#cfcabe'));
  const H1 = 4.0, H2 = 3.2, HT = H1 + o.floors * H2, x0 = 1.0, z0 = 1.0, x1 = 8.4, z1 = 7.6;
  const Wm = o.brick ? M.brick('#a7735a', MORTAR) : M.render(o.wall, 'sh' + o.wall);
  volume(B, Wm, x0, z0, x1, z1, HT, { plinth: false }); B.box(M.plain(o.front, 0.55, 0.1), x0 - 0.005, 0, z0 - 0.005, x1 + 0.005, H1, z1 + 0.005);
  band(B, x0, z0, x1, z1, H1 - 0.05, 0.28, 0.12); for (let f = 1; f < o.floors; f++) band(B, x0, z0, x1, z1, H1 + f * H2 - 0.1, 0.18, 0.06);
  B.box(M.stone('#e6dfcf'), x0 - 0.25, HT - 0.1, z0 - 0.25, x1 + 0.25, HT + 0.3, z1 + 0.25);
  if (o.roof === 'zinc') roofHip(B, M.zinc('#8d969c'), x0, z0, x1, z1, HT + 0.3, 2.2, 0.15); else if (o.roof === 'tiles') roofHip(B, M.tiles(TILE), x0, z0, x1, z1, HT + 0.3, 2.4, 0.3); else roofHip(B, M.slate(SLATE), x0, z0, x1, z1, HT + 0.3, 2.6, 0.2);
  B.box(M.brick('#9a6550', MORTAR), 2.2, HT + 1.0, 2.0, 3.0, HT + 3.0, 2.6);
  const sh = { ys: [0.4], w: 2.0, h: 2.6, frame: '#e9e6df', sill: '#b9b3a8', mullion: false, transom: false, shop: true };
  windowRow(B, Object.assign({ face: 'Z', c: z1, u0: x0 + 0.1, u1: x1 - 0.1, n: 3, skip: i => i === 1 }, sh)); door(B, { face: 'Z', c: z1, u: (x0 + x1) / 2, w: 1.6, h: 2.6, frame: '#e9e6df' });
  windowRow(B, Object.assign({ face: 'X', c: x1, u0: z0 + 0.1, u1: z1 - 0.1, n: 2 }, sh));
  signBand(B, 'L', x0 + 0.3, x1 - 0.3, H1 - 0.72, H1 - 0.2, z1 + 0.02, '#f2efe7'); signBand(B, 'R', z0 + 0.3, z1 - 0.3, H1 - 0.72, H1 - 0.2, x1 + 0.02, '#f2efe7');
  if (o.awn) {   // stores bannes rayés, couleurs sobres, lambrequin
    const am = M.awning(o.awn[0], o.awn[1]); const ya = H1 - 0.85, yb = ya - 0.75, d = 1.3;
    B.roofPlane(am, [x1 - 0.2, yb, z1 + d], [x0 + 0.2, yb, z1 + d], [x0 + 0.2, ya, z1 + 0.05], [x1 - 0.2, ya, z1 + 0.05]); B.box(am, x0 + 0.2, yb - 0.3, z1 + d - 0.03, x1 - 0.2, yb, z1 + d + 0.02);
    B.roofPlane(am, [x1 + d, yb, z0 + 0.2], [x1 + d, yb, z1 - 0.2], [x1 + 0.05, ya, z1 - 0.2], [x1 + 0.05, ya, z0 + 0.2]); B.box(am, x1 + d - 0.03, yb - 0.3, z0 + 0.2, x1 + d + 0.02, yb, z1 - 0.2);
  }
  const fo = { w: 1.1, h: 1.9, frame: '#efece5', lintel: '#e1d9c8', shutters: o.brick ? '#56635b' : null };
  const ys = []; for (let f = 0; f < o.floors; f++) ys.push(H1 + f * H2 + 0.55);
  windowRow(B, Object.assign({ face: 'Z', c: z1, u0: x0, u1: x1, n: 3, ys }, fo)); windowRow(B, Object.assign({ face: 'X', c: x1, u0: z0, u1: z1, n: 3, ys }, fo));
  railing(B, 'Z', z1, x0 + 0.3, x1 - 0.3, H1 + 0.45, 0.9, '#2f3337', 0.4);
  // terrasse / trottoir
  const R = B.R;
  if (o.terrace === 'cafe' || o.terrace === 'resto') {
    const tab = M.plain('#d9d6cf', 0.5, 0.3), ch = M.plain(o.terrace === 'cafe' ? '#3d4a44' : '#5b4636', 0.7), pole = M.plain('#5f6469', 0.5, 0.4), cloth = M.plain('#ece7da', 0.85);
    const spots = o.terrace === 'cafe' ? [[2.0, 8.6], [3.9, 8.7], [5.8, 8.6], [9.2, 3.0], [9.2, 5.4]] : [[2.2, 8.7], [5.6, 8.7], [9.2, 4.2]];
    spots.forEach(([x, z]) => { B.cyl(pole, x, 0, z, 0.04, 0.75, 8); B.cyl(tab, x, 0.72, z, 0.38, 0.05, 14); [[0.55, 0], [-0.55, 0]].forEach(([a, b]) => { B.box(ch, x + a - 0.18, 0.42, z + b - 0.18, x + a + 0.18, 0.47, z + b + 0.18); B.box(ch, x + a + (a > 0 ? 0.14 : -0.18), 0.47, z - 0.18, x + a + (a > 0 ? 0.18 : -0.14), 0.95, z + 0.18); }); });
    if (o.terrace === 'resto') spots.forEach(([x, z]) => { B.cyl(pole, x, 0.75, z, 0.03, 1.6, 6); const g = new THREE.ConeGeometry(1.25, 0.55, 8, 1, true); g.translate(x, 2.6, z); B.add(cloth, g); });
    B.box(M.plain('#6a6f72', 0.7), 8.8, 0, 8.6, 9.7, 0.5, 9.5); bush(B, 9.25, 9.05, 0.42, 300);
  } else if (o.terrace === 'bancs') { bench(B, 3.0, 8.9); bench(B, 9.1, 4.2, 'z'); [[1.5, 8.9], [9.2, 8.7]].forEach(([x, z], i) => { B.box(M.plain('#6a6f72', 0.7), x - 0.35, 0, z - 0.35, x + 0.35, 0.5, z + 0.35); bush(B, x, z, 0.38, 310 + i); }); }
  else { [[2.0, 8.6], [6.8, 8.6], [9.2, 2.2], [9.2, 6.0]].forEach(([x, z], i) => { B.box(M.plain('#5d6265', 0.7), x - 0.35, 0, z - 0.35, x + 0.35, 0.55, z + 0.35); bush(B, x, z, 0.4, 320 + i); }); }
  for (let x = 1.2; x < 8.4; x += 1.8) B.cyl(M.plain('#3d4247', 0.5, 0.4), x, 0, 9.65, 0.05, 0.8, 8);
}
Object.assign(SPRITES, NAVIRES, CHANTIER);   // chantier naval HD (chantier.js) ; Responsable Port : navires (porte-conteneurs inerte du terminal)
// ===================== Front de mer de luxe (quai de la baie de plaisance) =====================
// Registre : quai méditerranéen contemporain (Saint-Tropez, Saint-Raphaël, Ibiza) : enduits clairs ocre et blanc, volets gris-vert, tuiles, toits-terrasses,
// terrasses de cafés à parasols carrés, palmiers en fosses alignés, lampadaires de style, bancs. La façade commerçante regarde +X (face « R ») : sur la carte, le quai
// est à l'est des lots (côté eau), donc les devantures, terrasses et enseignes sont visibles par la caméra. Aucun texte : les noms sont peints par le jeu (B.sign).
const QUAI = '#e3dccb', OCHRE = '#e6cfa3', LIME = '#efe9dd', SAGE = '#7f9686', NAVY = '#2f3f56';
function palm(B, x, z, h = 6.4, seed = 1, s = 1) {   // palmier (Phoenix / Washingtonia) : stipe annelé légèrement penché, couronne de palmes retombantes (couleurs par sommet)
  const R = rng(seed * 131 + 7), lx = (R() - 0.5) * 0.7 * s, lz = (R() - 0.5) * 0.7 * s, seg = 10, ring = [M.plain('#7a6550', 0.95), M.plain('#6a5644', 0.95)];
  for (let i = 0; i < seg; i++) { const t0 = i / seg, t1 = (i + 1) / seg, ox = lx * t0 * t0, oz = lz * t0 * t0, r0 = (0.3 - 0.1 * t0) * s;
    const g = new THREE.CylinderGeometry(r0 * 0.92, r0, (t1 - t0) * h * s, 9); g.translate(x + ox, (t0 + t1) / 2 * h * s, z + oz); B.add(ring[i % 2], g); }
  const top = [x + lx, h * s, z + lz], c = new THREE.Color();
  B.add(M.plain('#6e5a43', 0.9), (() => { const g = new THREE.CylinderGeometry(0.42 * s, 0.3 * s, 0.7 * s, 10); g.translate(top[0], top[1] - 0.3 * s, top[2]); return g; })());   // bourre des gaines de palmes
  const tiers = [[7, 0.95, 2.0, '#5f803f'], [8, 0.5, 2.6, '#58783a'], [6, 0.05, 2.5, '#6f7d45']];   // couronne : palmes jeunes dressées, palmes adultes, palmes basses retombantes
  tiers.forEach(([n, up0, L0, colr], ti) => { const base = new THREE.Color(colr);
  for (let k = 0; k < n; k++) {
    const a = (k + ti * 0.37) / n * Math.PI * 2 + R() * 0.3, L = (L0 + R() * 0.5) * s, up = up0 + (R() - 0.5) * 0.25, dx = Math.cos(a), dz = Math.sin(a), sx = -dz, sz = dx, st = 12, P = [];
    const pt = t => [top[0] + dx * L * t * (1 - 0.15 * up), top[1] + L * (up * t * 1.1 - (0.55 + 0.35 * (1 - up)) * t * t), top[2] + dz * L * t * (1 - 0.15 * up)];
    for (let i = 0; i <= st; i++) { const t = i / st, p = pt(t), w = 0.5 * s * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.04)), 0.55) * (i % 2 ? 1 : 0.72), d = 0.28 * w;
      P.push([p[0] - sx * w, p[1] - d, p[2] - sz * w], [p[0], p[1] + 0.03, p[2]], [p[0] + sx * w, p[1] - d, p[2] + sz * w]); }
    const pos = [], col = [];
    for (let i = 0; i < st; i++) { const q = j => P[i * 3 + j], r = j => P[(i + 1) * 3 + j];
      [[q(0), q(1), r(1)], [q(0), r(1), r(0)], [q(1), q(2), r(2)], [q(1), r(2), r(1)]].forEach(tr => tr.forEach(v => { pos.push(...v); const l = 0.72 + 0.2 * (v[1] - top[1] + 1.2) / 2 + (R() - 0.5) * 0.14; c.copy(base).multiplyScalar(l); col.push(c.r, c.g, c.b); })); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); B.add(M.leaf(), g);
  } });
}
function pit(B, x, z, r = 0.75) {   // fosse d'arbre carrée : bordure de granit et grille de fonte
  B.box(M.plain('#8b8780', 0.8), x - r, 0, z - r, x + r, 0.06, z + r); B.box(M.plain('#3b3d3e', 0.6, 0.3), x - r + 0.1, 0, z - r + 0.1, x + r - 0.1, 0.07, z + r - 0.1);
  for (let u = -r + 0.2; u < r - 0.1; u += 0.18) B.box(M.plain('#55585a', 0.5, 0.4), x + u - 0.02, 0.07, z - r + 0.12, x + u + 0.02, 0.085, z + r - 0.12);
}
function lamp(B, x, z, h = 4.2) {   // lampadaire de style (fût cannelé gris-vert, crosse, lanterne)
  const m = M.plain('#3c4642', 0.5, 0.45); B.cyl(m, x, 0, z, 0.13, 0.5, 10, { r2: 0.1 }); B.cyl(m, x, 0.5, z, 0.07, h - 0.5, 8, { r2: 0.05 });
  B.box(m, x - 0.05, h - 0.1, z - 0.05, x + 0.05, h + 0.05, z + 0.55); B.cyl(M.plain('#f3ead2', 0.3), x, h - 0.45, z + 0.55, 0.16, 0.45, 8, { r2: 0.2 }); B.cyl(m, x, h - 0.02, z + 0.55, 0.24, 0.12, 8, { r2: 0.05 });
}
function bollard(B, x, z) { const m = M.plain('#2f3336', 0.5, 0.5); B.cyl(m, x, 0, z, 0.16, 0.42, 10, { r2: 0.13 }); B.cyl(m, x, 0.42, z, 0.2, 0.1, 10); }   // bitte d'amarrage en fonte
function parasol(B, x, z, r = 1.3, col = '#efe9dc', y = 2.4, sq = true) {   // parasol à mât central (carré : 4 pans) avec sa table et deux chaises
  const pole = M.plain('#5d5a55', 0.5, 0.4); B.cyl(pole, x, 0, z, 0.035, y + 0.35, 6);
  const g = new THREE.ConeGeometry(r, 0.55, sq ? 4 : 10, 1, true); if (sq) g.rotateY(Math.PI / 4); g.translate(x, y + 0.27, z); B.add(M.plain(col, 0.85), g);
  if (sq) B.box(M.plain(col, 0.85), x - r * 0.71, y - 0.12, z - r * 0.71, x + r * 0.71, y, z + r * 0.71, { ns: true });
}
function tableSet(B, x, z, chair = '#9c7b55', axis = 'x') {   // table ronde et deux chaises en rotin
  B.cyl(M.plain('#5f6469', 0.5, 0.4), x, 0, z, 0.04, 0.74, 8); B.cyl(M.plain('#e4e1da', 0.5, 0.2), x, 0.72, z, 0.36, 0.05, 14);
  const ch = M.plain(chair, 0.8); [[0.55, 0], [-0.55, 0]].forEach(([a]) => { const cx = axis === 'x' ? x + a : x, cz = axis === 'x' ? z : z + a; B.box(ch, cx - 0.2, 0.42, cz - 0.2, cx + 0.2, 0.47, cz + 0.2);
    const bx = axis === 'x' ? cx + (a > 0 ? 0.16 : -0.2) : cx - 0.2, bz = axis === 'x' ? cz - 0.2 : cz + (a > 0 ? 0.16 : -0.2); B.box(ch, bx, 0.47, bz, axis === 'x' ? bx + 0.04 : cx + 0.2, 0.98, axis === 'x' ? cz + 0.2 : bz + 0.04); });
}
function potOlive(B, x, z, s = 0.55, seed = 1) { B.box(M.plain('#cfc6b4', 0.8), x - 0.38, 0, z - 0.38, x + 0.38, 0.7, z + 0.38); tree(B, x, z, s, seed, 'olive'); }   // olivier en bac de pierre
function shutterRow(B, face, c, u0, u1, n, ys, o = {}) { windowRow(B, Object.assign({ face, c, u0, u1, n, ys, w: 1.05, h: 1.85, frame: '#f1eee6', lintel: null, shutters: SAGE }, o)); }
function quaiSlab(B) { slab(B, 10, 10, M.quai()); }
function quaiCurb(B) {   // bord du quai côté eau (+X) : margelle de pierre et bittes d'amarrage
  B.box(M.stone('#bdb6a6'), 9.35, 0, 0, 10, 0.32, 10); B.box(M.plain('#d9d2c2', 0.8), 9.3, 0.32, 0, 10.02, 0.4, 10); [2.5, 7.5].forEach(z => bollard(B, 9.7, z));
}
// Personnage (≈ 1,75 m) en marche, vu de face (dir = +1 : vers +Z) ou de dos (dir = −1) ; o : couleurs du haut, du bas, chapeau, robe
function person(B, o, dir = 1, x = 5, z = 5) {
  const sk = M.plain(o.skin || '#d4a985', 0.7), top = M.plain(o.top, 0.85), bot = M.plain(o.bot, 0.85), sh = M.plain(o.shoe || '#4a3b30', 0.7);
  const leg = (side, sw) => { const g = new THREE.CylinderGeometry(0.075, 0.065, 0.86, 8); g.translate(0, -0.43, 0); g.rotateX(sw * dir); g.translate(x + side * 0.11, 0.9, z); B.add(o.dress || o.bare ? sk : bot, g);
    const f = new THREE.BoxGeometry(0.11, 0.08, 0.24); f.translate(0, -0.86, 0.05 * dir); f.rotateX(sw * dir); f.translate(x + side * 0.11, 0.9, z); B.add(sh, f); };
  leg(-1, 0.32); leg(1, -0.32);
  if (o.dress) { const g = new THREE.CylinderGeometry(0.2, 0.32, 0.62, 12); g.translate(x, 0.62 + 0.31, z); B.add(top, g); }
  else { const g = new THREE.CylinderGeometry(0.17, 0.16, 0.22, 10); g.translate(x, 0.98, z); B.add(bot, g); }
  B.box(top, x - 0.2, 1.05, z - 0.12, x + 0.2, 1.5, z + 0.12);
  const arm = (side, sw) => { const g = new THREE.CylinderGeometry(0.055, 0.048, 0.62, 8); g.translate(0, -0.31, 0); g.rotateX(sw * dir); g.translate(x + side * 0.25, 1.47, z); B.add(o.sleeve === false ? sk : top, g);
    const h = new THREE.SphereGeometry(0.055, 8, 6); h.translate(0, -0.64, 0); h.rotateX(sw * dir); h.translate(x + side * 0.25, 1.47, z); B.add(sk, h); };
  arm(-1, -0.35); arm(1, 0.35);
  B.cyl(sk, x, 1.5, z, 0.05, 0.1, 8); const hd = new THREE.SphereGeometry(0.115, 12, 10); hd.scale(1, 1.12, 1); hd.translate(x, 1.66, z); B.add(sk, hd);
  const hr = new THREE.SphereGeometry(0.12, 12, 8, 0, Math.PI * 2, 0, Math.PI * (o.long ? 0.62 : 0.5)); hr.translate(x, 1.68, z - (dir < 0 ? 0 : 0.01)); B.add(M.plain(o.hair || '#3a2c22', 0.9), hr);
  if (o.long) B.box(M.plain(o.hair || '#3a2c22', 0.9), x - 0.11, 1.42, z - 0.12 * dir - 0.03, x + 0.11, 1.66, z - 0.12 * dir + 0.03);
  if (o.hat === 'straw') { B.cyl(M.plain('#d6bf8c', 0.85), x, 1.74, z, 0.27, 0.025, 16); B.cyl(M.plain('#d6bf8c', 0.85), x, 1.74, z, 0.13, 0.1, 12); B.cyl(M.plain('#2f3f56', 0.8), x, 1.76, z, 0.132, 0.03, 12); }
  if (o.hat === 'cap') { B.cyl(M.plain('#f1efe9', 0.8), x, 1.72, z, 0.125, 0.08, 12); B.box(M.plain('#f1efe9', 0.8), x - 0.08, 1.72, z + 0.05 * dir, x + 0.08, 1.74, z + 0.2 * dir); }
}
const PEOPLE = {
  a: { top: '#ece8de', bot: '#c8b48f', hair: '#3b2e25', shoe: '#6a4a32' },                                   // promeneur en lin
  b: { top: '#f2efe7', bot: '#f2efe7', dress: 1, hat: 'straw', long: 1, hair: '#6b4a30', shoe: '#b49470', sleeve: false },   // promeneuse en robe blanche, chapeau de paille
  c: { top: NAVY, bot: '#ebe8e0', hat: 'cap', hair: '#2a221c', shoe: '#e9e6df' }                              // membre d'équipage (polo marine, short blanc)
};

// ---------- Plage de la baie (Rémy : « une PLAGE plutôt que 2 arbres sur une bande sablée, avec des gens qui bronzent ») ----------
// Objets posés sur le sable du jeu (aucune dalle : l'ombre tombe sur un plan transparent, le sol reste la texture de sable de la carte)
const SKIN = ['#d9ae8a', '#c28d68', '#e6bf9e', '#a87452', '#d0a07a'], TOWEL = ['#2f4f7f', '#d9b24a', '#b8443c', '#ebe5d8', '#5d8a8c', '#9a6a8c', '#e0805e'];
const SHADOW = new THREE.ShadowMaterial({ opacity: 0.32 }); SHADOW.userData.uvMode = 'own';
function shadowPlane(B, W = 10, D = 10) { const g = new THREE.PlaneGeometry(W, D); g.rotateX(-Math.PI / 2); g.translate(W / 2, 0.005, D / 2); B.add(SHADOW, g, true); }
function lounger(B, x, z, axis = 'x', col = '#f3efe6', y = 0) {   // transat : cadre de teck, matelas, dossier relevé (tête vers −axe)
  const w = M.wood('#9b7552'), c = M.plain(col, 0.9), L = 1.9, h = 0.36, hw = 0.33;
  if (axis === 'x') { B.box(w, x - L / 2, y + 0.08, z - hw, x + L / 2, y + h - 0.06, z + hw); B.box(c, x - L / 2 + 0.55, y + h - 0.06, z - hw + 0.03, x + L / 2 - 0.02, y + h + 0.04, z + hw - 0.03);
    B.quad(c, [x - L / 2 + 0.55, y + h + 0.04, z + hw - 0.03], [x - L / 2 + 0.55, y + h + 0.04, z - hw + 0.03], [x - L / 2 + 0.05, y + h + 0.55, z - hw + 0.03], [x - L / 2 + 0.05, y + h + 0.55, z + hw - 0.03]); }
  else { B.box(w, x - hw, y + 0.08, z - L / 2, x + hw, y + h - 0.06, z + L / 2); B.box(c, x - hw + 0.03, y + h - 0.06, z - L / 2 + 0.55, x + hw - 0.03, y + h + 0.04, z + L / 2 - 0.02);
    B.quad(c, [x - hw + 0.03, y + h + 0.04, z - L / 2 + 0.55], [x + hw - 0.03, y + h + 0.04, z - L / 2 + 0.55], [x + hw - 0.03, y + h + 0.55, z - L / 2 + 0.05], [x - hw + 0.03, y + h + 0.55, z - L / 2 + 0.05]); }
}
function beachUmbrella(B, x, z, r = 1.35, col = '#efe8da', y = 0) {   // parasol de plage rond (8 pans), mât de bois
  B.cyl(M.wood('#a07a55'), x, y, z, 0.04, 2.35, 6); const g = new THREE.ConeGeometry(r, 0.5, 8, 1, true); g.translate(x, y + 2.35 + 0.22, z); B.add(M.plain(col, 0.9), g);
  B.cyl(M.wood('#a07a55'), x, y + 2.55, z, 0.05, 0.18, 6);
}
function glassRail(B, x0, z0, x1, z1, y) { const g = mat('verre_garde', { color: '#cfe3ea', roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.35 }), f = M.plain('#c9ced2', 0.4, 0.5);
  [[x0, z0, x1, z0 + 0.05], [x0, z1 - 0.05, x1, z1], [x0, z0, x0 + 0.05, z1], [x1 - 0.05, z0, x1, z1]].forEach(([a, b, c, d]) => { B.box(g, a, y, b, c, y + 1.0, d, { ns: true }); B.box(f, a, y + 1.0, b, c, y + 1.06, d); }); }
function towel(B, x, z, axis, col) { if (axis === 'x') B.box(M.plain(col, 0.95), x - 0.95, 0, z - 0.45, x + 0.95, 0.03, z + 0.45, { ns: true }); else B.box(M.plain(col, 0.95), x - 0.45, 0, z - 0.95, x + 0.45, 0.03, z + 0.95, { ns: true }); }
// baigneur allongé (bronzage) : tête vers −axe ; o.k : peau, o.sw : maillot, o.top : haut de maillot (ou null)
function sunbather(B, x, z, axis, o, y = 0.03) {
  const sk = M.plain(o.k, 0.65), sw = M.plain(o.sw, 0.8), A = (u, v, w) => axis === 'x' ? [x + u, y + w, z + v] : [x + v, y + w, z + u];
  const bx = (m, u0, v0, w0, u1, v1, w1) => { const p = A(u0, v0, w0), q = A(u1, v1, w1); B.box(m, Math.min(p[0], q[0]), p[1], Math.min(p[2], q[2]), Math.max(p[0], q[0]), q[1], Math.max(p[2], q[2])); };
  bx(sk, -0.15, -0.2, 0, 0.5, 0.2, 0.2); bx(o.top ? M.plain(o.top, 0.8) : sk, -0.45, -0.21, 0, -0.12, 0.21, 0.21);   // ventre, poitrine (haut de maillot)
  bx(sk, -0.62, -0.19, 0, -0.42, 0.19, 0.19); bx(sw, 0.45, -0.19, 0, 0.75, 0.19, 0.19);   // épaules, maillot
  bx(sk, 0.75, -0.17, 0, 1.6, -0.03, 0.13); bx(sk, 0.75, 0.03, 0, 1.6, 0.17, 0.13);   // jambes
  bx(sk, -0.5, -0.31, 0, 0.25, -0.22, 0.1); bx(sk, -0.5, 0.22, 0, 0.25, 0.31, 0.1);   // bras le long du corps
  const h = A(-0.82, 0, 0.12); const hd = new THREE.SphereGeometry(0.12, 10, 8); hd.translate(h[0], h[1], h[2]); B.add(sk, hd);
  const hh = new THREE.SphereGeometry(0.125, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.55); hh.translate(h[0], h[1] + 0.01, h[2]); B.add(M.plain(o.hair || '#3a2c22', 0.9), hh);
  if (o.hat) B.cyl(M.plain('#d6bf8c', 0.85), h[0], h[1] + 0.1, h[2], 0.26, 0.025, 14);
}
function swimmerUp(B, x, z, o, dir = 1) { person(B, { skin: o.k, bare: 1, top: o.top || o.k, bot: o.sw, sleeve: false, shoe: o.k, hair: o.hair, long: o.top ? 1 : 0, hat: o.hat ? 'straw' : null }, dir, x, z); }   // debout en maillot
// baigneur dans l'eau jusqu'à la taille : buste, bras, tête, ride d'écume autour
const FOAM = mat('ecume', { color: '#f2f7f6', roughness: 0.6, transparent: true, opacity: 0.55 });
function bather(B, x, z, o) {
  const sk = M.plain(o.k, 0.65); B.box(o.top ? M.plain(o.top, 0.8) : sk, x - 0.2, 0, z - 0.12, x + 0.2, 0.5, z + 0.12); B.cyl(sk, x, 0.5, z, 0.05, 0.1, 8);
  const hd = new THREE.SphereGeometry(0.12, 10, 8); hd.translate(x, 0.67, z); B.add(sk, hd); const hh = new THREE.SphereGeometry(0.125, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.5); hh.translate(x, 0.69, z); B.add(M.plain(o.hair || '#3a2c22', 0.9), hh);
  [-1, 1].forEach(s => { const g = new THREE.CylinderGeometry(0.05, 0.045, 0.55, 8); g.translate(0, -0.27, 0); g.rotateZ(s * (o.arms ? 2.3 : 0.5)); g.translate(x + s * 0.24, 0.48, z); B.add(sk, g); });
  const r = new THREE.RingGeometry(0.28, 0.5, 18); r.rotateX(-Math.PI / 2); r.translate(x, 0.02, z); B.add(FOAM, r, true);
}
const SWIM = [{ k: SKIN[0], sw: '#2f4f7f', top: null, hair: '#3a2c22' }, { k: SKIN[2], sw: '#b8443c', top: '#b8443c', hair: '#6b4a30', hat: 1 }, { k: SKIN[1], sw: '#1f2a36', top: '#1f2a36', hair: '#2a221c' },
  { k: SKIN[3], sw: '#d9b24a', top: null, hair: '#1f1a16' }, { k: SKIN[4], sw: '#ebe5d8', top: '#ebe5d8', hair: '#8a6440' }, { k: SKIN[0], sw: '#5d8a8c', top: null, hair: '#4a3a2c' }];
Object.assign(SPRITES, {
  // Quai piéton (1 case) : grandes dalles de pierre claire, margelle et bittes côté eau, palmier en fosse (un par case : alignement régulier le long du quai),
  // lampadaire de style (un par case, décalé d'une demi-case), deux bancs tournés vers l'eau
  fdm_promenade: { cases: [1, 1], seed: 51, build(B) {
    quaiSlab(B); quaiCurb(B);
    pit(B, 8.1, 5.0); palm(B, 8.1, 5.0, 6.6, 3);
    lamp(B, 8.3, 0.6); bench(B, 6.9, 2.6, 'z'); bench(B, 6.9, 7.4, 'z');
  } },
  // Kiosque de quai (1 case) : kiosque octogonal (glacier, journaux) à ossature gris-vert et toit de zinc, deux guéridons sous parasols ronds, palmier, lampadaire
  fdm_kiosque: { cases: [1, 1], seed: 52, build(B) {
    quaiSlab(B); quaiCurb(B);
    const cx = 4.8, cz = 4.6, r = 1.75, fr = M.plain('#465a52', 0.5, 0.3);
    { const g = new THREE.CylinderGeometry(r, r, 1.0, 8); g.translate(cx, 0.5, cz); B.add(M.plain('#ece6d6', 0.75), g); }
    { const g = new THREE.CylinderGeometry(r - 0.02, r - 0.02, 1.4, 8, 1, true); g.translate(cx, 1.7, cz); B.add(M.shop(), g); }
    for (let k = 0; k < 8; k++) { const a = (k + 0.5) / 8 * Math.PI * 2, px = cx + Math.cos(a) * r * 0.97, pz = cz + Math.sin(a) * r * 0.97; B.box(fr, px - 0.06, 0, pz - 0.06, px + 0.06, 2.6, pz + 0.06); }
    { const g = new THREE.CylinderGeometry(r + 0.25, r + 0.25, 0.25, 8); g.translate(cx, 2.55, cz); B.add(fr, g); }
    { const g = new THREE.ConeGeometry(r + 0.45, 1.5, 8); g.translate(cx, 2.68 + 0.75, cz); B.add(M.zinc('#87968e'), g); }
    B.cyl(fr, cx, 4.1, cz, 0.06, 0.6, 6); B.cyl(fr, cx, 4.68, cz, 0.12, 0.12, 8);
    [[7.6, 2.2], [7.4, 7.6]].forEach(([x, z]) => { parasol(B, x, z, 1.15, '#f0ebdf', 2.3, false); tableSet(B, x, z); });
    pit(B, 2.0, 8.6, 0.65); palm(B, 2.0, 8.6, 5.6, 9, 0.9); lamp(B, 8.3, 0.6);
  } },
  // Café-restaurant de quai (1 case) : maison de quai R+2 (deux étages sur rez-de-chaussée commerçant ; Rémy : « des R+2 auraient été largement suffisants »), enduit ocre, volets gris-vert, balcons de fer forgé, toit de tuiles,
  // store banne marine et écru au-dessus d'une terrasse à parasols carrés côté quai (+X), bandeau d'enseigne vierge sur la façade du quai
  fdm_facade_cafe: { cases: [1, 1], seed: 53, build(B) {
    slab(B, 10, 10, M.paving(QUAI));
    const H1 = 4.2, H2 = 3.25, HT = H1 + 2 * H2, x0 = 0.6, z0 = 0.5, x1 = 6.6, z1 = 9.5;
    volume(B, M.render(OCHRE, 'fdmc'), x0, z0, x1, z1, HT, { plinth: false }); B.box(M.stone('#d9cfbb'), x0 - 0.01, 0, z0 - 0.01, x1 + 0.01, H1, z1 + 0.01);
    band(B, x0, z0, x1, z1, H1 - 0.05, 0.28, 0.12, '#e8dfcd'); B.box(M.stone('#ece4d2'), x0 - 0.28, HT - 0.1, z0 - 0.28, x1 + 0.28, HT + 0.32, z1 + 0.28);
    roofHip(B, M.tiles(TILE), x0, z0, x1, z1, HT + 0.32, 2.1, 0.35); B.box(M.render(OCHRE, 'fdmc'), 1.6, HT + 0.8, 2.0, 2.4, HT + 2.8, 2.7);
    // rez-de-chaussée : trois grandes baies vitrées côté quai, deux côté rue
    windowRow(B, { face: 'X', c: x1, u0: z0 + 0.2, u1: z1 - 0.2, n: 3, ys: [0.35], w: 2.2, h: 2.9, frame: '#3b4842', sill: '#b9b3a8', mullion: true, transom: true, shop: true });
    windowRow(B, { face: 'Z', c: z1, u0: x0 + 0.2, u1: x1 - 0.2, n: 2, ys: [0.35], w: 2.0, h: 2.9, frame: '#3b4842', sill: '#b9b3a8', mullion: false, transom: false, shop: true });
    signBand(B, 'R', z0 + 0.5, z1 - 0.5, H1 - 0.62, H1 - 0.16, x1 + 0.02, '#f2eee5'); signBand(B, 'L', x0 + 0.4, x1 - 0.4, H1 - 0.62, H1 - 0.16, z1 + 0.02, '#f2eee5');
    { const am = M.awning(NAVY, '#ece6d8'), ya = H1 - 0.85, yb = ya - 0.7, d = 1.6; B.roofPlane(am, [x1 + d, yb, z0 + 0.3], [x1 + d, yb, z1 - 0.3], [x1 + 0.05, ya, z1 - 0.3], [x1 + 0.05, ya, z0 + 0.3]); B.box(am, x1 + d - 0.03, yb - 0.28, z0 + 0.3, x1 + d + 0.02, yb, z1 - 0.3); }
    const ys = [H1 + 0.55, H1 + H2 + 0.55];
    shutterRow(B, 'X', x1, z0, z1, 3, ys); shutterRow(B, 'Z', z1, x0, x1, 2, ys);
    for (let f = 0; f < 2; f++) [1.95, 5.0, 8.05].forEach(z => railing(B, 'X', x1, z - 0.75, z + 0.75, H1 + f * H2 + 0.45, 0.95, '#2f3337', 0.42));
    // terrasse : parasols carrés écrus, tables, jardinières basses en bordure
    [[8.35, 2.0], [8.35, 5.0], [8.35, 8.0]].forEach(([x, z]) => { parasol(B, x, z, 1.25, '#efe9dc', 2.45); tableSet(B, x, z - 0.1, '#9a7a55', 'z'); });
    [[9.65, 0.7], [9.65, 9.3]].forEach(([x, z], i) => { B.box(M.plain('#cbc2ae', 0.8), x - 0.25, 0, z - 0.45, x + 0.25, 0.55, z + 0.45); bush(B, x, z, 0.4, 540 + i); });
  } },
  // Boutique de luxe de quai (1 case) : immeuble blanc R+2 à toit-terrasse (pergola, oliviers), rez-de-chaussée à hautes vitrines encadrées de bronze, balcons filants,
  // oliviers en bacs de pierre de part et d'autre de l'entrée ; sert aux boutiques, joailliers, galeristes et agences nautiques
  fdm_facade_boutique: { cases: [1, 1], seed: 54, build(B) {
    slab(B, 10, 10, M.paving(QUAI));
    const H1 = 4.6, H2 = 3.3, HT = H1 + 2 * H2, x0 = 0.7, z0 = 0.6, x1 = 7.4, z1 = 9.4;
    volume(B, M.render(LIME, 'fdmb'), x0, z0, x1, z1, HT, { plinth: false }); B.box(M.plain('#3a342c', 0.45, 0.35), x0 - 0.01, 0, z0 - 0.01, x1 + 0.01, H1 - 0.05, z1 + 0.01);
    band(B, x0, z0, x1, z1, H1 - 0.1, 0.3, 0.1, '#e6dfcf'); [1].forEach(f => band(B, x0, z0, x1, z1, H1 + f * H2 - 0.12, 0.16, 0.05, '#e9e3d6'));
    roofFlat(B, x0, z0, x1, z1, HT, { cap: '#ece7dd', memb: '#b9ad97', par: 0.9 });
    { const w = M.wood('#8c6e4f'); for (let z = 2.0; z <= 8.2; z += 1.55) B.box(w, 3.3, HT + 2.6, z - 0.07, 6.9, HT + 2.75, z + 0.07); [[3.4, 1.9], [6.8, 1.9], [3.4, 8.1], [6.8, 8.1]].forEach(([x, z]) => B.box(w, x - 0.08, HT, z - 0.08, x + 0.08, HT + 2.75, z + 0.08)); B.box(w, 3.3, HT + 2.5, 1.85, 3.45, HT + 2.6, 8.15); B.box(w, 6.75, HT + 2.5, 1.85, 6.9, HT + 2.6, 8.15); }
    potOlive(B, 1.9, 2.0, 0.42, 61); potOlive(B, 1.9, 7.9, 0.42, 62); parasol(B, 5.1, 5.0, 1.4, '#efe9dc', HT + 2.2, true);
    windowRow(B, { face: 'X', c: x1, u0: z0 + 0.25, u1: z1 - 0.25, n: 3, ys: [0.3], w: 2.25, h: 3.45, frame: '#7d6a4c', sill: '#3a342c', mullion: false, transom: false, shop: true, skip: i => i === 1 });
    door(B, { face: 'X', c: x1, u: (z0 + z1) / 2, w: 1.7, h: 3.0, frame: '#7d6a4c' });
    windowRow(B, { face: 'Z', c: z1, u0: x0 + 0.25, u1: x1 - 0.25, n: 2, ys: [0.3], w: 2.3, h: 3.45, frame: '#7d6a4c', sill: '#3a342c', mullion: false, transom: false, shop: true });
    signBand(B, 'R', z0 + 0.4, z1 - 0.4, H1 - 0.72, H1 - 0.22, x1 + 0.02, '#efeae0'); signBand(B, 'L', x0 + 0.3, x1 - 0.3, H1 - 0.72, H1 - 0.22, z1 + 0.02, '#efeae0');
    const fo = { w: 1.15, h: 2.3, frame: '#efece6', lintel: '#e3dccb' }, ys = [H1 + 0.35, H1 + H2 + 0.35];
    windowRow(B, Object.assign({ face: 'X', c: x1, u0: z0, u1: z1, n: 3, ys }, fo)); windowRow(B, Object.assign({ face: 'Z', c: z1, u0: x0, u1: x1, n: 2, ys }, fo));
    [0, 1].forEach(f => { railing(B, 'X', x1, z0 + 0.3, z1 - 0.3, H1 + f * H2 + 0.3, 0.95, '#2b2e31', 0.6); });
    potOlive(B, 8.4, 3.0, 0.5, 63); potOlive(B, 8.4, 7.0, 0.5, 64);
  } },
  // Hôtel du Port (1 × 2 cases, le long du quai) : R+3 (Rémy : « un HÔTEL DU PORT, un peu plus large, avec dessus une PISCINE »), façade méditerranéenne chic :
  // enduit blanc cassé, rez-de-chaussée à hautes baies de pierre claire, volets gris-vert et balcons de fer forgé, corniche, marquise sur l'entrée du quai, pavillons unis ;
  // toit-terrasse : piscine le long de la façade du quai, plage de teck, transats, parasols écrus, pergola et oliviers en bacs, garde-corps vitré
  fdm_hotel: { cases: [1, 2], seed: 55, build(B) {
    slab(B, 10, 20, M.paving(QUAI));
    const H1 = 4.8, H2 = 3.3, n = 3, HT = H1 + n * H2, x0 = 0.7, z0 = 0.7, x1 = 7.2, z1 = 19.3, W0 = M.render('#efe6d6', 'fdmh2');
    volume(B, W0, x0, z0, x1, z1, HT, { plinth: false }); B.box(M.stone('#e2d8c5'), x0 - 0.03, 0, z0 - 0.03, x1 + 0.03, H1, z1 + 0.03);
    band(B, x0, z0, x1, z1, H1 - 0.05, 0.32, 0.12, '#ebe3d2'); band(B, x0, z0, x1, z1, H1 + H2 - 0.1, 0.14, 0.05, '#ebe3d2'); band(B, x0, z0, x1, z1, H1 + 2 * H2 - 0.1, 0.14, 0.05, '#ebe3d2');
    B.box(M.stone('#eee7d9'), x0 - 0.32, HT - 0.12, z0 - 0.32, x1 + 0.32, HT + 0.35, z1 + 0.32);   // corniche
    roofFlat(B, x0, z0, x1, z1, HT + 0.35, { cap: '#efe9de', memb: '#bdb4a3', par: 0.3 });
    // rez-de-chaussée : hautes baies à imposte, entrée centrale sous marquise
    windowRow(B, { face: 'X', c: x1, u0: z0 + 0.3, u1: z1 - 0.3, n: 6, ys: [0.3], w: 2.0, h: 3.5, frame: '#3a4440', sill: '#cfc6b2', mullion: true, transom: true, skip: i => i === 2 || i === 3 });
    windowRow(B, { face: 'Z', c: z1, u0: x0 + 0.3, u1: x1 - 0.3, n: 2, ys: [0.3], w: 2.0, h: 3.5, frame: '#3a4440', sill: '#cfc6b2', mullion: true, transom: true });
    door(B, { face: 'X', c: x1, u: 10.0, w: 2.6, h: 3.3, frame: '#3a4440' });
    { const g = M.plain('#f2eee5', 0.6), mm = M.plain('#2c2f33', 0.5, 0.5); B.box(g, x1, 3.75, 7.9, x1 + 2.2, 3.87, 12.1); B.box(mm, x1 + 2.14, 3.68, 7.9, x1 + 2.22, 3.88, 12.1);
      [8.0, 12.0].forEach(z => B.box(mm, x1 + 2.12, 0, z - 0.05, x1 + 2.22, 3.75, z + 0.05)); }
    signBand(B, 'R', 7.6, 12.4, H1 - 0.8, H1 - 0.22, x1 + 0.02, '#f4f0e8');
    // étages : fenêtres à volets, balcons filants de fer forgé sur le quai et sur le petit côté
    const ys = [0, 1, 2].map(f => H1 + f * H2 + 0.45);
    shutterRow(B, 'X', x1, z0 + 0.2, z1 - 0.2, 7, ys, { w: 1.15, h: 2.2 }); shutterRow(B, 'Z', z1, x0 + 0.2, x1 - 0.2, 3, ys, { w: 1.15, h: 2.2 });
    ys.forEach(y => { railing(B, 'X', x1, z0 + 0.4, z1 - 0.4, y - 0.15, 0.95, '#2c2f33', 0.75); railing(B, 'Z', z1, x0 + 1.0, x1 - 1.0, y - 0.15, 0.95, '#2c2f33', 0.55); });
    // toit-terrasse : plage de teck, piscine le long de la façade du quai, transats, parasols, pergola, oliviers, garde-corps vitré
    const yr = HT + 0.35, tk = M.wood('#9b7552');
    ground(B, tk, x0 + 0.35, z0 + 0.35, x1 - 0.35, z1 - 0.35, yr + 0.08);
    B.box(M.stone('#f1ece2'), 3.9, yr, 2.2, 6.75, yr + 0.42, 15.2); B.box(mat('piscine', { color: '#4fb3c6', roughness: 0.12, metalness: 0.05 }), 4.1, yr, 2.4, 6.55, yr + 0.44, 15.0);
    for (let z = 3.0; z <= 14.2; z += 1.6) lounger(B, 2.4, z, 'x', '#f3efe6', yr + 0.08);
    [[1.6, 6.2], [1.6, 11.0]].forEach(([x, z]) => beachUmbrella(B, x, z, 1.2, '#efe8da', yr + 0.08));
    { const w = M.wood('#86684a'); for (let z = 16.0; z <= 18.6; z += 0.65) B.box(w, 1.2, yr + 2.7, z - 0.06, 6.6, yr + 2.82, z + 0.06); [[1.3, 15.9], [6.5, 15.9], [1.3, 18.7], [6.5, 18.7]].forEach(([x, z]) => B.box(w, x - 0.09, yr, z - 0.09, x + 0.09, yr + 2.82, z + 0.09)); }
    [[2.6, 17.3], [5.2, 17.3]].forEach(([x, z]) => { B.cyl(M.plain('#5f6469', 0.5, 0.4), x, yr, z, 0.05, 0.74, 8); B.cyl(M.plain('#ece8e0', 0.5, 0.2), x, yr + 0.72, z, 0.5, 0.05, 14); });
    [[1.3, 1.3], [6.6, 1.3], [6.6, 18.7]].forEach(([x, z], i) => { B.box(M.plain('#d6cdb9', 0.8), x - 0.4, yr, z - 0.4, x + 0.4, yr + 0.65, z + 0.4); tree(B, x, z + 0, 0.38, 80 + i, 'olive'); });
    glassRail(B, x0 + 0.1, z0 + 0.1, x1 - 0.1, z1 - 0.1, yr + 0.08);
    // pied d'immeuble : pavillons unis, palmiers en bacs
    [[8.7, 5.0, NAVY], [8.7, 10.0, '#efe9dc'], [8.7, 15.0, NAVY]].forEach(([x, z, c]) => flag(B, x, z, 6.2, [c, c, c]));
    [[8.2, 7.4], [8.2, 12.6], [8.2, 2.4], [8.2, 17.6]].forEach(([x, z], i) => { B.box(M.plain('#cfc6b4', 0.8), x - 0.45, 0, z - 0.45, x + 0.45, 0.6, z + 0.45); palm(B, x, z, 2.8, 70 + i, 0.55); });
  } },
  // Yacht-club (1 case) : pavillon blanc contemporain à deux niveaux (étage en retrait), grandes baies vers le quai, terrasse en teck à parasols marine, mât de signaux
  yacht_club: { cases: [1, 1], seed: 56, build(B) {
    slab(B, 10, 10, M.paving(QUAI));
    const W0 = M.render('#f2f0ea', 'fdmy'), H1 = 4.0, H2 = 3.4;
    volume(B, W0, 0.7, 0.7, 6.4, 9.3, H1, { plinth: false }); B.box(M.stone('#cfc9bc'), 0.65, 0, 0.65, 6.45, 0.5, 9.35);
    roofFlat(B, 0.7, 0.7, 6.4, 9.3, H1, { cap: '#f4f2ec', memb: '#c9c2b2', par: 0.35 });
    volume(B, W0, 1.0, 2.2, 4.6, 8.2, H1 + H2, { plinth: false }); roofFlat(B, 0.85, 2.05, 4.75, 8.35, H1 + H2, { cap: '#f4f2ec', memb: '#bfb8a8', par: 0.3 });
    B.box(M.plain('#f4f2ec', 0.6), 0.6, H1 + H2 - 0.05, 1.8, 5.3, H1 + H2 + 0.25, 8.6);   // casquette débordante
    ribbonGlass(B, 'X', 6.4, 1.2, 8.8, 0.45, 3.0); ribbonGlass(B, 'X', 4.6, 2.6, 7.8, H1 + 0.4, 2.5); ribbonGlass(B, 'Z', 9.3, 1.1, 6.0, 0.45, 3.0);
    railing(B, 'X', 6.4, 0.9, 9.1, H1, 1.0, '#c9ced2', 0.12);
    signBand(B, 'R', 2.0, 8.0, H1 - 0.62, H1 - 0.12, 6.42, '#f6f4ef');
    ground(B, M.wood('#a07a55'), 6.4, 0.4, 9.7, 9.6, 0.12);
    [[8.0, 2.4], [8.0, 6.0]].forEach(([x, z]) => { parasol(B, x, z, 1.2, NAVY, 2.4, true); tableSet(B, x, z, '#e9e6df', 'z'); });
    { const lch = M.plain('#ece8de', 0.8); [[8.9, 8.3], [7.6, 8.3]].forEach(([x, z]) => { B.box(lch, x - 0.32, 0.12, z - 0.9, x + 0.32, 0.42, z + 0.9); B.quad(lch, [x - 0.32, 0.42, z - 0.9], [x + 0.32, 0.42, z - 0.9], [x + 0.32, 0.95, z - 1.25], [x - 0.32, 0.95, z - 1.25]); }); }
    { const m = M.plain('#f1f0ec', 0.4, 0.2), x = 9.2, z = 0.9, h = 9.0; B.cyl(m, x, 0, z, 0.09, h, 8, { r2: 0.05 }); B.box(m, x - 0.04, h - 2.6, z - 1.3, x + 0.04, h - 2.52, z + 1.3);
      const cols = ['#b8443c', '#f0ece2', '#2f4f7f', '#d9b24a', '#b8443c', '#2f4f7f']; cols.forEach((c, i) => { const zz = z - 1.2 + (i % 3) * 0.32, yy = h - 2.75 - Math.floor(i / 3) * 0.45 - (i % 3) * 0.12; B.box(M.plain(c, 0.85), x - 0.02, yy - 0.3, zz, x + 0.02, yy, zz + 0.28); }); }
  } }
});
// Plage : 7 compositions d'une case, tirées au sort (hash) sur les cases de sable et sur l'eau du bord ; aucune enseigne, aucun texte
Object.assign(SPRITES, {
  plage_parasols: { cases: [1, 1], seed: 91, opts: { aoR: 0.4 }, build(B) {   // deux parasols, quatre transats tournés vers l'eau (+Z), deux personnes qui bronzent
    shadowPlane(B);
    [[2.8, 3.4, '#efe8da'], [7.0, 5.6, NAVY]].forEach(([x, z, c], k) => { beachUmbrella(B, x, z - 0.6, 1.45, c); lounger(B, x - 0.55, z, 'z'); lounger(B, x + 0.55, z, 'z', k ? '#e9e4d8' : '#f3efe6');
      sunbather(B, x - 0.55, z - 0.35, 'z', SWIM[k * 2], 0.44); });
    towel(B, 4.9, 8.2, 'z', TOWEL[1]); sunbather(B, 4.9, 7.6, 'z', SWIM[3]);
  } },
  plage_serviettes: { cases: [1, 1], seed: 92, opts: { aoR: 0.4 }, build(B) {   // serviettes, gens qui bronzent sur le ventre et sur le dos, sac de plage, petit parasol
    shadowPlane(B);
    [[2.2, 2.6, 0], [4.6, 4.2, 2], [7.6, 2.8, 4], [3.4, 7.4, 6]].forEach(([x, z, c], i) => { towel(B, x, z, 'z', TOWEL[c % TOWEL.length]); if (i !== 2) sunbather(B, x, z - 0.6, 'z', SWIM[(i + 1) % SWIM.length]); });
    swimmerUp(B, 7.4, 3.6, SWIM[4], 1); beachUmbrella(B, 6.6, 6.9, 1.2, '#e0805e'); towel(B, 7.0, 7.6, 'x', TOWEL[3]); sunbather(B, 6.4, 7.6, 'x', SWIM[5]);
    B.box(M.plain('#c8b48f', 0.9), 5.6, 0, 4.0, 6.0, 0.32, 4.25);   // sac de plage
  } },
  plage_poste: { cases: [1, 1], seed: 93, opts: { aoR: 0.4 }, build(B) {   // poste de secours sur pilotis (bois blanchi), mât et pavillon de baignade unis, sauveteur
    shadowPlane(B); const w = M.wood('#d9d2c4'), d = M.wood('#9b7552');
    [[3.6, 3.6], [5.6, 3.6], [3.6, 5.6], [5.6, 5.6]].forEach(([x, z]) => B.box(w, x - 0.1, 0, z - 0.1, x + 0.1, 2.3, z + 0.1));
    B.box(d, 3.3, 2.3, 3.3, 5.9, 2.42, 6.4); B.box(M.plain('#f2efe8', 0.8), 3.7, 2.42, 3.6, 5.6, 4.1, 5.5); B.box(M.plain('#2f3f56', 0.6), 3.7, 3.2, 5.48, 5.6, 3.9, 5.52);   // cabine, baie vers l'eau
    B.box(M.plain('#c9483f', 0.85), 3.5, 4.1, 3.4, 5.8, 4.22, 5.8); B.quad(M.plain('#c9483f', 0.85), [3.5, 4.22, 3.4], [5.8, 4.22, 3.4], [5.8, 4.5, 4.4], [3.5, 4.5, 4.4]);
    for (let k = 0; k < 6; k++) B.box(d, 4.2, 0.35 * k + 0.3, 6.4 + 0.28 * k, 5.0, 0.35 * k + 0.36, 6.6 + 0.28 * k);   // échelle
    B.cyl(M.plain('#e9e9e6', 0.4, 0.3), 6.4, 0, 3.4, 0.05, 6.0, 8); B.box(M.plain('#d23f36', 0.8), 6.45, 5.1, 3.38, 7.6, 5.9, 3.42);   // pavillon de baignade (uni)
    swimmerUp(B, 6.8, 7.4, { k: SKIN[1], sw: '#c9483f', top: '#c9483f', hair: '#2a221c' }, 1); towel(B, 2.2, 7.6, 'z', TOWEL[4]); sunbather(B, 2.2, 7.0, 'z', SWIM[1]);
  } },
  plage_volley: { cases: [1, 1], seed: 94, opts: { aoR: 0.4 }, build(B) {   // beach-volley : poteaux, filet, lignes de corde, quatre joueurs, ballon
    shadowPlane(B); const r = M.plain('#2f3f56', 0.7);
    [[1.3, 1.3, 8.7, 1.38], [1.3, 8.62, 8.7, 8.7], [1.3, 1.3, 1.38, 8.7], [8.62, 1.3, 8.7, 8.7]].forEach(([a, b, c, d]) => B.box(r, a, 0, b, c, 0.025, d, { ns: true }));
    [[5, 0.8], [5, 9.2]].forEach(([x, z]) => B.box(M.plain('#e9e9e6', 0.5, 0.3), x - 0.07, 0, z - 0.07, x + 0.07, 2.6, z + 0.07));
    B.box(M.plain('#f2f2ee', 0.7), 4.98, 2.38, 0.8, 5.02, 2.5, 9.2); for (let z = 1.0; z < 9.2; z += 0.35) B.box(M.plain('#3a3f44', 0.8), 4.99, 1.55, z, 5.01, 2.38, z + 0.03, { ns: true });
    B.box(M.plain('#3a3f44', 0.8), 4.99, 1.55, 0.8, 5.01, 1.58, 9.2, { ns: true });
    [[2.6, 3.4, 0, 1], [2.9, 6.6, 3, 1], [7.4, 3.3, 2, -1], [7.1, 6.8, 5, -1]].forEach(([x, z, k]) => swimmerUp(B, x, z, SWIM[k], 1));
    const bl = new THREE.SphereGeometry(0.16, 12, 10); bl.translate(5.8, 3.4, 4.6); B.add(M.plain('#f0d34a', 0.6), bl);
  } },
  plage_paillote: { cases: [1, 1], seed: 95, opts: { aoR: 0.4 }, build(B) {   // paillote (bar de plage) : poteaux de bois, toit de chaume, comptoir, tabourets ; transats sous parasols marine
    shadowPlane(B); const w = M.wood('#8a6a4a');
    [[1.5, 1.5], [4.3, 1.5], [1.5, 4.3], [4.3, 4.3]].forEach(([x, z]) => B.box(w, x - 0.1, 0, z - 0.1, x + 0.1, 2.7, z + 0.1));
    { const g = new THREE.ConeGeometry(2.6, 1.5, 4, 1); g.rotateY(Math.PI / 4); g.translate(2.9, 3.35, 2.9); B.add(M.plain('#c4a46a', 0.95), g); }
    B.box(M.wood('#a07a55'), 1.8, 0, 3.6, 4.0, 1.1, 4.0); B.box(M.plain('#ece6d8', 0.6), 1.7, 1.1, 3.5, 4.1, 1.17, 4.1);   // comptoir
    [2.3, 3.4].forEach(x => { B.cyl(M.plain('#5f6469', 0.5, 0.4), x, 0, 4.6, 0.03, 0.75, 6); B.cyl(M.wood('#8a6a4a'), x, 0.75, 4.6, 0.2, 0.06, 10); });
    swimmerUp(B, 2.9, 2.9, { k: SKIN[3], sw: '#1f2a36', top: '#ebe5d8', hair: '#1f1a16' }, 1);
    [[6.0, 7.0], [7.6, 7.0], [9.0, 7.0]].forEach(([x, z], i) => { lounger(B, x, z, 'z', i === 1 ? '#e9e4d8' : '#f3efe6'); if (i !== 2) sunbather(B, x, z - 0.35, 'z', SWIM[(i * 3 + 2) % SWIM.length], 0.44); });
    [6.8, 8.3].forEach(x => beachUmbrella(B, x, 6.2, 1.15, NAVY));
    swimmerUp(B, 3.0, 7.6, SWIM[4], 1);
  } },
  plage_promeneurs: { cases: [1, 1], seed: 96, opts: { aoR: 0.4 }, build(B) {   // au bord de l'eau : promeneurs, enfant et château de sable, serviettes
    shadowPlane(B);
    swimmerUp(B, 3.0, 6.8, SWIM[1], 1); swimmerUp(B, 3.6, 7.2, SWIM[0], 1); swimmerUp(B, 7.2, 4.6, SWIM[3], -1);
    { const c = M.plain('#d4bd8e', 0.95); B.cyl(c, 6.0, 0, 7.6, 0.55, 0.3, 12, { r2: 0.45 }); B.cyl(c, 6.0, 0.3, 7.6, 0.32, 0.3, 12, { r2: 0.26 }); B.cyl(c, 6.0, 0.6, 7.6, 0.16, 0.22, 10, { r2: 0.1 }); }   // château de sable
    B.box(M.plain('#d23f36', 0.6), 6.8, 0, 7.9, 7.1, 0.28, 8.2);   // seau
    towel(B, 2.4, 2.8, 'z', TOWEL[6]); sunbather(B, 2.4, 2.2, 'z', SWIM[2]); towel(B, 5.4, 2.2, 'x', TOWEL[0]); sunbather(B, 5.9, 2.2, 'x', SWIM[4]);
  } },
  plage_bain: { cases: [1, 1], seed: 97, opts: { aoR: 0.3 }, build(B) {   // dans l'eau du bord : baigneurs, bouée, planche à pagaie
    shadowPlane(B);
    bather(B, 2.6, 3.4, SWIM[0]); bather(B, 3.4, 3.9, Object.assign({ arms: 1 }, SWIM[1])); bather(B, 6.8, 6.4, SWIM[3]); bather(B, 5.2, 2.4, SWIM[4]);
    { const t = new THREE.TorusGeometry(0.42, 0.14, 8, 18); t.rotateX(-Math.PI / 2); t.translate(4.4, 0.08, 6.8); B.add(M.plain('#e0805e', 0.6), t); }
    B.box(M.plain('#ebe5d8', 0.5), 7.3, 0, 1.6, 7.85, 0.12, 4.4); swimmerUp(B, 7.57, 3.0, SWIM[5], 1); B.cyl(M.plain('#2f3336', 0.5), 7.95, 0.1, 2.6, 0.03, 1.9, 6);   // planche à pagaie
  } }
});
Object.keys(PEOPLE).forEach(k => { [[1, ''], [-1, '_dos']].forEach(([d, s]) => { SPRITES['fdm_pieton_' + k + s] = { cases: [1, 1], seed: 60, opts: { aoR: 0.3 }, build(B) { person(B, PEOPLE[k], d); } }; }); });
function ribbonGlass(B, face, c, a0, a1, y, h) {   // grande baie vitrée continue à fins montants anthracite
  const G = M.glass(), F = M.plain('#3a3e44', 0.5, 0.3), L = a1 - a0;
  if (face === 'Z') { B.quad(G, [a0, y, c + 0.02], [a1, y, c + 0.02], [a1, y + h, c + 0.02], [a0, y + h, c + 0.02], [[0, 0], [L / 2, 0], [L / 2, 1], [0, 1]]); for (let x = a0; x <= a1 + 1e-6; x += L / Math.round(L / 1.6)) B.box(F, x - 0.035, y, c, x + 0.035, y + h, c + 0.08); B.box(F, a0, y + h - 0.06, c, a1, y + h, c + 0.08); }
  else { B.quad(G, [c + 0.02, y, a1], [c + 0.02, y, a0], [c + 0.02, y + h, a0], [c + 0.02, y + h, a1], [[0, 0], [L / 2, 0], [L / 2, 1], [0, 1]]); for (let z = a0; z <= a1 + 1e-6; z += L / Math.round(L / 1.6)) B.box(F, c, y, z - 0.035, c + 0.08, y + h, z + 0.035); B.box(F, c, y + h - 0.06, a0, c + 0.08, y + h, a1); }
}
export async function render(name, opts) { const s = SPRITES[name]; const r = await renderSprite(s, Object.assign({}, s.opts, opts)); r.cases = s.cases; return r; }
