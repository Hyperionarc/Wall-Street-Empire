// Chantier naval HD (docs/journal/chantier_naval_hd.md) : rendu 3D procédural du chantier (3 × 3 cases), de son portique Goliath, de son ponton d'armement,
// des coques à chaque étape de construction (cargo, pétrolier, yacht, voilier) et du décor de la zone du chantier.
// Repère (lib3d.js) : X = axe x de la grille, vers l'eau (le rivage est à X = 30 m) ; Z = axe y de la grille ; Y = hauteur ; 1 case = 10 m.
// Orientation de référence : la mer à l'est (+X), comme les deux emplacements de la zone du chantier ; le jeu retourne l'image pour une mer au sud (+y).
// Aucun texte, aucune marque. Jaune des engins : ocre industriel (teinte ≤ 45°, compté comme teinte de terre par l'audit de la charte).
import * as THREE from 'three';
import { M, mat, rng, fence } from './lib3d.js';

// ---------- textures propres au chantier ----------
const TX = new Map();
function tex(key, w, h, draw, m) {
  if (TX.has(key)) return TX.get(key); const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData.m = m || 1; TX.set(key, t); return t;
}
function grain(g, w, h, amp, seed, size = 1) { const R = rng(seed), d = g.getImageData(0, 0, w, h), a = d.data; for (let y = 0; y < h; y += size) for (let x = 0; x < w; x += size) { const v = (R() - 0.5) * amp; for (let j = 0; j < size && y + j < h; j++) for (let i = 0; i < size && x + i < w; i++) { const k = ((y + j) * w + x + i) * 4; a[k] += v; a[k + 1] += v; a[k + 2] += v; } } g.putImageData(d, 0, 0); }
const OCRE = '#d39b2c', OCRE_D = '#a8781f', STEEL = '#6f767d', PRIMER = '#9a5640', PRIMER_G = '#8f938f', NAVY = '#2f3f56';
const Mx = {
  bardage: c => mat('bard' + c, { map: tex('bard' + c, 128, 128, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, 'rgba(255,255,255,.16)'); gr.addColorStop(0.45, 'rgba(255,255,255,0)'); gr.addColorStop(0.55, 'rgba(0,0,0,.12)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x, 0, 16, h); } grain(g, w, h, 6, 3); }, 2), roughness: 0.6, metalness: 0.2 }),
  tole: c => mat('tole' + c, { map: tex('tole' + c, 128, 128, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); grain(g, w, h, 14, 5); g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 1.5; for (let y = 0; y < h; y += 43) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } }, 3), roughness: 0.75, metalness: 0.15 }),
  conc: () => mat('beton_cn', { map: tex('beton_cn', 256, 256, (g, w, h) => { g.fillStyle = '#b9b5ac'; g.fillRect(0, 0, w, h); grain(g, w, h, 16, 7); grain(g, w, h, 8, 8, 4); }, 4), roughness: 0.95 }),
  wet: () => WET2.on ? mat('beton_immerge_v2', { color: '#506a74', roughness: 0.92 }) : mat('beton_mouille', { map: tex('beton_mouille', 256, 256, (g, w, h) => { g.fillStyle = '#6f6c63'; g.fillRect(0, 0, w, h); grain(g, w, h, 18, 9); g.fillStyle = 'rgba(70,90,60,.35)'; for (let i = 0; i < 40; i++) g.fillRect((i * 53) % w, (i * 97) % h, 30, 6); }, 4), roughness: 0.5 }),
  wood: c => M.wood(c || '#8a6a4a'),
};
const WET2 = { on: false, tl: false, t3: false };   // chantier_naval_v2 : pied du quai immergé sans les barres de la texture mouillée d'origine
const P = (c, r = 0.8, m = 0) => M.plain(c, r, m);
// pavé orienté entre deux points du plan YZ (membrure, montant incliné) : largeur w le long de X, épaisseur t
function segYZ(B, m, x, y1, z1, y2, z2, w, t) { const L = Math.hypot(y2 - y1, z2 - z1); if (L < 1e-3) return; const g = new THREE.BoxGeometry(w, L, t); g.rotateX(Math.atan2(z2 - z1, y2 - y1)); g.translate(x, (y1 + y2) / 2, (z1 + z2) / 2); B.add(m, g); }
function segXY(B, m, z, x1, y1, x2, y2, w, t) { const L = Math.hypot(x2 - x1, y2 - y1); if (L < 1e-3) return; const g = new THREE.BoxGeometry(L, t, w); g.rotateZ(Math.atan2(y2 - y1, x2 - x1)); g.translate((x1 + x2) / 2, (y1 + y2) / 2, z); B.add(m, g); }
function seg3(B, m, a, b, r) { const v = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = v.length(); if (L < 1e-3) return; const g = new THREE.CylinderGeometry(r, r, L, 5); g.translate(0, L / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize())); g.translate(a[0], a[1], a[2]); B.add(m, g); }
const SHADOW = new THREE.ShadowMaterial({ opacity: 0.34 }); SHADOW.userData.uvMode = 'own';
function shadowPlane(B, x0, z0, x1, z1, y = 0.005) { const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, y, (z0 + z1) / 2); B.add(SHADOW, g, true); }
// ouvrier de chantier (≈ 1,75 m) : casque blanc, gilet orange, pantalon bleu de travail
function worker(B, x, z, k = 0, y = 0) {
  const sk = P(['#d6a982', '#b98962', '#e2b996'][k % 3], 0.7), vest = P(k % 2 ? '#e07a2a' : '#d8b02c', 0.7), pant = P('#2e3d57', 0.85), hat = P('#f1f0ea', 0.5);
  B.box(pant, x - 0.17, y, z - 0.1, x - 0.03, y + 0.86, z + 0.1); B.box(pant, x + 0.03, y, z - 0.1, x + 0.17, y + 0.86, z + 0.1); B.box(pant, x - 0.18, y + 0.8, z - 0.12, x + 0.18, y + 1.0, z + 0.12);
  B.box(vest, x - 0.21, y + 0.98, z - 0.13, x + 0.21, y + 1.48, z + 0.13); B.box(vest, x - 0.29, y + 0.95, z - 0.07, x - 0.21, y + 1.45, z + 0.07); B.box(vest, x + 0.21, y + 0.95, z - 0.07, x + 0.29, y + 1.45, z + 0.07);
  B.box(P('#e9e6dc', 0.6), x - 0.215, y + 1.18, z - 0.135, x + 0.215, y + 1.23, z + 0.135);   // bande réfléchissante
  const hd = new THREE.SphereGeometry(0.115, 10, 8); hd.translate(x, y + 1.62, z); B.add(sk, hd); const h = new THREE.SphereGeometry(0.135, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.5); h.translate(x, y + 1.66, z); B.add(hat, h); B.cyl(hat, x, y + 1.65, z, 0.16, 0.02, 12);
}
// conteneur d'atelier (20 pieds : 6 × 2,4 × 2,6 m) le long de X ou de Z
function container(B, x, z, axis, col, y = 0) {
  const rib = tex('rib', 64, 64, (g, w, h) => { for (let i = 0; i < w; i++) { const v = 0.84 + 0.16 * Math.cos(i / w * Math.PI * 4); g.fillStyle = `rgb(${255 * v | 0},${255 * v | 0},${255 * v | 0})`; g.fillRect(i, 0, 1, h); } }, 0.6);
  const m = mat('cont_cn' + col, { color: col, map: rib, roughness: 0.7, metalness: 0.1 }), L = 6, Wd = 2.4, H = 2.6;
  if (axis === 'x') B.box(m, x, y, z, x + L, y + H, z + Wd); else B.box(m, x, y, z, x + Wd, y + H, z + L);
  const f = P(new THREE.Color(col).multiplyScalar(0.8).getStyle(), 0.6);
  if (axis === 'x') { B.box(f, x - 0.02, y + H - 0.12, z - 0.02, x + L + 0.02, y + H, z + Wd + 0.02); B.box(f, x + L - 0.08, y, z - 0.02, x + L + 0.02, y + H, z + Wd + 0.02); }
  else { B.box(f, x - 0.02, y + H - 0.12, z - 0.02, x + Wd + 0.02, y + H, z + L + 0.02); B.box(f, x - 0.02, y, z + L - 0.08, x + Wd + 0.02, y + H, z + L + 0.02); }
}
function plates(B, x, z, n, w = 2.2, l = 6, y = 0) {   // pile de tôles d'acier sur madriers (bords rouillés)
  const wd = Mx.wood('#6e5843'); [0.4, l / 2, l - 0.4].forEach(a => B.box(wd, x + a - 0.12, y, z - 0.1, x + a + 0.12, y + 0.18, z + w + 0.1));
  for (let i = 0; i < n; i++) { const yy = y + 0.18 + i * 0.07, dx = (i % 3) * 0.04; B.box(i % 4 === 3 ? P('#7a5a46', 0.85, 0.2) : Mx.tole('#5f6468'), x + dx, yy, z + dx * 0.5, x + l + dx, yy + 0.06, z + w + dx * 0.5); }
}
function profiles(B, x, z, n, l = 7, y = 0) {   // botte de profilés (cornières, plats à boudin) sur chevalets
  const wd = Mx.wood('#6e5843'); [0.6, l - 0.6].forEach(a => B.box(wd, x + a - 0.12, y, z - 0.1, x + a + 0.12, y + 0.3, z + 1.3));
  for (let r = 0; r < 3; r++) for (let i = 0; i < n; i++) { const zz = z + i * 0.22, yy = y + 0.3 + r * 0.16; B.box(P(r === 2 && i % 2 ? '#8a5a44' : '#5b6167', 0.7, 0.3), x, yy, zz, x + l, yy + 0.04, zz + 0.16); B.box(P('#5b6167', 0.7, 0.3), x, yy, zz, x + l, yy + 0.14, zz + 0.04); }
}
function lampMast(B, x, z, h = 16) {   // mât d'éclairage de chantier (projecteurs)
  const m = P('#9aa1a6', 0.45, 0.5); B.cyl(m, x, 0, z, 0.22, h, 8, { r2: 0.12 }); B.box(P('#5e6469', 0.6, 0.3), x - 0.9, h - 0.3, z - 0.2, x + 0.9, h, z + 0.2);
  [-0.6, 0, 0.6].forEach(d => B.box(P('#e9e4d0', 0.4), x + d - 0.22, h - 0.75, z - 0.25, x + d + 0.22, h - 0.3, z + 0.18));
}
function signPanel(B, x, z, face = 'z') {   // panneau de sécurité sans texte : triangle d'avertissement jaune liseré noir sur poteau
  const post = P('#7c8288', 0.5, 0.4); B.box(post, x - 0.04, 0, z - 0.04, x + 0.04, 1.9, z + 0.04);
  const tri = (m, s, dz) => { const g = new THREE.BufferGeometry(); const pts = face === 'z' ? [[x - s, 1.45, z + dz], [x + s, 1.45, z + dz], [x, 1.45 + s * 1.7, z + dz]] : [[x + dz, 1.45, z + s], [x + dz, 1.45, z - s], [x + dz, 1.45 + s * 1.7, z]]; g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flat(), 3)); g.computeVertexNormals(); B.add(m, g); };
  tri(P('#1f2226', 0.6), 0.34, 0.05); tri(P('#e2b12c', 0.6), 0.27, 0.07);
}
function meshFence(B, x0, z0, x1, z1, h = 2.0) {   // clôture de chantier : poteaux galvanisés, panneaux de treillis soudé (semi-transparents), lisses
  const post = P('#a4abb0', 0.45, 0.5), L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(L / 2.5)), mesh = mat('treillis', { color: '#9ea6ab', roughness: 0.5, metalness: 0.4, transparent: true, opacity: 0.38 });
  for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, z = z0 + (z1 - z0) * i / n; B.box(post, x - 0.05, 0, z - 0.05, x + 0.05, h, z + 0.05); }
  const ax = Math.abs(x1 - x0) > Math.abs(z1 - z0); if (ax) { B.box(mesh, Math.min(x0, x1), 0.08, z0 - 0.015, Math.max(x0, x1), h - 0.05, z0 + 0.015, { ns: true }); [0.1, h - 0.06].forEach(y => B.box(post, Math.min(x0, x1), y, z0 - 0.03, Math.max(x0, x1), y + 0.05, z0 + 0.03)); }
  else { B.box(mesh, x0 - 0.015, 0.08, Math.min(z0, z1), x0 + 0.015, h - 0.05, Math.max(z0, z1), { ns: true }); [0.1, h - 0.06].forEach(y => B.box(post, x0 - 0.03, y, Math.min(z0, z1), x0 + 0.03, y + 0.05, Math.max(z0, z1))); }
}
function bollard(B, x, z) { const m = P('#2f3336', 0.5, 0.5); B.cyl(m, x, 0, z, 0.2, 0.45, 10, { r2: 0.16 }); B.cyl(m, x, 0.45, z, 0.25, 0.1, 10); }
// sol du chantier : dalles de béton, joints, taches, cheminements piétons et zones de sécurité peints (aucun texte)
function yardGroundTex() {
  return tex('sol_chantier', 1024, 1024, (g, w, h) => {
    const s = w / 30, X = v => v * s;   // 1 m = s px ; canevas : x ↔ X, y ↔ Z
    g.fillStyle = '#aaa69c'; g.fillRect(0, 0, w, h); const R = rng(17);
    for (let y = 0; y < 30; y += 6) for (let x = 0; x < 30; x += 6) { g.fillStyle = `rgba(${R() < 0.5 ? '255,255,250' : '90,88,80'},${0.03 + R() * 0.05})`; g.fillRect(X(x), X(y), X(6), X(6)); }
    grain(g, w, h, 16, 21); grain(g, w, h, 7, 22, 6);
    g.strokeStyle = 'rgba(70,68,62,.45)'; g.lineWidth = 2; for (let v = 0; v <= 30; v += 6) { g.beginPath(); g.moveTo(X(v), 0); g.lineTo(X(v), h); g.stroke(); g.beginPath(); g.moveTo(0, X(v)); g.lineTo(w, X(v)); g.stroke(); }
    for (let i = 0; i < 46; i++) { const x = R() * w, y = R() * h, r = 8 + R() * 40; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${R() < 0.4 ? '120,72,40' : '50,48,44'},${0.18 + R() * 0.15})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, r, r * (0.4 + R() * 0.6), R() * 3, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(222,178,52,.9)'; [[7.2, 12.0, 22.4, 0.12], [7.2, 27.75, 22.4, 0.12], [7.2, 13.1, 22.4, 0.06], [7.2, 26.95, 22.4, 0.06]].forEach(([x, z, l, t]) => g.fillRect(X(x), X(z), X(l), X(t)));   // bandes jaunes le long des voies du portique
    g.fillStyle = 'rgba(80,140,95,.55)'; g.fillRect(X(0.6), X(28.2), X(28.6), X(1.1));   // cheminement piéton (vert)
    g.fillStyle = 'rgba(240,238,230,.8)'; for (let x = 1; x < 29; x += 1.6) g.fillRect(X(x), X(28.2), X(0.12), X(1.1));
    g.save(); g.beginPath(); g.rect(X(23.2), X(0.6), X(6), X(11)); g.clip(); g.strokeStyle = 'rgba(222,178,52,.75)'; g.lineWidth = X(0.25); for (let k = -12; k < 12; k++) { g.beginPath(); g.moveTo(X(23 + k * 1.4), X(0.6)); g.lineTo(X(23 + k * 1.4 + 11), X(11.6)); g.stroke(); } g.restore();   // zone de levage hachurée (parc à blocs)
    g.fillStyle = 'rgba(30,30,30,.0)';
  }, 30);
}
// ---------- coques : lofting d'une carène par sections ----------
// s ∈ [0, 1] de l'étrave (s = 0, côté terre) au tableau arrière (s = 1, côté mer) ; demi-largeur selon la hauteur y (quille à y = 0)
export const HULLS = {
  cargo: { L: 27, Bm: 4.6, D: 2.7, Tw: 1.25, sb: 0.26, ent: 0.62, se: 0.8, tw: 0.78, fore: 0.25, sb2: 0.12, aft: 0.95, se2: 0.84, sheer: 0.55, rake: 1.4, g0: 0.82, bilge: 0.55, flare: 0.25,
    af: '#963a2f', top: '#24406a', boot: '#1d2633', deck: '#5f6b5c', primer: PRIMER_G },
  petrolier: { L: 28, Bm: 5.0, D: 2.5, Tw: 1.3, sb: 0.22, ent: 0.55, se: 0.82, tw: 0.8, fore: 0.2, sb2: 0.1, aft: 0.85, se2: 0.86, sheer: 0.45, rake: 1.2, g0: 0.86, bilge: 0.5, flare: 0.2,
    af: '#963a2f', top: '#34383e', boot: '#1d2025', deck: '#7c3f31', primer: PRIMER_G },
  yacht: { L: 20, Bm: 4.4, D: 2.15, Tw: 0.95, sb: 0.42, ent: 0.75, se: 0.86, tw: 0.86, fore: 0.85, sb2: 0.34, aft: 0.3, se2: 0.8, sheer: 0.7, rake: 1.6, g0: 0.12, vee: 0.62, flare: 0.35,
    af: '#1e2a44', top: '#f2f3f4', boot: '#26324e', deck: '#a88a62', primer: '#c5c8cb' },
  voilier: { L: 12.5, Bm: 3.8, D: 1.25, Tw: 0.42, keel: 1.75, sb: 0.4, ent: 0.8, se: 0.75, tw: 0.84, fore: 0.35, sb2: 0.3, aft: 0.55, se2: 0.62, sheer: 0.25, rake: 0.9, g0: 0.05, vee: 0.48, flare: 0.1,
    af: '#22304d', top: '#f4f4f2', boot: '#22304d', deck: '#b39370', primer: '#dedcd6' },
};
const FR = { x0: 1.0, zm: 1.5 };   // cadre de l'image d'une coque : 1 m devant l'étrave, 1,5 m de marge côté −Z ; largeur du cadre = L + 2, profondeur = Bm + 4
export function hullFrame(k) { const H = HULLS[k], kl = H.keel || 0; return { W: H.L + 2, D: H.Bm + 4, zc: FR.zm + H.Bm / 2, x0: FR.x0, keel: kl, Tw: H.Tw + kl }; }
function hullFns(H, kl) {
  const plan = s => { let f = 1; if (s < H.sb) f = Math.pow(Math.max(0, s) / H.sb, H.ent); if (s > H.se) f *= 1 - (1 - H.tw) * Math.pow((s - H.se) / (1 - H.se), 2); return f; };
  const bot = s => { let y = 0; if (s < H.sb2) y = H.fore * Math.pow(1 - s / H.sb2, 2); if (s > H.se2) y = Math.max(y, H.aft * Math.pow((s - H.se2) / (1 - H.se2), 1.5)); return kl + y; };
  const deck = s => kl + H.D + H.sheer * Math.pow(1 - s, 3);
  const half = (s, y) => { const y0 = bot(s), y1 = deck(s), t = Math.max(0, Math.min(1, (y - y0) / Math.max(0.01, y1 - y0))), pf = plan(s), fine = 1 - pf; let g;
    if (H.vee) g = H.g0 + (1 - H.g0) * Math.pow(t, H.vee); else { const r = Math.min(1, H.bilge / Math.max(0.3, y1 - y0)); g = t >= r ? 1 : H.g0 + (1 - H.g0) * Math.sqrt(Math.max(0, 1 - Math.pow(1 - t / r, 2))); }
    g = Math.pow(Math.max(0, g), 1 + 2.2 * fine); return H.Bm / 2 * pf * g * (1 + (H.flare || 0) * t * fine); };
  const xs = (s, y) => FR.x0 + s * H.L - H.rake * Math.max(0, (y - kl) / H.D) * Math.pow(Math.max(0, 1 - s / H.sb), 2);
  return { plan, bot, deck, half, xs };
}
const sGrid = (a, b, n) => { const o = []; for (let i = 0; i <= n; i++) { const u = i / n, s = a + (b - a) * (0.5 - 0.5 * Math.cos(Math.PI * u)) * 0.35 + (b - a) * u * 0.65; o.push(s); } return o; };
// carène plaquée de s = sA à s = 1 ; bandes de couleur par hauteur (antifouling, liston, bordé), pont et tableau
function hullShell(B, H, kl, sA, col) {
  const F = hullFns(H, kl), zc = FR.zm + H.Bm / 2, S = sGrid(sA, 1, 44), yTop = kl + H.D + H.sheer + 0.01;
  const lv = [kl - 0.01, kl + 0.15, kl + 0.35, kl + H.Tw * 0.55, kl + H.Tw, kl + H.Tw + 0.14, kl + H.Tw + (H.D - H.Tw) * 0.5, kl + H.D - 0.18, kl + H.D, kl + H.D + H.sheer * 0.4, yTop].sort((a, b) => a - b);
  const bandOf = y => y < kl + H.Tw - 1e-3 ? 'af' : y < kl + H.Tw + 0.14 - 1e-3 ? 'boot' : y > kl + H.D - 0.18 + 1e-3 && y < kl + H.D - 1e-3 && col.lis ? 'lis' : 'top';
  const V = (s, y, sg) => { const y0 = F.bot(s), y1 = F.deck(s), yy = Math.max(y0, Math.min(y1, y)); return [F.xs(s, yy), yy, zc + sg * F.half(s, yy)]; };
  const geos = {}, put = (k, tris) => { (geos[k] = geos[k] || []).push(...tris.flat()); };
  for (let j = 0; j < lv.length - 1; j++) { const b = bandOf((lv[j] + lv[j + 1]) / 2);
    for (let i = 0; i < S.length - 1; i++) [1, -1].forEach(sg => { const a = V(S[i], lv[j], sg), bb = V(S[i + 1], lv[j], sg), c = V(S[i + 1], lv[j + 1], sg), d = V(S[i], lv[j + 1], sg); put(b, sg > 0 ? [a, bb, c, a, c, d] : [a, c, bb, a, d, c]); });
    const n = S.length - 1, a = V(S[n], lv[j], -1), bb = V(S[n], lv[j + 1], -1), c = V(S[n], lv[j + 1], 1), d = V(S[n], lv[j], 1); put(b, [a, bb, c, a, c, d]); }   // tableau arrière
  for (let i = 0; i < S.length - 1; i++) { const s0 = S[i], s1 = S[i + 1], a = V(s0, 99, -1), b = V(s0, 99, 1), c = V(s1, 99, 1), d = V(s1, 99, -1); put('deck', [a, b, c, a, c, d]);
    const e = V(s0, -9, -1), f = V(s1, -9, -1), g = V(s1, -9, 1), h = V(s0, -9, 1); put('af', [e, f, g, e, g, h]); }
  if (sA > 0.02) { const s = S[0]; for (let j = 0; j < lv.length - 1; j++) { const a = V(s, lv[j], -1), b = V(s, lv[j], 1), c = V(s, lv[j + 1], 1), d = V(s, lv[j + 1], -1); put('cut', [a, b, c, a, c, d]); } }   // tranche du bloc (côté étrave)
  Object.keys(geos).forEach(k => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(geos[k], 3)); g.computeVertexNormals();
    const m = k === 'deck' ? (col.deckM || P(col.deck, 0.85)) : k === 'cut' ? P('#5a4034', 0.9) : col[k] && col[k].isMaterial ? col[k] : P(col[k], k === 'top' ? 0.45 : 0.75, 0.05); B.add(m, g); });
  return F;
}
// membrures (couples) d'une section, quille, étrave
function frames(B, H, kl, sA, sB, step, m) {
  const F = hullFns(H, kl), zc = FR.zm + H.Bm / 2;
  for (let s = sB; s >= sA - 1e-6; s -= step / H.L) { if (s < 0.015) continue; const y0 = F.bot(s), y1 = F.deck(s), pts = [];
    for (let k = 0; k <= 8; k++) { const y = y1 - (y1 - y0) * k / 8; pts.push([y, zc - F.half(s, y)]); } for (let k = 8; k >= 0; k--) { const y = y1 - (y1 - y0) * k / 8; pts.push([y, zc + F.half(s, y)]); }
    for (let k = 0; k < pts.length - 1; k++) segYZ(B, m, F.xs(s, (pts[k][0] + pts[k + 1][0]) / 2), pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], 0.12, 0.16);
    segYZ(B, m, F.xs(s, y1), y1 - 0.05, zc - F.half(s, y1), y1 - 0.05, zc + F.half(s, y1), 0.1, 0.1); }   // barrot de pont
}
function keel(B, H, kl, sA, m) { const F = hullFns(H, kl), zc = FR.zm + H.Bm / 2; for (let i = 0; i < 30; i++) { const s0 = sA + (1 - sA) * i / 30, s1 = sA + (1 - sA) * (i + 1) / 30; segXY(B, m, zc, F.xs(s0, F.bot(s0)), F.bot(s0) + 0.1, F.xs(s1, F.bot(s1)), F.bot(s1) + 0.1, 0.5, 0.2); }
  if (sA < 0.02) for (let k = 0; k < 6; k++) { const y0 = F.bot(0) + (F.deck(0) - F.bot(0)) * k / 6, y1 = F.bot(0) + (F.deck(0) - F.bot(0)) * (k + 1) / 6; segXY(B, m, zc, F.xs(0, y0), y0, F.xs(0, y1), y1, 0.16, 0.18); } }   // étrave
function finKeel(B, H, m, mb) {   // voilier : quille à bulbe et safran (sous la coque)
  const zc = FR.zm + H.Bm / 2, xk = FR.x0 + H.L * 0.45, kl = H.keel; const g = new THREE.BufferGeometry(), t = 0.09;
  const pts = [[xk - 0.9, kl + 0.05], [xk + 0.6, kl + 0.05], [xk + 0.25, 0.25], [xk - 0.55, 0.25]]; const v = []; [[-t, 1], [t, -1]].forEach(([dz]) => pts.forEach(p => v.push([p[0], p[1], zc + dz])));
  const q = (a, b, c, d) => [v[a], v[b], v[c], v[a], v[c], v[d]]; const tris = [...q(0, 1, 2, 3), ...q(4, 7, 6, 5), ...q(0, 4, 5, 1), ...q(1, 5, 6, 2), ...q(3, 2, 6, 7), ...q(0, 3, 7, 4)].flat();
  g.setAttribute('position', new THREE.Float32BufferAttribute(tris, 3)); g.computeVertexNormals(); B.add(m, g);
  const bulb = new THREE.SphereGeometry(0.22, 12, 8); bulb.scale(5.5, 1, 1.2); bulb.translate(xk - 0.25, 0.22, zc); B.add(mb, bulb);
  B.box(m, FR.x0 + H.L * 0.9 - 0.35, kl - 0.75 + H.aft * 0.6, zc - 0.05, FR.x0 + H.L * 0.9 + 0.25, kl + 0.3 + H.aft * 0.6, zc + 0.05);   // safran
}
function scaffold(B, x0, x1, z, y0, y1, yFloor = 0) {   // échafaudage le long du bordé (côté +Z) : montants, lisses, planchers, garde-corps
  const tube = P('#b7bcc0', 0.4, 0.6), plank = Mx.wood('#9c7b52'); for (let x = x0; x <= x1 + 1e-6; x += 2) { B.box(tube, x - 0.03, yFloor, z - 0.03, x + 0.03, y1 + 1, z + 0.03); B.box(tube, x - 0.03, yFloor, z + 0.67, x + 0.03, y1 + 1, z + 0.73); }
  for (let y = y0; y <= y1 + 1e-6; y += 1.8) { B.box(plank, x0, y, z, x1, y + 0.05, z + 0.7); B.box(tube, x0, y + 1.0, z + 0.68, x1, y + 1.04, z + 0.72); }
  for (let x = x0; x < x1 - 1; x += 4) seg3(B, tube, [x, yFloor, z + 0.7], [x + 2, Math.min(y1 + 1, yFloor + 4), z + 0.7], 0.025);
}
// superstructures (étape finale ou en cours) ; sup : 0..1 (part montée)
function upperWorks(B, k, H, kl, sup, primer) {
  const F = hullFns(H, kl), zc = FR.zm + H.Bm / 2, Dk = s => F.deck(s), x = s => FR.x0 + s * H.L, wh = primer ? P('#9a9e9c', 0.8) : P('#f1f1ee', 0.6), dark = P('#27323e', 0.25, 0.2), half = s => F.half(s, Dk(s) - 0.05);
  const tier = (s0, s1, w, y, h, m) => B.box(m, x(s0), y, zc - w, x(s1), y + h, zc + w);
  if (k === 'cargo' || k === 'petrolier') {
    const y0 = Dk(0.9), w = half(0.88) * 0.86, nT = Math.round(4 * sup);
    for (let t = 0; t < nT; t++) { tier(0.8, 0.95, w, y0 + t * 1.15, 1.15, wh); if (!primer) { B.box(dark, x(0.8) - 0.02, y0 + t * 1.15 + 0.45, zc - w * 0.85, x(0.8), y0 + t * 1.15 + 0.85, zc + w * 0.85); B.box(dark, x(0.83), y0 + t * 1.15 + 0.45, zc + w, x(0.93), y0 + t * 1.15 + 0.85, zc + w + 0.02); } }
    if (primer && sup < 1) { const yt = y0 + nT * 1.15, st = P('#8a4a36', 0.7); for (let i = 0; i <= 3; i++) for (const sg of [-1, 1]) B.box(st, x(0.8 + i * 0.05) - 0.06, yt, zc + sg * w - 0.06, x(0.8 + i * 0.05) + 0.06, yt + 1.15, zc + sg * w + 0.06); }   // poteaux du niveau suivant
    if (sup >= 1 && !primer) { const yb = y0 + 4 * 1.15; B.box(wh, x(0.79), yb, zc - half(0.8) - 0.1, x(0.86), yb + 1.0, zc + half(0.8) + 0.1); B.box(dark, x(0.79) - 0.02, yb + 0.35, zc - half(0.8), x(0.79), yb + 0.8, zc + half(0.8));   // passerelle à ailerons
      B.box(P('#d4d7d9', 0.5), x(0.785), yb + 1.0, zc - half(0.8) - 0.15, x(0.865), yb + 1.1, zc + half(0.8) + 0.15); B.box(P('#d7d9db', 0.5), x(0.82) - 0.06, yb + 1.1, zc - 0.06, x(0.82) + 0.06, yb + 2.6, zc + 0.06);   // toit, mât radar
      B.box(P('#2a2f35', 0.6), x(0.9), yb - 1.2, zc - 0.55, x(0.95), yb + 1.6, zc + 0.55); B.box(P(k === 'cargo' ? '#b5402f' : '#2f5d93', 0.6), x(0.9) - 0.01, yb + 0.6, zc - 0.56, x(0.95) + 0.01, yb + 1.1, zc + 0.56);   // cheminée, bande unie
      [-1, 1].forEach(sg => B.box(P('#e47a2c', 0.55), x(0.86), y0 + 2.1, zc + sg * (w + 0.12) - 0.18, x(0.93), y0 + 2.5, zc + sg * (w + 0.12) + 0.18)); }   // canots
    if (k === 'cargo') {
      const bays = 9, s0 = 0.18, s1 = 0.78, bl = (s1 - s0) / bays, R = rng(7), C = ['#2f5d93', '#24477a', '#a33a30', '#7b4a2e', '#8a9096', '#c9cbc8', '#3d6f52', '#b87532', '#5b6b7a'];
      for (let b = 0; b < bays; b++) { const sa = s0 + b * bl + 0.004, sb = sa + bl - 0.008, w2 = Math.min(half(sa), half(sb)) * 0.94, nR = 6, cw = 2 * w2 / nR;
        B.box(P('#4f5a55', 0.8), x(sa), Dk(sb), zc - w2, x(sb), Dk(sb) + 0.2, zc + w2);   // panneau de cale
        if (primer) continue; const tiers = b === 0 ? 2 : b < 3 ? 3 : 4;
        for (let r = 0; r < nR; r++) { const tt = tiers - (R() < 0.25 ? 1 : 0); for (let t = 0; t < tt; t++) { const col = C[Math.floor(R() * C.length)], y = Dk(sb) + 0.2 + t * 0.62; B.box(mat('ctn' + col, { color: col, roughness: 0.7 }), x(sa) + 0.03, y, zc - w2 + r * cw + 0.02, x(sb) - 0.03, y + 0.6, zc - w2 + (r + 1) * cw - 0.02); } } }
      B.box(P('#d8dbdd', 0.5), x(0.12) - 0.08, Dk(0.12), zc - 0.08, x(0.12) + 0.08, Dk(0.12) + 2.6, zc + 0.08);   // mât avant
    } else {
      const pipe = P(primer ? '#8a8e8c' : '#c9ccc9', 0.5, 0.4), red = P(primer ? '#8a5040' : '#7c3f31', 0.85); B.box(red, x(0.1), Dk(0.5) + 0.01, zc - half(0.5) * 0.95, x(0.78), Dk(0.5) + 0.03, zc + half(0.5) * 0.95);
      [-0.5, -0.2, 0.2].forEach(dz => seg3(B, pipe, [x(0.12), Dk(0.4) + 0.35, zc + dz], [x(0.79), Dk(0.4) + 0.35, zc + dz], 0.09));
      seg3(B, P('#b9bec1', 0.5, 0.4), [x(0.1), Dk(0.4) + 0.9, zc + 0.5], [x(0.8), Dk(0.4) + 0.9, zc + 0.5], 0.12);   // passerelle
      for (let s = 0.14; s < 0.78; s += 0.08) B.box(pipe, x(s) - 0.05, Dk(0.4), zc + 0.45, x(s) + 0.05, Dk(0.4) + 0.9, zc + 0.55);
      if (!primer) { B.box(P('#d2d5d6', 0.5, 0.3), x(0.47), Dk(0.5), zc - half(0.5) * 0.8, x(0.53), Dk(0.5) + 0.6, zc + half(0.5) * 0.8); [-1, 1].forEach(sg => { B.box(P('#d4a033', 0.6), x(0.5) - 0.07, Dk(0.5), zc + sg * 1.2 - 0.07, x(0.5) + 0.07, Dk(0.5) + 2.2, zc + sg * 1.2 + 0.07); }); }   // collecteur, grues à flexibles
    }
    return;
  }
  if (k === 'yacht') {
    const wht = primer ? P('#bfc3c6', 0.7) : P('#f4f5f6', 0.35), glass = P('#1e2836', 0.15, 0.3), teak = Mx.wood('#a88a62'), y0 = Dk(0.6);
    B.box(teak, x(0.3), y0, zc - half(0.6) * 0.92, x(0.99), y0 + 0.04, zc + half(0.6) * 0.92);
    if (sup > 0) { B.box(wht, x(0.3), y0, zc - half(0.55) * 0.78, x(0.82), y0 + 1.5 * Math.min(1, sup * 2), zc + half(0.55) * 0.78); }
    if (primer) { const st = P('#9aa0a4', 0.5, 0.4); for (let i = 0; i <= 5; i++) for (const sg of [-1, 1]) B.box(st, x(0.34 + i * 0.09) - 0.04, y0 + 1.5, zc + sg * half(0.55) * 0.7 - 0.04, x(0.34 + i * 0.09) + 0.04, y0 + 2.8, zc + sg * half(0.55) * 0.7 + 0.04); return; }
    B.box(glass, x(0.32), y0 + 0.5, zc - half(0.55) * 0.79, x(0.8), y0 + 1.25, zc + half(0.55) * 0.79);   // vitrage du salon
    const y1 = y0 + 1.5; B.box(wht, x(0.38), y1, zc - half(0.55) * 0.7, x(0.86), y1 + 1.3, zc + half(0.55) * 0.7); B.box(glass, x(0.4), y1 + 0.45, zc - half(0.55) * 0.71, x(0.78), y1 + 1.05, zc + half(0.55) * 0.71);
    B.quad(glass, [x(0.38), y1 + 0.2, zc + half(0.55) * 0.7], [x(0.38), y1 + 0.2, zc - half(0.55) * 0.7], [x(0.33), y1 - 0.4, zc - half(0.55) * 0.75], [x(0.33), y1 - 0.4, zc + half(0.55) * 0.75]);   // pare-brise incliné
    const y2 = y1 + 1.3; B.box(teak, x(0.5), y2, zc - half(0.55) * 0.66, x(0.9), y2 + 0.05, zc + half(0.55) * 0.66); B.box(wht, x(0.56), y2 + 2.0, zc - half(0.55) * 0.55, x(0.82), y2 + 2.12, zc + half(0.55) * 0.55);   // flybridge et hard-top
    [[0.58, -1], [0.58, 1], [0.8, -1], [0.8, 1]].forEach(([s, sg]) => B.box(P('#c9cdd1', 0.3, 0.6), x(s) - 0.05, y2, zc + sg * half(0.55) * 0.5 - 0.05, x(s) + 0.05, y2 + 2.0, zc + sg * half(0.55) * 0.5 + 0.05));
    B.box(P('#cfd3d6', 0.3, 0.6), x(0.68) - 0.08, y2 + 2.12, zc - 0.08, x(0.68) + 0.08, y2 + 3.0, zc + 0.08); B.box(P('#2a2f35', 0.4), x(0.66), y2 + 2.9, zc - 0.5, x(0.7), y2 + 3.0, zc + 0.5);   // mât radar
    B.box(P('#d9dde0', 0.4, 0.5), x(0.62), y2 + 0.05, zc - 0.6, x(0.72), y2 + 0.9, zc + 0.6); B.box(P('#24496f', 0.85), x(0.84), y2 + 0.05, zc - 0.8, x(0.9), y2 + 0.5, zc + 0.8);   // poste de pilotage, banquette
    B.box(teak, x(0.995), Dk(1) - 0.9, zc - half(1) * 0.9, x(1) + 1.0, Dk(1) - 0.75, zc + half(1) * 0.9);   // plateforme de bain
    seg3(B, P('#d2d6da', 0.3, 0.7), [x(0.02), Dk(0.02) + 0.9, zc], [x(0.3), Dk(0.3) + 0.9, zc + half(0.3) * 0.85], 0.03); seg3(B, P('#d2d6da', 0.3, 0.7), [x(0.02), Dk(0.02) + 0.9, zc], [x(0.3), Dk(0.3) + 0.9, zc - half(0.3) * 0.85], 0.03);   // balcon avant
    return;
  }
  // voilier : rouf, cockpit, mât, bôme, gréement dormant
  const gel = P('#f4f4f2', 0.35), y0 = Dk(0.5), glass = P('#22303e', 0.15, 0.3), teak = Mx.wood('#b39370');
  B.box(teak, x(0.6), y0 - 0.05, zc - half(0.7) * 0.75, x(0.97), y0 - 0.01, zc + half(0.7) * 0.75);
  if (sup <= 0) return;
  B.box(gel, x(0.3), y0, zc - half(0.45) * 0.62, x(0.62), y0 + 0.55, zc + half(0.45) * 0.62); B.box(glass, x(0.36), y0 + 0.22, zc + half(0.45) * 0.62, x(0.56), y0 + 0.4, zc + half(0.45) * 0.63); B.box(glass, x(0.36), y0 + 0.22, zc - half(0.45) * 0.63, x(0.56), y0 + 0.4, zc - half(0.45) * 0.62);
  B.box(gel, x(0.62), y0 - 0.02, zc - half(0.75) * 0.82, x(0.64), y0 + 0.35, zc + half(0.75) * 0.82);   // hiloire du cockpit
  if (sup < 1) return;
  const alu = P('#c9ced3', 0.3, 0.7), mx = x(0.4), mz = zc, mh = 15.5; B.cyl(alu, mx, y0, mz, 0.09, mh, 8, { r2: 0.07 }); B.box(alu, mx - 0.03, y0 + mh * 0.55, mz - 0.7, mx + 0.03, y0 + mh * 0.55 + 0.05, mz + 0.7);   // mât, barres de flèche
  seg3(B, alu, [mx, y0 + 1.3, mz], [x(0.78), y0 + 1.3, mz], 0.06);   // bôme
  const cover = new THREE.CylinderGeometry(0.22, 0.17, x(0.75) - mx - 0.2, 10); cover.rotateZ(Math.PI / 2); cover.translate((mx + x(0.75)) / 2 + 0.05, y0 + 1.5, mz); B.add(P(NAVY, 0.85), cover);   // taud de grand-voile
  const wire = P('#8c939a', 0.4, 0.6); seg3(B, wire, [mx, y0 + mh, mz], [x(0.01), Dk(0.01) + 0.1, zc], 0.012); seg3(B, wire, [mx, y0 + mh, mz], [x(0.99), Dk(0.99) + 0.1, zc], 0.012);
  [-1, 1].forEach(sg => { seg3(B, wire, [mx, y0 + mh * 0.95, mz], [mx + 0.2, Dk(0.42), zc + sg * half(0.42) * 0.95], 0.012); seg3(B, wire, [mx, y0 + mh * 0.55, mz + sg * 0.7], [mx, Dk(0.4), zc + sg * half(0.4) * 0.95], 0.012); });
  const furl = new THREE.CylinderGeometry(0.08, 0.05, 12.5, 8); furl.translate(0, 6.25, 0); furl.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(mx - x(0.02), mh * 0.85, 0).normalize())); furl.translate(x(0.02), Dk(0.02) + 0.3, zc); B.add(P('#e9e7df', 0.8), furl);   // génois enroulé
}
// coque à une étape : 1 quille posée, 2 coque à 30 %, 3 coque à 60 % (bordé complet, apprêt, superstructure commencée), 4 navire achevé
function hullStage(B, k, st) {
  const H = HULLS[k], kl = H.keel || 0, fr = P(PRIMER, 0.75, 0.15), frG = P('#7f8483', 0.7, 0.2), yacht = k === 'yacht' || k === 'voilier';
  const paint = { af: H.af, boot: H.boot, top: H.top, deck: H.deck, lis: k === 'yacht' || k === 'voilier' ? '#26324e' : '#e9e9e6' }, primer = { af: k === 'voilier' ? H.af : '#8e3c2f', boot: k === 'voilier' ? H.boot : '#7c3628', top: H.primer, deck: yacht ? '#c9c5bb' : '#6f7471' };
  if (k === 'voilier' && st >= 2) finKeel(B, H, P(st >= 3 ? H.af : '#6e7378', 0.7, 0.2), P('#4c5258', 0.6, 0.4));
  if (st === 1) { keel(B, H, kl, 0, fr); frames(B, H, kl, 0.6, 1.0, yacht ? 1.0 : 1.5, fr); return; }
  if (st === 2) { keel(B, H, kl, 0, fr); hullShell(B, H, kl, 0.55, { af: '#8e3c2f', boot: '#7c3628', top: Mx.tole(yacht ? '#b6b9bb' : '#868b89'), deck: '#6f7471' }); frames(B, H, kl, 0.08, 0.53, yacht ? 0.9 : 1.4, fr);
    const zc = FR.zm + H.Bm / 2; scaffold(B, FR.x0 + H.L * 0.56, FR.x0 + H.L * 0.98, zc + H.Bm / 2 + 0.35, kl + 0.9, kl + H.D - 0.3, -2.95); return; }
  if (st === 3) { hullShell(B, H, kl, 0, yacht ? { af: primer.af, boot: primer.boot, top: primer.top, deck: primer.deck } : { af: primer.af, boot: primer.boot, top: Mx.tole(H.primer), deck: primer.deck }); upperWorks(B, k, H, kl, k === 'voilier' ? 0.6 : 0.5, true); return; }
  hullShell(B, H, kl, 0, paint); upperWorks(B, k, H, kl, 1, false);
}
// ---------- portique Goliath (deux sprites : jambe arrière, puis jambe avant, poutres, chariot et crochet, dessinés après la coque) ----------
export const KY_SLIP = 1.0;   // hauteur de la quille sur les tins (m)
const CR = { xc: 15, z0: 12.6, z1: 27.4, H: 21 };
function craneLeg(B, z, side) {
  const y = P(OCRE, 0.55, 0.25), yd = P(OCRE_D, 0.6, 0.25), xc = CR.xc;
  B.box(P('#4b5055', 0.6, 0.4), xc - 3.6, 0, z - 0.5, xc + 3.6, 0.9, z + 0.5);   // sommier et bogies
  [-3.1, -1.6, 1.6, 3.1].forEach(dx => { const w = new THREE.CylinderGeometry(0.38, 0.38, 0.3, 14); w.rotateX(Math.PI / 2); w.translate(xc + dx, 0.38, z + 0.56); B.add(P('#2d3136', 0.5, 0.5), w); });
  B.box(y, xc - 3.4, 0.9, z - 0.45, xc + 3.4, 1.5, z + 0.45);
  // A : deux montants caissons inclinés qui se rejoignent sous la poutre
  [-1, 1].forEach(sg => { const g = new THREE.BoxGeometry(0.75, CR.H - 1.5, 0.75); const a = Math.atan2(sg * 2.6, CR.H - 1.5); g.rotateZ(a); g.translate(xc + sg * 1.3, 1.5 + (CR.H - 1.5) / 2, z); B.add(y, g); });
  for (let k = 1; k < 4; k++) { const yy = 1.5 + (CR.H - 1.5) * k / 4, half = 2.6 * (1 - k / 4) + 0.1; B.box(yd, xc - half, yy - 0.18, z - 0.2, xc + half, yy + 0.18, z + 0.2); }   // entretoises
  B.box(P('#1f2226', 0.6), xc - 3.42, 0.9, z + 0.46, xc + 3.42, 1.5, z + 0.47);   // bande noire du sommier
  for (let i = 0; i < 6; i++) B.box(P(i % 2 ? '#1f2226' : '#e0b232', 0.6), xc - 3.42 + i * 1.14, 0.9, z + 0.47, xc - 3.42 + (i + 1) * 1.14, 1.5, z + 0.48);   // chevrons de sécurité
  if (side > 0) { B.box(P('#e8e6df', 0.5), xc - 1.1, CR.H - 2.3, z - 2.4, xc + 1.1, CR.H - 0.02, z - 0.5); B.box(P('#2a3440', 0.2, 0.3), xc - 1.12, CR.H - 1.8, z - 2.41, xc + 1.12, CR.H - 0.7, z - 1.2); B.box(P('#2a3440', 0.2, 0.3), xc + 1.1, CR.H - 1.8, z - 2.3, xc + 1.12, CR.H - 0.7, z - 0.6); }   // cabine du grutier
  B.box(P('#5c6166', 0.5, 0.4), xc - 0.25, 1.5, z + 0.4, xc + 0.25, CR.H - 1, z + 0.48);   // échelle à crinoline (simplifiée)
}
function craneTop(B) {
  const y = P(OCRE, 0.55, 0.25), xc = CR.xc, z0 = CR.z0 - 1.2, z1 = CR.z1 + 1.2, Y = CR.H;
  [-1, 1].forEach(sg => { B.box(y, xc + sg * 1.1 - 0.45, Y, z0, xc + sg * 1.1 + 0.45, Y + 1.7, z1); B.box(P(OCRE_D, 0.6), xc + sg * 1.1 - 0.47, Y + 1.7, z0, xc + sg * 1.1 + 0.47, Y + 1.78, z1); });   // deux poutres caissons
  B.box(P(OCRE_D, 0.6, 0.25), xc - 1.6, Y - 0.2, z0 - 0.3, xc + 1.6, Y + 1.9, z0 + 0.6); B.box(P(OCRE_D, 0.6, 0.25), xc - 1.6, Y - 0.2, z1 - 0.6, xc + 1.6, Y + 1.9, z1 + 0.3);   // têtes de poutre
  const rail = P('#d8d4c8', 0.4, 0.6); [-1, 1].forEach(sg => { B.box(rail, xc + sg * 1.75 - 0.02, Y + 1.78, z0, xc + sg * 1.75 + 0.02, Y + 2.8, z1 - 0.0 + 0.0); for (let z = z0; z <= z1; z += 1.5) B.box(rail, xc + sg * 1.75 - 0.03, Y + 1.78, z - 0.03, xc + sg * 1.75 + 0.03, Y + 2.8, z + 0.03); });   // garde-corps de la passerelle
  // chariot et crochet au-dessus de la cale (Z ≈ 20)
  const zt = 18.4; B.box(P('#e9e6dd', 0.55, 0.1), xc - 1.5, Y + 1.78, zt - 1.3, xc + 1.5, Y + 3.3, zt + 1.3); B.box(P('#3b4148', 0.5, 0.4), xc - 1.55, Y + 3.3, zt - 1.35, xc + 1.55, Y + 3.45, zt + 1.35);
  const cab = P('#2b2f34', 0.35, 0.7); [-0.7, 0.7].forEach(dx => B.box(cab, xc + dx - 0.03, Y - 8.5, zt - 0.03, xc + dx + 0.03, Y + 1.8, zt + 0.03));
  B.box(P('#e0b232', 0.5, 0.3), xc - 1.0, Y - 9.3, zt - 0.35, xc + 1.0, Y - 8.5, zt + 0.35); B.box(P('#1f2226', 0.5), xc - 0.15, Y - 9.9, zt - 0.1, xc + 0.15, Y - 9.3, zt + 0.1);   // moufle et crochet
  B.box(P('#5b6167', 0.6, 0.4), xc - 2.6, Y - 10.4, zt - 0.25, xc + 2.6, Y - 10.0, zt + 0.25);   // palonnier
}
// ---------- sprites ----------
const SPR = {};
SPR.chantier_naval = { cases: [3, 3], seed: 501, opts: { aoR: 0.9, yCut: -1.6, exposure: 1.02 }, build(B) {
  const W = 30, conc = Mx.conc(), top = mat('sol_ch', { map: yardGroundTex(), roughness: 0.92, uvMode: 'own' });
  const ramp = x => -1.05 * Math.max(0, (x - 1.5) / 28.5);   // cale : du terre-plein (X 1,5) jusque sous l'eau (X 30)
  // terre-plein : dalle de béton (sauf la tranchée de la cale), quai côté mer
  B.box(conc, 0, -0.35, 0, W, 0, 13.7); B.box(conc, 0, -0.35, 26.3, W, 0, W); B.box(WET2.on ? Mx.wet() : conc, W - 0.6, -1.55, 0, W, -0.35, 13.7); B.box(WET2.on ? Mx.wet() : conc, 20, -1.55, 26.3, W, -0.35, W);
  B.quad(top, [0, 0.01, 13.7], [W, 0.01, 13.7], [W, 0.01, 0], [0, 0.01, 0], [[0, 1 - 13.7 / 30], [1, 1 - 13.7 / 30], [1, 1], [0, 1]]);
  B.quad(top, [0, 0.01, W], [W, 0.01, W], [W, 0.01, 26.3], [0, 0.01, 26.3], [[0, 0], [1, 0], [1, 1 - 26.3 / 30], [0, 1 - 26.3 / 30]]);
  B.box(P('#cfcabd', 0.85), 0, 0, 0, 1.5, 0.01, W);
  B.box(P('#a29d92', 0.9), W - 0.6, 0, 0, W, 0.25, 13.7); B.box(P('#a29d92', 0.9), W - 0.6, 0, 26.3, W, 0.25, W);   // couronnement du quai
  B.box(P('#d6a832', 0.6), W - 0.62, 0.25, 0, W - 0.5, 0.27, 13.7); B.box(P('#d6a832', 0.6), W - 0.62, 0.25, 26.3, W - 0.5, 0.27, W);
  [2.5, 7.5, 12.2, 28.2].forEach(z => bollard(B, W - 0.35, z));
  B.box(Mx.wet(), W - 0.05, -1.55, 0, W, -0.6, 13.7); B.box(Mx.wet(), W - 0.05, -1.55, 26.3, W, -0.6, W);   // pied du quai mouillé
  // cale de construction inclinée : radier, murs bajoyers, coulisses de lancement, tins et accores
  const cw = Mx.conc(); for (let i = 0; i < 30; i++) { const x0 = 1.5 + i * 28.5 / 30, x1 = x0 + 28.5 / 30, y0 = ramp(x0), y1 = ramp(x1), wet = x0 > 23;
    B.quad(wet ? Mx.wet() : P('#a8a397', 0.95), [x0, y0, 26.3], [x1, y1, 26.3], [x1, y1, 13.7], [x0, y0, 13.7]);
    B.quad(P('#8f8a80', 0.9), [x0, y0, 13.7], [x1, y1, 13.7], [x1, 0, 13.7], [x0, 0, 13.7]); }   // mur du fond (face +Z, éclairée)
  B.box(cw, 1.2, -1.55, 13.7, 1.5, 0, 26.3);
  const way = Mx.wood('#5a4a3a'), steelW = P('#4a4f55', 0.45, 0.6);
  [17.4, 22.6].forEach(z => { for (let i = 0; i < 28; i++) { const x0 = 2 + i, x1 = x0 + 1, y0 = ramp(x0), y1 = ramp(x1); B.quad(way, [x0, y0 + 0.28, z + 0.45], [x1, y1 + 0.28, z + 0.45], [x1, y1 + 0.28, z - 0.45], [x0, y0 + 0.28, z - 0.45]);
    B.quad(way, [x0, y0, z + 0.45], [x1, y1, z + 0.45], [x1, y1 + 0.28, z + 0.45], [x0, y0 + 0.28, z + 0.45]); B.quad(steelW, [x0, y0 + 0.3, z + 0.1], [x1, y1 + 0.3, z + 0.1], [x1, y1 + 0.3, z - 0.1], [x0, y0 + 0.3, z - 0.1]); } });   // coulisses (bois, plat d'acier)
  const KY = KY_SLIP, tin = Mx.wood('#7c6248'), tinS = P('#5f6469', 0.5, 0.5);
  for (let x = 2.5; x <= 28.6; x += 1.45) { const y0 = ramp(x); B.box(tinS, x - 0.4, y0, 19.4, x + 0.4, y0 + 0.25, 20.6); for (let y = y0 + 0.25, k = 0; y < KY - 0.05; y += 0.3, k++) B.box(k % 2 ? tin : Mx.wood('#6e563f'), x - 0.32 + (k % 2) * 0.04, y, 19.55, x + 0.32, Math.min(KY, y + 0.3), 20.45); }   // tins de quille (piles de bois sur semelle d'acier)
  for (let x = 4.0; x <= 27.6; x += 2.9) { const y0 = ramp(x); [18.5, 21.5].forEach(z => { B.box(tinS, x - 0.3, y0, z - 0.3, x + 0.3, y0 + 0.2, z + 0.3); B.box(tin, x - 0.22, y0 + 0.2, z - 0.22, x + 0.22, KY + 0.12, z + 0.22); }); }   // tins de bouchain
  // eau qui remonte dans le bas de la cale
  B.quad(mat('eau_cale', { color: '#3a6683', roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.82 }), [23.9, -0.62, 26.3], [W, -0.62, 26.3], [W, -0.62, 13.7], [23.9, -0.62, 13.7]);
  B.box(P('#e8eef0', 0.6), 23.85, -0.61, 13.7, 24.05, -0.6, 26.3, { ns: true });   // écume au pied de l'eau
  // voies du portique (rails sur longrines)
  [CR.z0, CR.z1].forEach(z => { B.box(P('#6d7176', 0.7, 0.3), 7.2, 0.01, z - 0.32, 29.6, 0.06, z + 0.32); B.box(P('#3a3e43', 0.35, 0.8), 7.2, 0.06, z - 0.06, 29.6, 0.2, z + 0.06); B.box(P('#4b4f55', 0.6), 7.2, 0, z - 0.4, 7.5, 0.9, z + 0.4); B.box(P('#4b4f55', 0.6), 29.3, 0, z - 0.4, 29.6, 0.9, z + 0.4); });
  craneLeg(B, CR.z0, -1);   // jambe arrière (dessinée avec le chantier, derrière la coque)
  // atelier de préfabrication : charpente métallique, bardage, lanterneau, pignon ouvert côté mer avec pont roulant et bloc de coque
  const hx0 = 5, hx1 = 22, hz0 = 0.6, hz1 = 11.2, hE = 12.5, hR = 14.6, bard = Mx.bardage('#a9b4be'), bardD = Mx.bardage('#8e9aa6'), roof = Mx.bardage('#8d969d'), frameM = P('#56606b', 0.55, 0.4);
  B.box(bard, hx0, 0, hz0, hx1, hE, hz0 + 0.2); B.box(bardD, hx0, 0, hz0, hx0 + 0.2, hE, hz1);   // murs arrière (peu visibles)
  B.box(bard, hx0, 0, hz1 - 0.2, hx1, hE, hz1);   // long pan avant (face +Z, éclairée)
  for (let x = hx0; x <= hx1 + 1e-6; x += 4.25) B.box(frameM, x - 0.18, 0, hz1, x + 0.18, hE + 0.1, hz1 + 0.12);   // poteaux de charpente apparents
  B.box(P('#c9d4da', 0.25, 0.1), hx0 + 0.3, hE - 2.6, hz1, hx1 - 0.3, hE - 1.0, hz1 + 0.06);   // bandeau de polycarbonate (jour zénithal)
  B.box(P('#3d4650', 0.5, 0.4), hx0 + 0.25, hE - 2.65, hz1 + 0.06, hx1 - 0.25, hE - 2.55, hz1 + 0.09); B.box(P('#3d4650', 0.5, 0.4), hx0 + 0.25, hE - 1.05, hz1 + 0.06, hx1 - 0.25, hE - 0.95, hz1 + 0.09);
  B.box(P('#4a5056', 0.6, 0.3), hx0 + 8.6, 0, hz1, hx0 + 12.6, 6.5, hz1 + 0.15); B.box(P('#2c3238', 0.9), hx0 + 8.75, 0, hz1 + 0.15, hx0 + 10.6, 6.3, hz1 + 0.16);   // porte coulissante entrouverte
  B.box(P('#d6d8d4', 0.5), hx0 + 2, 0, hz1, hx0 + 3.0, 2.3, hz1 + 0.08); B.box(P('#2d3a46', 0.2), hx0 + 1.6, 3.2, hz1, hx0 + 3.6, 4.4, hz1 + 0.05);   // porte piétonne, fenêtre d'atelier
  // pignon côté mer (+X) : ouvert sur 2/3 de la hauteur, intérieur sombre visible, pont roulant, bloc de coque sur ses tins
  const gx = hx1; B.box(bardD, gx - 0.2, 9.0, hz0, gx, hE, hz1); B.box(bardD, gx - 0.2, 0, hz0, gx, 9.0, hz0 + 1.2); B.box(bardD, gx - 0.2, 0, hz1 - 1.2, gx, 9.0, hz1);
  B.tri(bardD, [gx, hE, hz0], [gx, hE, hz1], [gx, hR, (hz0 + hz1) / 2]); B.box(frameM, gx - 0.05, 8.9, hz0 + 1.2, gx + 0.1, 9.2, hz1 - 1.2);
  B.box(P('#4a4d50', 0.9), hx0 + 0.2, 0.005, hz0 + 0.2, gx - 0.2, 0.02, hz1 - 0.2); B.box(P('#5b6064', 0.9), hx0 + 0.2, 0, hz0 + 0.2, hx0 + 0.4, hE - 0.2, hz1 - 0.2);   // sol et fond de la halle
  [[hz0 + 1.6], [hz1 - 1.6]].forEach(([z]) => B.box(P(OCRE_D, 0.6, 0.2), hx0 + 0.4, 8.3, z - 0.25, gx + 6.5, 8.7, z + 0.25));   // chemins de roulement (prolongés dehors au-dessus du parc à blocs)
  for (let x = gx + 1.5; x <= gx + 6.6; x += 2.5) [hz0 + 1.6, hz1 - 1.6].forEach(z => B.box(P(OCRE_D, 0.6, 0.2), x - 0.2, 0, z - 0.2, x + 0.2, 8.3, z + 0.2));   // poteaux extérieurs du chemin de roulement
  B.box(P(OCRE, 0.55, 0.25), gx + 2.4, 8.7, hz0 + 1.2, gx + 3.4, 9.5, hz1 - 1.2); B.box(P('#4c5258', 0.5, 0.4), gx + 2.5, 8.2, (hz0 + hz1) / 2 - 0.6, gx + 3.3, 8.7, (hz0 + hz1) / 2 + 0.6);   // pont roulant dehors (au-dessus du parc)
  B.box(P(OCRE, 0.55, 0.25), gx - 6, 8.7, hz0 + 1.2, gx - 5, 9.5, hz1 - 1.2);   // second pont roulant, dans la halle
  const blk = (x0, z0, l, w, h, col) => { B.box(Mx.tole(col), x0, 0.5, z0, x0 + l, 0.5 + h, z0 + w); const fr = P('#6b4032', 0.7, 0.2); for (let x = x0 + 0.8; x < x0 + l; x += 1.2) B.box(fr, x - 0.06, 0.5 + h, z0 + 0.1, x + 0.06, 0.5 + h + 0.25, z0 + w - 0.1);
    [x0 + 0.5, x0 + l - 0.5].forEach(x => B.box(Mx.wood('#6e563f'), x - 0.3, 0, z0 + 0.4, x + 0.3, 0.5, z0 + w - 0.4)); };
  blk(gx - 5.5, hz0 + 3.0, 4.6, 4.2, 2.6, '#8f5544');   // bloc dans la halle
  // toiture : bacs acier à faible pente, lanterneau d'aération
  const xm = (hx0 + hx1) / 2; B.roofPlane(roof, [hx0 - 0.3, hE, hz1 + 0.3], [hx1 + 0.3, hE, hz1 + 0.3], [hx1 + 0.3, hR, (hz0 + hz1) / 2], [hx0 - 0.3, hR, (hz0 + hz1) / 2]);
  B.roofPlane(roof, [hx1 + 0.3, hE, hz0 - 0.3], [hx0 - 0.3, hE, hz0 - 0.3], [hx0 - 0.3, hR, (hz0 + hz1) / 2], [hx1 + 0.3, hR, (hz0 + hz1) / 2]);
  B.box(P('#c4ccd2', 0.3, 0.2), hx0 + 1, hR - 0.1, (hz0 + hz1) / 2 - 0.9, hx1 - 1, hR + 0.6, (hz0 + hz1) / 2 + 0.9); B.box(P('#7b848c', 0.5, 0.4), hx0 + 0.8, hR + 0.6, (hz0 + hz1) / 2 - 1.05, hx1 - 0.8, hR + 0.75, (hz0 + hz1) / 2 + 1.05);
  [8, 12, 16].forEach(x => B.cyl(P('#9aa2a8', 0.4, 0.5), x, hE + 0.8, hz1 - 2.2, 0.35, 0.9, 10));   // extracteurs de fumées de soudage
  B.box(P('#e9e6de', 0.6), hx0 - 0.3, hE - 0.15, hz1 + 0.2, hx1 + 0.3, hE + 0.05, hz1 + 0.38);   // chéneau
  // parc à blocs et à tôles (entre la halle et le quai), bloc de coque en attente
  blk(23.6, 1.3, 4.2, 4.6, 2.2, '#8e9290'); blk(23.9, 6.6, 3.6, 4.0, 1.7, '#9a5a44');
  plates(B, 23.3, 11.0, 9, 1.4, 5.2);
  // bureaux de chantier (angle avant, près du portail) : modules préfabriqués superposés, coursive et escalier extérieurs
  const mod = Mx.bardage('#e4e5e1'), trim = P('#4f5f73', 0.6), win = P('#2c3a47', 0.15, 0.3), ox0 = 0.6, ox1 = 6.4, oz0 = 26.0, oz1 = 29.3;
  [0, 1].forEach(lv => { const y = lv * 2.75; B.box(mod, ox0, y, oz0, ox1, y + 2.6, oz1); B.box(trim, ox0 - 0.05, y + 2.55, oz0 - 0.05, ox1 + 0.05, y + 2.75, oz1 + 0.05); B.box(trim, ox0 - 0.05, y, oz0 - 0.05, ox1 + 0.05, y + 0.15, oz1 + 0.05);
    [1.4, 3.1, 4.8].forEach(x => B.box(win, x - 0.55, y + 1.0, oz1, x + 0.55, y + 2.0, oz1 + 0.03)); B.box(win, ox1, y + 1.0, oz0 + 0.5, ox1 + 0.03, y + 2.0, oz0 + 1.6); B.box(P('#7c8792', 0.5), ox1, y + 0.15, oz1 - 1.3, ox1 + 0.04, y + 2.2, oz1 - 0.5); });
  const gr = P('#8a9096', 0.5, 0.4); B.box(gr, ox1, 2.75, oz0, ox1 + 1.0, 2.85, oz1); for (let z = oz0; z <= oz1 + 1e-6; z += 0.55) B.box(gr, ox1 + 0.95, 2.85, z - 0.02, ox1 + 1.0, 3.85, z + 0.02); B.box(gr, ox1 + 0.95, 3.8, oz0, ox1 + 1.0, 3.85, oz1);   // coursive
  for (let k = 0; k < 9; k++) B.box(gr, ox1 + 0.05 + k * 0.32, k * 0.3, oz0 + 0.1, ox1 + 0.4 + k * 0.32, k * 0.3 + 0.06, oz0 + 1.0);   // escalier
  B.box(P('#5e666d', 0.5, 0.4), 2.0, 5.5, 27.0, 3.0, 6.3, 28.0);   // climatiseur
  // conteneurs d'atelier (angle arrière), véhicule de service, signalisation
  container(B, 0.7, 1.0, 'z', '#3d6188'); container(B, 0.7, 1.0, 'z', '#8a5a3a', 2.62); B.box(P('#2c2f33', 0.9), 3.12, 0, 2.6, 3.14, 2.4, 4.8); container(B, 0.7, 7.3, 'z', '#7d8a5c');
  B.box(P('#e7e8e4', 0.5), 15.4, 0.3, 28.35, 18.5, 1.6, 29.3); B.box(P('#2a3440', 0.2), 15.4, 0.95, 29.3, 16.3, 1.45, 29.31); [15.9, 18.0].forEach(x => { const w = new THREE.CylinderGeometry(0.33, 0.33, 0.2, 12); w.rotateX(Math.PI / 2); w.translate(x, 0.33, 29.32); B.add(P('#1f2226', 0.7), w); });   // fourgon de service
  profiles(B, 20.0, 27.6, 5, 6.5);
  signPanel(B, 1.0, 13.3); signPanel(B, 27.8, 26.9); signPanel(B, 8.8, 27.0);
  lampMast(B, 0.9, 12.9, 16); lampMast(B, 29.3, 0.9, 15);
  meshFence(B, 0.15, 29.85, 14.8, 29.85); meshFence(B, 19.0, 29.85, 29.6, 29.85); meshFence(B, 0.15, 0.2, 0.15, 29.85, 2.0);
  B.box(P('#d9dbd6', 0.5), 14.8, 0, 29.6, 15.0, 2.3, 30.0); B.box(P('#d9dbd6', 0.5), 18.8, 0, 29.6, 19.0, 2.3, 30.0); for (let i = 0; i < 8; i++) B.box(P(i % 2 ? '#c23b2e' : '#efefe9', 0.6), 15.0 + i * 0.47, 1.0, 29.75, 15.0 + (i + 1) * 0.47, 1.12, 29.8);   // portail et barrière
  // ouvriers (à pied d'œuvre près de la cale, au parc à blocs, sur le quai)
  [[8.2, 28.6, 0], [11.4, 27.9, 1], [25.8, 9.8, 2], [27.6, 5.4, 1], [3.6, 12.6, 0], [13.6, 14.2, 2]].forEach(([x, z, k]) => worker(B, x, z, k));
} };
SPR.chantier_portique = { cases: [3, 3], seed: 503, opts: { aoR: 0.6, yCut: -0.4 }, build(B) { craneLeg(B, CR.z1, 1); craneTop(B); shadowPlane(B, CR.xc - 4, CR.z1 - 1.2, CR.xc + 4, CR.z1 + 1.8); } };
// coques : 4 types × 4 étapes ; cadre : L + 2 m × Bm + 4 m ; quille à Y = 0 (le jeu la pose sur les tins à 2 m, ou à flot, la flottaison à Tw)
Object.keys(HULLS).forEach((k, i) => [1, 2, 3, 4].forEach(st => { const F = hullFrame(k); SPR['coque_' + k + '_' + st] = { cases: [F.W / 10, F.D / 10], seed: 520 + i * 4 + st, opts: { aoR: 0.45, yCut: st === 2 ? -3.2 : -0.4 }, build(B) { hullStage(B, k, st); } }; }));
// ponton d'armement : estacade sur pieux, bittes, grue d'armement à flèche, passerelle, remorqueur à couple (dessiné à flot devant le chantier)
const PT = { v3: false };   // ponton d'armement v3 (?cn=v2) : 50 m au lieu de 28, grue et passerelle repoussées pour laisser 16 m d'eau libre entre la tête du quai et l'étrave
SPR.chantier_ponton = { cases: [3, 1], seed: 540, opts: { aoR: 0.6, yCut: -1.2 }, build(B) {
  const deck = Mx.conc(), z0 = 1.6, z1 = 4.0, L = PT.v3 ? 50 : 28;
  for (let x = 0.8; x < L; x += 3.2) [z0 + 0.3, z1 - 0.3].forEach(z => B.cyl(P('#4d4f50', 0.7, 0.3), x, -1.2, z, 0.28, 2.2, 10));   // pieux
  B.box(deck, 0, 0.6, z0, L, 1.0, z1); B.box(P('#9e998e', 0.9), 0, 0.3, z0 - 0.05, L, 0.6, z0 + 0.25); B.box(P('#9e998e', 0.9), 0, 0.3, z1 - 0.25, L, 0.6, z1 + 0.05);
  B.box(P('#d6a832', 0.6), 0, 1.0, z1 - 0.12, L, 1.02, z1 - 0.02);
  for (let x = 2; x < L; x += 4.5) { [z0 + 0.3, z1 - 0.3].forEach(z => { B.cyl(P('#2f3336', 0.5, 0.5), x, 1.0, z, 0.16, 0.35, 8); }); }
  for (let x = 1.2; x < L; x += 2.3) B.box(P('#1d1f21', 0.9), x - 0.4, 0.25, z1 + 0.05, x + 0.4, 0.75, z1 + 0.3);   // défenses en caoutchouc
  // grue d'armement à flèche relevable (colonne, cabine, flèche en treillis)
  const cx = PT.v3 ? 17 : 13, cz = (z0 + z1) / 2, y = P(OCRE, 0.55, 0.25); B.box(P('#4b5055', 0.6, 0.4), cx - 1.0, 1.0, cz - 1.0, cx + 1.0, 1.6, cz + 1.0); B.cyl(y, cx, 1.6, cz, 0.55, 9.5, 12);
  B.box(y, cx - 1.4, 11.1, cz - 1.1, cx + 1.2, 12.6, cz + 1.1); B.box(P('#2a3440', 0.2, 0.3), cx + 1.2, 11.4, cz - 0.9, cx + 1.22, 12.3, cz + 0.2); B.box(P('#5b6167', 0.6, 0.4), cx - 3.0, 11.2, cz - 0.9, cx - 1.4, 12.2, cz + 0.9);   // cabine, contrepoids
  const jb = (a, b) => seg3(B, y, a, b, 0.09), j0 = [cx + 0.6, 12.4, cz], j1 = [cx + 7.5, 22.5, cz + 6.2];
  [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]].forEach(([a, b]) => jb([j0[0] + a * 0.3, j0[1] + b * 0.3, j0[2] + a], [j1[0] + a * 0.1, j1[1] + b * 0.1, j1[2] + a * 0.2]));
  for (let t = 0.1; t < 0.95; t += 0.12) { const p = k => j0[k] + (j1[k] - j0[k]) * t, q = k => j0[k] + (j1[k] - j0[k]) * (t + 0.06); jb([p(0) - 0.15, p(1), p(2) - 0.5], [q(0) + 0.15, q(1), q(2) + 0.5]); }
  seg3(B, P('#2b2f34', 0.4, 0.6), j1, [j1[0], 9.0, j1[2]], 0.035); B.box(P('#e0b232', 0.5), j1[0] - 0.3, 8.4, j1[2] - 0.3, j1[0] + 0.3, 9.0, j1[2] + 0.3);
  const gx = PT.v3 ? 29 : 22; B.box(P('#8a9096', 0.5, 0.4), gx, 1.0, z1 - 0.1, gx + 3.4, 1.1, z1 + 1.4);   // passerelle
  lampMast(B, PT.v3 ? 48.2 : 26.8, z0 + 0.3, 9); worker(B, 4.2, 2.8, 1, 1.0); worker(B, PT.v3 ? 35.0 : 21.0, 2.4, 2, 1.0); if (PT.v3) { lampMast(B, 7.5, z0 + 0.3, 9); worker(B, 12.0, 3.0, 3, 1.0); }
} };
// décor de la zone du chantier (cases libres hors emplacement 3 × 3) : dalle de stockage inscrite dans la case, matériaux, élévateur à bateaux
function yardSlab(B) { B.box(P('#a9a59b', 0.9), 0.5, -0.3, 0.5, 9.5, 0, 9.5); B.box(Mx.conc(), 0.55, 0, 0.55, 9.45, 0.02, 9.45); }
SPR.chantier_stock = { cases: [1, 1], seed: 550, opts: { aoR: 0.5 }, build(B) {
  yardSlab(B); plates(B, 1.2, 1.3, 11, 2.0, 5.8); plates(B, 1.4, 4.0, 6, 2.0, 5.2); profiles(B, 1.0, 6.9, 5, 6.2);
  container(B, 7.0, 1.2, 'z', '#a5432f'); B.box(P('#2c2f33', 0.9), 7.0, 0, 7.2, 9.4, 2.5, 7.22);
  const coil = new THREE.CylinderGeometry(0.75, 0.75, 0.9, 18); coil.rotateX(Math.PI / 2); coil.translate(8.0, 0.75, 8.5); B.add(P('#7b8086', 0.4, 0.6), coil);
  worker(B, 6.4, 7.6, 0);
} };
SPR.chantier_bloc = { cases: [1, 1], seed: 551, opts: { aoR: 0.5 }, build(B) {
  yardSlab(B); const sh = Mx.tole('#8d5242'), fr = P('#6b4032', 0.7, 0.2), wd = Mx.wood('#6e563f');
  // bloc de double fond et de bouchain : bordé courbe, varangues et lisses apparentes
  [1.6, 4.2, 6.8].forEach(x => B.box(wd, x - 0.35, 0, 1.4, x + 0.35, 0.7, 7.8));
  const z0 = 1.2, z1 = 8.2, x0 = 1.0, x1 = 7.6, y0 = 0.7; B.box(sh, x0, y0, z0, x1, y0 + 0.18, z1);
  for (let i = 0; i < 6; i++) { const a0 = i / 6 * Math.PI / 2, a1 = (i + 1) / 6 * Math.PI / 2, r = 2.6, za = z1 - r + Math.sin(a0) * r, zb = z1 - r + Math.sin(a1) * r, ya = y0 + r - Math.cos(a0) * r, yb = y0 + r - Math.cos(a1) * r;
    B.quad(sh, [x0, ya, za], [x1, ya, za], [x1, yb, zb], [x0, yb, zb]); }   // bouchain arrondi
  for (let x = x0 + 0.6; x < x1; x += 1.1) { B.box(fr, x - 0.06, y0 + 0.18, z0 + 0.2, x + 0.06, y0 + 1.1, z1 - 2.2); segYZ(B, fr, x, y0 + 0.4, z1 - 2.4, y0 + 2.4, z1 - 0.15, 0.12, 0.25); }
  for (let z = z0 + 0.8; z < z1 - 2.4; z += 1.3) B.box(fr, x0, y0 + 1.1, z - 0.05, x1, y0 + 1.2, z + 0.05);
  scaffold(B, x0, x1 - 0.4, z1 + 0.1, 1.4, 2.6, 0); worker(B, 3.2, 9.0, 1); worker(B, 8.3, 4.0, 2, 0);
} };
SPR.chantier_travelift = { cases: [1, 1], seed: 552, opts: { aoR: 0.5 }, build(B) {
  yardSlab(B); const bl = P('#3f6f9a', 0.5, 0.3), tyre = P('#1d1f21', 0.85);
  // élévateur à bateaux : deux poutres latérales sur quatre pieds à roues, sangles sous un yacht
  const TL = WET2.tl, x0 = TL ? 0.7 : 1.3, x1 = TL ? 9.3 : 8.6, za = WET2.t3 ? 2.7 : 1.6, zb = WET2.t3 ? 6.3 : 7.4, h = 7.0;
  [za, zb].forEach(z => { B.box(bl, x0, h - 0.9, z - 0.35, x1, h, z + 0.35); [x0, x1 - 0.6].forEach(x => { B.box(bl, x, 0.9, z - 0.3, x + 0.6, h - 0.9, z + 0.3); const w = new THREE.CylinderGeometry(0.55, 0.55, 0.45, 14); w.rotateX(Math.PI / 2); w.translate(x + 0.3, 0.55, z); B.add(tyre, w); }); });
  B.box(bl, x0, h - 0.6, za, x0 + 0.6, h, zb); B.box(P('#e9e6dd', 0.5), x0 - 0.1, h - 2.4, zb + 0.35, x0 + 1.1, h - 0.95, zb + 1.3); B.box(P('#2a3440', 0.2), x0, h - 2.0, zb + 1.3, x0 + 1.0, h - 1.2, zb + 1.31);   // traverse, cabine
  const H = HULLS.yacht, F = hullFrame('yacht'), sc = WET2.t3 ? 0.38 : TL ? 0.44 : 0.42, YK = WET2.t3 ? 2.1 : 2.4, g = new THREE.Group();   // yacht de 8,4 m (coque du yacht du jeu à l'échelle 0,42)
  const sub = { parts: new Map(), add(m, geo) { geo.scale(sc, sc, sc); geo.translate(WET2.t3 ? 5.0 - 11 * sc : TL ? 0.16 : 1.3, TL ? YK : 2.0, (za + zb) / 2 - F.zc * sc); B.add(m, geo); return this; }, box(m, a, b, c, d, e, f) { const gg = new THREE.BoxGeometry(Math.abs(d - a), Math.abs(e - b), Math.abs(f - c)); gg.translate((a + d) / 2, (b + e) / 2, (c + f) / 2); return this.add(m, gg); }, quad(m, ...q) { B.quad.call({ add: (mm, gg) => this.add(mm, gg) }, m, ...q.slice(0, 4)); return this; }, cyl(m, x, y0, z, r, hh, seg = 10, o = {}) { const gg = new THREE.CylinderGeometry(o.r2 != null ? o.r2 : r, r, hh, seg); gg.translate(x, y0 + hh / 2, z); return this.add(m, gg); }, tri(m, a, b, c) { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute([a, b, c].flat(), 3)); gg.computeVertexNormals(); return this.add(m, gg); } };
  hullStage(sub, 'yacht', 4);
  const strap = P('#2c3e5a', 0.9);
  if (WET2.t3) { const zc = (za + zb) / 2, yk = YK, gold = P('#d6a832', 0.5);   // portique resserré sur la coque ; élingues verticales le long du bordé, passées sous la quille, suspendues aux poutres par des étriers jaunes
    [3.0, 7.0].forEach(x => [-1, 1].forEach(sg => { const zs = zc + sg * 1.25;
      B.box(gold, x - 0.2, h - 1.15, Math.min(zs, sg > 0 ? zb - 0.35 : za + 0.35), x + 0.2, h - 0.9, Math.max(zs, sg > 0 ? zb - 0.35 : za + 0.35));   // étrier : de la poutre à l'élingue
      B.box(strap, x - 0.17, yk + 0.5, zs - 0.035, x + 0.17, h - 1.15, zs + 0.035);   // élingue verticale
      segYZ(B, strap, x, yk + 0.5, zs, yk + 0.01, zc + sg * 0.1, 0.34, 0.07); }));   // sous la quille
  }
  else if (TL) { const zc = (za + zb) / 2, yk = 2.4; [3.0, 7.0].forEach(x => { const pts = [[h - 0.9, za + 0.35], [yk + 1.0, zc - 1.05], [yk + 0.02, zc], [yk + 1.0, zc + 1.05], [h - 0.9, zb - 0.35]]; for (let i = 0; i < 4; i++) segYZ(B, strap, x, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.32, 0.07); });   // sangles : de la poutre sous la coque, de part et d'autre de la quille
    [3.0, 7.0].forEach(x => { B.box(P('#d6a832', 0.5), x - 0.2, h - 1.0, za - 0.1, x + 0.2, h - 0.9, za + 0.4); B.box(P('#d6a832', 0.5), x - 0.2, h - 1.0, zb - 0.4, x + 0.2, h - 0.9, zb + 0.1); }); }   // palonniers jaunes
  else [2.8, 6.2].forEach(x => { [za, zb].forEach(z => B.box(strap, x - 0.12, 1.9, z - 0.05, x + 0.12, h - 0.9, z + 0.05)); });
  worker(B, 9.0, 8.8, 1);
} };
// ---------- v2 (retour de Rémy : « le remorqueur doit ressembler à un vrai remorqueur », « un bateau sous un ponton ne fait pas de sens ») ----------
// chantier_naval_v2 : même chantier, pied du quai immergé sans artefact. chantier_remorqueur_v2 : remorqueur portuaire à propulsion azimutale (type ASD, 28 m × 9,2 m),
// rendu hors de l'eau à partir de la flottaison (Y = 0) : le jeu le pose sur l'eau, trace sillage, ombre portée et aussière.
SPR.chantier_naval_v2 = { cases: SPR.chantier_naval.cases, seed: SPR.chantier_naval.seed, opts: SPR.chantier_naval.opts, build(B, o) { WET2.on = true; try { SPR.chantier_naval.build(B, o); } finally { WET2.on = false; } } };
export const TUG = { L: 28, B: 8.4, FR: 2.0 };   // longueur, largeur hors membres, marge du cadre de l'image (m) ; proue vers +X, flottaison à Y = 0
export const tugPlan = t => {   // demi-largeur relative (0..1) du contour à la flottaison, t : 0 tableau arrière, 1 étrave
  if (t < 0.1) return 0.8 + 0.2 * Math.sqrt(Math.max(0, 1 - Math.pow(1 - t / 0.1, 2)));
  if (t < 0.56) return 1;
  return Math.pow(Math.max(0, 1 - Math.pow((t - 0.56) / 0.44, 1.7)), 0.6);
};
const tugDeck = t => 2.05 + 2.5 * Math.pow(Math.max(0, (t - 0.58) / 0.42), 2.0) + 0.12 * (1 - t);   // pont : franc-bord bas à l'arrière, tonture à l'étrave (m au-dessus de l'eau)
function tugBuild(B) {
  const L = TUG.L, Bm = TUG.B, cx = L / 2 + TUG.FR, cz = Bm / 2 + TUG.FR, xAt = t => cx - L / 2 + t * L;
  const red = P('#c4392d', 0.55, 0.1), boot = P('#171b21', 0.7), fend = P('#14161a', 0.95), deckM = P('#59635f', 0.9), bulw = P('#cf4a3b', 0.55), white = P('#eef0ee', 0.55), grey = P('#9aa2a8', 0.6, 0.3),
    dark = mat('verre_tug', { color: '#3a5a72', roughness: 0.12, metalness: 0.4 }), steel = P('#4c535a', 0.5, 0.6), blk = P('#222629', 0.6, 0.3), stripe = P('#c8382c', 0.55), ora = P('#e0742a', 0.6);
  const N = 44, T = []; for (let i = 0; i <= N; i++) T.push(Math.pow(i / N, 1.0));
  const half = (t, y) => { const f = y / tugDeck(t); return Bm / 2 * tugPlan(t) * (1 + (t > 0.55 ? 0.22 : 0.05) * f * (t > 0.55 ? Math.pow((t - 0.55) / 0.45, 0.8) + 0.3 : 1)); };
  const pt = (t, y, sg, off = 0) => [xAt(t) + (t > 0.9 ? 0 : 0), y, cz + sg * (half(t, y) + off)];
  const strip = (m, y0, y1, off0, off1, t0 = 0, t1 = 1) => { for (let i = 0; i < N; i++) { if (T[i] < t0 - 1e-6 || T[i + 1] > t1 + 1e-6) continue;
    [1, -1].forEach(sg => { const a = pt(T[i], Math.min(y0, tugDeck(T[i]) + 5), sg, off0), b = pt(T[i + 1], y0, sg, off0), c = pt(T[i + 1], y1, sg, off1), d = pt(T[i], y1, sg, off1); B.quad(m, a, b, c, d); }); } };
  // coque : bandes par hauteur (flottaison noire, œuvres mortes rouges), le pont suit la tonture
  const lvl = (t, k) => [0, 0.45, tugDeck(t)][k];
  for (let k = 0; k < 2; k++) for (let i = 0; i < N; i++) [1, -1].forEach(sg => { const t0 = T[i], t1 = T[i + 1]; B.quad(k === 0 ? boot : red, pt(t0, lvl(t0, k), sg), pt(t1, lvl(t1, k), sg), pt(t1, lvl(t1, k + 1), sg), pt(t0, lvl(t0, k + 1), sg)); });
  // tableau arrière et étrave : fermés par le pont et le contour
  for (let i = 0; i < N; i++) { const t0 = T[i], t1 = T[i + 1]; B.quad(deckM, pt(t0, tugDeck(t0), 1), pt(t1, tugDeck(t1), 1), pt(t1, tugDeck(t1), -1), pt(t0, tugDeck(t0), -1)); }
  { const t = 0; B.quad(red, pt(t, 0, -1), pt(t, 0, 1), pt(t, tugDeck(t), 1), pt(t, tugDeck(t), -1)); }
  // pavois : plat-bord rouge de 0,85 m (1,05 m à l'étrave), face intérieure et liston
  const bh = t => 0.85 + 0.25 * Math.pow(Math.max(0, (t - 0.7) / 0.3), 1.5);
  for (let i = 0; i < N; i++) { const t0 = T[i], t1 = T[i + 1]; [1, -1].forEach(sg => { const o = -0.12;
    B.quad(red, pt(t0, tugDeck(t0), sg), pt(t1, tugDeck(t1), sg), pt(t1, tugDeck(t1) + bh(t1), sg), pt(t0, tugDeck(t0) + bh(t0), sg));
    B.quad(bulw, pt(t0, tugDeck(t0), sg, o), pt(t1, tugDeck(t1), sg, o), pt(t1, tugDeck(t1) + bh(t1), sg, o), pt(t0, tugDeck(t0) + bh(t0), sg, o));
    B.quad(P('#d9d6cf', 0.5), pt(t0, tugDeck(t0) + bh(t0), sg, 0.02), pt(t1, tugDeck(t1) + bh(t1), sg, 0.02), pt(t1, tugDeck(t1) + bh(t1), sg, o), pt(t0, tugDeck(t0) + bh(t0), sg, o)); }); }
  // bourrelet de défense continu (cordon de caoutchouc noir autour de la coque, étrave comprise) : deux rangs de profil trapézoïdal
  for (let i = 0; i < N; i++) { const t0 = T[i], t1 = T[i + 1]; if (t0 < 0.06) continue; [1, -1].forEach(sg => { const yb = t => tugDeck(t) - 0.85, yt = t => tugDeck(t) - 0.18;
    B.quad(fend, pt(t0, yb(t0), sg, 0.0), pt(t1, yb(t1), sg, 0.0), pt(t1, yb(t1) + 0.12, sg, 0.34), pt(t0, yb(t0) + 0.12, sg, 0.34));
    B.quad(fend, pt(t0, yb(t0) + 0.12, sg, 0.34), pt(t1, yb(t1) + 0.12, sg, 0.34), pt(t1, yt(t1) - 0.12, sg, 0.34), pt(t0, yt(t0) - 0.12, sg, 0.34));
    B.quad(fend, pt(t0, yt(t0) - 0.12, sg, 0.34), pt(t1, yt(t1) - 0.12, sg, 0.34), pt(t1, yt(t1), sg, 0.0), pt(t0, yt(t0), sg, 0.0)); }); }
  // pneus d'étrave (poussée) : trois gros boudins noirs verticaux à la proue
  [-0.28, 0, 0.28].forEach(k => { const t = 0.985, x = xAt(t) + 0.15, z = cz + k * Bm * 0.36; const g = new THREE.CylinderGeometry(0.33, 0.33, 1.5, 12); g.translate(x - Math.abs(k) * 0.9, tugDeck(1) - 0.35, z); B.add(fend, g); });
  // ---- pont : écoutille, bittes, treuil de remorquage, portique de remorquage arrière, guindeau d'avant ----
  const yD = t => tugDeck(t), bollard = (x, z, y) => { B.cyl(blk, x, y, z, 0.2, 0.4, 10, { r2: 0.16 }); B.cyl(blk, x, y + 0.4, z, 0.26, 0.1, 10); };
  [0.16, 0.34, 0.74, 0.86].forEach(t => [1, -1].forEach(sg => bollard(xAt(t), cz + sg * (half(t, yD(t)) - 0.5), yD(t))));
  // treuil de remorquage : tambour à axe transversal sur socle, flasques, frein ; ligne de remorque enroulée
  { const x0 = xAt(0.2), y0 = yD(0.2); B.box(steel, x0 - 1.3, y0, cz - 1.9, x0 + 1.3, y0 + 0.5, cz + 1.9);
    const drum = new THREE.CylinderGeometry(0.85, 0.85, 2.3, 18); drum.rotateX(Math.PI / 2); drum.translate(x0, y0 + 1.35, cz); B.add(P('#d9902c', 0.5, 0.4), drum);
    [-1, 1].forEach(sg => { const f = new THREE.CylinderGeometry(1.15, 1.15, 0.12, 18); f.rotateX(Math.PI / 2); f.translate(x0, y0 + 1.35, cz + sg * 1.2); B.add(steel, f); });
    const rope = new THREE.CylinderGeometry(0.9, 0.9, 2.1, 18); rope.rotateX(Math.PI / 2); rope.translate(x0, y0 + 1.35, cz); B.add(P('#c9b88e', 0.95), rope);
    B.box(P('#2a2e32', 0.6), x0 + 0.9, y0 + 0.5, cz - 1.9, x0 + 1.5, y0 + 1.5, cz - 1.2); }
  // portique de remorquage (arche) en poupe + rouleau d'extrémité
  { const x0 = xAt(0.055), y0 = yD(0.055); [-1, 1].forEach(sg => B.box(P('#d6d9d6', 0.5, 0.3), x0 - 0.2, y0, cz + sg * 2.5 - 0.2, x0 + 0.2, y0 + 2.9, cz + sg * 2.5 + 0.2)); B.box(P('#d6d9d6', 0.5, 0.3), x0 - 0.22, y0 + 2.7, cz - 2.7, x0 + 0.22, y0 + 3.05, cz + 2.7);
    const rl = new THREE.CylinderGeometry(0.16, 0.16, 5.2, 10); rl.rotateX(Math.PI / 2); rl.translate(xAt(0) - 0.15, y0 + 0.55, cz); B.add(steel, rl); const rr = new THREE.CylinderGeometry(0.2, 0.2, 5.0, 10); rr.rotateX(Math.PI / 2); rr.translate(x0 - 0.45, y0 + 2.9, cz); B.add(P('#b8bec3', 0.4, 0.6), rr); }
  // guindeau d'avant, chaumard et manchon de remorquage avant
  { const x0 = xAt(0.84), y0 = yD(0.84); B.box(steel, x0 - 0.8, y0, cz - 0.9, x0 + 0.8, y0 + 0.5, cz + 0.9); const g = new THREE.CylinderGeometry(0.4, 0.4, 1.7, 14); g.rotateX(Math.PI / 2); g.translate(x0, y0 + 0.85, cz); B.add(P('#d9902c', 0.5, 0.4), g); B.box(blk, x0 + 0.9, y0, cz - 0.3, x0 + 1.25, y0 + 0.75, cz + 0.3);
    bollard(xAt(0.93), cz, yD(0.93)); }
  B.box(P('#aab1b6', 0.55, 0.3), xAt(0.46), yD(0.46), cz - 0.7, xAt(0.46) + 1.5, yD(0.46) + 0.18, cz + 0.7);   // écoutille de pont
  // ---- superstructures ----
  const dX0 = xAt(0.24), dX1 = xAt(0.64), y0 = yD(0.4), W1 = Bm / 2 - 1.45;   // grand rouf : demi-largeur 3,15 m, coursives de 1,45 m
  B.box(white, dX0, y0, cz - W1, dX1, y0 + 2.95, cz + W1);
  B.box(P('#d8dcdd', 0.6), dX0 - 0.05, y0 + 2.95, cz - W1 - 0.05, dX1 + 0.05, y0 + 3.08, cz + W1 + 0.05);   // toit du rouf, léger débord
  // hublots (face +Z éclairée, face avant +X, face -Z) et portes étanches
  for (let i = 0; i < 6; i++) { const x = dX0 + 1.2 + i * 1.75; B.box(dark, x, y0 + 1.55, cz + W1, x + 0.95, y0 + 2.4, cz + W1 + 0.05); B.box(grey, x - 0.06, y0 + 1.49, cz + W1, x + 1.01, y0 + 1.55, cz + W1 + 0.06); }
  B.box(grey, dX0 + 0.2, y0, cz + W1, dX0 + 1.05, y0 + 1.9, cz + W1 + 0.06); B.box(P('#c8382c', 0.55), dX1 - 1.1, y0, cz + W1, dX1 - 0.25, y0 + 1.9, cz + W1 + 0.06);
  for (let i = 0; i < 3; i++) { const z = cz - W1 + 0.7 + i * 2.0; B.box(dark, dX1, y0 + 1.5, z, dX1 + 0.05, y0 + 2.4, z + 1.25); }
  // timonerie haute, avancée et débordante : vitrage enveloppant incliné, ailes de passerelle
  const wY = y0 + 3.08, wX0 = xAt(0.43), wX1 = xAt(0.665), wW = 3.35, wH = 2.4;
  B.box(white, wX0, wY, cz - wW, wX1 - 0.6, wY + wH, cz + wW);   // volume arrière de la timonerie
  { const a = [wX1 - 0.6, wY, cz - wW], b = [wX1 - 0.6, wY, cz + wW], c = [wX1 + 0.35, wY + 0.55, cz + wW], d = [wX1 + 0.35, wY + 0.55, cz - wW]; B.quad(white, a, b, c, d);   // soubassement incliné
    B.quad(dark, [wX1 + 0.35, wY + 0.55, cz - wW + 0.2], [wX1 + 0.35, wY + 0.55, cz + wW - 0.2], [wX1 - 0.6, wY + wH - 0.1, cz + wW - 0.2], [wX1 - 0.6, wY + wH - 0.1, cz - wW + 0.2]); }   // glace avant
  { const x = wX1 - 0.6; [1, -1].forEach(sg => { const o = [x, wY + 0.55, cz + sg * wW], p2 = [wX1 + 0.35, wY + 0.55, cz + sg * wW], q = [x, wY + wH - 0.1, cz + sg * wW];
    B.tri(dark, o, p2, q); }); }
  for (let i = 0; i < 5; i++) { const xx = wX0 + 0.5 + i * 1.5; B.box(dark, xx, wY + 0.7, cz + wW, xx + 1.2, wY + 1.95, cz + wW + 0.05); B.box(dark, xx, wY + 0.7, cz - wW - 0.05, xx + 1.2, wY + 1.95, cz - wW); }
  { const mw = P('#eceeee', 0.5); for (let k = 0; k <= 6; k++) { const z = cz - wW + 0.2 + k * (2 * wW - 0.4) / 6; seg3(B, mw, [wX1 + 0.38, wY + 0.55, z], [wX1 - 0.58, wY + wH - 0.1, z], 0.05); } }   // montants de la glace avant
  for (let i = 0; i <= 5; i++) { const xx = wX0 + 0.5 + i * 1.5 - 0.15; B.box(P('#eceeee', 0.5), xx, wY + 0.7, cz + wW, xx + 0.1, wY + 1.95, cz + wW + 0.07); }
  B.box(P('#e3e6e6', 0.55), wX0 - 0.05, wY + wH, cz - wW - 0.2, wX1 + 0.4, wY + wH + 0.14, cz + wW + 0.2);   // toit de la timonerie, léger débord
  [1, -1].forEach(sg => { const z0 = cz + sg * wW, z1 = cz + sg * (wW + 1.05); B.box(white, wX1 - 2.4, wY, Math.min(z0, z1), wX1 - 0.4, wY + 0.9, Math.max(z0, z1)); B.box(white, wX1 - 2.4, wY + 0.9, z1 - 0.02, wX1 - 0.4, wY + 1.0, z1 + 0.02);   // ailes de passerelle
    B.box(P(sg > 0 ? '#3a9a52' : '#c8382c', 0.4), wX1 - 1.0, wY + 1.0, z1 - 0.12, wX1 - 0.7, wY + 1.35, z1 + 0.12); });   // feux de côté (tribord vert, bâbord rouge)
  // cheminées jumelles, mât radar, tourelle de lance d'incendie, projecteurs
  [-1, 1].forEach(sg => { const fx = xAt(0.33), fz = cz + sg * 1.85; B.box(white, fx - 0.75, y0 + 3.08, fz - 0.62, fx + 0.75, y0 + 6.3, fz + 0.62); B.box(stripe, fx - 0.77, y0 + 5.3, fz - 0.64, fx + 0.77, y0 + 5.9, fz + 0.64); B.box(blk, fx - 0.78, y0 + 5.9, fz - 0.65, fx + 0.78, y0 + 6.5, fz + 0.65); B.box(P('#3a3e42', 0.8), fx - 0.55, y0 + 6.5, fz - 0.42, fx + 0.55, y0 + 6.52, fz + 0.42); });
  const mx = wX0 + 1.8; B.box(P('#d8dcdd', 0.5, 0.3), mx - 0.08, wY + wH + 0.14, cz - 0.08, mx + 0.08, wY + wH + 2.7, cz + 0.08); B.box(P('#d8dcdd', 0.5), mx - 0.9, wY + wH + 2.1, cz - 0.05, mx + 0.9, wY + wH + 2.25, cz + 0.05); B.box(P('#f4f4f1', 0.5), mx - 0.9, wY + wH + 2.7, cz - 0.28, mx + 0.9, wY + wH + 2.95, cz + 0.28); B.box(P('#f6f4ea', 0.3), mx - 0.15, wY + wH + 2.95, cz - 0.15, mx + 0.15, wY + wH + 3.2, cz + 0.15);
  { const fx = wX1 - 0.9, fy = wY + wH + 0.14; [-1, 1].forEach(sg => { B.cyl(P('#c8382c', 0.5), fx, fy, cz + sg * 1.4, 0.28, 1.0, 10); const g = new THREE.CylinderGeometry(0.1, 0.1, 1.5, 8); g.rotateZ(Math.PI / 2 - 0.45); g.translate(fx + 0.55, fy + 1.25, cz + sg * 1.5); B.add(P('#c8382c', 0.5), g); });
    B.box(P('#f0efe9', 0.5), fx - 0.4, fy, cz - 0.4, fx + 0.4, fy + 0.5, cz + 0.4); [-0.8, 0.8].forEach(dz => B.box(P('#f6f1d6', 0.2), fx + 0.25, fy + 0.5, cz + dz - 0.2, fx + 0.65, fy + 0.85, cz + dz + 0.2)); }   // lances d'incendie, projecteurs
  [-1, 1].forEach(sg => { const g = new THREE.CylinderGeometry(0.34, 0.34, 1.7, 12); g.rotateZ(Math.PI / 2); g.translate(dX0 + 2.2, y0 + 3.5, cz + sg * 2.3); B.add(ora, g); });   // radeaux de survie
  const rail = P('#d8dcdd', 0.5, 0.4); [[dX0, dX1]].forEach(([a, b]) => [1, -1].forEach(sg => { B.box(rail, a, y0 + 3.08 + 0.9, cz + sg * (W1 + 0.0) - 0.02, b, y0 + 3.08 + 0.95, cz + sg * W1 + 0.02); for (let x = a; x <= b; x += 1.6) B.box(rail, x - 0.025, y0 + 3.08, cz + sg * W1 - 0.025, x + 0.025, y0 + 3.08 + 0.95, cz + sg * W1 + 0.025); }));
  // lumières : feu de mât blanc, feu de poupe
  B.box(P('#f4f1de', 0.2), mx - 0.08, wY + wH + 3.2, cz - 0.08, mx + 0.08, wY + wH + 3.4, cz + 0.08); B.box(P('#f4f1de', 0.2), xAt(0.02), yD(0.02) + 0.9, cz - 0.15, xAt(0.02) + 0.18, yD(0.02) + 1.2, cz + 0.15);
  // ombre portée sur l'eau
  shadowPlane(B, 0.2, 0.2, L + 2 * TUG.FR - 0.2, Bm + 2 * TUG.FR - 0.2, 0.004);
}
SPR.chantier_remorqueur_v2 = { cases: [(TUG.L + 2 * TUG.FR) / 10, (TUG.B + 2 * TUG.FR) / 10], seed: 560, opts: { aoR: 0.7, yCut: -0.06, exposure: 1.02 }, build: tugBuild };
SPR.chantier_travelift_v2 = { cases: SPR.chantier_travelift.cases, seed: SPR.chantier_travelift.seed, opts: SPR.chantier_travelift.opts, build(B, o) { WET2.tl = true; try { SPR.chantier_travelift.build(B, o); } finally { WET2.tl = false; } } };   // élévateur à bateaux : yacht centré dans le portique, sangles sous la coque (v1 : sangles dans le vide, yacht plus long que le portique)

// ---------- v3 (audit du chantier naval v2) : vrai yacht à moteur, remorqueur plus petit, ponton allongé, élévateur resserré ----------
// Yacht de 20 m : coque peinte (liston bleu), pont de teck, rouf de salon à vitrage continu et pare-brise incliné, flybridge à hard-top, arche radar, plateforme de bain, filières.
// Niveau 3 : à flot, aménagement en cours (rouf et vitrage posés, pas de flybridge, d'arche radar ni de filières) ; niveau 4 : livré.
function yachtV3(B, lvl) {
  const H = HULLS.yacht, F = hullFns(H, 0), zc = FR.zm + H.Bm / 2, Dk = s => F.deck(s), x = s => FR.x0 + s * H.L, hf = (s, y) => F.half(s, y), hd = s => hf(s, Dk(s) - 0.05);
  const wht = P('#f4f5f6', 0.32), whtD = P('#e3e6e8', 0.4), glass = mat('verre_yacht', { color: '#243346', roughness: 0.1, metalness: 0.45 }), teak = Mx.wood('#b08f63'), grey = P('#8f979d', 0.5, 0.5), navy = P('#24324e', 0.5), cush = P('#e9e4d6', 0.8), steel = P('#c9ced3', 0.3, 0.7);
  const y0 = Dk(0.6), wS = hd(0.55) * 0.82;   // pont principal du rouf, demi-largeur du rouf
  // hublots de coque (bandes sombres sur le bordé, de chaque bord)
  for (let s = 0.34; s < 0.8; s += 0.075) [1, -1].forEach(sg => { const y = Dk(s) - 0.78; B.box(glass, x(s), y, zc + sg * (hf(s, y) + 0.035) - 0.02, x(s) + 0.5, y + 0.26, zc + sg * (hf(s, y) + 0.035) + 0.02); });
  // pont de teck arrière, cockpit
  B.box(teak, x(0.62), Dk(0.8) - 0.02, zc - hd(0.8) * 0.94, x(0.985), Dk(0.8) + 0.03, zc + hd(0.8) * 0.94);
  B.box(teak, x(0.5), Dk(0.5) - 0.02, zc - hd(0.5) * 0.94, x(0.62), Dk(0.5) + 0.03, zc + hd(0.5) * 0.94);
  B.box(teak, x(0.995), Dk(1) - 0.85, zc - hd(1) * 0.92, x(1) + 1.15, Dk(1) - 0.72, zc + hd(1) * 0.92);   // plateforme de bain
  B.box(P('#2c3138', 0.7), x(0.9), Dk(0.9) + 0.03, zc - 0.9, x(0.97), Dk(0.9) + 0.5, zc + 0.9);   // banquette de cockpit
  B.box(cush, x(0.9) + 0.01, Dk(0.9) + 0.5, zc - 0.88, x(0.965), Dk(0.9) + 0.58, zc + 0.88);
  // salon : volume blanc, ceinture de vitrage, montants, pare-brise incliné, toit débordant
  const sa = 0.36, sb = 0.76, hS = 1.3;
  B.box(wht, x(sa), y0, zc - wS, x(sb), y0 + 0.4, zc + wS);   // soubassement plein
  B.box(wht, x(sa), y0 + 1.0, zc - wS, x(sb), y0 + hS, zc + wS);   // bandeau haut
  B.box(glass, x(sa) + 0.1, y0 + 0.4, zc - wS - 0.025, x(sb) - 0.05, y0 + 1.0, zc + wS + 0.025);   // vitrage continu (les deux bords en un seul volume sombre)
  for (let s = sa + 0.06; s < sb; s += 0.07) [1, -1].forEach(sg => B.box(wht, x(s), y0 + 0.4, zc + sg * (wS + 0.03) - 0.025, x(s) + 0.1, y0 + 1.0, zc + sg * (wS + 0.03) + 0.025));   // montants
  B.box(glass, x(sb), y0 + 0.4, zc - wS * 0.8, x(sb) + 0.03, y0 + 1.0, zc + wS * 0.8);   // baie arrière
  B.quad(glass, [x(sa) - 0.95, y0 + 0.4, zc + wS * 0.94], [x(sa) - 0.95, y0 + 0.4, zc - wS * 0.94], [x(sa) + 0.05, y0 + hS - 0.05, zc - wS * 0.9], [x(sa) + 0.05, y0 + hS - 0.05, zc + wS * 0.9]);   // pare-brise incliné
  B.box(wht, x(sa) - 0.95, y0, zc - wS * 0.94, x(sa), y0 + 0.4, zc + wS * 0.94);   // étrave du rouf
  [1, -1].forEach(sg => B.tri(wht, [x(sa) - 0.95, y0 + 0.4, zc + sg * wS * 0.94], [x(sa) + 0.05, y0 + hS - 0.05, zc + sg * wS * 0.9], [x(sa) + 0.05, y0 + 0.4, zc + sg * wS]));
  B.box(whtD, x(sa) - 0.1, y0 + hS, zc - wS - 0.1, x(sb) + 0.35, y0 + hS + 0.12, zc + wS + 0.1);   // toit
  // proue : plage avant, bain de soleil, guindeau, balcon
  B.box(cush, x(0.12), Dk(0.12) + 0.02, zc - hd(0.12) * 0.55, x(0.28), Dk(0.12) + 0.16, zc + hd(0.12) * 0.55);
  B.box(grey, x(0.05), Dk(0.05), zc - 0.28, x(0.08), Dk(0.05) + 0.2, zc + 0.28);
  if (lvl >= 4) {
    // flybridge : pont, console, pare-brise, hard-top sur montants, arche radar, mât
    const y1 = y0 + hS + 0.12, fa = 0.5, fb = 0.76, wF = hd(0.6) * 0.62;
    B.box(whtD, x(fa), y1, zc - wF, x(fb), y1 + 0.12, zc + wF);
    B.box(P('#d9dde0', 0.4, 0.4), x(fa) + 0.1, y1 + 0.12, zc - 0.55, x(fa) + 0.9, y1 + 0.85, zc + 0.55);   // console de barre
    B.quad(glass, [x(fa) + 0.9, y1 + 0.85, zc + 0.55], [x(fa) + 0.9, y1 + 0.85, zc - 0.55], [x(fa) + 0.35, y1 + 1.25, zc - 0.5], [x(fa) + 0.35, y1 + 1.25, zc + 0.5]);   // glace de barre
    B.box(navy, x(fb) - 0.9, y1 + 0.12, zc - wF * 0.9, x(fb) - 0.1, y1 + 0.55, zc + wF * 0.9); B.box(cush, x(fb) - 0.88, y1 + 0.55, zc - wF * 0.88, x(fb) - 0.12, y1 + 0.63, zc + wF * 0.88);   // banquette
    [[fa + 0.01, 1], [fa + 0.01, -1], [fb - 0.02, 1], [fb - 0.02, -1]].forEach(([s, sg]) => B.box(steel, x(s) - 0.045, y1 + 0.12, zc + sg * (wF - 0.08) - 0.045, x(s) + 0.045, y1 + 2.0, zc + sg * (wF - 0.08) + 0.045));
    B.box(whtD, x(fa) - 0.25, y1 + 2.0, zc - wF - 0.15, x(fb) + 0.3, y1 + 2.12, zc + wF + 0.15);   // hard-top
    [1, -1].forEach(sg => B.box(steel, x(fb) + 0.55, y0 + hS + 0.12, zc + sg * (wF * 0.75) - 0.05, x(fb) + 0.65, y1 + 2.7, zc + sg * (wF * 0.75) + 0.05)); B.box(steel, x(fb) + 0.55, y1 + 2.6, zc - wF * 0.75, x(fb) + 0.65, y1 + 2.7, zc + wF * 0.75);   // arche radar
    B.box(P('#2a2f35', 0.4), x(fb) + 0.42, y1 + 2.7, zc - 0.55, x(fb) + 0.78, y1 + 2.82, zc + 0.55); B.box(steel, x(fb) + 0.6, y1 + 2.82, zc - 0.04, x(fb) + 0.64, y1 + 3.5, zc + 0.04); B.box(P('#f4f1de', 0.2), x(fb) + 0.56, y1 + 3.5, zc - 0.08, x(fb) + 0.68, y1 + 3.62, zc + 0.08);
    // filières : chandeliers et lisse haute le long des deux bords, de l'étrave au tableau
    for (let s = 0.1; s < 0.97; s += 0.055) [1, -1].forEach(sg => B.box(steel, x(s) - 0.02, Dk(s), zc + sg * (hd(s) - 0.08) - 0.02, x(s) + 0.02, Dk(s) + 0.6, zc + sg * (hd(s) - 0.08) + 0.02));
    [1, -1].forEach(sg => { for (let s = 0.1; s < 0.96; s += 0.055) seg3(B, steel, [x(s), Dk(s) + 0.58, zc + sg * (hd(s) - 0.08)], [x(s + 0.055), Dk(s + 0.055) + 0.58, zc + sg * (hd(s + 0.055) - 0.08)], 0.016); });
    B.box(grey, x(0.82), Dk(0.82) + 0.03, zc - 0.7, x(0.93), Dk(0.82) + 0.42, zc + 0.7);   // annexe sur bers
  }
}
function hullStageYachtV3(B, st) { const H = HULLS.yacht; hullShell(B, H, 0, 0, { af: H.af, boot: H.boot, top: H.top, deck: H.deck, lis: '#26324e' }); yachtV3(B, st); }
[3, 4].forEach(st => { const F = hullFrame('yacht'); SPR['coque_yacht_' + st + '_v3'] = { cases: [F.W / 10, F.D / 10], seed: 600 + st, opts: { aoR: 0.45, yCut: -0.4 }, build(B) { hullStageYachtV3(B, st); } }; });
SPR.chantier_ponton_v3 = { cases: [5, 1], seed: SPR.chantier_ponton.seed, opts: SPR.chantier_ponton.opts, build(B, o) { PT.v3 = true; try { SPR.chantier_ponton.build(B, o); } finally { PT.v3 = false; } } };
export const TS = 0.68;   // échelle v3 du remorqueur : 28 m x 8,4 m -> 19 m x 5,7 m (remorqueur de port, plus petit que le cargo de 27 m qu'il tire)
SPR.chantier_remorqueur_v3 = { cases: [(TUG.L + 2 * TUG.FR) * TS / 10, (TUG.B + 2 * TUG.FR) * TS / 10], seed: 561, opts: { aoR: 0.5, yCut: -0.05, exposure: 1.02 }, build(B) { tugBuild(B); B.parts.forEach(p => p.g.forEach(g => g.scale(TS, TS, TS))); } };
SPR.chantier_travelift_v3 = { cases: SPR.chantier_travelift.cases, seed: SPR.chantier_travelift.seed, opts: SPR.chantier_travelift.opts, build(B, o) { WET2.tl = true; WET2.t3 = true; try { SPR.chantier_travelift.build(B, o); } finally { WET2.tl = false; WET2.t3 = false; } } };
export const CHANTIER = SPR;
