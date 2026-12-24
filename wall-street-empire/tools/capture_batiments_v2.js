#!/usr/bin/env node
// Captures « avant / après » de la banque et de l'éolienne v2 dans le jeu réel (headless, 1280 × 800), à côté de bâtiments voisins, à deux zooms (normal et maximal).
// Usage : NODE_PATH=$(npm root -g) WSE_URL=file:///…/city.html node wall-street-empire/tools/capture_batiments_v2.js <dossier> <prefixe>
//   avant : WSE_URL = le city.html actuel du dépôt ;  après : WSE_URL = le city.html du build de test (planche_batiments_v2.py) ; le fichier spots.json du dossier fige les emplacements.
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const OUT = process.argv[2] || '/tmp/bat_v2', PRE = process.argv[3] || 'avant';
fs.mkdirSync(OUT, { recursive: true });
// grappes : [nom, [[type, dx, dy], …]] (dx, dy en cases depuis l'origine libre trouvée) ; le premier élément est le bâtiment mis en valeur
const GRAPPES = [
  ['banque', [['bank', 0, 0], ['tech', 2, 0], ['s1', 0, 2], ['res', 2, 2], ['f2', 4, 0]]],
  ['eolienne', [['wind', 0, 0], ['wind', 2, 0], ['plant', 0, 2], ['f1', 3, 2], ['pylon', 2, 2]]],
];
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('free'); W.setCaste('industriel'); });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const sf = path.join(OUT, 'spots.json'); const known = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')) : null;
  const R = await pg.evaluate(({ GRAPPES, known }) => {
    const W = window.WSE, S = W.S, N = W.N, o = {};
    const free = (x, y, w, h) => { for (let j = y - 1; j < y + h + 1; j++) for (let i = x - 1; i < x + w + 1; i++) { if (i < 0 || j < 0 || i >= N || j >= N) return false; const q = j * N + i; if (W.ZONE[q] !== 0 || S.grid[q] || S.dep[q]) return false; } return true; };
    GRAPPES.forEach(([nom, liste], gi) => {
      let org = known && known[nom];
      if (!org) { for (let r = 0; r < 70 && !org; r++) for (let dy = -r; dy <= r && !org; dy++) for (let dx = -r; dx <= r && !org; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; const x = 50 + dx + gi * 14, y = 50 + dy; if (free(x, y, 8, 6)) org = [x, y]; } }
      if (!org) return;
      const placed = [];
      liste.forEach(([key, dx, dy]) => { const x = org[0] + dx, y = org[1] + dy; if (!W.footprintError(x, y, key) && W.place(x, y, key)) { const c = S.grid[y * N + x]; if (c) { try { W.autoConnect(x, y); } catch (e) { } c.util = 1; placed.push([key, x, y]); } } });
      o[nom] = org; o[nom + '_placed'] = placed;
    });
    for (let i = 0; i < 3; i++) W.step();
    return o;
  }, { GRAPPES, known });
  if (!known) fs.writeFileSync(sf, JSON.stringify(R));
  console.log(JSON.stringify(R));
  const zl = await pg.evaluate(() => window.WSE.zlv());
  console.log('paliers de zoom', zl.map(v => +v.toFixed(2)).join(' '));
  const files = [];
  for (const [nom] of GRAPPES) {
    const org = R[nom]; if (!org) { console.log('manque', nom); continue; }
    for (const [zn, z] of [['normal', zl[1]], ['max', zl[0]]]) {
      await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); W.setTool('view'); }, { z, x: org[0] + 0.5, y: org[1] + 0.5 });
      await pg.waitForTimeout(1500);
      const f = path.join(OUT, `${PRE}_${nom}_${zn}.png`); await pg.screenshot({ path: f }); files.push(f);
    }
  }
  console.log(files.join('\n')); console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 3).join(' ; ') : '0 erreur de page');
  await L.closeBrowser();
})();
