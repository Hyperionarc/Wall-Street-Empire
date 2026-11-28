// Abords du Mall central : passants (clients, familles, retraités, étudiants), commerçants en tablier, étals du marché, terrasses de café,
// jardinières et arbres d'alignement, rendus en 3D procédurale (Three.js, même lumière et même projection 2:1 que lib3d.js) et assemblés en UN atlas.
// Unité : mètre. Repère : X = axe x de la grille (vers le bas-droit de l'écran), Z = axe y (vers le bas-gauche), Y = hauteur. Origine = point au sol (ancre).
// Personnages : vue « F » = de face, marche vers +X (bas-droit de l'écran) ; vue « B » = de dos, marche vers −X (haut-gauche). Le jeu obtient
// les deux autres sens (+Y, −Y) par miroir horizontal (le miroir de l'écran échange les axes x et y de la grille). Aucun texte, aucune marque.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, M, mat, tree } from './lib3d.js';

const hexc = c => new THREE.Color(c);
const std = (c, r = 0.85, m = 0) => M.plain(c, r, m);

// ---------- assembleur minimal (maillages fusionnés par matériau) ----------
class P {
  constructor() { this.parts = new Map(); }
  add(m, g) { const k = m.uuid; if (!this.parts.has(k)) this.parts.set(k, { m, g: [] }); const q = g.index ? g.toNonIndexed() : g; if (!q.attributes.uv) q.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 2), 2)); this.parts.get(k).g.push(q); return this; }
  // segment arrondi (capsule) entre a et b, rayons ra (en a) et rb (en b)
  limb(m, a, b, ra, rb, seg = 10) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length();
    const g = new THREE.CylinderGeometry(rb == null ? ra : rb, ra, L, seg, 1); g.translate(0, L / 2, 0);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); g.applyQuaternion(q); g.translate(A.x, A.y, A.z); this.add(m, g);
    this.ball(m, a, ra, seg); this.ball(m, b, rb == null ? ra : rb, seg); return this;
  }
  ball(m, c, r, seg = 10, s = [1, 1, 1]) { const g = new THREE.SphereGeometry(r, seg, Math.max(6, seg * 0.7 | 0)); g.scale(...s); g.translate(...c); return this.add(m, g); }
  box(m, x0, y0, z0, x1, y1, z1, rotY = 0) { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); if (rotY) g.rotateY(rotY); return this.add(m, g); }
  cyl(m, x, y0, z, r, h, seg = 14, r2) { const g = new THREE.CylinderGeometry(r2 == null ? r : r2, r, h, seg); g.translate(x, y0 + h / 2, z); return this.add(m, g); }
  geo(m, g) { return this.add(m, g); }
  build(scene) { for (const { m, g } of this.parts.values()) { const geo = mergeGeometries(g, false); const me = new THREE.Mesh(geo, m); me.castShadow = true; me.receiveShadow = true; scene.add(me); } }
}

// ---------- personnages ----------
// palette sobre (aucun fluo) : manteaux de laine, vestes, jeans, cuir ; peaux et cheveux variés
const SKIN = ['#e9c6a8', '#d9a885', '#b98361', '#8a5b3e', '#f0d2b8'];
const HAIR = { brun: '#3a2a20', chatain: '#6a4a32', blond: '#b8945e', noir: '#1e1b1a', blanc: '#d8d3ca', gris: '#8e8a84', roux: '#8c4a2c' };
// kind : silhouette ; c : manteau / veste ; p : pantalon ; s : chaussures ; long : manteau long ; hair : coupe ; acc : accessoires
export const PEOPLE = {
  homme_manteau:   { c: '#2f3a4f', p: '#55585e', s: '#2a2624', long: 1, hair: ['court', 'brun'], skin: 0, h: 1.80 },
  femme_manteau:   { c: '#a8835a', p: '#2d3444', s: '#3b2a22', long: 1, hair: ['chignon', 'chatain'], skin: 1, h: 1.68, acc: ['sac_main'] },
  homme_veste:     { c: '#7a6a52', p: '#3d4d66', s: '#4a3a2e', hair: ['court', 'noir'], skin: 3, h: 1.78 },
  femme_veste:     { c: '#6b2e36', p: '#2a2b30', s: '#1f1d1c', hair: ['long', 'blond'], skin: 4, h: 1.66, jupe: '#2a2b30', acc: ['sac_epaule'] },
  retraite:        { c: '#6d6f70', p: '#4b4d50', s: '#2c2a28', long: 1, hair: ['court', 'blanc'], skin: 0, h: 1.72, acc: ['casquette'], dos: 0.06 },
  retraitee:       { c: '#4e5d52', p: '#5a5c60', s: '#3a302a', long: 1, hair: ['carre', 'gris'], skin: 4, h: 1.60, acc: ['sac_main'], dos: 0.04 },
  etudiant:        { c: '#5d6247', p: '#3a4660', s: '#d8d4cc', hair: ['court', 'chatain'], skin: 2, h: 1.80, acc: ['sac_dos'] },
  etudiante:       { c: '#4c5f78', p: '#26272b', s: '#e2ded6', hair: ['queue', 'roux'], skin: 1, h: 1.65, acc: ['sac_dos'] },
  enfant:          { c: '#8a4a3e', p: '#3d4d66', s: '#4a3a2e', hair: ['court', 'blond'], skin: 1, h: 1.22 },
  parent_poussette:{ c: '#3e5446', p: '#2d3444', s: '#2a2624', long: 1, hair: ['queue', 'brun'], skin: 2, h: 1.68, acc: ['poussette'] },
  vendeur:         { c: '#e6e1d6', p: '#3f4044', s: '#2a2624', hair: ['court', 'brun'], skin: 2, h: 1.78, acc: ['tablier'], tab: '#4d5a3f' },
  vendeuse:        { c: '#8f6f5a', p: '#2f3136', s: '#2a2624', hair: ['chignon', 'noir'], skin: 3, h: 1.66, acc: ['tablier'], tab: '#6e4b36' },
};
const BAGS = ['#b89a6a', '#ece8df', '#3a3f46', '#7d5a44'];   // sacs de courses : kraft, papier blanc, toile sombre, cuir (jamais d'inscription)

// pose : 'debout' | 'pasA' | 'pasB' (jambe gauche puis droite en avant) ; sacs : nombre de sacs de courses portés (0, 1, 2)
function person(G, key, pose, sacs, seed) {
  const o = PEOPLE[key], k = o.h / 1.75, R = rng(seed || 7);
  const skin = std(SKIN[o.skin % SKIN.length], 0.7), coat = std(o.c, 0.9), pant = std(o.p, 0.9), shoe = std(o.s, 0.55), hair = std(HAIR[o.hair[1]], 0.8);
  const sw = pose === 'pasA' ? 1 : pose === 'pasB' ? -1 : 0, leg = 0.42 * sw, arm = 0.36 * sw;
  const hipY = 0.92 * k, hipZ = 0.095 * k, footY = 0.07 * k, legL = hipY - footY - 0.02 * k, lean = o.dos || 0;
  // jambes (pivot à la hanche, balancier dans le plan x-y), chaussures
  [[1, leg], [-1, -leg]].forEach(([sd, a]) => {
    const z = hipZ * sd, knee = [Math.sin(a) * legL * 0.5, hipY - Math.cos(a) * legL * 0.5, z], ank = [Math.sin(a) * legL + (a < 0 ? -0.03 : 0.03) * Math.abs(sw), hipY - Math.cos(a) * legL, z];
    G.limb(pant, [0, hipY, z], knee, 0.078 * k, 0.066 * k); G.limb(pant, knee, ank, 0.066 * k, 0.052 * k);
    const sh = new THREE.CapsuleGeometry(0.045 * k, 0.15 * k, 4, 10); sh.rotateZ(Math.PI / 2); sh.scale(1, 0.8, 1.05); sh.translate(0.05 * k, 0, 0); sh.rotateZ(a * 0.35); sh.translate(ank[0], Math.max(0.036 * k, ank[1] - 0.03 * k), z); G.geo(shoe, sh);
  });
  // jupe éventuelle (au-dessus des jambes)
  if (o.jupe) { const g = new THREE.CylinderGeometry(0.17 * k, 0.24 * k, 0.4 * k, 18); g.scale(0.82, 1, 1); g.translate(0, hipY - 0.12 * k, 0); G.geo(std(o.jupe, 0.9), g); }
  // buste : manteau long (jusqu'aux genoux) ou veste (jusqu'aux hanches) ; épaules arrondies, col
  const y0 = o.long ? 0.5 * k : 0.84 * k, y1 = 1.43 * k, bt = new THREE.CylinderGeometry(0.2 * k, o.long ? 0.25 * k : 0.2 * k, y1 - y0, 22);
  bt.scale(0.66, 1, 1); bt.translate(lean * 0.5, (y0 + y1) / 2, 0); bt.rotateZ(-lean); G.geo(coat, bt);
  G.ball(coat, [lean * 1.4, y1 - 0.01 * k, 0], 0.2 * k, 18, [0.66, 0.42, 1.07]);
  if (o.long) G.box(std(o.c, 0.9), 0.12 * k, 0.55 * k, -0.01 * k, 0.175 * k, 1.38 * k, 0.012 * k);   // boutonnage (relief discret)
  // cou, tête, cheveux
  const hx = lean * 2.2, hy = 1.58 * k;
  G.cyl(skin, hx, y1 - 0.03 * k, 0, 0.052 * k, 0.12 * k, 10);
  G.ball(skin, [hx + 0.01, hy, 0], 0.104 * k, 16, [1.0, 1.15, 0.92]);
  G.ball(skin, [hx + 0.1 * k, hy - 0.005 * k, 0], 0.022 * k, 8);   // nez
  // cheveux : calotte décalée vers l'arrière, un peu plus grande que la tête (le visage dépasse devant ; de dos on voit les cheveux, pas la peau)
  const hs = o.hair[0], cs = hs === 'court' ? 1.0 : 1.12, cap = (o.acc || []).includes('casquette'); G.ball(hair, [hx - 0.028 * k, hy + (cap ? -0.005 : hs === 'court' ? 0.035 : 0.018) * k, 0], (cap ? 0.106 : 0.112) * k, 16, [1.0, cs, 1.0]);
  if (hs === 'long') G.box(hair, hx - 0.11 * k, hy - 0.3 * k, -0.1 * k, hx - 0.02 * k, hy + 0.06 * k, 0.1 * k);
  if (hs === 'carre') G.box(hair, hx - 0.1 * k, hy - 0.14 * k, -0.11 * k, hx + 0.02 * k, hy + 0.06 * k, 0.11 * k);
  if (hs === 'chignon') G.ball(hair, [hx - 0.1 * k, hy + 0.06 * k, 0], 0.055 * k, 10);
  if (hs === 'queue') G.limb(hair, [hx - 0.1 * k, hy + 0.03 * k, 0], [hx - 0.16 * k, hy - 0.16 * k, 0], 0.035 * k, 0.022 * k, 8);
  if ((o.acc || []).includes('casquette')) { G.ball(std('#4a4c4f', 0.9), [hx - 0.02 * k, hy + 0.07 * k, 0], 0.118 * k, 14, [1.05, 0.5, 1.0]); G.box(std('#4a4c4f', 0.9), hx + 0.05 * k, hy + 0.055 * k, -0.08 * k, hx + 0.16 * k, hy + 0.07 * k, 0.08 * k); }
  // bras : balancier opposé aux jambes ; mains ; sacs
  const shY = 1.37 * k, shZ = 0.2 * k, armL = 0.6 * k, push = (o.acc || []).includes('poussette');
  const hands = [];
  [[1, -arm], [-1, arm]].forEach(([sd, a]) => {
    const z = shZ * sd, ang = a;
    const hd = push ? [0.42 * k, 0.98 * k, z * 0.85] : [lean * 1.4 + Math.sin(ang) * armL * 0.98, shY - Math.cos(ang) * armL * 0.98, z * 1.06];
    const elb = push ? [0.2 * k, 1.15 * k, z * 0.95] : [lean * 1.4 + Math.sin(ang) * armL * 0.5, shY - Math.cos(ang) * armL * 0.5, z * 1.04];
    G.limb(coat, [lean * 1.4, shY, z], elb, 0.06 * k, 0.052 * k); G.limb(coat, elb, hd, 0.052 * k, 0.045 * k); G.ball(skin, hd, 0.043 * k, 10); hands.push(hd);
  });
  const acc = o.acc || [];
  if (acc.includes('tablier')) { const tb = std(o.tab, 0.9); G.box(tb, 0.115 * k, 0.6 * k, -0.15 * k, 0.15 * k, 1.32 * k, 0.15 * k); G.box(tb, 0.1 * k, 1.3 * k, -0.08 * k, 0.15 * k, 1.42 * k, 0.08 * k); }
  if (acc.includes('sac_dos')) { const bp = std(R() < 0.5 ? '#3b4048' : '#5a4a3a', 0.8); G.box(bp, -0.27 * k, 0.95 * k, -0.15 * k, -0.11 * k, 1.36 * k, 0.15 * k); }
  if (acc.includes('sac_epaule')) { const bp = std('#3a2c26', 0.6); G.box(bp, -0.06 * k, 0.86 * k, 0.21 * k, 0.12 * k, 1.04 * k, 0.27 * k); G.limb(bp, [-0.02 * k, 1.04 * k, 0.24 * k], [0, 1.4 * k, 0.17 * k], 0.008, 0.008, 5); }
  if (acc.includes('sac_main') && !sacs) { const hd = hands[0], bp = std('#4a3426', 0.55); G.box(bp, hd[0] - 0.11 * k, hd[1] - 0.24 * k, hd[2] - 0.04 * k, hd[0] + 0.11 * k, hd[1] - 0.06 * k, hd[2] + 0.05 * k); }
  if (sacs && !push) for (let i = 0; i < sacs; i++) { const hd = hands[i], bc = std(BAGS[(seed + i) % BAGS.length], 0.9);
    G.box(bc, hd[0] - 0.12 * k, hd[1] - 0.42 * k, hd[2] - 0.06 * k, hd[0] + 0.12 * k, hd[1] - 0.08 * k, hd[2] + 0.06 * k);
    G.limb(std('#5c4a36', 0.8), [hd[0] - 0.07 * k, hd[1] - 0.08 * k, hd[2]], [hd[0], hd[1], hd[2]], 0.008, 0.008, 5); }
  if (push) stroller(G, 0.45 * k + 0.02, seed);
}
function stroller(G, x0, seed) {   // poussette : nacelle sombre, capote, châssis et quatre roues
  const fr = std('#3b3e42', 0.4, 0.5), body = std(['#4a5560', '#5d4a44', '#3f4a42'][seed % 3], 0.85), wh = std('#1e1f21', 0.6);
  G.limb(fr, [x0, 0.98, 0.17], [x0 + 0.18, 0.55, 0.17], 0.012, 0.012, 6); G.limb(fr, [x0, 0.98, -0.17], [x0 + 0.18, 0.55, -0.17], 0.012, 0.012, 6); G.limb(fr, [x0, 0.98, -0.17], [x0, 0.98, 0.17], 0.014, 0.014, 6);
  const nb = new THREE.CylinderGeometry(0.2, 0.17, 0.62, 18, 1); nb.rotateZ(Math.PI / 2); nb.scale(1, 0.7, 1); nb.translate(x0 + 0.47, 0.52, 0); G.geo(body, nb);
  const cap = new THREE.SphereGeometry(0.21, 16, 8, 0, Math.PI, 0, Math.PI / 2); cap.rotateY(Math.PI / 2); cap.scale(1.0, 1.1, 1); cap.translate(x0 + 0.3, 0.6, 0); G.geo(body, cap);
  [[x0 + 0.2, 0.17], [x0 + 0.2, -0.17], [x0 + 0.74, 0.17], [x0 + 0.74, -0.17]].forEach(([x, z]) => { const g = new THREE.CylinderGeometry(0.065, 0.065, 0.035, 16); g.rotateX(Math.PI / 2); g.translate(x, 0.065, z); G.geo(wh, g); G.limb(fr, [x, 0.09, z], [x0 + 0.47, 0.4, z * 0.9], 0.01, 0.01, 5); });
}

// ---------- mobilier et marché ----------
const AWN = [['#efe8d8', '#6f8a6a'], ['#efe8d8', '#b06a4e'], ['#efe8d8', '#5d7088'], ['#efe8d8', '#b8955a']];   // toiles rayées : écru et sauge, terre cuite, bleu ardoise, ocre
const PRODUCE = ['#a83a2e', '#d8892c', '#7a9a3c', '#c9b56a', '#5d7a34', '#8e2f3b', '#e0c27a', '#b0603a'];   // pommes, oranges, salades, pains, poireaux, raisin, citrons, potirons
function stall(G, face, seed) {   // étal en bois 2,6 × 1,4 m (front vers +Z si face = 'L', vers +X si face = 'R'), caisses de produits, toile rayée en pente vers le client
  const R = rng(seed * 31 + 5), wood = M.wood('#8a6a4a'), dark = std('#5b4a3a', 0.8), [ca, cb] = AWN[seed % AWN.length];
  const T = (x, y, z) => face === 'L' ? [x, y, z] : [z, y, x];   // face R : échange x et z (le front regarde +X)
  const bx = (x0, y0, z0, x1, y1, z1, m) => { const a = T(x0, y0, z0), b = T(x1, y1, z1); G.box(m, Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.min(a[2], b[2]), Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.max(a[2], b[2])); };
  const W = 2.6, D = 1.4, x0 = -W / 2, x1 = W / 2, z0 = -D / 2, z1 = D / 2;
  bx(x0, 0, z1 - 0.9, x1, 0.82, z1, wood); bx(x0 - 0.03, 0.82, z1 - 0.95, x1 + 0.03, 0.88, z1 + 0.05, dark);   // comptoir
  // caisses inclinées de produits (couleurs naturelles), deux rangées
  for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) { const cx = x0 + 0.27 + i * 0.52, cz = z1 - 0.25 - j * 0.42, y = 0.88 + j * 0.12, c = PRODUCE[Math.floor(R() * PRODUCE.length)];
    bx(cx - 0.23, y, cz - 0.17, cx + 0.23, y + 0.12, cz + 0.17, M.wood('#a5865e'));
    for (let a = 0; a < 6; a++) for (let b = 0; b < 4; b++) { const p = T(cx - 0.18 + a * 0.072, y + 0.13, cz - 0.12 + b * 0.08); G.ball(std(c, 0.7), p, 0.045, 7); } }
  // montants et toile rayée (bandes perpendiculaires au front)
  [[x0 + 0.05, z0 + 0.05], [x1 - 0.05, z0 + 0.05], [x0 + 0.05, z1 - 0.02], [x1 - 0.05, z1 - 0.02]].forEach(([x, z]) => { const a = T(x, 0, z); G.cyl(dark, a[0], 0, a[2], 0.035, z < 0 ? 2.45 : 2.2, 8); });
  const nS = 8; for (let s = 0; s < nS; s++) { const xa = x0 - 0.12 + s * (W + 0.24) / nS, xb = xa + (W + 0.24) / nS, m = std(s % 2 ? cb : ca, 0.95);
    const g = new THREE.BufferGeometry(), p = [T(xa, 2.45, z0 - 0.05), T(xb, 2.45, z0 - 0.05), T(xb, 2.12, z1 + 0.35), T(xa, 2.12, z1 + 0.35)];
    g.setAttribute('position', new THREE.Float32BufferAttribute([p[0], p[1], p[2], p[0], p[2], p[3]].flat(), 3)); g.computeVertexNormals(); G.geo(m, g);
    const v = [T(xa, 2.12, z1 + 0.35), T(xb, 2.12, z1 + 0.35), T(xb, 1.92, z1 + 0.37), T(xa, 1.92, z1 + 0.37)], g2 = new THREE.BufferGeometry();   // lambrequin
    g2.setAttribute('position', new THREE.Float32BufferAttribute([v[0], v[1], v[2], v[0], v[2], v[3]].flat(), 3)); g2.computeVertexNormals(); G.geo(m, g2); }
  // cagettes empilées au pied, sur le côté
  bx(x1 + 0.1, 0, z0 + 0.1, x1 + 0.55, 0.3, z0 + 0.5, M.wood('#9b7b55')); bx(x1 + 0.12, 0.3, z0 + 0.12, x1 + 0.53, 0.58, z0 + 0.48, M.wood('#a5865e'));
}
function cafe(G, seed) {   // terrasse de café : parasol carré toile écru ou vert sombre, table ronde, trois chaises bistrot
  const pole = std('#4a4d50', 0.5, 0.5), top = std('#d8d4cb', 0.45, 0.3), chair = std(seed % 2 ? '#3d4a44' : '#5b4636', 0.7), cloth = std(seed % 2 ? '#8a6f55' : '#3f5446', 0.9);
  G.cyl(pole, 0, 0, 0, 0.05, 0.72, 10); G.cyl(top, 0, 0.72, 0, 0.42, 0.04, 20); G.cyl(pole, 0, 0, 0, 0.3, 0.03, 16);
  [[0.62, 0.15], [-0.45, 0.5], [-0.3, -0.58]].forEach(([x, z]) => { G.cyl(chair, x, 0.44, z, 0.2, 0.04, 14); [[0.12, 0.12], [-0.12, 0.12], [0.12, -0.12], [-0.12, -0.12]].forEach(([a, b]) => G.limb(chair, [x + a, 0, z + b], [x + a * 0.9, 0.44, z + b * 0.9], 0.012, 0.012, 5));
    const d = Math.hypot(x, z), ux = x / d, uz = z / d; G.box(chair, x + ux * 0.17 - 0.16 * Math.abs(uz), 0.46, z + uz * 0.17 - 0.16 * Math.abs(ux), x + ux * 0.2 + 0.16 * Math.abs(uz), 0.86, z + uz * 0.2 + 0.16 * Math.abs(ux)); });
  G.cyl(pole, 0, 0.74, 0, 0.03, 1.75, 8);
  const g = new THREE.ConeGeometry(1.45, 0.5, 4, 1, true); g.rotateY(Math.PI / 4); g.translate(0, 2.55, 0); G.geo(cloth, g);
  const v = new THREE.CylinderGeometry(1.45, 1.45, 0.16, 4, 1, true); v.rotateY(Math.PI / 4); v.translate(0, 2.22, 0); G.geo(cloth, v);
}
function planter(G, seed, grate) {   // jardinière de pierre 1,6 × 1,6 m (ou fosse à grille de fonte au ras du sol) et arbre d'alignement (tilleul / platane)
  const st = M.stone('#cfc6b4'), cap = std('#e3dccd', 0.8);
  if (grate) { G.box(std('#3c3f42', 0.45, 0.6), -0.75, 0, -0.75, 0.75, 0.05, 0.75); G.box(std('#4a3b2c', 1), -0.55, 0.01, -0.55, 0.55, 0.055, 0.55); }
  else { G.box(st, -0.8, 0, -0.8, 0.8, 0.55, 0.8); G.box(cap, -0.86, 0.55, -0.86, 0.86, 0.62, 0.86); G.box(std('#4a3b2c', 1), -0.72, 0.55, -0.72, 0.72, 0.6, 0.72);
    for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28; G.ball(M.leaf ? std('#56733c', 0.95) : std('#56733c'), [Math.cos(a) * 0.5, 0.66, Math.sin(a) * 0.5], 0.16, 8, [1, 0.6, 1]); } }
  return grate ? 0.05 : 0.6;
}
function lamp(G) { const m = std('#3a3e42', 0.45, 0.6); G.cyl(m, 0, 0, 0, 0.09, 0.3, 10); G.cyl(m, 0, 0.3, 0, 0.05, 3.6, 8, 0.035); G.box(m, -0.05, 3.85, -0.05, 0.45, 3.9, 0.05); G.cyl(std('#f2ead8', 0.3), 0.42, 3.62, 0, 0.11, 0.25, 12, 0.06); }
function bench(G, face) { const w = M.wood('#8a6a4a'), f = std('#3d4247', 0.5, 0.4); if (face === 'L') { G.box(w, -0.9, 0.42, -0.22, 0.9, 0.48, 0.22); G.box(w, -0.9, 0.5, -0.24, 0.9, 0.85, -0.2); [-0.75, 0.75].forEach(x => G.box(f, x - 0.04, 0, -0.2, x + 0.04, 0.42, 0.2)); } else { G.box(w, -0.22, 0.42, -0.9, 0.22, 0.48, 0.9); G.box(w, -0.24, 0.5, -0.9, -0.2, 0.85, 0.9); [-0.75, 0.75].forEach(z => G.box(f, -0.2, 0, z - 0.04, 0.2, 0.42, z + 0.04)); } }

// ---------- catalogue des cellules de l'atlas ----------
export function catalogue() {
  const L = [];
  const walkers = ['homme_manteau', 'femme_manteau', 'homme_veste', 'femme_veste', 'retraite', 'retraitee', 'etudiant', 'etudiante'];
  walkers.forEach((k, i) => [0, 2].forEach(sacs => ['F', 'B'].forEach(v => ['debout', 'pasA', 'pasB'].forEach(p => L.push({ n: `p_${k}${sacs ? '_sacs' : ''}_${v}_${p}`, t: 'p', k, sacs: sacs ? (i % 3 === 0 ? 1 : 2) : 0, v, p, seed: i + 1 })))));
  ['enfant', 'parent_poussette'].forEach((k, i) => ['F', 'B'].forEach(v => ['debout', 'pasA', 'pasB'].forEach(p => L.push({ n: `p_${k}_${v}_${p}`, t: 'p', k, sacs: 0, v, p, seed: 20 + i }))));
  ['vendeur', 'vendeuse'].forEach((k, i) => ['F', 'B'].forEach(v => L.push({ n: `p_${k}_${v}_debout`, t: 'p', k, sacs: 0, v, p: 'debout', seed: 30 + i })));
  for (let s = 0; s < 4; s++) ['L', 'R'].forEach(f => L.push({ n: `etal_${s}_${f}`, t: 'etal', f, seed: s }));
  [0, 1].forEach(s => L.push({ n: `cafe_${s}`, t: 'cafe', seed: s }));
  [0, 1, 2].forEach(s => L.push({ n: `arbre_bac_${s}`, t: 'arbre', seed: s, grate: 0 }));
  [0, 1, 2].forEach(s => L.push({ n: `arbre_fosse_${s}`, t: 'arbre', seed: s + 5, grate: 1 }));
  L.push({ n: 'lampadaire', t: 'lamp' }); ['L', 'R'].forEach(f => L.push({ n: `banc_${f}`, t: 'banc', f }));
  return L;
}
function buildCell(c) {
  const G = new P(), extra = [];
  if (c.t === 'p') { person(G, c.k, c.p, c.sacs, c.seed); if (c.v === 'B') { /* vue de dos : le personnage regarde vers −X */ for (const pt of G.parts.values()) pt.g.forEach(g => g.rotateY(Math.PI)); } }
  else if (c.t === 'etal') stall(G, c.f, c.seed);
  else if (c.t === 'cafe') cafe(G, c.seed);
  else if (c.t === 'arbre') { const y = planter(G, c.seed, c.grate); extra.push({ tree: 1, y, seed: c.seed }); }
  else if (c.t === 'lamp') lamp(G);
  else if (c.t === 'banc') bench(G, c.f);
  return { G, extra };
}
// arbre d'alignement : réutilise l'arbre de lib3d (houppier de sphères déformées, verts désaturés) posé sur la jardinière
function addTree(scene, y, seed) {
  const B = { parts: new Map(), add(m, g) { const k = m.uuid; if (!this.parts.has(k)) this.parts.set(k, { m, g: [] }); const q = g.index ? g.toNonIndexed() : g; if (!q.attributes.uv) q.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 2), 2)); this.parts.get(k).g.push(q); return this; },
    cyl(m, x, y0, z, r, h, seg = 10, o = {}) { const g = new THREE.CylinderGeometry(o.r2 != null ? o.r2 : r, r, h, seg); g.translate(x, y0 + h / 2, z); return this.add(m, g); } };
  tree(B, 0, 0, 1.15 + 0.1 * (seed % 3), seed + 3);
  for (const { m, g } of B.parts.values()) { const geo = mergeGeometries(g, false); geo.translate(0, y, 0); const me = new THREE.Mesh(geo, m); me.castShadow = true; me.receiveShadow = true; scene.add(me); }
}

// ---------- rendu d'une cellule (cadrage sur la boîte englobante, ppm fixe) ----------
const EL = Math.PI / 6, DIR = new THREE.Vector3(Math.cos(EL) * Math.SQRT1_2, Math.sin(EL), Math.cos(EL) * Math.SQRT1_2);
function renderCell(c, ppm, R, SS) {
  const scene = new THREE.Scene(), { G, extra } = buildCell(c); G.build(scene); extra.forEach(e => { if (e.tree) addTree(scene, e.y, e.seed); });
  const sunDir = new THREE.Vector3(-0.42, 0.80, 0.52).normalize();
  scene.add(new THREE.HemisphereLight(0xdfe8f2, 0x8a8174, 1.05));
  const sun = new THREE.DirectionalLight(0xfff3e2, 2.9); sun.position.copy(sunDir).multiplyScalar(40); sun.target.position.set(0, 0, 0); scene.add(sun, sun.target);
  sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 100 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; sun.shadow.radius = 2;
  const fill = new THREE.DirectionalLight(0xe8eef7, 0.5); fill.position.set(30, 20, -6); scene.add(fill);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400); cam.position.copy(DIR).multiplyScalar(150); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
  const toCam = p => p.clone().applyMatrix4(cam.matrixWorldInverse);
  const bb = new THREE.Box3().setFromObject(scene); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const x of [bb.min.x, bb.max.x]) for (const y of [bb.min.y, bb.max.y]) for (const z of [bb.min.z, bb.max.z]) { const q = toCam(new THREE.Vector3(x, y, z)); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
  const mg = 2 / ppm; x0 -= mg; x1 += mg; y0 -= mg; y1 += mg;
  const W = Math.ceil((x1 - x0) * ppm), H = Math.ceil((y1 - y0) * ppm); cam.left = x0; cam.right = x0 + W / ppm; cam.top = y1; cam.bottom = y1 - H / ppm; cam.updateProjectionMatrix();
  R.setSize(W * SS, H * SS, false); R.setClearColor(0x000000, 0); R.render(scene, cam);
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(R.domElement, 0, 0, W * SS, H * SS, 0, 0, W, H);
  const o = toCam(new THREE.Vector3(0, 0, 0)); scene.traverse(m => { if (m.geometry) m.geometry.dispose(); });
  return { cv, W, H, ax: +((o.x - x0) * ppm).toFixed(1), ay: +((y1 - o.y) * ppm).toFixed(1) };
}
// atlas : rangées de hauteur variable, 2 px d'écart ; renvoie le PNG et la table { nom: [x, y, w, h, ancre x, ancre y] } ; ppm = px de l'atlas par mètre
export async function atlas(opts = {}) {
  const ppm = opts.ppm || 50, SS = 3, list = catalogue().filter(c => !opts.only || opts.only.includes(c.n));
  const cv0 = document.createElement('canvas'), R = new THREE.WebGLRenderer({ canvas: cv0, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: false });
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0; R.outputColorSpace = THREE.SRGBColorSpace;
  const cells = list.map(c => Object.assign({ c }, renderCell(c, c.t === 'p' ? ppm : ppm * 0.72, R, SS)));
  const AW = 1024; let x = 0, y = 0, rh = 0; const pos = {};
  cells.sort((a, b) => b.H - a.H).forEach(e => { if (x + e.W > AW) { x = 0; y += rh + 2; rh = 0; } e.x = x; e.y = y; x += e.W + 2; rh = Math.max(rh, e.H); });
  const AH = y + rh, out = document.createElement('canvas'); out.width = AW; out.height = AH; const g = out.getContext('2d');
  cells.forEach(e => { g.drawImage(e.cv, e.x, e.y); pos[e.c.n] = [e.x, e.y, e.W, e.H, e.ax, e.ay]; });
  R.dispose(); return { png: out.toDataURL('image/png'), w: AW, h: AH, pos, ppm: { p: ppm, o: ppm * 0.72 } };
}
export { mat };
