#!/usr/bin/env node
// Captures « avant / après » de l'isométrie v2 : 6 bâtiments représentatifs posés sur la carte, vraies captures du jeu (headless, 1280 × 800).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_iso.js <dossier> <prefixe> [--zoom=1.6]
//   avant : WSE_URL='file:///…/city.html'            node … <dossier> avant
//   après : WSE_URL='file:///…/city.html?iso=v2'     node … <dossier> apres
// Les emplacements sont choisis une fois (fichier spots.json dans le dossier) puis réutilisés : les deux séries montrent exactement les mêmes cases.
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2).filter(a => !a.startsWith('--')), OUT = args[0] || '/tmp/iso', PRE = args[1] || 'avant';
const ZOOM = +((process.argv.find(a => a.startsWith('--zoom=')) || '').slice(7) || 1.6);
const SIX = [['usine', 'f2'], ['centrale', 'plant'], ['entrepot', 'wh'], ['mine', 'miron'], ['eolienne', 'wind'], ['banque', 'bank']];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const sf = path.join(OUT, 'spots.json'); const known = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')) : null;
  const R = await pg.evaluate(({ SIX, known }) => {
    const W = window.WSE, S = W.S, N = W.N, o = {};
    const free = (x, y, w, h) => { for (let j = y - 1; j < y + h + 1; j++) for (let i = x - 1; i < x + w + 1; i++) { if (i < 0 || j < 0 || i >= N || j >= N) return false; const q = j * N + i; if (W.ZONE[q] !== 0 || S.grid[q] || S.dep[q]) return false; } return true; };
    SIX.forEach(([nom, key], idx) => {
      let spot = known && known[nom], c = null;
      if (spot) { if (W.place(spot[0], spot[1], key)) c = S.grid[spot[1] * N + spot[0]]; }
      else if (key === 'miron') { for (let i = 0; i < N * N && !c; i++) { const d = S.dep[i]; if (d && d.k === 'iron' && !S.grid[i] && d.r > 0 && !W.footprintError(i % N, (i / N) | 0, key) && W.place(i % N, (i / N) | 0, key)) c = S.grid[i]; } }
      else { const w = W.TYPES[key].w || 1, h = W.TYPES[key].h || 1; for (let r = 0; r < 60 && !c; r++) for (let dy = -r; dy <= r && !c; dy++) for (let dx = -r; dx <= r && !c; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; const x = 50 + dx + idx * 9, y = 50 + dy; if (free(x, y, w, h) && !W.footprintError(x, y, key) && W.place(x, y, key)) c = S.grid[y * N + x]; } }
      if (c) { try { W.autoConnect(c.x, c.y); } catch (e) { } c.util = 1; o[nom] = [c.x, c.y, c.w, c.h]; }
    });
    for (let i = 0; i < 3; i++) W.step();
    return o;
  }, { SIX, known });
  if (!known) fs.writeFileSync(sf, JSON.stringify(R));
  console.log(JSON.stringify(R));
  const files = [];
  for (const [nom] of SIX) {
    const s = R[nom]; if (!s) { console.log('manque', nom); continue; }
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); W.setTool('view'); }, { z: ZOOM, x: s[0] + s[2] / 2, y: s[1] + s[3] / 2 });
    await pg.waitForTimeout(1200);
    const f = path.join(OUT, `${PRE}_${nom}.png`); await pg.screenshot({ path: f }); files.push(f);
  }
  console.log(files.join('\n')); console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 3).join(' ; ') : '0 erreur de page');
  await L.closeBrowser();
})();
