#!/usr/bin/env node
// Rendu procédural 3D des véhicules (Responsable Véhicules) : Three.js 0.160.0 dans Chromium headless, même caméra et même lumière que les bâtiments.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_vehicules.js [--dirs 4|8] [--s 2.6] [--out dossier] [--only modele,...]
//   Prérequis : (cd wall-street-empire/tools/sprites_procedural && npm install).
//   Sortie : assets/phase2_hd/vehicules_atlas.png (racine du dépôt) et vehicules.json (cadres : modèle_teinte_sens -> [x, y, w, h, ancre x, ancre y]),
//   repris par tools/build.py (VEH_ATLAS, VEH_META). --s : px de l'image par px monde du jeu ; --k : échelle des véhicules par rapport au bâti (0,78 : une voiture ≈ 1/3 de case,
//   comme le demande la charte de circulation : la case de 10 m porte une rue à deux voies et ses trottoirs ; dimensions du méta déjà mises à l'échelle).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, REPO = path.resolve(HERE, '..', '..', '..');
const args = process.argv.slice(2), opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const NDIR = +(opt('dirs') || 4), S = +(opt('s') || 2.3), K = +(opt('k') || 0.78), OUT = path.resolve(opt('out') || path.join(REPO, 'assets', 'phase2_hd')), ONLY = opt('only') ? opt('only').split(',') : null;
const THREE_DIR = process.env.THREE_DIR || path.join(HERE, 'node_modules', 'three');
if (!fs.existsSync(path.join(THREE_DIR, 'build', 'three.module.js'))) { console.error('three introuvable : (cd ' + HERE + ' && npm install)'); process.exit(1); }
const HOST = 'http://wse-proc.local';
const HTML = `<!doctype html><html><head><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script></head>
<body style="margin:0;background:#888"><script type="module">import * as V from '/src/vehicules.js'; window.V = V; window.ready = true;</script></body></html>`;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
  await pg.route(HOST + '/**', r => { const u = new URL(r.request().url()).pathname; let f = null;
    if (u === '/' || u === '/index.html') return r.fulfill({ contentType: 'text/html', body: HTML });
    if (u.startsWith('/three/')) f = path.join(THREE_DIR, u.slice(7)); else if (u.startsWith('/src/')) f = path.join(HERE, u.slice(5));
    if (!f || !fs.existsSync(f)) return r.fulfill({ status: 404, body: '' }); r.fulfill({ contentType: f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream', body: fs.readFileSync(f) }); });
  await pg.goto(HOST + '/index.html'); await pg.waitForFunction(() => window.ready, null, { timeout: 30000 });
  const t0 = Date.now();
  const res = await pg.evaluate(async ({ NDIR, S, K, ONLY }) => {
    const V = window.V, dirs = NDIR === 8 ? ['SE', 'S', 'SW', 'W', 'NW', 'N', 'NE', 'E'] : ['SE', 'SW', 'NW', 'NE'];
    const pxm = S * K * 132 / (10 * Math.SQRT2), frames = [], imgs = [];   // px de l'image par mètre de l'axe horizontal de la caméra
    for (const m of Object.keys(V.MODELES)) { if (ONLY && !ONLY.includes(m)) continue; for (const t of V.MODELES[m].teintes) for (const d of dirs) {
      const r = V.renderView(m, t, d, pxm); const im = new Image(); im.src = r.png; await im.decode(); imgs.push(im); frames.push({ k: m + '_' + t + '_' + d, w: r.w, h: r.h, ax: r.ax, ay: r.ay, dim: [r.L * K, r.W * K, r.H * K] }); } }
    // atlas : étagères par hauteur décroissante, largeur 1024 (2 px de marge)
    const ord = frames.map((f, i) => i).sort((a, b) => frames[b].h - frames[a].h), AW = 1024; let x = 0, y = 0, rh = 0;
    ord.forEach(i => { const f = frames[i]; if (x + f.w + 2 > AW) { x = 0; y += rh + 2; rh = 0; } f.x = x; f.y = y; x += f.w + 2; rh = Math.max(rh, f.h); });
    const AH = y + rh, cv = document.createElement('canvas'); cv.width = AW; cv.height = AH; const g = cv.getContext('2d'); frames.forEach((f, i) => g.drawImage(imgs[i], f.x, f.y));
    const meta = { s: S, k: K, dirs, frames: {}, dim: {} }; frames.forEach(f => { meta.frames[f.k] = [f.x, f.y, f.w, f.h, f.ax, f.ay]; meta.dim[f.k.split('_')[0]] = f.dim.map(v => +v.toFixed(2)); });
    meta.teintes = {}; Object.keys(V.MODELES).forEach(m => { if (!ONLY || ONLY.includes(m)) meta.teintes[m] = V.MODELES[m].teintes; });
    return { png: cv.toDataURL('image/png'), meta, AW, AH, n: frames.length };
  }, { NDIR, S, K, ONLY });
  fs.mkdirSync(OUT, { recursive: true }); const f = path.join(OUT, 'vehicules_atlas.png'); fs.writeFileSync(f, Buffer.from(res.png.split(',')[1], 'base64'));
  const mf = OUT === path.join(REPO, 'assets', 'phase2_hd') ? path.join(HERE, 'vehicules.json') : path.join(OUT, 'vehicules.json'); fs.writeFileSync(mf, JSON.stringify(res.meta) + '\n');
  console.log(f, res.AW + '×' + res.AH, res.n, 'vues', fs.statSync(f).size, 'octets', ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  const bad = errs.filter(e => !/GPU stall|THREE.WebGLRenderer|Automatic fallback|swiftshader|WebGL/i.test(e)); if (bad.length) console.log('messages de la page :', bad.slice(0, 8).join(' | '));
  await b.close();
})();
