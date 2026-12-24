// Relecture iso v2 : captures réelles + mesures (hook sur drawImage). Usage : node run_game.js <url> <etiquette> <dossier_sortie> [spots.json] [--zoom=1.6]
const fs = require('fs'), path = require('path');
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const URL = process.argv[2], LAB = process.argv[3], OUT = process.argv[4], SPOTS = process.argv[5] && !process.argv[5].startsWith('--') ? process.argv[5] : null;
const ZOOM = +((process.argv.find(a => a.startsWith('--zoom=')) || '').slice(7) || 1.6);
const TARGETS = [['usine', 'f2'], ['centrale', 'plant'], ['entrepot', 'wh'], ['mine', 'miron'], ['eolienne', 'wind'], ['banque', 'bank'],
  ['usine_mega', 'f4'], ['fonderie', 'foundry'], ['station_service', 'sfuel'], ['mine_or', 'mgold'], ['nucleaire', 'nuclear'], ['petit_marche', 's1'], ['immo', 'immo'], ['puits_gaz', 'gwell']];
fs.mkdirSync(OUT, { recursive: true });
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  await ctx.addInitScript(() => { window.__DI = []; window.__REC = false; const o = CanvasRenderingContext2D.prototype.drawImage;
    CanvasRenderingContext2D.prototype.drawImage = function (im, ...a) { if (window.__REC && a.length >= 4 && (im instanceof HTMLImageElement || im instanceof HTMLCanvasElement) && this.canvas.id !== 'x') { const t = this.getTransform(); window.__DI.push({ im, a: a.slice(0, a.length === 9 ? 0 : 4), t: [t.a, t.d, t.e, t.f], n: a.length }); } return o.call(this, im, ...a); }; });
  const pg = await ctx.newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push('pageerror: ' + e.message)); pg.on('console', m => { if (m.type() === 'error') pg.errs.push('console: ' + m.text().slice(0, 200)); }); pg.on('dialog', d => d.dismiss());
  await pg.goto(URL, { timeout: 120000 }); await pg.waitForTimeout(3500);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await pg.evaluate(() => { const W = window.WSE, S = W.S; W.setSpeed(0); W.setCaste('industriel'); S.noEv = true; S.cash = 5e10; S.unlockAll = true; });
  await pg.evaluate(HELP);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const known = SPOTS ? JSON.parse(fs.readFileSync(SPOTS, 'utf8')) : null;
  const R = await pg.evaluate(({ TARGETS, known }) => {
    const W = window.WSE, S = W.S, N = W.N, o = {};
    const free = (x, y, w, h) => { for (let j = y - 1; j < y + h + 1; j++) for (let i = x - 1; i < x + w + 1; i++) { if (i < 0 || j < 0 || i >= N || j >= N) return false; const q = j * N + i; if (W.ZONE[q] !== 0 || S.grid[q] || S.dep[q]) return false; } return true; };
    const inCity = (x, y, w, h) => { for (let j = y - 1; j < y + h + 1; j++) for (let i = x - 1; i < x + w + 1; i++) { if (i < 0 || j < 0 || i >= N || j >= N) return false; const q = j * N + i; if (S.grid[q] || S.dep[q]) return false; } return true; };
    TARGETS.forEach(([nom, key], idx) => {
      let spot = known && known[nom], c = null;
      if (spot) { if (W.place(spot[0], spot[1], key)) c = S.grid[spot[1] * N + spot[0]]; }
      else if (['miron', 'mgold', 'gwell'].includes(key)) { const kk = { miron: 'iron', mgold: 'gold', gwell: 'gas' }[key]; for (let i = 0; i < N * N && !c; i++) { const d = S.dep[i]; if (d && d.k === kk && !S.grid[i] && d.r > 0 && !W.footprintError(i % N, (i / N) | 0, key) && W.place(i % N, (i / N) | 0, key)) c = S.grid[i]; } }
      else { const w = W.TYPES[key].w || 1, h = W.TYPES[key].h || 1; for (let r = 0; r < 70 && !c; r++) for (let dy = -r; dy <= r && !c; dy++) for (let dx = -r; dx <= r && !c; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; const x = 50 + dx + idx * 9, y = 50 + dy; if (free(x, y, w, h) && !W.footprintError(x, y, key) && W.place(x, y, key)) c = S.grid[y * N + x]; } }
      if (c) { try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; o[nom] = [c.x, c.y, c.w, c.h, key]; }
    });
    for (let i = 0; i < 3; i++) W.step();
    return o;
  }, { TARGETS, known });
  fs.writeFileSync(path.join(OUT, 'spots_' + LAB + '.json'), JSON.stringify(R));
  console.log(JSON.stringify(R));
  const M = {};
  for (const [nom, key] of TARGETS) {
    const s = R[nom]; if (!s) { console.log('manque', nom); continue; }
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); W.setTool('view'); }, { z: ZOOM, x: s[0] + s[2] / 2, y: s[1] + s[3] / 2 });
    await pg.waitForTimeout(1300);
    await pg.evaluate(() => { window.__DI.length = 0; window.__REC = true; }); await pg.waitForTimeout(500);
    const rec = await pg.evaluate(({ key, s }) => { window.__REC = false; const W = window.WSE, P = W.p2, name = P.type[key] || P.ext[key];
      const ref = W.tileToScreen(s[0] + s[2] / 2 - 0.5, s[1] + s[3] / 2 - 0.5), r = document.querySelector('canvas').getBoundingClientRect();
      const e = P.img[name], d = P.dim[name];
      const calls = window.__DI.filter(c => e && c.im === e.im).map(c => ({ x: c.a[0], y: c.a[1], w: c.a[2], h: c.a[3], t: c.t }));
      return { name, d, ref, canvas: [r.left, r.top, r.width, r.height], zoom: W.zoomZ, calls, ok: !!(e && e.ok), isCanvas: e && e.im instanceof HTMLCanvasElement }; }, { key, s });
    M[nom] = rec;
    const f = path.join(OUT, `${LAB}_${nom}.png`); await pg.screenshot({ path: f });
  }
  fs.writeFileSync(path.join(OUT, 'mesures_' + LAB + '.json'), JSON.stringify(M));
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 5).join(' ; ') : '0 erreur de page');
  await b.close();
})();
