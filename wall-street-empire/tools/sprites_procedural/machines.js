// Machines agricoles rendues en 3D procédurale (module chargé dans Chromium par render_machines.js). Responsable Agriculture visible.
// Même repère, même caméra (orthographique, azimut 45°, élévation 30° : losange 2:1), même soleil et même tone mapping que les véhicules (vehicules.js) et les bâtiments (lib3d.js).
// Repère du modèle : X = longueur (avant vers +X), Y = hauteur (sol en 0), Z = largeur. Mètres réels. Cap h : 0 = SE (+X), π/2 = SW, π = NW, −π/2 = NE.
// Modèles : tracteur seul, tracteur + charrue réversible (labour), tracteur + semoir à disques (semis), moissonneuse-batteuse (coupe, rabatteur, trémie, vis de vidange
// repliée), tracteur + benne à grain pleine (reçoit le grain de la moissonneuse), tracteur + pulvérisateur (rampes dépliées). Aucun texte, aucun logo, aucune marque :
// teintes unies sobres (rouge brique pour les tracteurs, vert profond pour la moissonneuse, gris-bleu pour les outils).
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const MODELES = {
  tracteur: { dim: [4.4, 2.4, 3.0] }, labour: { dim: [8.6, 2.6, 3.0] }, semoir: { dim: [7.4, 4.0, 3.0] },
  moissonneuse: { dim: [9.6, 6.6, 3.9] }, benne: { dim: [9.6, 2.7, 3.0] }, pulve: { dim: [8.0, 12.4, 3.0] },
};
const C = { tr: '#8c2a1f', trL: '#a3392a', mo: '#2f4a2c', moL: '#d9d2bd', jante: '#8f8a7e', outil: '#4d5f70', benne: '#5a6b4a', grain: '#d8b04a', cuve: '#e6e4dc' };

// ---------- matériaux ----------
let ENV = null; const MAT = new Map();
const mat = (k, f) => MAT.get(k) || (MAT.set(k, f()), MAT.get(k));
const paint = c => mat('p' + c, () => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0.25, roughness: 0.42, clearcoat: 0.6, clearcoatRoughness: 0.15, envMap: ENV, envMapIntensity: 0.5 }));
const plain = (c, r = 0.7, m = 0) => mat('m' + c + r + m, () => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, envMap: ENV, envMapIntensity: 0.4, side: THREE.DoubleSide }));
const GLASS = () => mat('glass', () => new THREE.MeshPhysicalMaterial({ color: '#1a2630', metalness: 0.1, roughness: 0.1, clearcoat: 0.5, envMap: ENV, envMapIntensity: 0.5, transparent: true, opacity: 0.82, side: THREE.DoubleSide }));
const LAMP = (c, e) => mat('l' + c + e, () => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: e, roughness: 0.2, envMap: ENV, side: THREE.DoubleSide }));
const DARK = () => plain('#24262a', 0.6, 0.2), TIRE = () => plain('#1b1c1e', 0.9), RIM = () => plain('#c7c3b8', 0.35, 0.6), STEEL = () => plain('#a9adb1', 0.3, 0.85);

// ---------- géométries ----------
function extr(shape, width, bt = 0.05) {
  let g = new THREE.ExtrudeGeometry(shape, { depth: Math.max(0.01, width - 2 * bt), bevelEnabled: bt > 0, bevelThickness: bt, bevelSize: bt * 0.8, bevelSegments: 3, curveSegments: 10 });
  g.translate(0, 0, -(width - 2 * bt) / 2); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g, 1e-4); return toCreasedNormals(g, 0.8);
}
const boxG = (x0, y0, z0, x1, y1, z1) => { const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return g; };
function rbox(x0, y0, z0, x1, y1, z1, r = 0.06) {
  const s = new THREE.Shape(), a = Math.min(r, (x1 - x0) / 2.2, (y1 - y0) / 2.2); s.moveTo(x0 + a, y0); s.lineTo(x1 - a, y0); s.quadraticCurveTo(x1, y0, x1, y0 + a); s.lineTo(x1, y1 - a); s.quadraticCurveTo(x1, y1, x1 - a, y1); s.lineTo(x0 + a, y1); s.quadraticCurveTo(x0, y1, x0, y1 - a); s.lineTo(x0, y0 + a); s.quadraticCurveTo(x0, y0, x0 + a, y0);
  const g = extr(s, z1 - z0, Math.min(r, (z1 - z0) / 2.2)); g.translate(0, 0, (z0 + z1) / 2); return g;
}
const prof = pts => { const s = new THREE.Shape(); pts.forEach((p, i) => i ? s.lineTo(p[0], p[1]) : s.moveTo(p[0], p[1])); s.closePath(); return s; };
function cylZ(x, y, z, r, w, seg = 20) { const g = new THREE.CylinderGeometry(r, r, w, seg); g.rotateX(Math.PI / 2); g.translate(x, y, z); return g; }
function cylX(x0, x1, y, z, r, seg = 16) { const g = new THREE.CylinderGeometry(r, r, Math.abs(x1 - x0), seg); g.rotateZ(Math.PI / 2); g.translate((x0 + x1) / 2, y, z); return g; }
function cylY(x, y0, y1, z, r, seg = 12) { const g = new THREE.CylinderGeometry(r, r, y1 - y0, seg); g.translate(x, (y0 + y1) / 2, z); return g; }
function tube(a, b, r, seg = 10) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), seg); g.translate(0, d.length() / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())); g.translate(A.x, A.y, A.z); return g; }
// roue agricole : pneu à crampons (chevrons), jante teintée, moyeu ; side = ±1 côté extérieur
function wheel(G, x, z, r, w, side, rimCol) {
  const ad = (m, g) => G.push([m, g]);
  const t = new THREE.TorusGeometry(r - w * 0.3, w * 0.38, 10, 30); t.translate(x, r, z); ad(TIRE(), t); ad(TIRE(), cylZ(x, r, z, r * 0.93, w * 0.92, 30));
  const nL = Math.round(r * 26); for (let k = 0; k < nL; k++) { const a = k / nL * Math.PI * 2; [-1, 1].forEach(sd => { const g = boxG(-0.045 + sd * 0.035, r * 0.96 - 0.03, sd > 0 ? 0 : -w * 0.47, 0.045 + sd * 0.035, r * 0.96 + 0.05, sd > 0 ? w * 0.47 : 0); g.rotateZ(a); g.translate(x, r, z); G.push([TIRE(), g]); }); }   // crampons en chevrons
  ad(paint(rimCol || C.moL), cylZ(x, r, z + side * (w * 0.47), r * 0.62, 0.03, 24)); ad(DARK(), cylZ(x, r, z + side * (w * 0.49), r * 0.22, 0.04, 16));
  for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2; ad(STEEL(), cylZ(x + Math.cos(a) * r * 0.32, r + Math.sin(a) * r * 0.32, z + side * (w * 0.5), 0.025, 0.03, 8)); }
}
// cabine vitrée : montants teintés, vitres sur 4 faces, toit débordant, gyrophare
function cab(G, x0, x1, y0, y1, w, col) {
  const P = paint(col), gl = GLASS(), z = w / 2, pl = 0.07;
  [[x0, -z], [x0, z], [x1, -z], [x1, z]].forEach(q => G.push([DARK(), boxG(q[0] - pl, y0, q[1] - pl, q[0] + pl, y1, q[1] + pl)]));
  G.push([gl, boxG(x0 + 0.02, y0 + 0.05, -z + 0.02, x1 - 0.02, y1 - 0.05, z - 0.02)]);
  G.push([P, rbox(x0 - 0.12, y1, -z - 0.12, x1 + 0.16, y1 + 0.16, z + 0.12, 0.06)]); G.push([plain('#e9e6dc', 0.5), rbox(x0 - 0.05, y1 + 0.16, -z + 0.05, x1 + 0.05, y1 + 0.22, z - 0.05, 0.04)]);
  G.push([LAMP('#f29a1c', 0.9), cylY(x0 + 0.2, y1 + 0.22, y1 + 0.36, -z + 0.25, 0.08)]);
  G.push([LAMP('#f6f1df', 0.6), rbox(x1 + 0.1, y1 - 0.02, -z + 0.15, x1 + 0.18, y1 + 0.1, -z + 0.45, 0.02)]); G.push([LAMP('#f6f1df', 0.6), rbox(x1 + 0.1, y1 - 0.02, z - 0.45, x1 + 0.18, y1 + 0.1, z - 0.15, 0.02)]);
}
// tracteur : avant vers +X, essieu arrière en x = xa ; renvoie le point d'attelage arrière
function tractor(G, xa = 0) {
  const P = paint(C.tr), PL = paint(C.trL);
  G.push([DARK(), boxG(xa - 0.5, 0.55, -0.42, xa + 2.7, 0.95, 0.42)]);   // châssis
  G.push([P, extr(prof([[xa + 0.85, 0.9], [xa + 2.95, 0.9], [xa + 3.05, 1.05], [xa + 3.05, 1.55], [xa + 2.85, 1.78], [xa + 0.85, 1.85]]), 1.02, 0.08)]);   // capot
  G.push([DARK(), rbox(xa + 3.02, 0.98, -0.42, xa + 3.1, 1.6, 0.42, 0.03)]); for (let i = 0; i < 5; i++) G.push([STEEL(), boxG(xa + 3.08, 1.04 + i * 0.11, -0.36, xa + 3.11, 1.08 + i * 0.11, 0.36)]);   // calandre
  [-1, 1].forEach(s => { G.push([LAMP('#f6f1df', 0.7), rbox(xa + 3.0, 1.42, s * 0.3 - 0.08, xa + 3.1, 1.52, s * 0.3 + 0.08, 0.02)]); G.push([DARK(), boxG(xa + 1.2, 1.0, s * 0.52 - 0.02, xa + 2.7, 1.7, s * 0.52 + 0.01)]); });
  G.push([DARK(), cylY(xa + 1.75, 1.8, 3.05, 0.36, 0.06)]); G.push([STEEL(), cylY(xa + 1.75, 3.05, 3.12, 0.36, 0.075)]);   // échappement
  cab(G, xa - 0.85, xa + 0.65, 1.55, 2.85, 1.5, C.tr);
  G.push([P, boxG(xa - 0.95, 1.2, -0.8, xa + 0.75, 1.58, 0.8)]);   // plancher de cabine
  [-1, 1].forEach(s => { const f = new THREE.CylinderGeometry(1.0, 1.0, 0.62, 24, 1, true, Math.PI * 0.05, Math.PI * 0.9); f.rotateX(Math.PI / 2); f.rotateZ(Math.PI / 2); f.translate(xa, 0.9, s * 0.98); G.push([P, f]); });   // ailes arrière
  [-1, 1].forEach(s => wheel(G, xa, s * 0.98, 0.88, 0.58, s, C.jante));
  [-1, 1].forEach(s => wheel(G, xa + 2.55, s * 0.86, 0.52, 0.38, s, C.jante));
  [-1, 1].forEach(s => { const f = new THREE.CylinderGeometry(0.6, 0.6, 0.42, 18, 1, true, Math.PI * 0.15, Math.PI * 0.7); f.rotateX(Math.PI / 2); f.rotateZ(Math.PI / 2); f.translate(xa + 2.55, 0.62, s * 0.86); G.push([PL, f]); });
  G.push([DARK(), boxG(xa - 1.35, 0.55, -0.35, xa - 0.6, 0.75, 0.35)]); [-1, 1].forEach(s => G.push([STEEL(), tube([xa - 0.7, 0.8, s * 0.3], [xa - 1.45, 0.55, s * 0.45], 0.05)]));   // relevage trois points
  return xa - 1.45;
}
// ---------- assemblage ----------
export function build(model) {
  const G = [];
  if (model === 'tracteur') tractor(G, -0.8);
  else if (model === 'labour') {   // charrue réversible 5 corps en position de travail, décalée à droite (vers −Z) derrière le tracteur
    const h = tractor(G, 1.4), O = paint(C.outil);
    G.push([O, tube([h, 0.75, 0], [h - 0.8, 0.9, 0], 0.09)]);
    const a = [h - 0.8, 0.9, 0], b = [h - 4.6, 0.9, -1.55]; G.push([O, tube(a, b, 0.1)]); G.push([O, boxG(h - 1.1, 0.75, -0.25, h - 0.5, 1.25, 0.25)]);   // tête et age
    for (let i = 0; i < 5; i++) { const t = 0.15 + i * 0.19, x = a[0] + (b[0] - a[0]) * t, z = a[2] + (b[2] - a[2]) * t;
      G.push([O, boxG(x - 0.06, 0.25, z - 0.06, x + 0.06, 0.9, z + 0.06)]);   // étançon
      const m = new THREE.CylinderGeometry(0.42, 0.42, 0.5, 14, 1, true, 0, Math.PI * 0.55); m.rotateZ(Math.PI * 0.08); m.rotateY(-0.6); m.translate(x + 0.05, 0.38, z - 0.18); G.push([STEEL(), m]);   // versoir poli
      G.push([STEEL(), boxG(x + 0.1, 0.05, z - 0.25, x + 0.45, 0.12, z + 0.05)]); }   // soc
    wheel(G, b[0] - 0.2, b[2] + 0.1, 0.38, 0.22, -1, C.jante);
    for (let i = 0; i < 5; i++) { const t = 0.2 + i * 0.19, x = a[0] + (b[0] - a[0]) * t, z = a[2] + (b[2] - a[2]) * t; G.push([plain('#5a4430', 0.95), rbox(x - 0.35, 0, z - 0.55, x + 0.2, 0.12, z - 0.15, 0.05)]); }   // mottes retournées
  }
  else if (model === 'semoir') {   // semoir à disques 4 m : trémie, rang de disques, traceur
    const h = tractor(G, 1.6), O = paint(C.outil), w = 4.0;
    G.push([O, boxG(h - 0.6, 0.55, -0.12, h + 0.05, 0.75, 0.12)]); G.push([DARK(), boxG(h - 2.1, 0.45, -w / 2, h - 0.5, 0.65, w / 2)]);
    G.push([O, extr(prof([[h - 2.0, 0.9], [h - 0.65, 0.9], [h - 0.5, 1.95], [h - 2.15, 1.95]]), w - 0.1, 0.06)]); G.push([plain('#3a3d40', 0.5), rbox(h - 2.2, 1.95, -w / 2 + 0.05, h - 0.45, 2.05, w / 2 - 0.05, 0.03)]);   // trémie et bâche
    for (let i = 0; i < 16; i++) { const z = -w / 2 + 0.15 + i * (w - 0.3) / 15; G.push([STEEL(), cylZ(h - 1.4, 0.28, z, 0.28, 0.03, 16)]); G.push([DARK(), boxG(h - 1.5, 0.3, z - 0.02, h - 0.9, 0.62, z + 0.02)]); }
    [-1, 1].forEach(s => wheel(G, h - 1.0, s * (w / 2 + 0.15), 0.42, 0.25, s, C.jante));
    G.push([O, tube([h - 1.3, 0.6, w / 2], [h - 1.6, 0.2, w / 2 + 1.1], 0.04)]); G.push([STEEL(), cylZ(h - 1.6, 0.2, w / 2 + 1.1, 0.18, 0.03)]);   // traceur
  }
  else if (model === 'benne') {   // tracteur + benne à grain (deux essieux), pleine
    const h = tractor(G, 2.2), B = paint(C.benne), x1 = h - 0.7, x0 = x1 - 4.4, w = 2.5;
    G.push([DARK(), tube([h, 0.7, 0], [x1, 0.75, 0], 0.08)]); G.push([DARK(), boxG(x0 + 0.2, 0.75, -0.5, x1, 0.95, 0.5)]);
    G.push([B, rbox(x0, 0.95, -w / 2, x1, 2.35, w / 2, 0.05)]); G.push([plain('#3c3a34', 0.9), boxG(x0 + 0.08, 2.0, -w / 2 + 0.08, x1 - 0.08, 2.36, w / 2 - 0.08)]);
    for (let i = 1; i < 5; i++) [-1, 1].forEach(s => G.push([B, boxG(x0 + i * 0.88 - 0.04, 1.0, s * (w / 2 + 0.02) - 0.02, x0 + i * 0.88 + 0.04, 2.33, s * (w / 2 + 0.02) + 0.02)]));   // raidisseurs
    const gm = new THREE.SphereGeometry(1, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2); gm.scale((x1 - x0) / 2 - 0.12, 0.55, w / 2 - 0.12); gm.translate((x0 + x1) / 2, 2.2, 0); G.push([plain(C.grain, 0.95), gm]);   // tas de grain
    [x0 + 1.4, x0 + 2.5].forEach(x => [-1, 1].forEach(s => wheel(G, x, s * 1.05, 0.62, 0.42, s, C.jante)));
  }
  else if (model === 'pulve') {   // tracteur + pulvérisateur traîné : cuve, rampes dépliées de 12 m
    const h = tractor(G, 1.8), O = paint(C.outil), x = h - 2.0;
    G.push([DARK(), tube([h, 0.7, 0], [x + 1.4, 0.8, 0], 0.07)]); G.push([DARK(), boxG(x - 1.4, 0.6, -0.5, x + 1.4, 0.85, 0.5)]);
    const tk = new THREE.CylinderGeometry(0.75, 0.75, 2.6, 24); tk.rotateZ(Math.PI / 2); tk.scale(1, 0.9, 1.1); tk.translate(x, 1.6, 0); G.push([plain(C.cuve, 0.4), tk]);
    [-1, 1].forEach(s => wheel(G, x, s * 0.95, 0.6, 0.32, s, C.jante));
    G.push([O, boxG(x - 1.55, 0.9, -0.6, x - 1.35, 2.0, 0.6)]);
    [-1, 1].forEach(s => { G.push([O, tube([x - 1.45, 1.1, s * 0.5], [x - 1.45, 1.1, s * 6.2], 0.06)]); G.push([O, tube([x - 1.45, 1.75, s * 0.5], [x - 1.45, 1.15, s * 4.5], 0.035)]);
      for (let i = 1; i <= 11; i++) G.push([DARK(), boxG(x - 1.48, 0.95, s * (0.5 * i + 0.3) - 0.02, x - 1.42, 1.1, s * (0.5 * i + 0.3) + 0.02)]); });
  }
  else if (model === 'moissonneuse') {   // moissonneuse-batteuse : coupe de 6 m, rabatteur, convoyeur, caisse, trémie, vis repliée, broyeur
    const P = paint(C.mo), PL = paint(C.moL), gr = plain(C.grain, 0.95);
    G.push([P, extr(prof([[-3.9, 0.95], [1.3, 0.95], [1.3, 3.0], [0.9, 3.15], [-3.4, 3.15], [-3.9, 2.6]]), 2.7, 0.1)]);   // caisse
    [-1, 1].forEach(s => { G.push([PL, boxG(-3.6, 1.15, s * 1.36 - 0.01, 0.9, 1.45, s * 1.36 + 0.01)]); for (let i = 0; i < 6; i++) G.push([DARK(), boxG(-3.4 + i * 0.55, 2.1, s * 1.36 - 0.012, -3.1 + i * 0.55, 2.7, s * 1.36 + 0.012)]); });   // bande claire, grilles d'aération
    G.push([PL, extr(prof([[-2.3, 3.1], [0.9, 3.1], [1.1, 3.75], [-2.5, 3.75]]), 2.5, 0.06)]);   // trémie à grain
    G.push([gr, boxG(-2.2, 3.7, -1.1, 0.95, 3.78, 1.1)]);
    cab(G, 1.25, 2.55, 2.3, 3.75, 1.75, C.mo); G.push([P, boxG(1.15, 1.9, -0.95, 2.65, 2.3, 0.95)]);
    G.push([P, extr(prof([[1.3, 1.25], [1.3, 2.05], [3.2, 1.05], [3.2, 0.45]]), 1.25, 0.06)]);   // convoyeur
    const hx = 3.1; G.push([P, extr(prof([[hx, 0.12], [hx + 1.35, 0.12], [hx + 1.55, 0.3], [hx + 0.35, 0.42], [hx + 0.1, 1.15], [hx, 1.15]]), 6.4, 0.05)]);   // coupe (auge)
    G.push([STEEL(), boxG(hx + 1.3, 0.1, -3.15, hx + 1.62, 0.16, 3.15)]);   // barre de coupe
    for (let i = 0; i < 26; i++) { const z = -3.1 + i * 0.248; G.push([STEEL(), extr(prof([[hx + 1.5, 0.1], [hx + 1.82, 0.13], [hx + 1.5, 0.19]]), 0.06, 0.005)]); G[G.length - 1][1].translate(0, 0, z); }   // doigts
    [-1, 1].forEach(s => G.push([P, extr(prof([[hx, 0.12], [hx + 1.9, 0.12], [hx + 0.2, 1.2], [hx, 1.2]]), 0.08, 0.02)])) ; G[G.length - 1][1].translate(0, 0, 3.17); G[G.length - 2][1].translate(0, 0, -3.17);   // diviseurs
    G.push([DARK(), cylZ(hx + 0.6, 0.55, 0, 0.28, 6.0, 16)]); for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; G.push([STEEL(), boxG(-0.02, -0.02, -2.95, 0.02, 0.02, 2.95)]); G[G.length - 1][1].translate(hx + 0.6 + Math.cos(a) * 0.29, 0.55 + Math.sin(a) * 0.29, 0); }   // vis d'alimentation
    const rx = hx + 1.05, ry = 1.45, rr = 0.62; G.push([DARK(), cylZ(rx, ry, 0, 0.07, 6.2, 10)]);   // rabatteur
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; G.push([PL, cylZ(rx + Math.cos(a) * rr, ry + Math.sin(a) * rr, 0, 0.035, 6.1, 8)]); [-2.9, -0.95, 0.95, 2.9].forEach(z => G.push([PL, tube([rx, ry, z], [rx + Math.cos(a) * rr, ry + Math.sin(a) * rr, z], 0.025, 6)])); }
    [-1, 1].forEach(s => G.push([P, tube([1.8, 2.6, s * 1.1], [rx, ry + 0.05, s * 3.0], 0.06)]));   // bras du rabatteur
    [-1, 1].forEach(s => wheel(G, 0.45, s * 1.55, 0.9, 0.72, s, C.jante));
    [-1, 1].forEach(s => wheel(G, -3.05, s * 1.15, 0.55, 0.42, s, C.jante));
    G.push([DARK(), boxG(-4.25, 0.95, -1.2, -3.85, 2.0, 1.2)]);   // broyeur de paille
    G.push([PL, tube([0.4, 3.55, 1.25], [-3.6, 3.95, 1.4], 0.17)]); G.push([PL, tube([-3.6, 3.95, 1.4], [-4.1, 3.6, 1.4], 0.14)]);   // vis de vidange repliée
    G.push([DARK(), cylY(-0.6, 3.15, 4.0, -0.9, 0.08)]); G.push([P, rbox(-3.2, 3.15, -1.0, -2.4, 3.55, 1.0, 0.05)]);   // échappement, capot moteur
    G.push([DARK(), boxG(1.15, 0.4, 1.05, 1.25, 2.3, 1.2)]); for (let i = 0; i < 6; i++) G.push([DARK(), boxG(1.1, 0.5 + i * 0.3, 1.05, 1.3, 0.54 + i * 0.3, 1.22)]);   // échelle
  }
  return G;
}

// ---------- rendu d'une vue (identique aux véhicules : vehicules.js renderView) ----------
const SUN = [-0.42, 0.80, 0.52];
export const DIRS = { SE: 0, SW: Math.PI / 2, NW: Math.PI, NE: -Math.PI / 2 };
let R = null, CV = null;
function renderer(w, h) {
  if (!CV) { CV = document.createElement('canvas'); R = new THREE.WebGLRenderer({ canvas: CV, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: false });
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0; R.outputColorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(R); ENV = pm.fromScene(new RoomEnvironment(R), 0.04).texture; }
  if (CV.width !== w || CV.height !== h) { CV.width = w; CV.height = h; R.setSize(w, h, false); }
  R.setClearColor(0x000000, 0); return R;
}
export function renderView(model, dir, pxm, SS = 3) {
  renderer(8, 8); MAT.clear();
  const G = build(model), [L, W, H] = MODELES[model].dim, scene = new THREE.Scene(), grp = new THREE.Group();
  const byM = new Map(); G.forEach(([m, g]) => { const gg = g.index ? g.toNonIndexed() : g; if (gg.attributes.uv) gg.deleteAttribute('uv'); gg.deleteAttribute('normal'); gg.computeVertexNormals(); (byM.get(m) || byM.set(m, []).get(m)).push(gg); });
  for (const [m, gs] of byM) { const geo = mergeGeometries(gs, false); if (!geo) continue; const me = new THREE.Mesh(geo, m); me.castShadow = true; me.receiveShadow = true; grp.add(me); }
  grp.rotation.y = -DIRS[dir]; scene.add(grp);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.36 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  scene.add(new THREE.HemisphereLight(0xdfe8f2, 0x8a8174, 1.0));
  const sd = new THREE.Vector3(...SUN).normalize(), sun = new THREE.DirectionalLight(0xfff3e2, 3.0); sun.position.copy(sd).multiplyScalar(40); scene.add(sun, sun.target);
  sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 90 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  const fill = new THREE.DirectionalLight(0xe8eef7, 0.45); fill.position.set(60, 40, -10); scene.add(fill);
  const el = Math.PI / 6, dv = new THREE.Vector3(Math.cos(el) * Math.SQRT1_2, Math.sin(el), Math.cos(el) * Math.SQRT1_2);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400); cam.position.copy(dv).multiplyScalar(100); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
  const half = Math.max(L, W, H * 1.6, 4) * 0.62 + 1.2, sz = Math.ceil(2 * half * pxm);
  cam.left = -half; cam.right = half; cam.top = half; cam.bottom = -half; cam.updateProjectionMatrix();
  const rw = sz * SS, Rr = renderer(rw, rw); Rr.render(scene, cam);
  const g2 = document.createElement('canvas'); g2.width = rw; g2.height = rw; const x2 = g2.getContext('2d'); x2.drawImage(CV, 0, 0); const A = x2.getImageData(0, 0, rw, rw).data;
  const out = new ImageData(sz, sz), O = out.data;
  for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) { let r = 0, g = 0, b = 0, a = 0;
    for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) { const k = ((y * SS + j) * rw + x * SS + i) * 4, al = A[k + 3] / 255; r += A[k] * al; g += A[k + 1] * al; b += A[k + 2] * al; a += al; }
    const k = (y * sz + x) * 4; if (a > 0) { O[k] = r / a; O[k + 1] = g / a; O[k + 2] = b / a; } O[k + 3] = Math.round(a / (SS * SS) * 255); }
  let x0 = sz, y0 = sz, x1 = -1, y1 = -1; for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) if (O[(y * sz + x) * 4 + 3] > 3) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const p = new THREE.Vector3(0, 0, 0).applyMatrix4(cam.matrixWorldInverse), ax = (p.x - cam.left) * pxm, ay = (cam.top - p.y) * pxm;
  const w = x1 - x0 + 1, h = y1 - y0 + 1, fc = document.createElement('canvas'); fc.width = w; fc.height = h; fc.getContext('2d').putImageData(out, -x0, -y0);
  grp.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  return { png: fc.toDataURL('image/png'), w, h, ax: +(ax - x0).toFixed(1), ay: +(ay - y0).toFixed(1), L, W, H };
}
