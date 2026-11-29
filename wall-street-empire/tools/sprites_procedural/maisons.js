// Visuels « photo » des produits immobiliers (house_wood, house_concrete) : rendu procédural 3D (Three.js 0.160.0, Chromium headless).
// Module chargé par render_maisons.js. Responsable : visuels des produits Immobilier.
// Repère : celui des bâtiments (lib3d.js) : 1 = 1 m, X vers le bas-droit de l'écran, Z vers le bas-gauche, Y = hauteur.
// Caméra en perspective longue focale à l'azimut 45° des sprites isométriques ; soleil haut-gauche (flanc +Z éclairé, flanc +X à l'ombre).
// Aucun texte, aucune marque : la camionnette du chantier vient de vehicules.js (plaques vierges).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { build as buildVehicle } from './vehicules.js';

// ---------- hasard déterministe ----------
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const rgbOf = c => { const n = parseInt(c.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
function vnoise(seed) {   // bruit de valeur 2D lissé (déterministe), renvoie f(x, y) dans [0, 1]
  const R = rng(seed), P = new Float32Array(256 * 256); for (let i = 0; i < P.length; i++) P[i] = R();
  const at = (x, y) => P[((y & 255) << 8) | (x & 255)], s = t => t * t * (3 - 2 * t);
  return (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), fx = s(x - xi), fy = s(y - yi); const a = at(xi, yi), b = at(xi + 1, yi), c = at(xi, yi + 1), d = at(xi + 1, yi + 1); return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy; };
}
const fbm = (n, x, y, o = 4) => { let v = 0, a = 0.5, f = 1, t = 0; for (let i = 0; i < o; i++) { v += a * n(x * f, y * f); t += a; a *= 0.5; f *= 2; } return v / t; };

// ---------- textures (canevas, couleurs sRGB) ----------
function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}
function pix(g, w, h, f) { const d = g.createImageData(w, h), a = d.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = (y * w + x) * 4, c = f(x, y); a[k] = c[0]; a[k + 1] = c[1]; a[k + 2] = c[2]; a[k + 3] = 255; } g.putImageData(d, 0, 0); }
const cl = v => v < 0 ? 0 : v > 255 ? 255 : v;

// Bois lamellé-collé blond : fil le long de u (1024 px = 2 m), lamelles de 4 cm (v : 256 px = 0,25 m), veines fines ondulées, rares nœuds
function woodTex(seed, base = '#d8b583') {
  const N = vnoise(seed), N2 = vnoise(seed + 7), R = rng(seed + 3), [r0, g0, b0] = rgbOf(base), lam = [];
  for (let i = 0; i < 12; i++) lam.push(0.9 + R() * 0.16);
  const knots = []; for (let i = 0; i < 3; i++) knots.push([R() * 1024, R() * 256, 5 + R() * 7]);
  const col = canvasTex(1024, 256, (g, w, h) => pix(g, w, h, (x, y) => {
    const li = Math.floor(y / 20.5), lv = y - li * 20.5, k0 = lam[li % 12];
    const warp = (N(x / 180, y / 40) - 0.5) * 18 + (N2(x / 60, li * 3.1) - 0.5) * 4;
    let yy = y + warp; for (const [kx, ky, kr] of knots) { const dx = (x - kx) / (kr * 3.2), dy = (y - ky) / kr, d2 = dx * dx + dy * dy; if (d2 < 9) yy += (y - ky) * 2.2 / (1 + d2); }
    const grain = Math.sin(yy * 1.9 + N(x / 300, yy / 9) * 6) * 0.5 + 0.5, fine = N2(x / 3, yy * 1.7);
    let k = k0 * (0.93 + 0.1 * grain * grain - 0.05 * fine + (N(x / 90, y / 90) - 0.5) * 0.08);
    if (lv < 1.1) k *= 0.86;   // joint de collage entre lamelles
    for (const [kx, ky, kr] of knots) { const dx = (x - kx) / (kr * 1.3), dy = (y - ky) / kr, d = Math.sqrt(dx * dx + dy * dy); if (d < 1) k *= 0.55 + 0.35 * d; else if (d < 1.4) k *= 0.9 + 0.1 * (d - 1) / 0.4; }
    return [cl(r0 * k), cl(g0 * k * 0.995), cl(b0 * k * 0.97)];
  }));
  col.userData.m = [2, 0.25]; return col;
}
function endTex(seed, base = '#cfa874') {   // bois de bout : cernes, lamelles
  const N = vnoise(seed), [r0, g0, b0] = rgbOf(base);
  const t = canvasTex(128, 128, (g, w, h) => pix(g, w, h, (x, y) => { const d = Math.hypot(x - 64 + (N(x / 20, y / 20) - 0.5) * 12, y + 220); const k = 0.82 + 0.1 * Math.sin(d * 0.9) + (y % 41 < 1.2 ? -0.1 : 0) + (N(x / 4, y / 4) - 0.5) * 0.08; return [cl(r0 * k), cl(g0 * k), cl(b0 * k)]; }));
  t.userData.m = [0.25, 0.25]; return t;
}
// Béton banché : banches de 0,9 × 1,65 m (joints, léger désaffleurement), 6 trous de tirants par banche, nuances par banche, coulures
const BAN_W = 0.9, BAN_H = 1.65;
function bancheTex(base = '#c9c7c1') {
  const W = 1024, H = Math.round(1024 * (2 * BAN_H) / (4 * BAN_W)), ppmX = W / (4 * BAN_W), ppmY = H / (2 * BAN_H);
  const N = vnoise(41), N2 = vnoise(42), R = rng(43), [r0, g0, b0] = rgbOf(base), tone = []; for (let i = 0; i < 8; i++) tone.push(0.95 + R() * 0.08);
  const holes = []; for (let pi = 0; pi < 4; pi++) for (let pj = 0; pj < 2; pj++) for (const fx of [0.2, 0.8]) for (const fy of [0.16, 0.5, 0.84]) holes.push([(pi + fx) * BAN_W * ppmX, (pj + fy) * BAN_H * ppmY]);
  const hr = 0.017 * ppmX;
  const shade = (x, y) => {
    const pi = Math.floor(x / (BAN_W * ppmX)), pj = Math.floor(y / (BAN_H * ppmY)), lx = x - pi * BAN_W * ppmX, ly = y - pj * BAN_H * ppmY;
    let k = tone[(pi + pj * 4) % 8] * (0.97 + 0.06 * fbm(N, x / 70, y / 70, 4)) + (N2(x / 1.6, y / 1.6) - 0.5) * 0.05;
    k += (N(x / 9, y / 140) - 0.5) * 0.025;   // légères traces verticales de la peau de coffrage
    const stain = fbm(N2, x / 40, y / 260, 3); if (stain > 0.62) k -= (stain - 0.62) * 0.18;   // coulures
    if (lx < 1.8 || ly < 1.8) k *= 0.7; else if (lx < 3.2 || ly < 3.2) k *= 1.04;   // joint de banche et arête
    let bump = 0.5; if (lx < 1.6 || ly < 1.6) bump = 0.3;
    for (const [hx, hy] of holes) { const d = Math.hypot(x - hx, y - hy); if (d < hr) { k *= 0.42 + 0.3 * (d / hr); bump = 0.05; } else if (d < hr * 1.7) { k *= 0.94; bump = 0.42; } }
    return [k, bump];
  };
  const col = canvasTex(W, H, (g, w, h) => pix(g, w, h, (x, y) => { const k = shade(x, y)[0]; return [cl(r0 * k), cl(g0 * k), cl(b0 * k * 1.01)]; }));
  const bmp = canvasTex(W, H, (g, w, h) => pix(g, w, h, (x, y) => { const b = shade(x, y)[1] * 255 + (N2(x / 1.3, y / 1.3) - 0.5) * 14; return [cl(b), cl(b), cl(b)]; }), false);
  col.userData.m = bmp.userData.m = [4 * BAN_W, 2 * BAN_H]; return { col, bmp };
}
function concreteTex(seed, base = '#a9a6a0', m = 4) {   // béton coulé (dalle) : nuages, grains
  const N = vnoise(seed), N2 = vnoise(seed + 1), [r0, g0, b0] = rgbOf(base);
  const t = canvasTex(512, 512, (g, w, h) => pix(g, w, h, (x, y) => { const k = 0.9 + 0.16 * fbm(N, x / 60, y / 60) + (N2(x / 1.5, y / 1.5) - 0.5) * 0.08; return [cl(r0 * k), cl(g0 * k), cl(b0 * k)]; }));
  t.userData.m = [m, m]; return t;
}
function dirtTex(seed) {   // terre battue de chantier : brun clair, cailloux, traces
  const N = vnoise(seed), N2 = vnoise(seed + 5), R = rng(seed + 9), peb = []; for (let i = 0; i < 380; i++) peb.push([R() * 512, R() * 512, 0.8 + R() * 2.2, 0.75 + R() * 0.5]);
  const t = canvasTex(512, 512, (g, w, h) => {
    pix(g, w, h, (x, y) => { const f = fbm(N, x / 50, y / 50), k = 0.82 + 0.3 * f + (N2(x / 1.4, y / 1.4) - 0.5) * 0.14; return [cl(152 * k), cl(126 * k), cl(96 * k)]; });
    peb.forEach(([x, y, r, k]) => { g.fillStyle = `rgb(${cl(170 * k)},${cl(160 * k)},${cl(146 * k)})`; g.beginPath(); g.ellipse(x, y, r, r * 0.8, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(40,30,20,.25)'; g.beginPath(); g.ellipse(x + r * 0.3, y + r * 0.4, r, r * 0.5, 0, 0, 7); g.fill(); });
  });
  t.userData.m = [6, 6]; return t;
}
function grassTex(seed, base = [98, 124, 64]) {   // pelouse / pré : 1024 px = 6 m, touffes, plaques sèches, brins
  const N = vnoise(seed), N2 = vnoise(seed + 3), N3 = vnoise(seed + 6);
  const t = canvasTex(1024, 1024, (g, w, h) => pix(g, w, h, (x, y) => { const f = fbm(N, x / 90, y / 90), dry = Math.max(0, fbm(N3, x / 140, y / 140) - 0.52) * 2.2, blade = N2(x / 1.1, y / 3.2), k = 0.7 + 0.32 * f + (blade - 0.5) * 0.42 + (N2(x / 6, y / 6) - 0.5) * 0.12;
    return [cl((base[0] + dry * 52) * k), cl((base[1] + dry * 22) * k), cl((base[2] + dry * 8) * k)]; }));
  t.userData.m = [6, 6]; return t;
}
function groundTex(seed, size, px, colorAt) {   // texture unique du terrain autour de la maison (size m de côté, centrée), colorAt(x, z) -> [r, g, b]
  const t = canvasTex(px, px, (g, w, h) => pix(g, w, h, (i, j) => colorAt((i / w - 0.5) * size, (j / h - 0.5) * size)));
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
}
function paverTex(seed) {   // dalles de béton 1,2 × 0,6 m, joints engazonnés
  const N = vnoise(seed), N2 = vnoise(seed + 2), R = rng(seed + 4), tone = []; for (let i = 0; i < 64; i++) tone.push(0.93 + R() * 0.1);
  const t = canvasTex(512, 512, (g, w, h) => pix(g, w, h, (x, y) => {   // 512 px = 2,4 m
    const bx = Math.floor(x / 256), by = Math.floor(y / 128), lx = x - bx * 256, ly = y - by * 128;
    if (lx < 6 || ly < 6) { const k = 0.6 + 0.5 * N2(x / 2, y / 2); return [cl(80 * k), cl(104 * k), cl(56 * k)]; }
    const k = tone[(bx + by * 5) % 64] * (0.92 + 0.12 * fbm(N, x / 30, y / 30)) + (N2(x / 1.3, y / 1.3) - 0.5) * 0.06; return [cl(196 * k), cl(192 * k), cl(184 * k)];
  }));
  t.userData.m = [2.4, 2.4]; return t;
}
function skyTex(top, mid, hor, w = 8, h = 512) { return canvasTex(w, h, (g) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, top); q.addColorStop(0.55, mid); q.addColorStop(1, hor); g.fillStyle = q; g.fillRect(0, 0, w, h); }); }

// ---------- UV de boîte : fil du bois le long du grand axe, densité en mètres, décalage par pièce ----------
function boxUV(geo, sx, sy, sz, tm, off, long) {   // tm = [m couverts par u, par v] ; long : 0 x, 1 y, 2 z (axe du fil)
  const uv = geo.attributes.uv, dims = [[sz, sy, 2, 1], [sz, sy, 2, 1], [sx, sz, 0, 2], [sx, sz, 0, 2], [sx, sy, 0, 1], [sx, sy, 0, 1]];
  for (let f = 0; f < 6; f++) { const [du, dv, au, av] = dims[f]; const swap = av === long;
    for (let i = 0; i < 4; i++) { const k = f * 4 + i; let u = uv.getX(k), v = uv.getY(k); if (swap) { const t = u; u = v; v = t; }
      const lu = swap ? dv : du, lv = swap ? du : dv; uv.setXY(k, off[0] + u * lu / tm[0], off[1] + v * lv / tm[1]); } }
  // groupes : faces dont la normale suit le fil -> matériau 1 (bois de bout)
  geo.clearGroups(); for (let f = 0; f < 6; f++) geo.addGroup(f * 6, 6, Math.floor(f / 2) === long ? 1 : 0);
  return geo;
}
function worldUVGeo(geo, tm, ox = 0, oy = 0) {   // UV monde (béton banché : banches alignées d'un volume à l'autre)
  const P = geo.attributes.position, Nn = geo.attributes.normal, uv = new Float32Array(P.count * 2);
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), ax = Math.abs(Nn.getX(i)), ay = Math.abs(Nn.getY(i)), az = Math.abs(Nn.getZ(i)); let u, v;
    if (ay >= ax && ay >= az) { u = x; v = z; } else if (ax >= az) { u = z; v = y; } else { u = x; v = y; } uv[i * 2] = (u + ox) / tm[0]; uv[i * 2 + 1] = (v + oy) / tm[1]; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo;
}

// ---------- assemblage ----------
class Scene3 {
  constructor(seed) { this.scene = new THREE.Scene(); this.R = rng(seed); this.byMat = new Map(); }
  add(m, geo, shadow = true) { const k = (Array.isArray(m) ? m.map(x => x.uuid).join('+') : m.uuid) + (shadow ? '' : '!'); if (!this.byMat.has(k)) this.byMat.set(k, { m, g: [], shadow }); this.byMat.get(k).g.push(geo.index ? geo.toNonIndexed() : geo); }
  box(m, x0, y0, z0, x1, y1, z1, tm = [4, 4], shadow = true) { const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); worldUVGeo(g, tm); this.add(m, g, shadow); }
  // pièce de bois de p0 à p1 (centres des sections d'extrémité), section w (horizontale) × h ; up : direction approximative de h
  beam(mats, p0, p1, w, h, up = [0, 1, 0], tm = [2, 0.25]) {
    const A = new THREE.Vector3(...p0), B = new THREE.Vector3(...p1), d = B.clone().sub(A), L = d.length(); d.normalize();
    let u = new THREE.Vector3(...up); u.sub(d.clone().multiplyScalar(u.dot(d))); if (u.lengthSq() < 1e-6) u = Math.abs(d.y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0), u.sub(d.clone().multiplyScalar(u.dot(d))); u.normalize();
    const s = new THREE.Vector3().crossVectors(d, u);
    const g = new THREE.BoxGeometry(L, h, w); boxUV(g, L, h, w, tm, [this.R() * 7, this.R() * 3], 0);
    const M4 = new THREE.Matrix4().makeBasis(d, u, s).setPosition(A.clone().add(B).multiplyScalar(0.5)); g.applyMatrix4(M4);
    const ng = g.toNonIndexed(); [0, 1].forEach(mi => { const idx = []; g.groups.forEach(gr => { if (gr.materialIndex === mi) for (let k = gr.start; k < gr.start + gr.count; k++) idx.push(k); }); if (!idx.length) return;
      const part = new THREE.BufferGeometry(); ['position', 'normal', 'uv'].forEach(a => { const src = ng.attributes[a], n = src.itemSize, arr = new Float32Array(idx.length * n); idx.forEach((k, i) => { for (let c = 0; c < n; c++) arr[i * n + c] = src.array[k * n + c]; }); part.setAttribute(a, new THREE.BufferAttribute(arr, n)); });
      this.add(mats[mi], part); });
  }
  build() { for (const { m, g, shadow } of this.byMat.values()) { const geo = mergeGeometries(g, false); if (!geo) { console.warn('fusion impossible'); continue; } const me = new THREE.Mesh(geo, m); me.castShadow = shadow; me.receiveShadow = true; if (m.alphaTest > 0 || m.transparent) me.userData.noAO = true; this.scene.add(me); } }
}
const STD = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.85, metalness: 0 }, o));
function woodMats(seed, base, endBase) { const t = woodTex(seed, base); return [STD({ map: t, roughness: 0.72, bumpMap: t, bumpScale: 0.6 }), STD({ map: endTex(seed + 1, endBase || base), roughness: 0.9 })]; }

// arbre feuillu : tronc, charpentières, houppier en cartes de feuillage (feuilles dessinées, découpe alpha), normales sphériques, teinte par sommet
const SUN_HINT = new THREE.Vector3(-0.5, 0.7, 0.5).normalize();
let LEAFTEX = null;
function leafTex() {
  if (LEAFTEX) return LEAFTEX; const R = rng(77);
  LEAFTEX = canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const a = R() * 6.28, d = Math.pow(R(), 0.6) * 100, x = 128 + Math.cos(a) * d, y = 128 + Math.sin(a) * d, r = 9 + R() * 9, k = 0.75 + R() * 0.5;
      g.save(); g.translate(x, y); g.rotate(R() * 6.28); g.fillStyle = `rgb(${cl(200 * k)},${cl(220 * k)},${cl(170 * k)})`; g.beginPath(); g.ellipse(0, 0, r, r * 0.5, 0, 0, 7); g.fill();
      g.strokeStyle = `rgba(80,90,60,.5)`; g.lineWidth = 1; g.beginPath(); g.moveTo(-r, 0); g.lineTo(r, 0); g.stroke(); g.restore(); } });
  LEAFTEX.wrapS = LEAFTEX.wrapT = THREE.ClampToEdgeWrapping; return LEAFTEX;
}
function tree(S, x, z, s, seed, base = '#4f6b36', light = 1.2) {
  const R = rng(seed), trunk = S._bark || (S._bark = STD({ color: '#5e5246', roughness: 0.95 }));
  const tg = new THREE.CylinderGeometry(0.1 * s, 0.18 * s, 3.4 * s, 8); tg.translate(x, 1.7 * s, z); S.add(trunk, tg);
  const yc = 4.7 * s, rx = (1.9 + R() * 0.5) * s, ry = (1.8 + R() * 0.4) * s, rz = (1.9 + R() * 0.5) * s;
  for (let i = 0; i < 5; i++) { const a = R() * 6.28, A = new THREE.Vector3(x, 2.6 * s, z), B = new THREE.Vector3(x + Math.cos(a) * rx * 0.7, yc + (R() - 0.2) * ry * 0.7, z + Math.sin(a) * rz * 0.7), d = B.clone().sub(A), L = d.length();
    const g = new THREE.CylinderGeometry(0.03 * s, 0.08 * s, L, 6); g.translate(0, L / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate(A.x, A.y, A.z); S.add(trunk, g); }
  const leaf = S._leafc || (S._leafc = STD({ map: leafTex(), alphaTest: 0.5, vertexColors: true, roughness: 0.85, side: THREE.DoubleSide }));
  const base3 = new THREE.Color(base), c = new THREE.Color(), pos = [], nor = [], uvs = [], col = [], n = Math.round(460 * Math.min(1.4, s)), o = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), q = new THREE.Quaternion();
  // grappes : quelques masses dans le houppier (silhouette irrégulière)
  const lobes = []; for (let i = 0; i < 7; i++) { const a = R() * 6.28, h = R() * 2 - 0.8; lobes.push([Math.cos(a) * 0.55, h * 0.45, Math.sin(a) * 0.55, 0.45 + R() * 0.25]); }
  for (let i = 0; i < n; i++) {
    const L = lobes[i % lobes.length]; let px, py, pz, d; do { px = R() * 2 - 1; py = R() * 2 - 1; pz = R() * 2 - 1; d = px * px + py * py + pz * pz; } while (d > 1);
    const k = Math.pow(d, 0.25) / Math.sqrt(d || 1); px = L[0] + px * k * L[3]; py = L[1] + py * k * L[3]; pz = L[2] + pz * k * L[3];
    const cx = x + px * rx, cy = yc + py * ry, cz = z + pz * rz, sz = (0.75 + R() * 0.5) * s * 0.62;
    o.set(px, py * 0.9 + 0.15, pz).normalize(); q.setFromAxisAngle(new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), R() * 6.28);
    e1.set(1, 0, 0).applyQuaternion(q).multiplyScalar(sz); e2.set(0, 1, 0).applyQuaternion(q).multiplyScalar(sz);
    const sun = Math.max(0, o.dot(SUN_HINT)), shell = Math.min(1, Math.hypot(px, py, pz)), l = (0.38 + 0.36 * sun + 0.26 * shell + 0.08 * (py + 1)) * light * (0.85 + R() * 0.3);
    c.copy(base3).multiplyScalar(l);
    const P = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]], U = [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]];
    P.forEach(([a, b2], j) => { pos.push(cx + e1.x * a + e2.x * b2, cy + e1.y * a + e2.y * b2, cz + e1.z * a + e2.z * b2); nor.push(o.x, o.y, o.z); uvs.push(...U[j]); col.push(c.r, c.g, c.b); });
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  S.add(leaf, g);
}
function forestEdge(S, cx, cz, r0, r1, a0, a1, n, seed, bases) {   // lisière : arbres sur un arc (au loin, fondus dans la brume)
  const R = rng(seed); for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * (i + R() * 0.8) / n, r = r0 + R() * (r1 - r0); const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
    if (R() < 0) conifer(S, x, z, 1.5 + R() * 0.7, seed * 7 + i); else tree(S, x, z, 1.5 + R() * 0.8, seed * 7 + i, bases[i % bases.length]); }
}
function conifer(S, x, z, s, seed) {
  const R = rng(seed), leaf = S._leaf || (S._leaf = STD({ vertexColors: true, roughness: 0.95 })), parts = [], c = new THREE.Color(), base = new THREE.Color('#34492c');
  for (let i = 0; i < 6; i++) { let g = new THREE.ConeGeometry((1.7 - i * 0.24) * s, 2.4 * s, 12, 3); g.translate(x, (1.6 + i * 1.15) * s, z); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g);
    const P = g.attributes.position, col = new Float32Array(P.count * 3); for (let k = 0; k < P.count; k++) { const j = Math.sin(P.getX(k) * 9 + P.getZ(k) * 7 + i) * 0.12 * s; P.setX(k, P.getX(k) + j); P.setZ(k, P.getZ(k) - j); c.copy(base).multiplyScalar(0.7 + R() * 0.3); col.set([c.r, c.g, c.b], k * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(P.count * 2), 2)); parts.push(g); }
  S.add(leaf, mergeGeometries(parts));
}
// touffe de graminées (lames effilées, épis clairs)
function grasses(S, x, z, r, seed, cols = ['#b89f6a', '#c9b27a', '#8e8a55', '#a38c58']) {
  const R = rng(seed), pos = [], col = [], c = new THREE.Color(), n = Math.round(240 * r);
  for (let i = 0; i < n; i++) {
    const a = R() * 6.28, d = R() * r * 0.35, bx = x + Math.cos(a) * d, bz = z + Math.sin(a) * d, h = r * (1.4 + R() * 0.9), lean = 0.25 + R() * 0.5, w = 0.016 + R() * 0.012;
    const tx = bx + Math.cos(a) * h * lean, tz = bz + Math.sin(a) * h * lean, ty = h * (0.85 + R() * 0.1), mx = (bx + tx) / 2 + Math.cos(a) * h * 0.05, mz = (bz + tz) / 2 + Math.sin(a) * h * 0.05, my = ty * 0.6;
    const px = -Math.sin(a) * w, pz = Math.cos(a) * w;
    c.set(cols[Math.floor(R() * cols.length)]).multiplyScalar(0.8 + R() * 0.35); const c2 = c.clone().lerp(new THREE.Color('#efe2bf'), 0.55);
    const P0 = [bx - px, 0, bz - pz], P1 = [bx + px, 0, bz + pz], M0 = [mx - px * 0.8, my, mz - pz * 0.8], M1 = [mx + px * 0.8, my, mz + pz * 0.8], T0 = [tx, ty, tz];
    pos.push(...P0, ...P1, ...M1, ...P0, ...M1, ...M0, ...M0, ...M1, ...T0); const cc = [c, c, c, c, c, c, c, c, c2]; cc.forEach(q => col.push(q.r, q.g, q.b));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(pos.length / 3 * 2), 2));
  S.add(S._grass || (S._grass = STD({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide })), g);
}
function rock(S, x, z, s, seed, base = '#8d877c') {
  const R = rng(seed), N = vnoise(seed); let g = new THREE.IcosahedronGeometry(1, 4); g.deleteAttribute('normal'); g.deleteAttribute('uv'); g = mergeVertices(g);
  const P = g.attributes.position, col = new Float32Array(P.count * 3), c = new THREE.Color(), b = new THREE.Color(base), sx = 1 + R() * 0.6, sy = 0.45 + R() * 0.25, rot = R() * 6.28;
  for (let k = 0; k < P.count; k++) { const v = new THREE.Vector3(P.getX(k), P.getY(k), P.getZ(k)), f = 0.75 + 0.45 * N(v.x * 2 + 10, v.z * 2 + v.y * 2 + 10) + 0.1 * N(v.x * 9 + 30, v.y * 9 + v.z * 5); v.multiplyScalar(f);
    v.x *= sx; v.y = v.y * sy; const cx = v.x * Math.cos(rot) - v.z * Math.sin(rot), cz = v.x * Math.sin(rot) + v.z * Math.cos(rot); P.setXYZ(k, x + cx * s, Math.max(-0.1, v.y * s + 0.12 * s), z + cz * s);
    c.copy(b).multiplyScalar(0.8 + 0.3 * N(v.x * 5, v.z * 5 + v.y * 3)); col.set([c.r, c.g, c.b], k * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(P.count * 2), 2));
  S.add(S._rock || (S._rock = STD({ vertexColors: true, roughness: 0.92 })), g);
}
function vehicle(S, model, teinte, x, z, rotY) {
  const { G } = buildVehicle(model, teinte), grp = new THREE.Group(), byM = new Map();
  G.forEach(([m, g]) => { const gg = g.index ? g.toNonIndexed() : g; if (!gg.attributes.normal) gg.computeVertexNormals(); if (gg.attributes.uv) gg.deleteAttribute('uv'); (byM.get(m) || byM.set(m, []).get(m)).push(gg); });
  for (const [m, gs] of byM) { const geo = mergeGeometries(gs, false); if (!geo) continue; const me = new THREE.Mesh(geo, m); me.castShadow = me.receiveShadow = true; grp.add(me); }
  grp.position.set(x, 0, z); grp.rotation.y = rotY; S.scene.add(grp);
}

// ======================= MAISON À OSSATURE BOIS (chantier, ossature apparente) =======================
function sceneWood() {
  const S = new Scene3(101), R = S.R;
  const WD = [woodMats(201, '#dcbb8a', '#cfa66f'), woodMats(202, '#d6b27c', '#c99f68'), woodMats(203, '#e0c193', '#d3ab76'), woodMats(204, '#d2ab74', '#c39a62')];
  const wm = () => WD[Math.floor(R() * WD.length)];
  const PLK = [woodMats(211, '#cfb48a', '#c4a272'), woodMats(212, '#c9ab7e', '#bb986a')];
  const LX = 10, LZ = 7, Y0 = 0.3, YT = 3.05, t = Math.tan(48 * Math.PI / 180);
  // sol : terre battue autour, herbe plus loin (texture), dalle béton
  { const N = vnoise(301), N2 = vnoise(302), N3 = vnoise(303), R2 = rng(304), peb = new Map(); const GS = 64, CX = 5, CZ = 4;
    const sm = (a, b, v) => { const t2 = Math.min(1, Math.max(0, (v - a) / (b - a))); return t2 * t2 * (3 - 2 * t2); };
    const colorAt = (x, z) => { x += CX; z += CZ;
      const dx = Math.max(0, Math.abs(x - 5) - 7.5), dz = Math.max(0, Math.abs(z - 5) - 6.5), dd = Math.hypot(dx, dz) + (fbm(N, x / 3, z / 3) - 0.5) * 5;
      let dirt = 1 - sm(0.5, 3.5, dd); const track = Math.abs(z - 6.2 - (x + 4.6) * 0.18), trk = (x < 2 && x > -40) ? Math.max(0, 1 - Math.abs(track - 0.85) / 0.3) : 0; dirt = Math.max(dirt, trk * (0.6 + 0.4 * N(x, z)));
      const f = fbm(N2, x / 4, z / 4), fine = N3(x * 40, z * 40), ruts = (track < 1.3 && x < 2) ? 0.9 + 0.1 * Math.sin(x * 9) : 1;
      const dk = (0.8 + 0.3 * f + (fine - 0.5) * 0.18) * ruts; const pebble = N3(x * 12 + 50, z * 12 + 50) > 0.84 ? 1.12 : 1;
      const dc = [152 * dk * pebble, 128 * dk * pebble, 98 * dk * (pebble > 1 ? 1.05 : 1)];
      const gf = fbm(N, x / 6, z / 6), dry = Math.max(0, fbm(N3, x / 9 + 9, z / 9) - 0.5) * 2.2, blade = N2(x * 30, z * 9), gk = 0.7 + 0.32 * gf + (blade - 0.5) * 0.35;
      const gc = [(100 + dry * 50) * gk, (122 + dry * 22) * gk, (66 + dry * 6) * gk];
      return [0, 1, 2].map(i => cl(gc[i] + (dc[i] - gc[i]) * dirt)); };
    const t2 = groundTex(305, GS, 2048, colorAt), m = STD({ map: t2, roughness: 0.97 });
    const g = new THREE.PlaneGeometry(GS, GS); g.rotateX(-Math.PI / 2); g.translate(CX, 0.01, CZ); S.add(m, g); }
  const slab = STD({ map: concreteTex(303, '#a29d94', 4), roughness: 0.92 });
  S.box(slab, -0.35, -0.2, -0.35, LX + 0.35, Y0 - 0.02, LZ + 0.35);
  // lisses basses (sur la dalle) et poteaux
  const post = 0.16, posts = [];
  [[0, 0, LX, 0], [0, LZ, LX, LZ], [0, 0, 0, LZ], [LX, 0, LX, LZ]].forEach(([x0, z0, x1, z1]) => { const dx = x1 - x0, dz = z1 - z0, sx = dx ? 1 : 0, sz = dz ? 1 : 0;
    S.beam(wm(), [x0 + (sx ? 0 : 0), Y0 + 0.04, z0], [x1, Y0 + 0.04, z1], 0.16, 0.08); });
  for (let i = 0; i <= 4; i++) { posts.push([i * 2.5, 0], [i * 2.5, LZ]); }
  for (const zz of [1.75, 3.5, 5.25]) posts.push([0, zz], [LX, zz]);
  posts.forEach(([x, z]) => S.beam(wm(), [x, Y0 + 0.08, z], [x, YT, z], post, post, [1, 0, 0]));
  // montants intermédiaires (ossature 60 cm) : façade avant (z = LZ) avec baies, pignon droit (x = LX), façade arrière
  const studs = (axis, c, from, to, gaps) => { for (let u = from + 0.625; u < to - 0.1; u += 0.625) { if (Math.abs(u % 2.5) < 0.12 || Math.abs(u % 2.5 - 2.5) < 0.12 || (axis === 'z' && Math.abs(u % 1.75) < 0.12)) continue;
    const gp = gaps.find(g => u > g[0] && u < g[1]); const p = axis === 'x' ? (y) => [u, y, c] : (y) => [c, y, u];
    if (!gp) S.beam(wm(), p(Y0 + 0.08), p(YT - 0.02), 0.06, 0.145, axis === 'x' ? [0, 0, 1] : [1, 0, 0]);
    else { if (gp[2] > Y0 + 0.2) S.beam(wm(), p(Y0 + 0.08), p(gp[2] - 0.08), 0.06, 0.145, axis === 'x' ? [0, 0, 1] : [1, 0, 0]); S.beam(wm(), p(gp[3] + 0.2), p(YT - 0.02), 0.06, 0.145, axis === 'x' ? [0, 0, 1] : [1, 0, 0]); } }
    gaps.forEach(([a, b, ys, yh]) => { const p = axis === 'x' ? (u, y) => [u, y, c] : (u, y) => [c, y, u]; S.beam(wm(), p(a, yh + 0.1), p(b, yh + 0.1), 0.12, 0.2, [0, 1, 0]); if (ys > Y0 + 0.2) S.beam(wm(), p(a, ys - 0.04), p(b, ys - 0.04), 0.12, 0.08, [0, 1, 0]);
      [a, b].forEach(u => S.beam(wm(), p(u, Y0 + 0.08), p(u, yh), 0.06, 0.145, axis === 'x' ? [0, 0, 1] : [1, 0, 0])); }); };
  studs('x', LZ, 0, LX, [[1.05, 2.45, Y0 + 0.95, Y0 + 2.2], [3.3, 4.3, Y0 + 0.08, Y0 + 2.2], [5.7, 8.0, Y0 + 0.95, Y0 + 2.2]]);
  studs('z', LX, 0, LZ, [[2.2, 3.1, Y0 + 0.08, Y0 + 2.2]]);
  studs('x', 0, 0, LX, []); studs('z', 0, 0, LZ, []);
  // murs en madriers pleins : façade arrière (moitié gauche) et bas du pignon droit
  const mad = (axis, c, a, b, y0, y1) => { for (let y = y0; y < y1 - 0.05; y += 0.2) { const p = axis === 'x' ? (u) => [u, y + 0.1, c] : (u) => [c, y + 0.1, u]; S.beam(PLK[Math.floor(R() * 2)], p(a), p(b), 0.07, 0.195, [0, 1, 0]); } };
  mad('x', -0.07, 0.08, 5.0, Y0 + 0.08, YT - 0.05); mad('z', LX + 0.115, 3.6, LZ - 0.08, Y0 + 0.08, Y0 + 1.7);
  // sablières hautes et solives du plancher des combles
  [[0, 0, LX, 0], [0, LZ, LX, LZ], [0, 0, 0, LZ], [LX, 0, LX, LZ]].forEach(([x0, z0, x1, z1]) => S.beam(wm(), [x0 - (z0 === z1 ? 0.08 : 0), YT + 0.11, z0 - (x0 === x1 ? 0.08 : 0)], [x1 + (z0 === z1 ? 0.08 : 0), YT + 0.11, z1 + (x0 === x1 ? 0.08 : 0)], 0.18, 0.22));
  const YJ = YT + 0.22;
  for (let x = 0.5; x < LX; x += 0.5) S.beam(wm(), [x, YJ + 0.11, -0.25], [x, YJ + 0.11, LZ + 0.25], 0.07, 0.22, [0, 1, 0]);
  // plancher partiel (panneaux posés sur l'arrière)
  const osb = STD({ map: concreteTex(305, '#c8a878', 1.2), roughness: 0.85 });
  S.box(osb, 0, YJ + 0.22, 0, 3.6, YJ + 0.24, LZ);
  // charpente : pannes (sablières, intermédiaires, faîtière) débordant aux pignons, poinçons, chevrons débordants
  const YB = YJ + 0.22, yR = z => YB + Math.min(z, LZ - z) * t, ov = 0.75;
  [[1.75, 0.12, 0.22], [3.5, 0.14, 0.26], [5.25, 0.12, 0.22]].forEach(([z, w, h]) => S.beam(wm(), [-ov, yR(z) - h / 2, z], [LX + ov, yR(z) - h / 2, z], w, h, [0, 1, 0]));
  [0, 5, LX].forEach(x => { [[1.75, 0.22], [3.5, 0.26], [5.25, 0.22]].forEach(([z, h]) => S.beam(wm(), [x, YB, z], [x, yR(z) - h, z], 0.14, 0.14, [1, 0, 0]));   // poinçons et jambes
    S.beam(wm(), [x, yR(1.75) - 0.3, 0.6], [x, yR(1.75) - 0.3, LZ - 0.6], 0.07, 0.2, [0, 1, 0]); });   // entrait retroussé
  const rw = 0.07, rh = 0.2, nrm = Math.cos(Math.atan(t)), eave = 0.6;
  for (let x = -0.62; x <= LX + 0.63; x += 0.6) {
    const xx = Math.min(LX + 0.68, Math.max(-0.68, x));
    for (const side of [0, 1]) { const zE = side ? LZ + eave : -eave, zR = LZ / 2, sg = side ? -1 : 1, off = rh / 2 / nrm;
      const p0 = [xx, yR(Math.max(0, Math.min(LZ, zE))) - Math.abs(zE - Math.max(0, Math.min(LZ, zE))) * t + off, zE], p1 = [xx, yR(zR) + off - 0.02, zR - sg * 0.035];
      S.beam(wm(), p0, p1, rw, rh, [0, 1, 0]); }
  }
  // liteaux sur la partie arrière gauche du versant avant (pose en cours)
  for (let k = 0; k < 9; k++) { const zz = LZ + eave - 0.3 - k * 0.42; if (zz < LZ / 2 + 0.3) break; const y = yR(Math.min(LZ, zz)) - Math.max(0, zz - LZ) * t + 0.2 / nrm + 0.03; S.beam(PLK[0], [-0.66, y, zz], [3.0, y, zz], 0.05, 0.03, [0, 1, 0]); }
  // échafaudage galvanisé le long du pignon droit
  const steel = STD({ color: '#a7adb1', roughness: 0.45, metalness: 0.75 }), deck = STD({ color: '#8f969b', roughness: 0.6, metalness: 0.5 }), toe = STD({ map: woodTex(221, '#b0895a'), roughness: 0.8 });
  const SX0 = LX + 0.55, SX1 = LX + 1.6, zs = [0.2, 2.6, 5.0, 7.0];
  const tube = (a, b, r = 0.026) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length(); const g = new THREE.CylinderGeometry(r, r, L, 8); g.translate(0, L / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate(...a); S.add(steel, g); };
  zs.forEach(z => [SX0, SX1].forEach(x => { tube([x, 0, z], [x, 6.4, z]); S.box(steel, x - 0.08, 0, z - 0.08, x + 0.08, 0.02, z + 0.08); }));
  [0.15, 2.1, 4.1, 6.1].forEach(y => { [SX0, SX1].forEach(x => tube([x, y, zs[0]], [x, y, zs[3]])); zs.forEach(z => tube([SX0, y, z], [SX1, y, z])); });
  [3.1, 5.1].forEach(y => tube([SX1, y, zs[0]], [SX1, y, zs[3]]));
  [[0, 1], [2, 3]].forEach(([a, b]) => tube([SX1, 0.15, zs[a]], [SX1, 2.1, zs[b]]));
  [2.12, 4.12].forEach(y => { for (let i = 0; i < 3; i++) S.box(deck, SX0 + 0.04 + i * 0.33, y, zs[0], SX0 + 0.34 + i * 0.33, y + 0.05, zs[3]); S.box(toe, SX1 - 0.02, y, zs[0], SX1 + 0.01, y + 0.15, zs[3]); });
  // échelle appuyée sur la façade avant
  { const L0 = [8.7, 0, LZ + 1.25], L1 = [8.7, YT + 0.5, LZ + 0.12], lad = woodMats(231, '#c79f6b'); [-0.22, 0.22].forEach(o => S.beam(lad, [L0[0] + o, L0[1], L0[2]], [L1[0] + o, L1[1], L1[2]], 0.045, 0.07, [0, 0, 1]));
    for (let k = 1; k < 12; k++) { const f = k / 12, p = [L0[0], L0[1] + (L1[1] - L0[1]) * f, L0[2] + (L1[2] - L0[2]) * f]; S.beam(lad, [p[0] - 0.22, p[1], p[2]], [p[0] + 0.22, p[1], p[2]], 0.035, 0.035); } }
  // piles de planches sur cales (devant), bastaings en vrac, tréteau
  const pile = (x0, z0, L, rows, cols, axis, seed) => { const P2 = woodMats(seed, '#d3b383', '#c4a06c'), Rr = rng(seed);
    for (let k = 0; k < 3; k++) { const u = x0 + 0.3 + k * (L - 0.6) / 2; axis === 'x' ? S.box(PLK[1][0], u - 0.05, 0, z0 - 0.15, u + 0.05, 0.1, z0 + cols * 0.21 + 0.1) : S.box(PLK[1][0], x0 - 0.15, 0, u - 0.05, x0 + cols * 0.21 + 0.1, 0.1, u + 0.05); }
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const y = 0.1 + r * 0.05 + 0.025 + Math.floor(r / 4) * 0.03, w = c * 0.21 + 0.1, j = (Rr() - 0.5) * 0.06;
      if (Math.floor(r / 4) > 0 && r % 4 === 0) for (let k = 0; k < 3; k++) { const u = x0 + 0.3 + k * (L - 0.6) / 2; axis === 'x' ? S.box(PLK[1][0], u - 0.02, y - 0.055, z0 - 0.05, u + 0.02, y - 0.025, z0 + cols * 0.21) : S.box(PLK[1][0], x0 - 0.05, y - 0.055, u - 0.02, x0 + cols * 0.21, y - 0.025, u + 0.02); }
      if (axis === 'x') S.beam(P2, [x0 + j, y, z0 + w], [x0 + L + j, y, z0 + w], 0.2, 0.045, [0, 1, 0]); else S.beam(P2, [x0 + w, y, z0 + j], [x0 + w, y, z0 + L + j], 0.2, 0.045, [0, 1, 0]); } };
  pile(1.0, LZ + 2.6, 4.2, 9, 5, 'x', 241); pile(5.9, LZ + 3.0, 3.6, 6, 4, 'x', 242); pile(LX + 2.6, 0.6, 4.0, 7, 3, 'z', 243);
  for (let k = 0; k < 4; k++) S.beam(wm(), [-2.4 + k * 0.05, 0.08 + (k % 2) * 0.16, LZ + 1.2 + k * 0.22], [-2.2 + k * 0.08, 0.08 + (k % 2) * 0.16, LZ - 3.2 + k * 0.22], 0.16, 0.16, [0, 1, 0]);
  // camionnette bleue, arbres et haie au fond
  vehicle(S, 'camionnette', 'bleu', -4.6, 6.2, -0.35);
  forestEdge(S, 5, 3.5, 34, 46, Math.PI * 0.85, Math.PI * 1.75, 26, 4, ['#4d6a35', '#5a7438', '#46612f']);
  tree(S, -10, -5, 1.6, 431, '#55703a'); tree(S, 21, -6, 1.7, 432, '#4d6a35');
  S.build(); return { S, target: [5.2, 3.2, 3.8], fit: [[-1.2, 0, -1.2], [LX + 1.7, 0, LZ + 2.6], [5, 8.1, 3.5], [-0.8, 7.6, 3.5], [LX + 1, 7.6, 3.5], [-5.2, 1.8, 5.4], [LX + 1.7, 6.4, 0.1], [LX + 3, 0, 4.8]] };
}

// ======================= MAISON EN BÉTON BANCHÉ (villa d'architecte) =======================
function sceneConcrete() {
  const S = new Scene3(501), R = S.R, ban = bancheTex('#c3c5c4');
  const conc = STD({ map: ban.col, bumpMap: ban.bmp, bumpScale: 1.2, roughness: 0.88 });
  const TM = ban.col.userData.m, frame = STD({ color: '#1c1e20', roughness: 0.4, metalness: 0.6 });
  const glass = new THREE.MeshPhysicalMaterial({ color: '#25323a', roughness: 0.04, metalness: 0.0, transparent: true, opacity: 0.5, envMapIntensity: 1.6, ior: 1.5, reflectivity: 0.6 });
  const box = (x0, y0, z0, x1, y1, z1) => { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); worldUVGeo(g, TM, 0.37, 0); S.add(conc, g); };
  const lawn = STD({ map: grassTex(601, [104, 134, 66]), roughness: 0.96 }), pav = STD({ map: paverTex(602), roughness: 0.9 }), gravel = STD({ map: concreteTex(603, '#b9b2a4', 2), roughness: 0.95 });
  { const g = new THREE.PlaneGeometry(400, 400); g.rotateX(-Math.PI / 2); worldUVGeo(g, [6, 6]); S.add(lawn, g); }
  { const N = vnoise(611), N2 = vnoise(612), N3 = vnoise(613), GS = 72, CX = 8, CZ = 5;   // pelouse tondue (bandes de tonte légères), plates-bandes de paillis au pied des graminées
    const colorAt = (x, z) => { x += CX; z += CZ; const f = fbm(N, x / 5, z / 5), dry = Math.max(0, fbm(N3, x / 8, z / 8) - 0.55) * 2, blade = N2(x * 34, z * 11), stripe = Math.floor((x + z * 0.08) / 2.2) % 2 ? 1.015 : 0.985;
      const k = (0.74 + 0.28 * f + (blade - 0.5) * 0.3) * stripe; return [cl((108 + dry * 46) * k), cl((128 + dry * 14) * k), cl((70 + dry * 4) * k)]; };
    const m = STD({ map: groundTex(614, GS, 2048, colorAt), roughness: 0.96 }), g = new THREE.PlaneGeometry(GS, GS); g.rotateX(-Math.PI / 2); g.translate(CX, 0.01, CZ); S.add(m, g); }
  const Y0 = 0.15, H1 = 3.3, T = 0.3;
  // volume bas A : x 0..13, z 0..7,5 ; volume haut B : x 4,5..17,5, z 1,2..8,2 (porte-à-faux de 4,5 m vers +X, débord de 0,7 m vers +Z)
  const A = [0, 0, 13, 7.5], B = [4.5, 1.2, 17.5, 8.2];
  // terrasses en dalles (devant et sous le porte-à-faux), socle
  S.box(pav, -2.5, 0, 7.5, 13.5, Y0, 8.9, [2.4, 2.4]); S.box(pav, -2.5, 0, 10.5, 13.5, Y0, 11.2, [2.4, 2.4]); S.box(pav, -2.5, 0, 8.9, 0.6, Y0, 10.5, [2.4, 2.4]); S.box(pav, 10.4, 0, 8.9, 13.5, Y0, 10.5, [2.4, 2.4]);
  { const water = new THREE.MeshPhysicalMaterial({ color: '#0c1d21', roughness: 0.06, metalness: 0, envMapIntensity: 0.55 }), basin = STD({ color: '#4a4f50', roughness: 0.9 });   // bassin miroir le long de la baie
    S.box(basin, 0.6, -0.4, 8.9, 10.4, -0.38, 10.5); const g = new THREE.PlaneGeometry(9.8, 1.6); g.rotateX(-Math.PI / 2); g.translate(5.5, Y0 - 0.06, 9.7); S.add(water, g, false);
    S.box(conc, 0.6, -0.4, 8.9, 10.4, Y0 - 0.06, 8.95); S.box(conc, 0.6, -0.4, 10.45, 10.4, Y0 - 0.06, 10.5); S.box(conc, 0.6, -0.4, 8.9, 0.65, Y0 - 0.06, 10.5); S.box(conc, 10.35, -0.4, 8.9, 10.4, Y0 - 0.06, 10.5); } S.box(pav, 13, 0, 0.4, 19.2, Y0, 11.2, [2.4, 2.4]);
  S.box(gravel, -2.5, 0, -1.2, 0, 0.05, 7.5, [2, 2]);
  // volume A : murs pleins aux extrémités, grande baie sur la façade avant (+Z) et le pignon (+X)
  const yA0 = Y0, yA1 = Y0 + H1;
  box(A[0], yA0, A[1], A[2], yA1, A[1] + T);   // mur arrière
  box(A[0], yA0, A[1], A[0] + T, yA1, A[3]);   // pignon gauche
  box(A[0], yA0, A[3] - T, 2.6, yA1, A[3]);    // trumeau avant gauche
  box(11.6, yA0, A[3] - T, A[2], yA1, A[3]);   // trumeau avant droit
  box(A[0], yA1 - 0.45, A[3] - T, A[2], yA1, A[3]);   // linteau avant (bandeau)
  box(A[2] - T, yA0, A[1], A[2], yA1, 3.0);    // pignon droit : partie pleine
  box(A[2] - T, yA1 - 0.45, 3.0, A[2], yA1, A[3]);
  box(A[0], yA1, A[1], A[2], yA1 + 0.32, A[3]);   // dalle haute / toit du volume A
  box(A[0], yA1 + 0.32, A[1], B[0], yA1 + 0.62, A[1] + 0.2); box(A[0], yA1 + 0.32, A[1], A[0] + 0.2, yA1 + 0.62, A[3]); box(A[0], yA1 + 0.32, A[3] - 0.2, B[0], yA1 + 0.62, A[3]);   // acrotère du toit-terrasse
  // volume B (étage) en porte-à-faux
  const yB0 = yA1 + 0.32, yB1 = yB0 + H1;
  box(B[0], yB0 - 0.32, B[1], B[2], yB0, B[3]);   // plancher (sous-face visible du porte-à-faux)
  box(B[0], yB0, B[1], B[2], yB1, B[1] + T);
  box(B[0], yB0, B[1], B[0] + T, yB1, B[3]);
  box(B[0], yB0, B[3] - T, 6.4, yB1, B[3]); box(15.6, yB0, B[3] - T, B[2], yB1, B[3]);
  box(B[0], yB0, B[3] - T, B[2], yB0 + 0.95, B[3]); box(B[0], yB1 - 0.5, B[3] - T, B[2], yB1, B[3]);   // allège et linteau de la fenêtre en bandeau
  box(B[2] - T, yB0, B[1], B[2], yB1, 2.6); box(B[2] - T, yB0, 7.0, B[2], yB1, B[3]); box(B[2] - T, yB0, 2.6, B[2], yB0 + 0.35, 7.0); box(B[2] - T, yB1 - 0.45, 2.6, B[2], yB1, 7.0);
  box(B[0], yB1, B[1], B[2], yB1 + 0.3, B[3]);   // toit plat
  box(B[0] - 0.02, yB1 + 0.3, B[1] - 0.02, B[2] + 0.02, yB1 + 0.5, B[1] + 0.18); box(B[0] - 0.02, yB1 + 0.3, B[3] - 0.18, B[2] + 0.02, yB1 + 0.5, B[3] + 0.02); box(B[0] - 0.02, yB1 + 0.3, B[1], B[0] + 0.18, yB1 + 0.5, B[3]); box(B[2] - 0.18, yB1 + 0.3, B[1], B[2] + 0.02, yB1 + 0.5, B[3]);
  // poteau mince en acier sous le bout du porte-à-faux ? non : porte-à-faux franc (signature). Mur de clôture banché en avancée
  box(-2.2, Y0, 8.6, -1.95, 2.3, 13.0);
  // intérieurs (lumière chaude) derrière les vitrages
  const inW = STD({ color: '#e8e2d6', roughness: 0.9, emissive: '#ffd9a8', emissiveIntensity: 0.16 }), inF = STD({ map: woodTex(611, '#b08a5e'), roughness: 0.6 }), inC = STD({ color: '#f1ece2', roughness: 0.9, emissive: '#ffe2b8', emissiveIntensity: 0.3 });
  const sofa = STD({ color: '#7d7468', roughness: 0.95 }), dark = STD({ color: '#2b2a28', roughness: 0.7 });
  S.box(inF, T, Y0, T, A[2] - T, Y0 + 0.02, A[3] - T, [2, 0.25]); S.box(inC, T, yA1 - 0.02, T, A[2] - T, yA1, A[3] - T); S.box(inF, B[0] + T, yB0, B[1] + T, B[2] - T, yB0 + 0.02, B[3] - T, [2, 0.25]); S.box(inC, B[0] + T, yB1 - 0.02, B[1] + T, B[2] - T, yB1, B[3] - T);
  S.box(inW, 6.0, Y0, T + 0.01, 6.25, yA1 - 0.02, 4.6);   // cloison intérieure
  S.box(sofa, 3.4, Y0, 4.4, 6.0, Y0 + 0.42, 5.4); S.box(sofa, 3.4, Y0, 4.4, 6.0, Y0 + 0.8, 4.65); S.box(dark, 7.4, Y0, 3.2, 9.6, Y0 + 0.75, 4.2); S.box(STD({ color: '#c9b79a', roughness: 0.8 }), 7.2, Y0 + 0.75, 3.0, 9.8, Y0 + 0.8, 4.4);
  S.box(STD({ color: '#d9d2c4', roughness: 0.9 }), B[0] + T, yB0, 3.0, 12.0, yB0 + 0.5, 5.2);   // lit à l'étage
  // vitrages et menuiseries noires fines
  const pane = (axis, c, a, b, y0, y1, nDiv) => {   // vitrage dans le plan axis = c, de a à b, avec montants
    const g = axis === 'z' ? new THREE.PlaneGeometry(b - a, y1 - y0) : new THREE.PlaneGeometry(b - a, y1 - y0); if (axis === 'x') g.rotateY(Math.PI / 2); g.translate(axis === 'z' ? (a + b) / 2 : c, (y0 + y1) / 2, axis === 'z' ? c : (a + b) / 2); S.add(glass, g, false);
    const fr = (u0, u1, v0, v1) => axis === 'z' ? S.box(frame, u0, v0, c - 0.04, u1, v1, c + 0.04) : S.box(frame, c - 0.04, v0, u0, c + 0.04, v1, u1);
    fr(a, b, y0, y0 + 0.05); fr(a, b, y1 - 0.05, y1); fr(a, a + 0.05, y0, y1); fr(b - 0.05, b, y0, y1);
    for (let i = 1; i < nDiv; i++) { const u = a + (b - a) * i / nDiv; fr(u - 0.025, u + 0.025, y0, y1); }
  };
  pane('z', A[3] - 0.12, 2.6, 11.6, yA0, yA1 - 0.45, 4); pane('x', A[2] - 0.12, 3.0, A[3] - T, yA0, yA1 - 0.45, 2);
  pane('z', B[3] - 0.12, 6.4, 15.6, yB0 + 0.95, yB1 - 0.5, 4); pane('x', B[2] - 0.12, 2.6, 7.0, yB0 + 0.35, yB1 - 0.45, 2);
  // jardin : pelouse, rochers, graminées, arbres
  [[-1.2, 11.9, 0.7], [0.4, 12.6, 0.45], [12.8, 12.0, 0.55], [19.8, 9.6, 0.8], [19.4, 0.6, 0.6], [-3.6, 8.2, 0.5], [16.4, 12.4, 0.4]].forEach(([x, z, s], i) => rock(S, x, z, s, 700 + i, i % 2 ? '#8f897e' : '#9a9286'));
  [[-0.5, 12.3, 0.8], [1.3, 12.1, 0.6], [11.8, 12.4, 0.7], [13.8, 12.2, 0.6], [20.6, 10.6, 0.8], [20.2, 7.6, 0.7], [20.5, 1.8, 0.7], [-3.1, 10.2, 0.75], [-3.4, 6.4, 0.6], [18.2, 12.6, 0.6], [6.0, 12.4, 0.55], [7.2, 12.7, 0.5]].forEach(([x, z, r], i) => grasses(S, x, z, r, 800 + i));
  [[-7, -4, 1.7], [-3, -8, 1.9], [5, -8, 1.8], [12, -7, 2.0], [20, -5, 1.7], [-8, 9, 1.5], [-12, -12, 1.8], [27, -9, 1.8], [-16, 2, 1.7]].forEach(([x, z, s], i) => tree(S, x, z, s, 900 + i, i % 2 ? '#5d7a3e' : '#557040', 1.3));
  [[-6, -14, 1.5], [9, -15, 1.6], [22, -14, 1.5]].forEach(([x, z, s], i) => tree(S, x, z, s, 950 + i, '#4f6a3a', 1.2));
  forestEdge(S, 8, 5, 30, 44, Math.PI * 0.8, Math.PI * 1.8, 30, 9, ['#56703a', '#4c6534', '#5d7a3e']);
  S.build(); return { S, target: [8.6, 3.4, 5.2], fit: [[-2.5, 0, -1], [11, 0, 11.4], [-2.2, 2.3, 12.4], [17.5, 7.6, 8.2], [4.5, 7.6, 1.2], [17.5, 7.6, 1.2], [19.4, 0, 0.6]] };
}

// ---------- éclairage, environnement, rendu ----------
const LOOKS = {
  wood: { build: sceneWood, sun: [-0.5, 0.72, 0.48], sunCol: '#fff1de', sunI: 3.4, hemiSky: '#bcd2ec', hemiGnd: '#8c7b63', hemi: 0.75, sky: ['#2d67b8', '#5e97d6', '#b9d2ea'], fog: '#b9d0e6', fogD: 0.0065, exposure: 1.0, envI: 0.55, el: 16, fov: 26 },
  concrete: { build: sceneConcrete, sun: [-0.66, 0.34, 0.67], sunCol: '#ffdfbd', sunI: 3.4, hemiSky: '#c9d4e4', hemiGnd: '#857a6a', hemi: 0.6, sky: ['#5f86b8', '#b4b9bf', '#f0caa0'], fog: '#e9cfae', fogD: 0.0045, exposure: 1.02, envI: 0.65, el: 15, fov: 26 },
};
function envFrom(R, sky, gnd) {   // environnement (reflets, IBL) : grand dôme en dégradé ciel / sol
  const sc = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 16), col = [], P = g.attributes.position, c = new THREE.Color(), t = new THREE.Color(sky[0]), m = new THREE.Color(sky[1]), h = new THREE.Color(sky[2]), gg = new THREE.Color(gnd);
  for (let i = 0; i < P.count; i++) { const y = P.getY(i) / 50; if (y >= 0) { c.copy(h).lerp(m, Math.min(1, y * 2.2)).lerp(t, Math.max(0, y - 0.45) / 0.55); } else c.copy(gg).multiplyScalar(0.7 - y * 0.2); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); sc.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const pm = new THREE.PMREMGenerator(R); const e = pm.fromScene(sc, 0.02).texture; pm.dispose(); return e;
}
function skyDome(sky, fog) {   // ciel : dôme en dégradé selon la hauteur angulaire (brume à l'horizon = couleur du brouillard)
  const g = new THREE.SphereGeometry(600, 48, 24), P = g.attributes.position, col = [], c = new THREE.Color(), t = new THREE.Color(sky[0]), m = new THREE.Color(sky[1]), h = new THREE.Color(fog);
  const sm = (a, b, v) => { const x = Math.min(1, Math.max(0, (v - a) / (b - a))); return x * x * (3 - 2 * x); };
  for (let i = 0; i < P.count; i++) { const e = Math.asin(Math.max(-1, Math.min(1, P.getY(i) / 600))); c.copy(h).lerp(m, sm(-0.005, 0.012, e)).lerp(t, sm(0.01, 0.09, e)); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); const me = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false })); me.renderOrder = -1; return me;
}
const BUILT = {};
// kind : 'wood' | 'concrete' ; W, H : taille de sortie ; SS : sur-échantillonnage ; zoom : marge du cadrage (1 = serré)
export function render(kind, W, H, SS = 2, zoom = 1, shift = [0, 0]) {
  const L = LOOKS[kind]; const built = BUILT[kind] || (BUILT[kind] = L.build()); const { S, target, fit } = built, scene = S.scene;
  const rw = W * SS, rh = H * SS, cv = document.createElement('canvas'); cv.width = rw; cv.height = rh;
  const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
  R.setSize(rw, rh, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = L.exposure; R.outputColorSpace = THREE.SRGBColorSpace;
  if (!built.lit) {
    built.lit = true; scene.background = new THREE.Color(L.sky[2]); scene.add(skyDome(L.sky, L.fog)); scene.fog = new THREE.FogExp2(L.fog, L.fogD);
    scene.environment = envFrom(R, L.sky, L.hemiGnd); scene.traverse(o => { if (o.material) [].concat(o.material).forEach(m => { if ('envMapIntensity' in m && m.envMapIntensity === 1) m.envMapIntensity = L.envI; }); });
    scene.add(new THREE.HemisphereLight(L.hemiSky, L.hemiGnd, L.hemi));
    const sd = new THREE.Vector3(...L.sun).normalize(), c0 = new THREE.Vector3(...target), sun = new THREE.DirectionalLight(L.sunCol, L.sunI); sun.position.copy(c0).addScaledVector(sd, 80); sun.target.position.copy(c0); scene.add(sun, sun.target);
    sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 200 }); sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.025; sun.shadow.radius = 2;
  }
  // caméra : azimut 45° (comme les sprites), élévation el, longue focale ; distance ajustée pour cadrer les points « fit »
  const el = L.el * Math.PI / 180, dir = new THREE.Vector3(Math.cos(el) * Math.SQRT1_2, Math.sin(el), Math.cos(el) * Math.SQRT1_2), c0 = new THREE.Vector3(...target);
  const cam = new THREE.PerspectiveCamera(L.fov, W / H, 0.5, 900); let dist = 40;
  let ox = 0, oy = 0;   // cadrage : boîte des points « fit » projetés, centrée dans l'image (décalage de vue), marge 1 - 0,86 × zoom
  for (let it = 0; it < 30; it++) { cam.position.copy(c0).addScaledVector(dir, dist); cam.lookAt(c0); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9; fit.forEach(p => { const q = new THREE.Vector3(...p).project(cam); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); });
    const m = Math.max((x1 - x0) / 2, (y1 - y0) / 2); ox = (x0 + x1) / 2; oy = (y0 + y1) / 2; dist *= Math.pow(m / (0.86 * zoom), 0.9); }
  cam.position.copy(c0).addScaledVector(dir, dist); cam.lookAt(c0); cam.updateMatrixWorld();
  cam.setViewOffset(rw, rh, (ox + shift[0]) * rw / 2, (-oy + shift[1]) * rh / 2, rw, rh);
  cam.updateProjectionMatrix();
  const dbg = { ox, oy, dist, pts: fit.map(p => { const q = new THREE.Vector3(...p).project(cam); return [+q.x.toFixed(2), +q.y.toFixed(2)]; }) };
  const read = () => { const g2 = document.createElement('canvas'); g2.width = rw; g2.height = rh; const x = g2.getContext('2d'); x.drawImage(cv, 0, 0); return x.getImageData(0, 0, rw, rh); };
  const comp = new EffectComposer(R); comp.setSize(rw, rh); comp.addPass(new RenderPass(scene, cam)); const gt = new GTAOPass(scene, cam, rw, rh); gt.output = GTAOPass.OUTPUT.Denoise;
  gt.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1, thickness: 1.2, scale: 1, samples: 16, distanceFallOff: 1 }); gt.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
  comp.addPass(gt); const bg = scene.background, fog = scene.fog, hid = []; scene.background = new THREE.Color('#ffffff'); scene.traverse(o => { if (o.userData.noAO && o.visible) { o.visible = false; hid.push(o); } }); comp.render(); const ao = read(); hid.forEach(o => { o.visible = true; }); scene.background = bg; scene.fog = fog;
  R.render(scene, cam); const beauty = read();
  const out = new ImageData(W, H), A = beauty.data, O = out.data, aoK = 0.5;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let r = 0, g = 0, b = 0;
    for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) { const k = ((y * SS + j) * rw + x * SS + i) * 4, f = 1 - aoK * (1 - ao.data[k] / 255); r += A[k] * f; g += A[k + 1] * f; b += A[k + 2] * f; }
    const k = (y * W + x) * 4, n = SS * SS; O[k] = r / n; O[k + 1] = g / n; O[k + 2] = b / n; O[k + 3] = 255; }
  const fc = document.createElement('canvas'); fc.width = W; fc.height = H; fc.getContext('2d').putImageData(out, 0, 0);
  comp.dispose && comp.dispose(); R.dispose(); return { png: fc.toDataURL('image/png'), w: W, h: H, dbg };
}
