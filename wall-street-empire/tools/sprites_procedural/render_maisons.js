#!/usr/bin/env node
// Visuels des produits immobiliers (house_wood, house_concrete) : rendu procédural 3D (maisons.js) dans Chromium headless.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_maisons.js [wood|concrete…] [--out dossier] [--test]
//   Sorties (par défaut) : assets/guide_hd/house_<k>.jpg (carte carrée 512 px du Guide, reprise partout où le produit s'affiche : fiche, rayons, halle, vignettes)
//   et wall-street-empire/assets/products_hd/house_<k>.jpg (visuel 16:9 de la révélation du produit). --out : tout dans un dossier (PNG), sans toucher aux assets.
//   Prérequis : three@0.160.0 (cd wall-street-empire/tools/sprites_procedural && npm install, ou THREE_DIR=<dossier du paquet three>) ; Python 3 + Pillow pour l'encodage JPEG.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HERE = __dirname, WSE = path.resolve(HERE, '..', '..'), REPO = path.resolve(WSE, '..');
const args = process.argv.slice(2), oi = args.indexOf('--out'), OUT = oi >= 0 ? path.resolve(args[oi + 1]) : null;
const kinds = args.filter((a, i) => !a.startsWith('--') && !(oi >= 0 && i === oi + 1)); const todo = kinds.length ? kinds : ['wood', 'concrete'];
const THREE_DIR = process.env.THREE_DIR || path.join(HERE, 'node_modules', 'three');
if (!fs.existsSync(path.join(THREE_DIR, 'build', 'three.module.js'))) { console.error('three introuvable : (cd ' + HERE + ' && npm install) ou THREE_DIR=…'); process.exit(1); }
const HOST = 'http://wse-proc.local';
const HTML = `<!doctype html><html><head><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script></head>
<body style="margin:0;background:#888"><script type="module">import * as Mx from '/src/maisons.js'; window.Mx = Mx; window.ready = true;</script></body></html>`;
// cadrages : carte du Guide (carrée) et révélation 16:9
const SHOTS = { guide: { w: 512, h: 512, ss: 3, zoom: 1.04 }, hero: { w: 960, h: 540, ss: 3, zoom: 1.06 } };
const JPG = { guide: 90, hero: 74 };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
  await pg.route(HOST + '/**', r => {
    const u = new URL(r.request().url()).pathname; let f = null;
    if (u === '/' || u === '/index.html') return r.fulfill({ contentType: 'text/html', body: HTML });
    if (u.startsWith('/three/')) f = path.join(THREE_DIR, u.slice(7)); else if (u.startsWith('/src/')) f = path.join(HERE, u.slice(5));
    if (!f || !fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
    r.fulfill({ contentType: f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream', body: fs.readFileSync(f) });
  });
  await pg.goto(HOST + '/index.html'); await pg.waitForFunction(() => window.ready, null, { timeout: 60000 });
  for (const k of todo) for (const [shot, o] of Object.entries(SHOTS).filter(e => !process.env.SHOT || e[0] === process.env.SHOT)) {
    const t0 = Date.now(); const r = await pg.evaluate(([k, o]) => window.Mx.render(k, o.w, o.h, o.ss, o.zoom), [k, o]);
    const png = Buffer.from(r.png.split(',')[1], 'base64'), key = 'house_' + k;
    let dst;
    if (OUT) { fs.mkdirSync(OUT, { recursive: true }); dst = path.join(OUT, key + '_' + shot + '.png'); fs.writeFileSync(dst, png); }
    else {
      dst = shot === 'guide' ? path.join(REPO, 'assets', 'guide_hd', key + '.jpg') : path.join(WSE, 'assets', 'products_hd', key + '.jpg');
      const tmp = dst + '.tmp.png'; fs.writeFileSync(tmp, png);
      execFileSync('python3', ['-c', 'import sys;from PIL import Image;Image.open(sys.argv[1]).convert("RGB").save(sys.argv[2],"JPEG",quality=int(sys.argv[3]),optimize=True,progressive=True,subsampling=2 if int(sys.argv[3])<85 else 0)', tmp, dst, String(JPG[shot])]);
      fs.unlinkSync(tmp);
      if (shot === 'guide') {   // copies tenues à jour comme pour les autres photos du Guide (assets/guide_hd_256 en 256 px, assets/phase2_hd/guide à l'identique)
        const d256 = path.join(REPO, 'assets', 'guide_hd_256', key + '.jpg'), dp2 = path.join(REPO, 'assets', 'phase2_hd', 'guide', key + '.jpg');
        if (fs.existsSync(path.dirname(d256))) execFileSync('python3', ['-c', 'import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert("RGB");im.thumbnail((256,256),Image.LANCZOS);im.save(sys.argv[2],"JPEG",quality=88,optimize=True)', dst, d256]);
        if (fs.existsSync(path.dirname(dp2))) fs.copyFileSync(dst, dp2);
      }
    }
    if (process.env.DBG) console.log(JSON.stringify(r.dbg)); console.log(key, shot, r.w + '×' + r.h, fs.statSync(dst).size + ' o', ((Date.now() - t0) / 1000).toFixed(1) + ' s', '->', path.relative(REPO, dst));
  }
  const bad = errs.filter(e => !/GPU stall|THREE.WebGLRenderer|Automatic fallback|swiftshader|WebGL|ReadPixels/i.test(e)); if (bad.length) console.log('messages de la page :', bad.slice(0, 8).join(' | '));
  await b.close();
})();
