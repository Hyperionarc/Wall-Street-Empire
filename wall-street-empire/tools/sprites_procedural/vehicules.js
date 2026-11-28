// Véhicules rendus en 3D procédurale (module chargé dans Chromium par render_vehicules.js). Responsable Véhicules.
// Repère du modèle : X = longueur (avant vers +X, centre du véhicule en 0), Y = hauteur (sol en 0), Z = largeur (centrée). Mètres réels.
// Repère de rendu : celui des bâtiments (lib3d.js) : X du monde = axe x de la grille (vers le bas-droit de l'écran), Z = axe y (vers le bas-gauche),
// caméra orthographique azimut 45°, élévation 30° (losange 2:1 exact), soleil haut-gauche (même direction, mêmes intensités, même tone mapping ACES).
// Cap h (radians, plan u, v du jeu) : 0 = SE (+X), π/2 = SW (+Z), π = NW, −π/2 = NE ; le modèle est tourné de −h autour de Y.
// Aucun texte, aucun logo : plaques vierges, gyrophares et bandes unies.
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- teintes de carrosserie (sRGB) : réalistes, désaturées, jamais « jouet » ----------
export const TEINTES = {
  blanc: ['#e4e5e2', 0.1], noir: ['#141619', 0.25], anthracite: ['#43484e', 0.55], argent: ['#a3a8ad', 0.7], bleu: ['#24406b', 0.45],
  rouge: ['#7f1a1c', 0.3], vert: ['#29402f', 0.4], beige: ['#bcae8f', 0.35], bleugris: ['#5d6f80', 0.5],
  jaune_taxi: ['#d9a51c', 0.15], rouge_pompier: ['#a01d1a', 0.15],
};
// modèle : [longueur, largeur, hauteur], teintes rendues ; « long » = longueur en cases pour l'espacement en jeu (calculé par le jeu depuis le méta)
export const MODELES = {
  citadine: { dim: [3.95, 1.74, 1.48], teintes: ['blanc', 'noir', 'anthracite', 'argent', 'bleu', 'rouge', 'vert', 'beige', 'bleugris'] },
  berline: { dim: [4.72, 1.82, 1.44], teintes: ['blanc', 'noir', 'anthracite', 'argent', 'bleu', 'rouge', 'vert', 'beige', 'bleugris'] },
  suv: { dim: [4.62, 1.88, 1.68], teintes: ['blanc', 'noir', 'anthracite', 'argent', 'bleu', 'rouge', 'vert', 'beige', 'bleugris'] },
  pickup: { dim: [5.3, 1.9, 1.8], teintes: ['blanc', 'anthracite', 'argent', 'rouge', 'bleu'] },
  camionnette: { dim: [4.5, 1.8, 1.84], teintes: ['blanc', 'argent', 'beige'] },
  fourgon: { dim: [5.95, 2.0, 2.55], teintes: ['blanc', 'argent', 'anthracite'] },
  camion: { dim: [7.4, 2.4, 3.25], teintes: ['blanc', 'bleu'] },
  bus: { dim: [10.6, 2.5, 3.05], teintes: ['blanc'] },
  taxi: { dim: [4.72, 1.82, 1.44], teintes: ['jaune_taxi'] },
  police: { dim: [4.72, 1.82, 1.44], teintes: ['blanc'] },
  ambulance: { dim: [5.95, 2.0, 2.6], teintes: ['blanc'] },
  pompiers: { dim: [7.6, 2.45, 3.2], teintes: ['rouge_pompier'] },
};

// ---------- matériaux ----------
let ENV = null; const MAT = new Map();
const mat = (k, f) => MAT.get(k) || (MAT.set(k, f()), MAT.get(k));
const paint = (c) => mat('p' + c, () => { const t = Object.values(TEINTES).find(q => q[0] === c), met = t ? t[1] : 0.3;
  return new THREE.MeshPhysicalMaterial({ color: c, metalness: met, roughness: 0.38, clearcoat: 1, clearcoatRoughness: 0.08, envMap: ENV, envMapIntensity: 0.55 }); });
const plain = (c, r = 0.7, m = 0) => mat('m' + c + r + m, () => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, envMap: ENV, envMapIntensity: 0.4, side: THREE.DoubleSide }));
const GLASS = () => mat('glass', () => new THREE.MeshPhysicalMaterial({ color: '#0d1218', metalness: 0.1, roughness: 0.12, clearcoat: 0.5, clearcoatRoughness: 0.08, envMap: ENV, envMapIntensity: 0.35, side: THREE.DoubleSide }));
const LAMP = (c, e) => mat('l' + c + e, () => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: e, roughness: 0.2, metalness: 0.1, envMap: ENV, envMapIntensity: 0.8, side: THREE.DoubleSide }));
const TRIM = () => plain('#1d1f22', 0.6), TIRE = () => plain('#1a1b1d', 0.85), RIM = () => plain('#b9bdc2', 0.28, 0.85), PLATE = () => plain('#e9e8e1', 0.5);

// ---------- géométries ----------
function extrudeSide(path, width, o = {}) {   // profil latéral (x, y) extrudé sur la largeur (z centré), arêtes arrondies (biseau à 3 segments), normales lissées par pli
  const bt = o.bt == null ? 0.07 : o.bt, bs = o.bs == null ? 0.05 : o.bs;
  let g = new THREE.ExtrudeGeometry(path, { depth: Math.max(0.01, width - 2 * bt), bevelEnabled: bt > 0, bevelThickness: bt, bevelSize: bs, bevelSegments: o.seg || 4, curveSegments: 10 });
  g.translate(0, 0, -(width - 2 * bt) / 2); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g, 1e-4); g = toCreasedNormals(g, o.crease || 0.75); return g;
}
const boxG = (x0, y0, z0, x1, y1, z1) => { const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return g; };
function rbox(x0, y0, z0, x1, y1, z1, r = 0.05) {   // pavé à arêtes arrondies (profil en x, y extrudé sur z)
  const s = new THREE.Shape(), a = Math.min(r, (x1 - x0) / 2.2, (y1 - y0) / 2.2); s.moveTo(x0 + a, y0); s.lineTo(x1 - a, y0); s.quadraticCurveTo(x1, y0, x1, y0 + a); s.lineTo(x1, y1 - a); s.quadraticCurveTo(x1, y1, x1 - a, y1); s.lineTo(x0 + a, y1); s.quadraticCurveTo(x0, y1, x0, y1 - a); s.lineTo(x0, y0 + a); s.quadraticCurveTo(x0, y0, x0 + a, y0);
  const g = extrudeSide(s, z1 - z0, { bt: Math.min(r, (z1 - z0) / 2.2), bs: 0.0001, seg: 3 }); g.translate(0, 0, (z0 + z1) / 2); return g; }
function poly(pts, z, out) {   // polygone plan (vitre) dans le plan z, normale vers +z (out = 1) ou −z
  const s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))), g = new THREE.ShapeGeometry(s); g.translate(0, 0, z); if (out < 0) { g.scale(1, 1, -1); g.translate(0, 0, 2 * z); }
  g.deleteAttribute('uv'); return g; }
function quad(a, b, c, d) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([a, b, c, a, c, d].flat(), 3)); g.computeVertexNormals(); return g; }
function wheel(G, x, z, r, w, side, dual) {   // pneu, flanc, jante à rayons suggérés, moyeu ; side = ±1 (côté extérieur)
  const add = (m, g) => G.push([m, g]);
  const cyl = (rr, ww, seg, dz) => { const g = new THREE.CylinderGeometry(rr, rr, ww, seg); g.rotateX(Math.PI / 2); g.translate(x, r, z + dz); return g; };
  const tire = new THREE.TorusGeometry(r - w * 0.28, w * 0.36, 8, 22); tire.translate(x, r, z); const tc = cyl(r * 0.98, w * 0.9, 22, 0);
  add(TIRE(), tire); add(TIRE(), tc);
  add(RIM(), cyl(r * 0.64, 0.02, 20, side * w * 0.46)); add(plain('#2a2c2f', 0.6, 0.3), cyl(r * 0.5, 0.01, 20, side * (w * 0.46 + 0.012)));
  for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2, g = boxG(-0.025, 0, -0.01, 0.025, r * 0.5, 0.01); g.rotateZ(a); g.translate(x, r, z + side * (w * 0.46 + 0.02)); add(RIM(), g); }
  add(RIM(), cyl(r * 0.16, 0.03, 12, side * (w * 0.46 + 0.025)));
  if (dual) add(TIRE(), cyl(r * 0.98, w * 0.9, 22, -side * w * 0.95));
}

// ---------- assemblage d'un véhicule ----------
// Profil latéral de la caisse basse : bas de caisse c, roues (xr, xf) de rayon r (passages de roue ra), nez arrondi à hauteur hf, ceinture hb, coffre ht.
function lowerBody(o) {
  const { L, c, r, xr, xf, hf, hb, ht, nose = 0.3, tail = 0.22, hood = null } = o, ra = r + 0.05, s = new THREE.Shape();
  const x0 = -L / 2, x1 = L / 2;
  s.moveTo(x0 + 0.12, c); s.lineTo(xr - ra, c); s.lineTo(xr - ra, r * 0.9); s.absarc(xr, r * 0.9, ra, Math.PI, 0, true); s.lineTo(xr + ra, c);
  s.lineTo(xf - ra, c); s.lineTo(xf - ra, r * 0.9); s.absarc(xf, r * 0.9, ra, Math.PI, 0, true); s.lineTo(xf + ra, c);
  s.lineTo(x1 - 0.14, c); s.quadraticCurveTo(x1, c, x1, c + 0.16); s.lineTo(x1, hf - nose * 0.7); s.quadraticCurveTo(x1, hf, x1 - nose, hf);
  if (hood) s.lineTo(hood[0], hood[1]);   // capot : point de cassure (pare-brise)
  s.lineTo(o.xb != null ? o.xb : x1 - nose - 0.3, hb); s.lineTo(o.xt != null ? o.xt : x0 + tail + 0.25, o.htb != null ? o.htb : hb);
  s.lineTo(x0 + tail, ht); s.quadraticCurveTo(x0, ht, x0, ht - tail * 0.8); s.lineTo(x0, c + 0.14); s.quadraticCurveTo(x0, c, x0 + 0.12, c);
  return s;
}
function shapeOf(pts) { const s = new THREE.Shape(); pts.forEach((p, i) => i ? s.lineTo(p[0], p[1]) : s.moveTo(p[0], p[1])); s.closePath(); return s; }
function inset(pts, d) {   // décalage vers l'intérieur d'un polygone convexe (sens quelconque)
  const n = pts.length, cx = pts.reduce((a, p) => a + p[0], 0) / n, cy = pts.reduce((a, p) => a + p[1], 0) / n;
  const lines = pts.map((p, i) => { const q = pts[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1; let nx = -dy / l, ny = dx / l; if ((cx - p[0]) * nx + (cy - p[1]) * ny < 0) { nx = -nx; ny = -ny; } return [p[0] + nx * d, p[1] + ny * d, dx, dy]; });
  return lines.map((a, i) => { const b = lines[(i + n - 1) % n], det = a[2] * b[3] - a[3] * b[2]; if (Math.abs(det) < 1e-9) return [a[0], a[1]]; const t = ((b[0] - a[0]) * b[3] - (b[1] - a[1]) * b[2]) / det; return [a[0] + a[2] * t, a[1] + a[3] * t]; });
}
// Habitacle vitré : profil [base arrière, haut arrière, haut avant, base avant] ; vitres posées sur les flancs, pare-brise, lunette ; montants et toit à la teinte
function greenhouse(G, P, prof, Wc, o = {}) {
  const [br, tr, tf, bf] = prof, bt = 0.06, side = Wc / 2;
  const gs = new THREE.Shape(); gs.moveTo(br[0], br[1]); gs.lineTo(bf[0], bf[1]); gs.lineTo(tf[0], tf[1]); gs.quadraticCurveTo((tf[0] + tr[0]) / 2, tf[1] + 0.07, tr[0], tr[1]); gs.closePath();   // toit légèrement bombé
  G.push([P, extrudeSide(gs, Wc, { bt: 0.09, bs: 0.035, crease: 0.9, seg: 5 })]);
  const g = GLASS(), zs = side + 0.004;
  const pil = o.pil || 0.07;
  const sidePts = inset([br, bf, tf, tr], pil);
  const xb = o.bpil != null ? o.bpil : (sidePts[0][0] + sidePts[1][0]) / 2 + 0.05;   // montant central (B)
  const cut = (pts, xa, xbb) => { const out = []; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length], inP = p[0] >= xa && p[0] <= xbb; if (inP) out.push(p);
    for (const xc of [xa, xbb]) if ((p[0] - xc) * (q[0] - xc) < 0) { const t = (xc - p[0]) / (q[0] - p[0]); out.push([xc, p[1] + (q[1] - p[1]) * t]); } } return out; };
  const parts = o.noB ? [sidePts] : [cut(sidePts, -99, xb - 0.05), cut(sidePts, xb + 0.05, 99)];
  if (o.rearSideDark !== undefined && !o.noB) parts.pop();
  parts.forEach(pp => { if (pp.length >= 3) { G.push([g, poly(pp, zs, 1)]); G.push([g, poly(pp, -zs, -1)]); } });
  // pare-brise (bf -> tf) et lunette (br -> tr) : quadrilatères légèrement en avant des pans
  const ws = (a, b, sgn) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy), nx = sgn * dy / l, ny = -sgn * dx / l, e = 0.042, k = 0.06 / l, zz = side - 0.06;
    const A = [a[0] + dx * k + nx * e, a[1] + dy * k + ny * e], B = [b[0] - dx * k + nx * e, b[1] - dy * k + ny * e];
    return quad([A[0], A[1], -zz], [A[0], A[1], zz], [B[0], B[1], zz], [B[0], B[1], -zz]); };
  G.push([g, ws(bf, tf, 1)]); G.push([g, ws(br, tr, -1)]);
}
function lights(G, xF, xR, o) {   // phares, calandre, plaques vierges, feux arrière (o : hauteurs et largeur)
  const { W, yH, yT, yP, hh = 0.12, tw = 0.34 } = o, z = W / 2;
  G.push([LAMP('#f4f1e4', 0.55), rbox(xF - 0.03, yH, -z + 0.12, xF + 0.02, yH + hh, -z + 0.12 + tw, 0.02)]); G.push([LAMP('#f4f1e4', 0.55), rbox(xF - 0.03, yH, z - 0.12 - tw, xF + 0.02, yH + hh, z - 0.12, 0.02)]);
  G.push([TRIM(), rbox(xF - 0.03, yH - 0.02, -z + 0.5, xF + 0.015, yH + hh * 0.9, z - 0.5, 0.02)]);   // calandre
  G.push([PLATE(), boxG(xF, yP, -0.26, xF + 0.02, yP + 0.11, 0.26)]); G.push([PLATE(), boxG(xR - 0.02, yP + 0.05, -0.26, xR, yP + 0.16, 0.26)]);
  G.push([LAMP('#9c1016', 0.6), rbox(xR - 0.02, yT, -z + 0.06, xR + 0.03, yT + 0.12, -z + 0.06 + tw * 0.9, 0.02)]); G.push([LAMP('#9c1016', 0.6), rbox(xR - 0.02, yT, z - 0.06 - tw * 0.9, xR + 0.03, yT + 0.12, z - 0.06, 0.02)]);
}
function mirrors(G, P, x, y, W) { [-1, 1].forEach(s => G.push([P, rbox(x - 0.08, y, s * (W / 2 + 0.02) - 0.1, x + 0.06, y + 0.12, s * (W / 2 + 0.02) + 0.1, 0.03)])); }
function lightbar(G, x, y, w, col) { G.push([plain('#2a2d31', 0.5), rbox(x - 0.2, y, -w / 2, x + 0.2, y + 0.05, w / 2, 0.02)]); G.push([LAMP(col, 1.1), rbox(x - 0.16, y + 0.05, -w / 2 + 0.03, x + 0.16, y + 0.15, -0.04, 0.03)]); G.push([LAMP(col, 1.1), rbox(x - 0.16, y + 0.05, 0.04, x + 0.16, y + 0.15, w / 2 - 0.03, 0.03)]); }

export function build(model, teinte) {
  const D = MODELES[model], [L, W, H] = D.dim, col = TEINTES[teinte][0], P = paint(col), G = [];
  const car = (kind) => {   // citadine, berline, suv (taxi, police : berline)
    const r = kind === 'suv' ? 0.36 : 0.31, c = kind === 'suv' ? 0.22 : 0.16, wb = kind === 'citadine' ? 2.5 : kind === 'suv' ? 2.75 : 2.82, xr = -wb / 2 - (kind === 'citadine' ? 0.05 : 0.08), xf = xr + wb;
    const hb = kind === 'suv' ? 1.02 : 0.86, hf = kind === 'suv' ? 0.92 : 0.74, ht = kind === 'berline' ? 0.9 : hb + 0.02;
    const xws = kind === 'citadine' ? 0.55 : kind === 'suv' ? 0.62 : 0.72, xrf = kind === 'citadine' ? -0.2 : kind === 'suv' ? -0.15 : -0.05;
    const xrr = kind === 'berline' ? -1.0 : -L / 2 + (kind === 'suv' ? 0.42 : 0.42), xbr = kind === 'berline' ? -1.55 : -L / 2 + 0.14;
    G.push([P, extrudeSide(lowerBody({ L, c, r, xr, xf, hf, hb, ht, nose: kind === 'suv' ? 0.28 : 0.34, tail: kind === 'berline' ? 0.22 : 0.18, hood: [xws + 0.35, hb - 0.03], xb: xws, xt: xbr + (kind === 'berline' ? 0 : 0.02), htb: hb }), W, { bt: 0.1, bs: 0.06 })]);
    G.push([TRIM(), boxG(xr + 0.4, c - 0.01, -W / 2 + 0.04, xf - 0.4, c + 0.07, W / 2 - 0.04)]);   // bas de caisse
    greenhouse(G, P, [[xbr, hb - 0.01], [xrr, H - 0.04], [xrf - (kind === 'suv' ? 0 : 0.05), H - 0.04], [xws, hb - 0.01]], W - 0.2, { pil: 0.065, bpil: (xws + xbr) / 2 + (kind === 'citadine' ? 0.15 : 0.1) });
    if (kind === 'suv') { [-1, 1].forEach(s => G.push([plain('#9a9ea3', 0.35, 0.7), boxG(xrr + 0.1, H - 0.02, s * (W / 2 - 0.22) - 0.025, xrf - 0.1, H + 0.04, s * (W / 2 - 0.22) + 0.025)])); }   // barres de toit
    mirrors(G, P, xws - 0.1, hb + 0.06, W - 0.1);
    lights(G, L / 2 + 0.06, -L / 2 - 0.1, { W, yH: hf - 0.2, yT: ht - 0.22, yP: c + 0.2 });
    [xr, xf].forEach(x => [-1, 1].forEach(s => wheel(G, x, s * (W / 2 - 0.14), r, 0.21, s)));
    G.push([plain('#111214', 0.9), boxG(xr - 0.4, c + 0.02, -W / 2 + 0.15, xr + 0.4, r * 1.75, W / 2 - 0.15)]); G.push([plain('#111214', 0.9), boxG(xf - 0.4, c + 0.02, -W / 2 + 0.15, xf + 0.4, r * 1.75, W / 2 - 0.15)]);   // passages de roue sombres
    return { xws, xrf, xrr, hb };
  };
  if (model === 'citadine' || model === 'berline' || model === 'suv') car(model);
  else if (model === 'taxi') { const k = car('berline'); G.push([plain('#f0ede2', 0.4), rbox(-0.32, H - 0.04, -0.28, 0.08, H + 0.13, 0.28, 0.04)]); G.push([LAMP('#f6e7a8', 0.4), rbox(-0.3, H + 0.02, -0.27, 0.06, H + 0.1, 0.27, 0.03)]); }
  else if (model === 'police') { car('berline'); lightbar(G, -0.15, H - 0.04, 1.2, '#2f63d6');
    [-1, 1].forEach(s => { G.push([paint('#1f3f86'), boxG(-L / 2 + 0.15, 0.55, s * (W / 2 + 0.005) - 0.02, L / 2 - 0.25, 0.68, s * (W / 2 + 0.005) + 0.02)]); }); }
  else if (model === 'pickup') {
    const r = 0.38, c = 0.26, xr = -1.55, xf = 1.65, hb = 1.08, hf = 1.02;
    G.push([P, extrudeSide(lowerBody({ L, c, r, xr, xf, hf, hb, ht: hb, nose: 0.25, tail: 0.1, hood: [1.2, hb - 0.02], xb: 0.9, xt: -L / 2 + 0.2, htb: hb }), W, { bt: 0.08, bs: 0.05 })]);
    greenhouse(G, P, [[-0.75, hb - 0.01], [-0.65, H - 0.04], [0.35, H - 0.04], [0.9, hb - 0.01]], W - 0.16, { pil: 0.07, bpil: 0.0 });
    G.push([plain('#26282b', 0.9), boxG(-L / 2 + 0.1, hb + 0.06, -W / 2 + 0.12, -0.8, hb + 0.075, W / 2 - 0.12)]);   // fond de benne
    [[-L / 2 - 0.02, -L / 2 + 0.1], [-0.86, -0.76]].forEach(q => G.push([P, rbox(q[0], hb - 0.05, -W / 2 + 0.02, q[1], hb + 0.34, W / 2 - 0.02, 0.03)]));
    [-1, 1].forEach(s => G.push([P, rbox(-L / 2 - 0.02, hb - 0.05, s * (W / 2 - 0.06) - 0.06, -0.76, hb + 0.34, s * (W / 2 - 0.06) + 0.06, 0.03)]));
    G.push([plain('#2a2c2f', 0.5, 0.5), boxG(L / 2 - 0.02, c + 0.05, -W / 2 + 0.1, L / 2 + 0.1, c + 0.2, W / 2 - 0.1)]);   // pare-buffle bas
    mirrors(G, P, 0.75, hb + 0.08, W);
    lights(G, L / 2 + 0.05, -L / 2 - 0.08, { W, yH: hf - 0.22, yT: hb - 0.3, yP: c + 0.22, hh: 0.14 });
    [xr, xf].forEach(x => [-1, 1].forEach(s => wheel(G, x, s * (W / 2 - 0.16), r, 0.25, s)));
    [xr, xf].forEach(x => G.push([plain('#111214', 0.9), boxG(x - 0.45, c, -W / 2 + 0.15, x + 0.45, r * 1.8, W / 2 - 0.15)]));
  }
  else if (model === 'camionnette' || model === 'fourgon' || model === 'ambulance') {
    const big = model !== 'camionnette', r = big ? 0.36 : 0.32, c = big ? 0.22 : 0.18, xr = big ? -L / 2 + 1.25 : -L / 2 + 0.9, xf = big ? L / 2 - 1.05 : L / 2 - 0.9, hb = big ? 1.12 : 0.98, hf = big ? 1.05 : 0.86;
    const xws = big ? L / 2 - 0.85 : L / 2 - 1.0;
    G.push([P, extrudeSide(lowerBody({ L, c, r, xr, xf, hf, hb, ht: hb, nose: 0.3, tail: 0.08, hood: [xws + 0.2, hb - 0.02], xb: xws, xt: -L / 2 + 0.1, htb: hb }), W, { bt: 0.1, bs: 0.06 })]);
    // caisse haute : du pare-brise à l'arrière, toit plat arrondi ; vitres seulement à la cabine
    const top = H - 0.02, xtf = xws - (big ? 0.75 : 0.85);
    G.push([P, extrudeSide(shapeOf([[-L / 2, hb - 0.02], [xws, hb - 0.02], [xtf, top], [-L / 2 + 0.06, top]]), W - 0.04, { bt: 0.12, bs: 0.06, crease: 0.9 })]);
    const g = GLASS(), zs = (W - 0.04) / 2 + 0.003;
    const win = inset([[xws - 0.15, hb + 0.08], [xtf + 0.02, top - (big ? 0.6 : 0.25)], [xtf - 0.75, top - (big ? 0.6 : 0.25)], [xtf - 0.75, hb + 0.08]], 0.02);
    G.push([g, poly(win, zs, 1)]); G.push([g, poly(win, -zs, -1)]);
    { const a = [xws + 0.02, hb + 0.02], b = [xtf + 0.05, top - 0.05], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy), nx = dy / l, ny = -dx / l, zz = W / 2 - 0.12;   // pare-brise
      G.push([g, quad([a[0] + nx * 0.015, a[1] + ny * 0.015 + 0.05, zz], [a[0] + nx * 0.015, a[1] + ny * 0.015 + 0.05, -zz], [b[0] + nx * 0.015, b[1] + ny * 0.015 - 0.05, -zz], [b[0] + nx * 0.015, b[1] + ny * 0.015 - 0.05, zz])]); }
    G.push([g, quad([-L / 2 - 0.125, hb + 0.55, W / 2 - 0.15], [-L / 2 - 0.125, hb + 0.55, 0.05], [-L / 2 - 0.125, top - 0.18, 0.05], [-L / 2 - 0.125, top - 0.18, W / 2 - 0.15])]);   // vitres des portes arrière
    G.push([g, quad([-L / 2 - 0.125, hb + 0.55, -0.05], [-L / 2 - 0.125, hb + 0.55, -W / 2 + 0.15], [-L / 2 - 0.125, top - 0.18, -W / 2 + 0.15], [-L / 2 - 0.125, top - 0.18, -0.05])]);
    G.push([TRIM(), boxG(-L / 2 - 0.13, c + 0.1, -0.012, -L / 2 - 0.115, top - 0.06, 0.012)]);   // joint des portes arrière
    [-1, 1].forEach(s => G.push([TRIM(), boxG(xtf - 1.3, hb + 0.1, s * zs - 0.006, xtf - 1.28, top - 0.15, s * zs + 0.006)]));   // porte latérale coulissante
    G.push([TRIM(), boxG(xr + 0.45, c - 0.01, -W / 2 + 0.04, xf - 0.45, c + 0.09, W / 2 - 0.04)]);
    mirrors(G, plain('#202225', 0.5), xws - 0.1, hb + 0.25, W + 0.06);
    lights(G, L / 2 + 0.06, -L / 2 - 0.13, { W, yH: hf - 0.22, yT: hb - 0.05, yP: c + 0.2, hh: 0.16, tw: 0.22 });
    [xr, xf].forEach(x => [-1, 1].forEach(s => wheel(G, x, s * (W / 2 - 0.16), r, 0.23, s)));
    [xr, xf].forEach(x => G.push([plain('#111214', 0.9), boxG(x - 0.45, c, -W / 2 + 0.15, x + 0.45, r * 1.8, W / 2 - 0.15)]));
    if (model === 'ambulance') {   // bandes et damier sobres (aucun texte ni emblème), rampe de feux bleus
      [-1, 1].forEach(s => { const z = s * (W / 2 + 0.035); G.push([paint('#1f4f9a'), boxG(-L / 2 + 0.05, hb + 0.18, z - 0.012, xws - 0.1, hb + 0.34, z + 0.012)]);
        for (let i = 0; i < 9; i++) G.push([paint(i % 2 ? '#e2b21f' : '#1f4f9a'), boxG(-L / 2 + 0.2 + i * 0.32, hb - 0.12, z - 0.012, -L / 2 + 0.52 + i * 0.32, hb + 0.08, z + 0.012)]); });
      lightbar(G, xtf - 0.25, top, 1.5, '#2f63d6'); G.push([LAMP('#2f63d6', 1.0), rbox(-L / 2 + 0.05, top - 0.02, -0.7, -L / 2 + 0.25, top + 0.12, -0.45, 0.03)]); G.push([LAMP('#2f63d6', 1.0), rbox(-L / 2 + 0.05, top - 0.02, 0.45, -L / 2 + 0.25, top + 0.12, 0.7, 0.03)]);
    }
  }
  else if (model === 'camion' || model === 'pompiers') {   // camion porteur : cabine avancée, caisse fourgon (ou équipement des pompiers), châssis, roues jumelées
    const r = 0.47, c = 0.32, xf = L / 2 - 1.1, xr = -L / 2 + 1.7, cab = 1.95, hc = H - 0.45, xc0 = L / 2 - cab;
    G.push([TRIM(), boxG(-L / 2 + 0.2, c + 0.2, -W / 2 + 0.35, L / 2 - 0.3, c + 0.45, W / 2 - 0.35)]);   // châssis
    G.push([P, extrudeSide(shapeOf([[xc0, c + 0.25], [L / 2, c + 0.25], [L / 2, 1.35], [L / 2 - 0.22, hc - 0.1], [L / 2 - 0.35, hc], [xc0, hc]]), W - 0.06, { bt: 0.12, bs: 0.08, crease: 0.9 })]);
    const g = GLASS(), zs = (W - 0.06) / 2 + 0.003;
    { const a = [L / 2 + 0.085, 1.45], b = [L / 2 - 0.13, hc - 0.18], zz = W / 2 - 0.16; G.push([g, quad([a[0], a[1], zz], [a[0], a[1], -zz], [b[0], b[1], -zz], [b[0], b[1], zz])]); }
    const wp = [[L / 2 - 0.95, 1.4], [L / 2 - 0.2, 1.4], [L / 2 - 0.36, hc - 0.2], [L / 2 - 0.95, hc - 0.2]]; G.push([g, poly(wp, zs, 1)]); G.push([g, poly(wp, -zs, -1)]);
    G.push([P === null ? TRIM() : TRIM(), rbox(L / 2 + 0.06, c + 0.25, -W / 2 + 0.05, L / 2 + 0.16, c + 0.5, W / 2 - 0.05, 0.04)]);   // pare-chocs
    lights(G, L / 2 + 0.1, -L / 2 - 0.02, { W, yH: c + 0.6, yT: c + 0.55, yP: c + 0.3, hh: 0.16, tw: 0.3 });
    mirrors(G, plain('#202225', 0.5), L / 2 - 0.1, hc - 0.9, W + 0.25);
    if (model === 'camion') {
      const boxC = teinte === 'blanc' ? '#e9e9e5' : '#dcdcd6';
      G.push([plain(boxC, 0.55), rbox(-L / 2, c + 0.45, -W / 2, xc0 - 0.12, H, W / 2, 0.06)]);
      for (let i = 1; i < 9; i++) [-1, 1].forEach(s => G.push([plain('#cfcfc9', 0.6), boxG(-L / 2 + i * (xc0 + L / 2) / 9 - 0.015, c + 0.5, s * (W / 2 + 0.005) - 0.004, -L / 2 + i * (xc0 + L / 2) / 9 + 0.015, H - 0.05, s * (W / 2 + 0.005) + 0.004)]));   // nervures
      G.push([TRIM(), boxG(-L / 2 - 0.012, c + 0.5, -0.012, -L / 2 + 0.002, H - 0.05, 0.012)]);
    } else {   // pompiers : coffres latéraux à rideaux, échelle sur le toit, bande blanche, gyrophares
      G.push([P, rbox(-L / 2, c + 0.45, -W / 2, xc0 - 0.12, H - 0.55, W / 2, 0.06)]);
      [-1, 1].forEach(s => { const z = s * (W / 2 + 0.006); for (let i = 0; i < 3; i++) G.push([plain('#b7bbbf', 0.35, 0.7), boxG(-L / 2 + 0.25 + i * 1.45, c + 0.75, z - 0.006, -L / 2 + 1.55 + i * 1.45, H - 0.85, z + 0.006)]);
        G.push([plain('#e8e6df', 0.5), boxG(-L / 2 + 0.02, c + 0.55, z - 0.008, L / 2 - 0.05, c + 0.68, z + 0.008)]); });
      const lad = plain('#c3c6c9', 0.35, 0.8); [-0.45, 0.45].forEach(z => G.push([lad, boxG(-L / 2 - 0.2, H - 0.42, z - 0.04, xc0 + 0.6, H - 0.34, z + 0.04)]));
      for (let x = -L / 2 - 0.1; x < xc0 + 0.5; x += 0.32) G.push([lad, boxG(x - 0.025, H - 0.42, -0.45, x + 0.025, H - 0.37, 0.45)]);
      G.push([plain('#3a3d41', 0.6), boxG(-L / 2 + 0.3, H - 0.55, -0.15, xc0 - 0.3, H - 0.42, 0.15)]);
      lightbar(G, L / 2 - 0.9, hc, 1.6, '#2f63d6');
    }
    wheel(G, xf, -(W / 2 - 0.2), r, 0.3, -1); wheel(G, xf, W / 2 - 0.2, r, 0.3, 1);
    wheel(G, xr, -(W / 2 - 0.2), r, 0.3, -1, true); wheel(G, xr, W / 2 - 0.2, r, 0.3, 1, true);
  }
  else if (model === 'bus') {   // autobus urbain : caisse aux angles arrondis, bandeau vitré continu, porte avant et milieu, toit technique
    const r = 0.48, c = 0.28, xf = L / 2 - 2.6, xr = -L / 2 + 3.0, base = '#e6e7e3';
    G.push([P, rbox(-L / 2, c, -W / 2, L / 2, H - 0.25, W / 2, 0.22)]);
    G.push([plain('#d9dad6', 0.5), rbox(-L / 2 + 0.3, H - 0.25, -W / 2 + 0.25, L / 2 - 0.5, H - 0.02, W / 2 - 0.25, 0.12)]);   // capot de toit (climatisation)
    G.push([paint('#2f5d74'), boxG(-L / 2 + 0.05, c + 0.06, -W / 2 - 0.004, L / 2 - 0.05, c + 0.5, W / 2 + 0.004)]);   // jupe de couleur (sobre)
    const g = GLASS();
    [-1, 1].forEach(s => { const z = s * (W / 2 + 0.006); G.push([g, boxG(-L / 2 + 0.25, 1.15, z - 0.004, L / 2 - 0.35, H - 0.45, z + 0.004)]);
      for (let x = -L / 2 + 1.4; x < L / 2 - 0.6; x += 1.35) G.push([TRIM(), boxG(x - 0.04, 1.15, z - 0.008, x + 0.04, H - 0.45, z + 0.008)]); });
    [L / 2 - 1.2, 0.2].forEach(x => G.push([g, boxG(x - 0.55, c + 0.1, W / 2 + 0.01 - 0.004, x + 0.55, H - 0.45, W / 2 + 0.014)]));   // portes (côté droit, +Z)
    G.push([g, boxG(L / 2 + 0.005, 1.0, -W / 2 + 0.12, L / 2 + 0.015, H - 0.4, W / 2 - 0.12)]);   // pare-brise
    G.push([g, boxG(-L / 2 - 0.015, 1.5, -W / 2 + 0.25, -L / 2 - 0.005, H - 0.5, W / 2 - 0.25)]);   // vitre arrière
    G.push([plain('#202225', 0.6), boxG(L / 2 + 0.005, H - 0.42, -W / 2 + 0.2, L / 2 + 0.02, H - 0.25, W / 2 - 0.2)]);   // girouette éteinte (sans texte)
    lights(G, L / 2 + 0.015, -L / 2 - 0.015, { W, yH: c + 0.45, yT: c + 0.55, yP: c + 0.2, hh: 0.14, tw: 0.3 });
    mirrors(G, plain('#202225', 0.5), L / 2 - 0.1, H - 0.8, W + 0.3);
    [xr, xf].forEach(x => [-1, 1].forEach(s => wheel(G, x, s * (W / 2 - 0.2), r, 0.3, s)));
    [xr, xf].forEach(x => G.push([plain('#111214', 0.9), boxG(x - 0.6, c, -W / 2 + 0.2, x + 0.6, r * 1.9, W / 2 - 0.2)]));
  }
  return { G, L, W, H };
}

// ---------- rendu d'une vue ----------
const SUN = [-0.42, 0.80, 0.52];
export const DIRS = { SE: 0, SW: Math.PI / 2, NW: Math.PI, NE: -Math.PI / 2, S: Math.PI / 4, W: 3 * Math.PI / 4, N: -3 * Math.PI / 4, E: -Math.PI / 4 };
let R = null, CV = null;
function renderer(w, h) {
  if (!CV) { CV = document.createElement('canvas'); R = new THREE.WebGLRenderer({ canvas: CV, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: false });
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0; R.outputColorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(R); ENV = pm.fromScene(new RoomEnvironment(R), 0.04).texture; }
  if (CV.width !== w || CV.height !== h) { CV.width = w; CV.height = h; R.setSize(w, h, false); }
  R.setClearColor(0x000000, 0); return R;
}
let CONTACT = null;
function contactTex() {   // ombre de contact (occlusion sous la caisse) : dégradé radial doux
  if (CONTACT) return CONTACT; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 8, 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,0.62)'); gr.addColorStop(0.55, 'rgba(0,0,0,0.38)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  CONTACT = new THREE.CanvasTexture(c); return CONTACT;
}
// pxm : px de l'image par mètre (axe horizontal de la caméra) ; renvoie l'image recadrée et l'ancre (centre du véhicule au sol)
export function renderView(model, teinte, dir, pxm, SS = 3) {
  renderer(8, 8); MAT.clear();
  const { G, L, W, H } = build(model, teinte), scene = new THREE.Scene(), grp = new THREE.Group();
  const byM = new Map(); G.forEach(([m, g]) => { const gg = g.index ? g.toNonIndexed() : g; if (!gg.attributes.normal) gg.computeVertexNormals(); if (gg.attributes.uv) gg.deleteAttribute('uv'); (byM.get(m) || byM.set(m, []).get(m)).push(gg); });
  for (const [m, gs] of byM) { const geo = mergeGeometries(gs, false); if (!geo) { console.warn('fusion impossible'); continue; } const me = new THREE.Mesh(geo, m); me.castShadow = true; me.receiveShadow = true; grp.add(me); }
  const hd = DIRS[dir]; grp.rotation.y = -hd; scene.add(grp);
  const cp = new THREE.Mesh(new THREE.PlaneGeometry(L + 0.7, W + 0.6), new THREE.MeshBasicMaterial({ map: contactTex(), transparent: true, depthWrite: false, color: 0x000000 }));
  cp.rotation.x = -Math.PI / 2; cp.position.y = 0.004; cp.renderOrder = 1; grp.add(cp);   // dans le repère du véhicule
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.34 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  scene.add(new THREE.HemisphereLight(0xdfe8f2, 0x8a8174, 1.0));
  const sd = new THREE.Vector3(...SUN).normalize(), sun = new THREE.DirectionalLight(0xfff3e2, 3.0); sun.position.copy(sd).multiplyScalar(40); sun.target.position.set(0, 0, 0); scene.add(sun, sun.target);
  sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 90 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  const fill = new THREE.DirectionalLight(0xe8eef7, 0.45); fill.position.set(60, 40, -10); scene.add(fill);
  const el = Math.PI / 6, dv = new THREE.Vector3(Math.cos(el) * Math.SQRT1_2, Math.sin(el), Math.cos(el) * Math.SQRT1_2);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400); cam.position.copy(dv).multiplyScalar(100); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
  const half = Math.max(L, H * 1.6, 4) * 0.62 + 1.2, sz = Math.ceil(2 * half * pxm);   // cadre carré généreux (ombre portée comprise), recadré ensuite
  cam.left = -half; cam.right = half; cam.top = half; cam.bottom = -half; cam.updateProjectionMatrix();
  const rw = sz * SS, Rr = renderer(rw, rw); Rr.render(scene, cam);
  const g2 = document.createElement('canvas'); g2.width = rw; g2.height = rw; const x2 = g2.getContext('2d'); x2.drawImage(CV, 0, 0); const A = x2.getImageData(0, 0, rw, rw).data;
  const out = new ImageData(sz, sz), O = out.data;
  for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) { let r = 0, g = 0, b = 0, a = 0;
    for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) { const k = ((y * SS + j) * rw + x * SS + i) * 4, al = A[k + 3] / 255; r += A[k] * al; g += A[k + 1] * al; b += A[k + 2] * al; a += al; }
    const k = (y * sz + x) * 4; if (a > 0) { O[k] = r / a; O[k + 1] = g / a; O[k + 2] = b / a; } O[k + 3] = Math.round(a / (SS * SS) * 255); }
  // recadrage sur l'alpha (> 3) ; ancre : projection de l'origine (centre du véhicule au sol)
  let x0 = sz, y0 = sz, x1 = -1, y1 = -1; for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) if (O[(y * sz + x) * 4 + 3] > 3) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const p = new THREE.Vector3(0, 0, 0).applyMatrix4(cam.matrixWorldInverse), ax = (p.x - cam.left) * pxm, ay = (cam.top - p.y) * pxm;
  const w = x1 - x0 + 1, h = y1 - y0 + 1, fc = document.createElement('canvas'); fc.width = w; fc.height = h; fc.getContext('2d').putImageData(out, -x0, -y0);
  // silhouette du véhicule seul (sans ombre) : boîte opaque utile pour le jeu (sélection, audit) — alpha ≥ 0,85 hors ombre
  grp.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  return { png: fc.toDataURL('image/png'), w, h, ax: +(ax - x0).toFixed(1), ay: +(ay - y0).toFixed(1), L, W, H };
}
