#!/usr/bin/env node
// Captures « avant / après » des bâtiments AAA (interrupteur ?batiments=aaa) dans le jeu réel : 1280 × 900 @2x, mêmes cadrages, même partie (graine fixe), mêmes cases.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_batiments_aaa.js <dossier> <prefixe> [aaa|defaut]
//   1) « après » d'abord (choisit sur la carte un exemplaire de chaque type AAA et écrit spots.json dans le dossier) ; 2) « avant » relit spots.json : mêmes cases, mêmes cadrages.
//   Le jeu est servi par http (python3 -m http.server 8765, depuis la racine du dépôt) : WSE_URL=http://127.0.0.1:8765/wall-street-empire/city.html
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '/tmp/bat_aaa', PRE = process.argv[3] || 'apres', MODE = process.argv[4] || (PRE === 'apres' ? 'aaa' : 'defaut');
const base = process.env.WSE_URL || 'http://127.0.0.1:8765/wall-street-empire/city.html';
process.env.WSE_URL = base + (MODE === 'aaa' ? (base.includes('?') ? '&' : '?') + 'batiments=aaa' : '');
const L = require('./tests/lib.js');
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { let t = 123456789; Math.random = () => { t = (t + 0x6D2B79F5) | 0; let r = Math.imul(t ^ (t >>> 15), 1 | t); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; });   // graine fixe : la même ville en « avant » et en « après »
  const pg = await L.newPage({ ctx, wait: 2500, w: 1280, h: 900 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast,#evcard,#recap,#cine{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); W.S.cash = 5e9; W.S.unlockAll = true;
    ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await L.inject(pg); await pg.waitForTimeout(3500);
  const sf = path.join(OUT, 'spots.json'); const known = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')) : null;
  const typesAAA = ['maison', 'rapport', 'haussmann', 'boutique', 'residence', 'bureaux'];
  const spots = known || await pg.evaluate((typesAAA) => {   // un exemplaire de chaque type, le plus proche du centre de la ville (les 6 types sont identifiés par le sprite AAA choisi)
    const W = window.WSE, S = W.S, N = W.N, out = {}, c0 = { x: 31, y: 31 };
    const seen = new Set(); const cand = {};
    for (let i = 0; i < N * N; i++) {
      const a = S.grid[i]; if (!a || a.t !== 'npc' || seen.has(a) || a.lm || a.k === 'mon' || a.k === 'park' || a.k === 'fdm' || (a.w || 1) > 1 || (a.h || 1) > 1) continue; seen.add(a);
      const v = (a.k === 'house' || a.k === 'res' || a.k === 'off') ? W.batAAA.pick(a.x, a.y, a.k, a.k === 'house' ? 1 : a.floors | 0, a.seed) : null; let t = v ? W.batAAA.cible(v) : null;
      if (!t) { const h = W.batAAA.spr(a); if (h && /^aaa:/.test(h.key || '')) t = h.key.slice(4); }
      if (!t) continue; const ty = /^bou|_co_/.test(t) ? 'boutique' : /^mai/.test(t) ? 'maison' : /^mdv|^rap/.test(t) ? 'rapport' : /^hau/.test(t) ? 'haussmann' : /^res/.test(t) ? 'residence' : /^bur/.test(t) ? 'bureaux' : 'autre'; (cand[ty] = cand[ty] || []).push([a.x, a.y, Math.hypot(a.x - c0.x, a.y - c0.y), t, v, a.floors]);
    }
    typesAAA.forEach(ty => { const l = (cand[ty] || []).sort((p, q) => p[2] - q[2]).filter(p => p[2] > 3); if (l.length) out[ty] = l[0]; });
    return out;
  }, typesAAA);
  if (!known) fs.writeFileSync(sf, JSON.stringify(spots)); console.log('spots', JSON.stringify(spots));
  const shot = async (n, z, x, y, wait) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.setTool('view'); W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(wait || 2200);
    const f = path.join(OUT, `${PRE}_${n}.png`); await pg.screenshot({ path: f }); console.log(f); };
  const zl = await pg.evaluate(() => window.WSE.zlv()); console.log('paliers de zoom', zl.map(v => +v.toFixed(2)).join(' '));
  await shot('ville_large', 0.42, 30, 30, 3000); await shot('ville_centre', 0.8, 31, 31, 3000);
  if (spots.maison) await shot('ville_pavillons_large', 0.55, spots.maison[0] + 0.5, spots.maison[1] + 0.5, 3000);
  if (spots.rapport) await shot('ville_faubourg', 0.8, spots.rapport[0] + 0.5, spots.rapport[1] + 0.5, 3000);
  const zz = Math.min(Math.max(...zl), 2.0);
  for (const ty of Object.keys(spots)) { const s = spots[ty]; await shot('zoom_' + ty, zz, s[0] + 0.5, s[1] + 0.5, 2500); }
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 5).join(' ; ') : '0 erreur de page');
  await L.closeBrowser();
})();
