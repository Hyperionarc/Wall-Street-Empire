#!/usr/bin/env node
// Atlas des abords du Mall (passants, commerçants, étals, terrasses, jardinières) : rendu 3D procédural (foule.js) -> assets/phase2_hd/foule_atlas.png
// et tools/sprites_procedural/foule_meta.json (cellules [x, y, w, h, ancre x, ancre y] et px par mètre), intégrés par tools/build.py.
// Usage : (cd wall-street-empire/tools/sprites_procedural && npm install) puis NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_foule.js [--out dossier]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, REPO = path.resolve(HERE, '..', '..', '..');
const args = process.argv.slice(2), oi = args.indexOf('--out'), OUT = oi >= 0 ? path.resolve(args[oi + 1]) : path.join(REPO, 'assets', 'phase2_hd');
const THREE_DIR = process.env.THREE_DIR || path.join(HERE, 'node_modules', 'three');
const HOST = 'http://wse-proc.local';
const HTML = `<!doctype html><html><head><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script></head>
<body style="margin:0;background:#888"><script type="module">import * as F from '/src/foule.js'; window.F = F; window.ready = true;</script></body></html>`;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.route(HOST + '/**', r => {
    const u = new URL(r.request().url()).pathname; let f = null;
    if (u === '/' || u === '/index.html') return r.fulfill({ contentType: 'text/html', body: HTML });
    if (u.startsWith('/three/')) f = path.join(THREE_DIR, u.slice(7)); else if (u.startsWith('/src/')) f = path.join(HERE, u.slice(5));
    if (!f || !fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
    r.fulfill({ contentType: f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream', body: fs.readFileSync(f) });
  });
  await pg.goto(HOST + '/index.html');
  try { await pg.waitForFunction(() => window.ready, null, { timeout: 30000 }); } catch (e) { console.log('module non chargé :', errs.join(' | ')); await b.close(); process.exit(1); }
  const t0 = Date.now(), r = await pg.evaluate(o => window.F.atlas(o), process.env.FOULE_ONLY ? { only: process.env.FOULE_ONLY.split(','), ppm: +process.env.FOULE_PPM || 56 } : {});
  fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(path.join(OUT, 'foule_atlas.png'), Buffer.from(r.png.split(',')[1], 'base64'));
  if (!process.env.NO_META) fs.writeFileSync(path.join(HERE, 'foule_meta.json'), JSON.stringify({ w: r.w, h: r.h, ppm: r.ppm, pos: r.pos }) + '\n');
  console.log('foule_atlas', r.w + '×' + r.h, Object.keys(r.pos).length, 'cellules', ((Date.now() - t0) / 1000).toFixed(1) + ' s');
  if (errs.length) console.log('messages de la page :', errs.slice(0, 8).join(' | '));
  await b.close();
})();
