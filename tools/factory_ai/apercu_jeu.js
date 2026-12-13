#!/usr/bin/env node
// Capture DANS LE JEU (chromium + swiftshader) : ferme de porcs, route, usine, éolienne posées côte à côte sur la carte.
// Usage : NODE_PATH=$(npm root -g) node apercu_jeu.js <city.html> <sortie.png> <taille_ferme> [zoom]
// Place : ferme n x n, route le long de sa face droite, usine et éolienne de l'autre côté de la route. Les bêtes vectorielles du jeu sont coupées si la ferme est celle du pilote (porcs dans le sprite).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [html, out, nArg, zArg] = process.argv.slice(2), n = +nArg || 2, ZOOM = +zArg || 1, ZV = (zArg || '').includes('.') ? +zArg : null;   // zArg entier : niveau de zoom du jeu ; décimal (ex. 1.2) : zoom direct
const CLIP = process.env.CLIP ? JSON.parse(process.env.CLIP) : null;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1 });
  const pg = await ctx.newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss());
  await pg.goto('file://' + path.resolve(html)); await pg.waitForTimeout(1500);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,#panel,.toast,#toolbar,#bottombar,#dock,.tb,.dock{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE, S = W.S; W.setSpeed(0); W.setCaste('industriel'); S.noEv = true; S.cash = 5e10; S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  const info = await pg.evaluate(({ n }) => {
    const W = window.WSE, S = W.S, N = W.N, T = W.TYPES;
    if (n !== 2) { T.fpig.w = n; T.fpig.h = n; if (W.farmFx && W.farmFx.FARM_FX) delete W.farmFx.FARM_FX.fpig; }   // ferme pilote : emprise n x n, bêtes déjà dans le sprite de démo
    const libre = (x0, y0, w, h) => { for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) { if (x < 0 || y < 0 || x >= N || y >= N) return false; const j = y * N + x; if (W.ZONE[j] !== 0 || S.grid[j] || S.dep[j]) return false; } return true; };
    let best = null;
    for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0; if (x < 6 || y < 6) continue; if (!libre(x, y, n + 4, n + 1)) continue; const d = Math.abs(x - 75) + Math.abs(y - 69); if (!best || d < best[0]) best = [d, x, y]; }
    if (!best) return { err: 'pas de place' };
    const [, x, y] = best, log = {};
    log.ferme = W.place(x, y, 'fpig');
    for (let k = 0; k < n; k++) log['route' + k] = W.place(x + n, y + k, 'road');
    log.usine = W.place(x + n + 1, y + 1, 'f1'); log.eol = W.place(x + n + 2, y + n - 3, 'wind'); log.route_fin = W.place(x + n, y + n, 'road');
    for (let i = 0; i < 3; i++) W.step();
    return { x, y, n, log };
  }, { n });
  console.log(JSON.stringify(info)); if (info.err) { await b.close(); process.exit(2); }
  await pg.evaluate(({ info, ZOOM, ZV }) => { const W = window.WSE, Z = W.zlv(); console.log('zlv', JSON.stringify(Z)); W.zoomTo(ZV || Z[ZOOM] || Z[1], 700, 450, { x: info.x + info.n / 2 + 1, y: info.y + info.n / 2 }); W.centerOn(info.x + info.n / 2 + 1, info.y + info.n / 2); }, { info, ZOOM, ZV });
  await pg.waitForTimeout(1200);
  await pg.screenshot(CLIP ? { path: out, clip: CLIP } : { path: out });
  if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await b.close();
})();
