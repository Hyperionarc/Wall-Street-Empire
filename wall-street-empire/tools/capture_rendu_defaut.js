#!/usr/bin/env node
// Captures « rendu par défaut » : mêmes cadrages avec ?rendu=aaa (défaut) et ?rendu=ancien. 1280x900 @1x (ou @2x : DPR=2), interface masquée.
// Vues : ville_large, ville_centre, commerces, bureaux, tours, habitat, industrie (zone du port), laiterie, gisements (taches grises/blanches/bleues au sol).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_rendu_defaut.js <dossier> <prefixe> [query]      ex. ... /tmp/x apres ''   |   ... /tmp/x avant 'rendu=ancien'
// WSE_URL pour viser un autre fichier (les chemins assets/... sont relatifs à ce fichier : il doit rester dans wall-street-empire/).
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const SETS = (process.env.VUES || '').split(',').filter(Boolean);
const OUT = process.argv[2] || '/tmp/rendu', PRE = process.argv[3] || 'apres', QUERY = process.argv[4] || '', DPR = +process.env.DPR || 1;
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: DPR });
  const bad = []; ctx.on('requestfailed', r => bad.push(r.url().replace(/^.*wall-street-empire\//, ''))); const pg = await L.newPage({ ctx, wait: 2500, query: QUERY });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); W.S.cash = 5e10; W.S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await L.inject(pg);
  // une laiterie (ferme bovins) et une usine dans la zone portuaire, posées par le joueur (même positions dans toutes les captures)
  const placed = await pg.evaluate(() => { const W = window.WSE, N = W.N, o = {}; const put = (key, x0, x1, y0, y1) => { for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) if (!W.footprintError(x, y, key) && W.place(x, y, key)) return [x, y]; return null; };
    o.cattle = put('fcattle', 66, 84, 54, 84) || put('fcattle', 0, N, 0, N); o.f2 = put('f2', 66, 84, 54, 84); o.f3 = put('f3', 66, 84, 54, 84); o.f1 = put('f1', 66, 84, 54, 84); return o; });
  console.log('posé', JSON.stringify(placed));
  await pg.waitForTimeout(1500);
  await pg.evaluate(() => { const cv = document.querySelector('canvas'); document.querySelectorAll('body *').forEach(el => { if (el === cv || el.contains(cv) || cv.contains(el)) return; el.style.setProperty('visibility', 'hidden', 'important'); }); });
  // repères : un bâtiment de chaque famille dans la ville (cases dont le sprite est un sprite de bâtiment AAA/ancien), gisements les plus proches du centre
  const info = await pg.evaluate(() => { const W = window.WSE, N = W.N, S = W.S, o = { dep: [] };
    const find = pred => { let best = null, bd = 1e9; for (let y = 10; y < 50; y++) for (let x = 10; x < 50; x++) { const c = S.grid[y * N + x]; if (c && c.x + c.y * N === y * N + x && pred(c)) { const d = Math.hypot(x - 30, y - 30); if (d < bd) { bd = d; best = [c.x + 0.5, c.y + 0.5, c.t]; } } } return best; };
    o.shop = find(c => /^s[1-4]$/.test(c.t)); o.bank = find(c => c.t === 'bank' || c.t === 'tech'); o.res = find(c => c.t === 'res'); o.mall = find(c => c.t === 'mall' || c.t === 'hq');
    const seen = {}; for (let i = 0; i < N * N; i++) { const d = S.dep[i]; if (d && d.r > 0 && !S.grid[i] && !seen[d.k]) { seen[d.k] = 1; o.dep.push([d.k, i % N, (i / N) | 0]); } }
    return o; });
  console.log('repères', JSON.stringify(info));
  const shot = async (n, z, x, y, wait) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(wait || +process.env.CAP_WAIT || 4500); await pg.screenshot({ path: path.join(OUT, PRE + '_' + n + '.png') }); console.log('capture', n); };
  await shot('ville_large', 0.42, 30, 30); await shot('ville_centre', 0.8, 31, 31);
  // quartiers à zoom 1,5 (cases fixes autour du Mall (30, 30) : commerces/immeubles de coin au centre, bureaux et tours au nord, habitat en faubourg)
  await shot('zoom_centre_nord', 1.5, 30, 22); await shot('zoom_centre_est', 1.5, 38, 30); await shot('zoom_faubourg_sud', 1.5, 30, 40); await shot('zoom_faubourg_ouest', 1.5, 21, 32); await shot('zoom_tours', 1.1, 34, 26);
  if (placed.f2) await shot('industrie', 1.0, placed.f2[0] + 1, placed.f2[1] + 1); if (placed.cattle) await shot('laiterie', 1.2, placed.cattle[0] + 3, placed.cattle[1] + 3);
  for (const d of info.dep.slice(0, 6)) await shot('gisement_' + d[0], 1.4, d[1] + 0.5, d[2] + 0.5, 3500);
  const u = {}; bad.forEach(x => { u[x] = 1; }); console.log('requêtes échouées', Object.keys(u).length, Object.keys(u).slice(0, 12).join(' | '));
  if (pg.errs.length) console.log('ERREURS :', pg.errs.slice(0, 6).join(' ; '));
  await L.closeBrowser();
})();
