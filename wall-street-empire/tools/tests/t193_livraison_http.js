// Livraison en ligne du rendu amélioré : le serveur (server/server.js) sert les images sous /assets/ par LISTE BLANCHE stricte, et le jeu par défaut s'affiche réellement en http:// (pas en file://).
//  1. reconstitue le contenu de l'image Docker : exactement les lignes « COPY assets/... » du Dockerfile (le test échoue si le Dockerfile oublie un dossier utile) + server.js + city.html, dans /dev/shm ;
//  2. lance ce serveur sur un port libre ; requêtes brutes : images servies (types, cache, 304), traversée « .. » / « %2e » / « %2f » / dossiers non listés / extension non listée / listage : tous en 404 ;
//  3. ouvre http://127.0.0.1:port/ avec Playwright (getImageData autorisé, comme en ligne) : aucune requête /assets/ en échec par défaut, tuiles de sol, sprites Blender et FLUX réellement chargés, chantier naval v2 chargé depuis assets/chantier_naval_v2,
//     aucune erreur de page, ombres au sol allégées actives (QUAL) ; mêmes cadrages en http et en ?rendu=ancien : le rendu amélioré se voit (pixels différents) ;
//  4. poids ajouté à l'image (Mo).
const fs = require('fs'), path = require('path'), http = require('http'), cp = require('child_process');
exports.name = 'Livraison en ligne : /assets/ en liste blanche, image Docker reconstituée, jeu par défaut affiché en http';
const RACINE = path.resolve(__dirname, '..', '..');
const get = (port, p, h) => new Promise(ok => { const r = http.request({ host: '127.0.0.1', port, path: p, method: 'GET', headers: h || {} }, res => { const c = []; res.on('data', d => c.push(d)); res.on('end', () => ok({ s: res.statusCode, h: res.headers, n: Buffer.concat(c).length })); }); r.on('error', e => ok({ s: -1, err: e.message })); r.end(); });
const rawGet = (port, line) => new Promise(ok => { const net = require('net'), s = net.connect(port, '127.0.0.1', () => s.write('GET ' + line + ' HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n')); let b = ''; s.on('data', d => { b += d; }); s.on('end', () => ok(+(/^HTTP\/1\.1 (\d+)/.exec(b) || [])[1] || -1)); s.on('error', () => ok(-1)); });
exports.run = async (t, L) => {
  // 1. contenu de l'image Docker
  const IMG = '/dev/shm/wse_image'; fs.rmSync(IMG, { recursive: true, force: true }); fs.mkdirSync(path.join(IMG, 'server'), { recursive: true });
  const dock = fs.readFileSync(path.join(RACINE, 'Dockerfile'), 'utf8'), copies = dock.split('\n').map(l => /^COPY (assets\/\S+) /.exec(l)).filter(Boolean).map(m => m[1]);
  let octets = 0; const du = d => { let n = 0; fs.readdirSync(d, { withFileTypes: true }).forEach(e => { const f = path.join(d, e.name); n += e.isDirectory() ? du(f) : fs.statSync(f).size; }); return n; };
  copies.forEach(c => { fs.mkdirSync(path.join(IMG, c), { recursive: true }); fs.cpSync(path.join(RACINE, c), path.join(IMG, c), { recursive: true }); octets += du(path.join(IMG, c)); });
  fs.copyFileSync(path.join(RACINE, 'server', 'server.js'), path.join(IMG, 'server', 'server.js')); fs.symlinkSync(path.join(RACINE, 'server', 'node_modules'), path.join(IMG, 'server', 'node_modules'));
  fs.copyFileSync(path.join(RACINE, 'city.html'), path.join(IMG, 'city.html'));
  const ig = fs.readFileSync(path.join(RACINE, '.dockerignore'), 'utf8');
  t.check('Dockerfile : copie les 5 dossiers d\'images utiles (terrain v1 et v2, bâtiments Blender, FLUX, chantier naval v2), jamais humains_v2 (47 Mo)', ['terrain_aaa', 'terrain_aaa_v2', 'batiments_aaa', 'batiments_flux', 'chantier_naval_v2'].every(d => copies.includes('assets/' + d)) && !copies.some(c => /humains/.test(c)), copies.join(' '));
  t.check('.dockerignore laisse passer exactement ces dossiers', copies.every(c => ig.includes('!' + c + '\n') && ig.includes('!' + c + '/**')), '');
  t.check('poids ajouté à l\'image : moins de 20 Mo', octets < 20e6, (octets / 1e6).toFixed(1) + ' Mo');
  // 2. serveur
  const port = 18000 + Math.floor(Math.random() * 1500), srv = cp.spawn('node', [path.join(IMG, 'server', 'server.js')], { env: Object.assign({}, process.env, { PORT: String(port), HOST: '127.0.0.1' }), stdio: 'ignore' });
  try {
    for (let i = 0; i < 40; i++) { const r = await get(port, '/healthz'); if (r.s === 200) break; await new Promise(r => setTimeout(r, 150)); }
    const a = await get(port, '/assets/terrain_aaa_v2/ta_herbe_0.webp'), a2 = await get(port, '/assets/terrain_aaa_v2/ta_herbe_0.webp', { 'if-none-match': a.h && a.h.etag }), j = await get(port, '/assets/batiments_flux/index.json'), c = await get(port, '/assets/chantier_naval_v2/chantier_naval_v2.png');
    t.check('image servie : 200, image/webp, cache public 1 jour, ETag, 304 si inchangée', a.s === 200 && a.h['content-type'] === 'image/webp' && /max-age=86400/.test(a.h['cache-control']) && a.h.etag && a2.s === 304 && a.n > 1000, JSON.stringify([a.s, a.h && a.h['content-type'], a2.s, a.n]));
    t.check('json (index FLUX) et png (chantier naval) servis avec le bon type', j.s === 200 && /application\/json/.test(j.h['content-type']) && c.s === 200 && c.h['content-type'] === 'image/png' && c.n > 100000, JSON.stringify([j.s, c.s, c.n]));
    const bad = ['/assets/../server/server.js', '/assets/terrain_aaa/../../city.html', '/assets/terrain_aaa/%2e%2e/%2e%2e/server/server.js', '/assets/terrain_aaa/..%2f..%2fcity.html', '/assets/%2e%2e/city.html', '/assets/terrain_aaa/..%5c..%5ccity.html',
      '/assets/terrain_aaa/', '/assets/terrain_aaa', '/assets/', '/assets/humains_v2/vie_voiture_0.png', '/assets/humains_v2/x.png', '/assets/factory/ancres.json', '/assets/terrain_aaa/ta_herbe_0.webp.bak', '/assets/terrain_aaa/ta_herbe_0.html', '/assets/terrain_aaa/.hidden.png', '/assets/terrain_aaa/a/b.png',
      '/assets/terrain_aaa/nexiste_pas.png', '/server/server.js', '/server/package.json', '/assets/terrain_aaa/ta_herbe_0.webp%00.png', '//assets/terrain_aaa/ta_herbe_0.webp/..'];
    const res = []; for (const b of bad) res.push([b, await rawGet(port, b)]);
    const ko = res.filter(r => r[1] !== 404 && r[1] !== 400); t.check('liste blanche : traversée (« .. », %2e, %2f, %5c, %00), dossiers non listés, listage, autres extensions, fichiers cachés, serveur : aucun ne répond 200', ko.length === 0, JSON.stringify(ko));
    const post = await new Promise(ok => { const r = http.request({ host: '127.0.0.1', port, path: '/assets/terrain_aaa_v2/ta_herbe_0.webp', method: 'POST' }, res => { res.resume(); ok(res.statusCode); }); r.on('error', () => ok(-1)); r.end(); });
    t.check('seule la méthode GET/HEAD sert une image (POST : 405)', post === 405, String(post));
    // 3. le jeu, en http
    const URLH = 'http://127.0.0.1:' + port + '/', b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
    const reqs = [], fails = []; ctx.on('request', r => reqs.push(r.url())); ctx.on('requestfailed', r => fails.push(r.url())); ctx.on('response', r => { if (r.status() >= 400) fails.push(r.status() + ' ' + r.url()); });
    const pg = await ctx.newPage(); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) pg.errs.push(m.text()); }); pg.on('dialog', d => d.dismiss());
    await pg.goto(URLH); await pg.waitForTimeout(3000);
    await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); W.S.cash = 5e10; W.S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
    await pg.evaluate(() => { const W = window.WSE; W.zoomTo(1.2, innerWidth / 2, innerHeight / 2, { x: 30, y: 38 }); W.centerOn(30, 38); }); await pg.waitForTimeout(4000);
    const st = await pg.evaluate(() => { const W = window.WSE; return { rendu: W.rendu.mode, terrain: W.rendu.terrain, bat: W.rendu.batiments, canvas: (() => { try { const c = document.createElement('canvas'); c.width = c.height = 2; const g = c.getContext('2d'); g.drawImage(document.images[0] || new Image(), 0, 0); g.getImageData(0, 0, 1, 1); return true; } catch (e) { return e.name; } })() }; });
    const assets = reqs.filter(u => /\/assets\//.test(u)), famille = r => assets.filter(u => r.test(u)).length;
    t.check('http : rendu par défaut actif, aucune requête /assets/ refusée ou échouée', st.rendu === 'aaa' && st.terrain && st.bat && fails.filter(u => /assets/.test(u)).length === 0, JSON.stringify({ st, fails: fails.slice(0, 5) }));
    t.check('http : tuiles de sol AAA (v2), sprites Blender et sprite FLUX réellement demandés au serveur', famille(/terrain_aaa_v2\/ta_/) >= 20 && famille(/batiments_aaa\/aaa_/) >= 5 && famille(/batiments_flux\/aaa_bou3_c/) >= 1, JSON.stringify([famille(/terrain_aaa_v2/), famille(/batiments_aaa/), famille(/batiments_flux/)]));
    t.check('http : aucune requête vers l\'ancien dossier ../assets/phase2_hd (le chantier naval v2 vient de assets/chantier_naval_v2) ni vers humains_v2 (ville vivante éteinte)', !reqs.some(u => /phase2_hd|humains_v2/.test(u)), reqs.filter(u => /phase2_hd|humains_v2/.test(u)).slice(0, 3).join(' '));
    t.check('http : aucune erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' | '));
    // chantier naval : une fois placé, ses images viennent du dossier servi
    const cn = await pg.evaluate(() => { const W = window.WSE; return W.cn && W.cn.v2 ? Object.keys(W.cn.dim2) : null; });
    await pg.waitForTimeout(1500); const cnReq = reqs.filter(u => /chantier_naval_v2\/(chantier|coque)/.test(u)).length;
    t.check('http : sprites du chantier naval v2 demandés à assets/chantier_naval_v2 et servis (200)', !!cn && cnReq >= 4 && !fails.some(u => /chantier_naval/.test(u)), JSON.stringify([cn && cn.length, cnReq]));
    const qual = await pg.evaluate(() => { const q = window.WSE.qual; return q ? { lvl: q.lvl, on: q.on } : null; });
    t.check('qualité graphique : niveau Standard (2) par défaut', qual && qual.lvl === 2, JSON.stringify(qual));
    // le rendu amélioré se voit : même cadrage en ?rendu=ancien
    const png1 = await pg.screenshot(); await ctx.close();
    const ctx2 = await b.newContext({ viewport: { width: 1280, height: 800 } }), pg2 = await ctx2.newPage(); pg2.on('dialog', d => d.dismiss()); await pg2.goto(URLH + '?rendu=ancien'); await pg2.waitForTimeout(3000);
    await pg2.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.zoomTo(1.2, innerWidth / 2, innerHeight / 2, { x: 30, y: 38 }); W.centerOn(30, 38); }); await pg2.waitForTimeout(3500);
    const png2 = await pg2.screenshot(); await ctx2.close();
    t.check('http : le rendu par défaut diffère nettement de ?rendu=ancien sur le même cadrage (captures différentes, taille PNG différente de plus de 3 %)', !png1.equals(png2) && Math.abs(png1.length - png2.length) / Math.max(png1.length, png2.length) > 0.03, png1.length + ' / ' + png2.length);
    fs.writeFileSync('/dev/shm/t193_http_defaut.png', png1);
  } finally { srv.kill(); fs.rmSync(IMG, { recursive: true, force: true }); }
};
