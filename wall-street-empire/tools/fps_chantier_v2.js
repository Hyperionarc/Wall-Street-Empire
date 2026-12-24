#!/usr/bin/env node
// Chantier naval v2 : images par seconde sur la vue du chantier (Playwright headless, serveur HTTP local), rendu par défaut contre ?cn=v2.
// Usage : (depuis la racine du dépôt) python3 -m http.server 8765 &  puis  NODE_PATH=$(npm root -g) node wall-street-empire/tools/fps_chantier_v2.js [--port=8765] [--page=city.html] [--secs=6] [--n=3]
// Mesure : images rAF par seconde (fortement bruitée si la machine est chargée, SwiftShader) et, de façon déterministe, nombre de sprites du chantier / remorqueur dessinés par image et leur poids en mégapixels ; alterne avant/après n fois.
const { chromium } = require('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3) || d;
const PORT = opt('port', '8765'), PAGE = opt('page', 'city.html'), SECS = +opt('secs', 6), N = +opt('n', 3);
const VIEWS = [['normal', 0.85, 87.4, 31.0], ['proche', 1.7, 90.6, 33.6]];
async function run(b, qs, view) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }), pg = await ctx.newPage(); pg.on('dialog', d => d.dismiss());
  await pg.goto(`http://127.0.0.1:${PORT}/wall-street-empire/${PAGE}${qs}`); await pg.waitForTimeout(2500);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.cash = 5e10; W.S.unlockAll = true; ['caste', 'hint', 'endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.waitForFunction(() => Object.values(window.WSE.gfx ? window.WSE.gfx.P2_IMG : {}).every(e => e.ok), null, { timeout: 30000 }).catch(() => {});
  await pg.evaluate(() => { const W = window.WSE; W.place(86, 27, 'shipyd'); W.S.noEv = true; for (let d = 0; d < 40; d++) W.step(); W.setSpeed(0); const A = W.S.nav, yi = 27 * W.N + 86; A.ord = A.ord.filter(q => q.y !== yi); [['cargo', 0.9], ['yacht', 0.75]].forEach(([k, pr], i) => A.ord.push({ id: 9000 + i, k, y: yi, pr, due: W.S.day + 30, b: 'test' })); });   // deux navires à flot : le cas le plus chargé (coques, amarres, remorqueur, aussière)
  await pg.evaluate(({ zz, cx, cy }) => { window.WSE.zoomTo(zz, 640, 400, { x: cx, y: cy }); window.WSE.centerOn(cx - 0.5, cy - 0.5); }, { zz: view[1], cx: view[2], cy: view[3] }); await pg.waitForTimeout(1500);
  const r = await pg.evaluate(secs => new Promise(res => {
    // Crochet sur drawImage : appels et pixels (largeur x hauteur sources) des sprites du chantier et du remorqueur, par image affichée ; le temps du jeu est dans CPU (performance.now autour de rAF).
    const C = { n: 0, px: 0, tot: 0 }, f0 = CanvasRenderingContext2D.prototype.drawImage;
    CanvasRenderingContext2D.prototype.drawImage = function (im) { C.tot++; try { const s = im && im.src; if (s && /chantier|remorqueur/.test(s)) { C.n++; C.px += (im.naturalWidth || 0) * (im.naturalHeight || 0); } } catch (e) { } return f0.apply(this, arguments); };
    let fr = 0, t0 = performance.now(), worst = 0, last = t0, busy = 0; const tick = t => { const b0 = performance.now(); fr++; worst = Math.max(worst, t - last); last = t; busy += performance.now() - b0; if (t - t0 < secs * 1000) requestAnimationFrame(tick); else { CanvasRenderingContext2D.prototype.drawImage = f0; res({ fps: fr / ((t - t0) / 1000), worst_ms: worst, images: fr, cn_appels_par_image: C.n / fr, cn_mpx_par_image: C.px / fr / 1e6, drawimage_total_par_image: C.tot / fr }); } };
    requestAnimationFrame(tick); }), SECS);
  await ctx.close(); return r;
}
(async () => { const b = await chromium.launch(), out = {};
  for (let i = 0; i < N; i++) for (const v of VIEWS) for (const [tag, qs] of [['avant', ''], ['apres', '?cn=v2']]) { const r = await run(b, qs, v); const k = v[0] + '_' + tag; (out[k] = out[k] || []).push(r); console.log(i, k, JSON.stringify(r)); }
  const avg = a => a.reduce((x, y) => x + y, 0) / a.length; const sum = {}; Object.keys(out).forEach(k => sum[k] = { fps: +avg(out[k].map(r => r.fps)).toFixed(2), images: out[k].map(r => r.images).join('/'), pire_image_ms: +Math.max(...out[k].map(r => r.worst_ms)).toFixed(0), sprites_chantier_par_image: +avg(out[k].map(r => r.cn_appels_par_image)).toFixed(1), mpx_sprites_par_image: +avg(out[k].map(r => r.cn_mpx_par_image)).toFixed(2), drawImage_total_par_image: +avg(out[k].map(r => r.drawimage_total_par_image)).toFixed(0) });
  console.log(JSON.stringify(sum, null, 1)); await b.close(); })();
