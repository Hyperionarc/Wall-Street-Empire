#!/usr/bin/env node
// Photo de studio du Guide du fabricant pour la « Biomasse d'algues » (assets/guide_hd/algae.jpg) : coupelle de paillettes d'algues séchées et flacon de culture verte
// sur fond gris clair sans couture, rendue en 3D procédurale (Three.js 0.160.0 dans Chromium headless, comme render.js). Aucun texte, aucune marque.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_guide_algues.js [sortie.jpg]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, REPO = path.resolve(HERE, '..', '..', '..'), OUT = process.argv[2] || path.join(REPO, 'assets', 'guide_hd', 'algae.jpg');
const THREE_DIR = process.env.THREE_DIR || path.join(HERE, 'node_modules', 'three'), HOST = 'http://wse-proc.local';
const SCENE = `import * as THREE from '/three/build/three.module.js';
const R = (() => { let a = 4711; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();
const S = 1024, cv = document.createElement('canvas'); cv.width = cv.height = S;
const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); r.setSize(S, S, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05; r.outputColorSpace = THREE.SRGBColorSpace;
const sc = new THREE.Scene(); sc.background = new THREE.Color('#dcdedf');
const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 100); cam.position.set(0.2, 6.2, 7.0); cam.lookAt(0.2, 0.75, 0.1);
sc.add(new THREE.HemisphereLight(0xf4f6f8, 0xb9bcbe, 1.3)); const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(-4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); sc.add(key);
const fill = new THREE.DirectionalLight(0xeef2ff, 0.7); fill.position.set(5, 3, 4); sc.add(fill);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: '#d9dbdc', roughness: 0.95 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; sc.add(floor);
const back = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ color: '#dfe1e2', roughness: 1 })); back.position.set(0, 10, -8); sc.add(back);
// coupelle de laboratoire en verre blanc et tas de paillettes d'algues séchées (vert profond, irrégulières)
const dish = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.45, 0.42, 64, 1, true), new THREE.MeshStandardMaterial({ color: '#f3f4f2', roughness: 0.35, side: THREE.DoubleSide })); dish.position.set(-0.55, 0.21, 0.75); dish.castShadow = dish.receiveShadow = true; sc.add(dish);
const base = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.05, 64), dish.material); base.position.set(-0.55, 0.025, 0.75); base.receiveShadow = true; sc.add(base);
const cols = ['#2a4a2c', '#33553a', '#3c6138', '#24402a', '#46683c', '#30502f'];
for (let i = 0; i < 2600; i++) { const a = R() * Math.PI * 2, d = Math.sqrt(R()) * 1.3, h = 0.05 + 0.7 * Math.pow(1 - d / 1.4, 1.4) * (0.8 + 0.25 * R());
  const g = new THREE.DodecahedronGeometry(0.045 + 0.035 * R(), 0); g.scale(1.6, 0.35, 1.1); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: cols[i % cols.length], roughness: 0.8 }));
  m.position.set(-0.55 + Math.cos(a) * d, h * Math.sqrt(R()) + 0.07, 0.75 + Math.sin(a) * d); m.rotation.set(R() * 3, R() * 3, R() * 3); m.castShadow = m.receiveShadow = true; sc.add(m); }
// flacon de culture (erlenmeyer) : verre clair et suspension verte de microalgues
const prof = []; [[0, 0], [1.05, 0], [1.08, 0.06], [0.42, 1.75], [0.36, 1.9], [0.36, 2.5], [0.42, 2.56]].forEach(p => prof.push(new THREE.Vector2(p[0], p[1])));
const glass = new THREE.Mesh(new THREE.LatheGeometry(prof, 64), new THREE.MeshStandardMaterial({ color: '#e8f2ee', roughness: 0.05, metalness: 0.0, transparent: true, opacity: 0.28, side: THREE.DoubleSide })); glass.position.set(1.45, 0, -0.55); sc.add(glass);
const liq = []; [[0, 0.03], [1.0, 0.03], [1.02, 0.08], [0.62, 1.15], [0, 1.15]].forEach(p => liq.push(new THREE.Vector2(p[0], p[1])));
const lm = new THREE.Mesh(new THREE.LatheGeometry(liq, 64), new THREE.MeshStandardMaterial({ color: '#3f8f45', roughness: 0.15, emissive: '#1f5a26', emissiveIntensity: 0.25 })); lm.position.copy(glass.position); lm.castShadow = true; sc.add(lm);
const hl = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 1.4), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.35 })); hl.position.set(1.08, 0.95, 0.0); hl.rotation.z = -0.55; sc.add(hl);
r.render(sc, cam); window.out = cv.toDataURL('image/png'); window.ready = true;`;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const pg = await b.newPage();
  await pg.route(HOST + '/**', r => { const u = new URL(r.request().url()).pathname; if (u === '/') return r.fulfill({ contentType: 'text/html', body: '<!doctype html><body style="margin:0"><script type="module" src="/s.js"></script>' });
    if (u === '/s.js') return r.fulfill({ contentType: 'text/javascript', body: SCENE }); const f = path.join(THREE_DIR, u.slice(7)); return fs.existsSync(f) ? r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
  await pg.goto(HOST + '/'); await pg.waitForFunction(() => window.ready, null, { timeout: 120000 });
  const png = Buffer.from((await pg.evaluate(() => window.out)).split(',')[1], 'base64'); await b.close();
  const tmp = OUT.replace(/\.jpg$/, '.png'); fs.writeFileSync(tmp, png);
  require('child_process').execFileSync('python3', ['-c', `from PIL import Image; im = Image.open(${JSON.stringify(tmp)}).convert('RGB').resize((512, 512), Image.LANCZOS); im.save(${JSON.stringify(OUT)}, 'JPEG', quality=84, optimize=True)`]); fs.unlinkSync(tmp);
  console.log('écrit', OUT, fs.statSync(OUT).size, 'octets');
})();
