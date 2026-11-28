// Navires rendus en 3D procédurale (Responsable Port) : porte-conteneurs complètement chargé, amarré au terminal (navire inerte du port, PY_INERT).
// Repère de lib3d.js : X = axe x de la grille (largeur du navire, tribord vers +X, côté large), Z = axe y (longueur, proue vers +Z = bas à gauche de l'écran), Y = hauteur,
// 1 case = 10 m. Emprise : 1,7 × 7,2 cases (17 × 72 m), comme le cargo d'escale vectoriel (PY_SH : x 88,2-89,9, demi-longueur 3,6) ; ligne de flottaison en Y = 0.
// Aucun texte, aucune marque : coque bleu nuit, antifouling rouge, liston blanc, château blanc, cheminée sombre à bande rouge, conteneurs de couleurs sobres.
import * as THREE from 'three';
import { M, mat, rng } from './lib3d.js';
let RIB = null;
function ribTex() {   // tôle ondulée des conteneurs (niveaux de gris, teintée par la couleur du matériau) : ondes tous les 0,3 m
  if (RIB) return RIB; const c = document.createElement('canvas'); c.width = 64; c.height = 64; const g = c.getContext('2d');
  for (let x = 0; x < 64; x++) { const v = 0.86 + 0.14 * Math.cos(x / 64 * Math.PI * 2 * 2); g.fillStyle = `rgb(${Math.round(255 * v)},${Math.round(255 * v)},${Math.round(255 * v)})`; g.fillRect(x, 0, 1, 64); }
  g.fillStyle = 'rgba(0,0,0,.08)'; g.fillRect(0, 0, 64, 2); RIB = new THREE.CanvasTexture(c); RIB.wrapS = RIB.wrapT = THREE.RepeatWrapping; RIB.colorSpace = THREE.SRGBColorSpace; RIB.anisotropy = 8; RIB.userData.m = 0.6; return RIB;
}

const COLS = ['#2f5d93', '#2f5d93', '#24477a', '#a33a30', '#8e3328', '#7b4a2e', '#8a5a36', '#8a9096', '#b9bcbf', '#d4d6d3', '#2a3f66', '#3d6f52', '#c47a2c', '#5b6b7a'];
function hullShape(B0, L, bowL, k = 1) {   // contour vu de dessus (x : 0..B0, z : 0..L), arrière à tableau légèrement arrondi, étrave effilée
  const s = new THREE.Shape(), m = B0 / 2, h = m * k;
  s.moveTo(m - h * 0.9, 0); s.lineTo(m + h * 0.9, 0); s.quadraticCurveTo(m + h, 0.2, m + h, 1.2);
  s.lineTo(m + h, L - bowL); s.bezierCurveTo(m + h, L - bowL * 0.45, m + h * 0.35, L - 0.6, m, L);
  s.bezierCurveTo(m - h * 0.35, L - 0.6, m - h, L - bowL * 0.45, m - h, L - bowL); s.lineTo(m - h, 1.2); s.quadraticCurveTo(m - h, 0.2, m - h * 0.9, 0); return s;
}
function slabOf(B, m, shape, y0, y1) { const g = new THREE.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: 14 }); g.rotateX(Math.PI / 2); g.translate(0, y1, 0); B.add(m, g); }   // extrusion verticale du contour (plan XZ)
export const NAVIRES = {
  port_porte_conteneurs: { cases: [1.7, 7.2], seed: 41, opts: { aoR: 0.8, exposure: 1.02 }, build(B) {
    const W0 = 17, L = 72, R = rng(41), FB = 2.7;   // largeur, longueur, franc-bord (m)
    const sh = hullShape(W0, L, 13);
    slabOf(B, M.plain('#a3382b', 0.75), sh, -1.2, 0.35);   // œuvres vives (antifouling) au ras de l'eau
    slabOf(B, M.plain('#27426b', 0.6, 0.15), sh, 0.35, FB - 0.35);   // coque
    slabOf(B, M.plain('#eef0f1', 0.55), sh, FB - 0.35, FB);   // liston
    slabOf(B, M.plain('#5d666e', 0.85), hullShape(W0, L, 13, 0.96), FB, FB + 0.05);   // pont
    // gaillard d'avant surélevé, brise-lames, treuils, mât
    const fc = new THREE.Shape(); { const m = W0 / 2; fc.moveTo(0.3, L - 10); fc.lineTo(W0 - 0.3, L - 10); fc.lineTo(W0 - 0.3, L - 8); fc.bezierCurveTo(W0 - 0.5, L - 4, m + 2.5, L - 0.8, m, L - 0.2); fc.bezierCurveTo(m - 2.5, L - 0.8, 0.5, L - 4, 0.3, L - 8); fc.closePath(); }
    slabOf(B, M.plain('#22395d', 0.6, 0.15), fc, FB, FB + 1.1); slabOf(B, M.plain('#eef0f1', 0.55), fc, FB + 1.1, FB + 1.3); slabOf(B, M.plain('#626b73', 0.85), fc, FB + 1.3, FB + 1.34);
    B.box(M.plain('#d9dcdf', 0.6), 1.5, FB, L - 10.6, W0 - 1.5, FB + 2.6, L - 10.2);   // brise-lames
    [[4.5, L - 6], [W0 - 4.5, L - 6], [6.5, L - 3.5], [W0 - 6.5, L - 3.5]].forEach(([x, z]) => { B.box(M.plain('#3d4650', 0.5, 0.3), x - 0.6, FB + 1.3, z - 0.5, x + 0.6, FB + 2.0, z + 0.5); B.box(M.plain('#b33b2c', 0.6), x - 0.25, FB + 2.0, z - 0.25, x + 0.25, FB + 2.3, z + 0.25); });
    B.box(M.plain('#e9eaea', 0.5), W0 / 2 - 0.18, FB + 1.3, L - 7.3, W0 / 2 + 0.18, FB + 9, L - 6.9); B.box(M.plain('#e9eaea', 0.5), W0 / 2 - 1.2, FB + 7.5, L - 7.2, W0 / 2 + 1.2, FB + 7.7, L - 7.0);
    // château arrière : bloc d'habitation, passerelle à ailerons vitrée, cheminée, canots
    const H0 = FB, cz0 = 2.2, cz1 = 10.5, white = M.plain('#f1f1ee', 0.7), dark = M.plain('#26323f', 0.25, 0.2);
    B.box(white, 2.6, H0, cz0, W0 - 2.6, H0 + 9.6, cz1);
    for (let k = 0; k < 4; k++) { const y = H0 + 1.4 + k * 2.2; B.box(dark, 3.0, y, cz1, W0 - 3.0, y + 0.75, cz1 + 0.05); B.box(dark, W0 - 2.6, y, cz0 + 0.5, W0 - 2.55, y + 0.75, cz1 - 0.5); }   // hublots (faces avant et tribord)
    B.box(white, 0.5, H0 + 9.6, cz1 - 2.6, W0 - 0.5, H0 + 12.2, cz1); B.box(dark, 0.6, H0 + 10.6, cz1, W0 - 0.6, H0 + 11.7, cz1 + 0.06); B.box(dark, W0 - 0.5, H0 + 10.6, cz1 - 2.4, W0 - 0.45, H0 + 11.7, cz1 - 0.3);   // passerelle et vitrage
    B.box(M.plain('#c9ccce', 0.6), 0.4, H0 + 12.2, cz1 - 2.7, W0 - 0.4, H0 + 12.45, cz1 + 0.1);   // toit de la passerelle
    B.box(M.plain('#d7d9db', 0.5), W0 / 2 - 0.12, H0 + 12.45, cz1 - 1.6, W0 / 2 + 0.12, H0 + 16, cz1 - 1.3); B.box(M.plain('#d7d9db', 0.5), W0 / 2 - 1.5, H0 + 14.8, cz1 - 1.55, W0 / 2 + 1.5, H0 + 15.0, cz1 - 1.35);   // mât radar
    B.box(M.plain('#2b3037', 0.6), W0 / 2 - 1.8, H0 + 9.6, cz0 + 0.3, W0 / 2 + 1.8, H0 + 14.5, cz0 + 3.2); B.box(M.plain('#b8402f', 0.6), W0 / 2 - 1.82, H0 + 12.2, cz0 + 0.28, W0 / 2 + 1.82, H0 + 13.2, cz0 + 3.22);   // cheminée
    [[0.9, 4.5], [W0 - 0.9, 4.5]].forEach(([x, z]) => B.box(M.plain('#e8752a', 0.55), x - 0.55, H0 + 5.2, z - 1.6, x + 0.55, H0 + 6.4, z + 1.6));   // canots de sauvetage
    // cales : panneaux, passerelles de saisissage, conteneurs (11 rangées en travers, 9 baies de 40 pieds, 3 à 4 niveaux)
    const z0 = 12.4, bayL = 5.25, gapZ = 0.55, nB = 9, nR = 11, cw = 1.27, ch = 1.3, x0 = (W0 - nR * cw - (nR - 1) * 0.06) / 2;
    const cmat = c => mat('cont' + c, { color: c, map: ribTex(), roughness: 0.72, metalness: 0.05 });
    for (let b = 0; b < nB; b++) { const za = z0 + b * (bayL + gapZ), zb = za + bayL, bow = b >= nB - 2, rowsN = bow ? nR - 2 : nR, xs = bow ? x0 + cw + 0.06 : x0;
      B.box(M.plain('#55606a', 0.8), xs - 0.2, FB, za - 0.1, xs + rowsN * (cw + 0.06) + 0.14, FB + 0.5, zb + 0.1);   // panneau de cale
      if (b > 0) { B.box(M.plain('#8d969c', 0.5, 0.3), x0 - 0.2, FB, za - gapZ + 0.1, W0 - x0 + 0.2, FB + 3.0, za - gapZ + 0.3); }   // passerelle de saisissage
      const base = bow ? 3 : 4;
      for (let r = 0; r < rowsN; r++) { const xa = xs + r * (cw + 0.06), tiers = base - (R() < 0.12 ? 1 : 0) - ((r === 0 || r === rowsN - 1) && R() < 0.4 ? 1 : 0);
        for (let t = 0; t < tiers; t++) { const col = COLS[Math.floor(R() * COLS.length)], y = FB + 0.5 + t * (ch + 0.02);
          if (R() < 0.18) { B.box(cmat(col), xa, y, za, xa + cw, y + ch, za + bayL / 2 - 0.05); B.box(cmat(COLS[Math.floor(R() * COLS.length)]), xa, y, za + bayL / 2 + 0.05, xa + cw, y + ch, zb); }   // deux 20 pieds
          else B.box(cmat(col), xa, y, za, xa + cw, y + ch, zb); } } }
    // bastingage et chaumards le long du pont (tribord, côté visible)
    B.box(M.plain('#d6d9dc', 0.5), W0 - 0.35, FB, 11.5, W0 - 0.3, FB + 0.9, L - 12);
  } },
};
