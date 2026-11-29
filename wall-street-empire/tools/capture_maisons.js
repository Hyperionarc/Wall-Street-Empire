#!/usr/bin/env node
// Captures des maisons (produits Immobilier) dans le jeu, à l'échelle vue par Rémy (deviceScaleFactor 2) : Guide du fabricant, révélation du produit, vignettes.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_maisons.js [dossier]   (défaut : docs/journal/captures)
const path = require('path'), fs = require('fs'), { chromium } = require('playwright');
const OUT = path.resolve(process.argv[2] || path.join(__dirname, '..', 'docs', 'journal', 'captures')), URL = 'file://' + path.resolve(__dirname, '..', 'city.html');
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 }), pg = await ctx.newPage(), errs = [];
  pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(URL); await pg.waitForTimeout(2500);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('promoteur'); W.S.noEv = true; W.S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.addStyleTag({ content: '#modesel,#caste,#hint,#endscr{display:none!important}' });
  const shot = async (name, clip) => { const f = path.join(OUT, name + '.jpg'); await pg.screenshot({ path: f, type: 'jpeg', quality: 86, clip }); console.log(path.relative(process.cwd(), f)); };
  for (const k of ['house_wood', 'house_concrete']) {
    await pg.evaluate(k => window.WSE.openGuide(k), k); await pg.waitForTimeout(900);
    const r = await pg.evaluate(() => { const e = document.getElementById('gview'); const b = e.getBoundingClientRect(); return { x: b.x, y: b.y, width: b.width, height: b.height }; });
    await shot('maisons_guide_' + k, r.width > 50 ? r : undefined);
    await pg.evaluate(() => { const v = document.getElementById('gview'); if (v) v.hidden = true; });
    await pg.evaluate(k => { const W = window.WSE; W.cine.setTest(true); W.cine.setOpt(true); W.cine.show(k, 'capture'); }, k); await pg.waitForTimeout(2600);
    await shot('maisons_revelation_' + k); await pg.evaluate(() => window.WSE.cine.close()); await pg.waitForTimeout(400);
  }
  // planche des vignettes : la même photo sert aux rayons, aux fournisseurs et aux bulles de la halle (compIcon / productSVG)
  await pg.evaluate(() => { const W = window.WSE, d = document.createElement('div'); d.id = 'planche'; d.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#14171f;display:flex;gap:28px;align-items:center;justify-content:center';
    ['house_wood', 'house_concrete'].forEach(k => [0, 1, 2].forEach(q => { const c = document.createElement('div'); c.style.cssText = 'width:150px;height:150px;border-radius:12px;overflow:hidden;background:#222'; c.innerHTML = W.productSVG(k, q); d.appendChild(c); }));
    [48, 32].forEach(s => ['house_wood', 'house_concrete'].forEach(k => { const im = document.createElement('img'); im.src = W.compIcon(k); im.style.cssText = `width:${s}px;height:${s}px;border-radius:6px`; d.appendChild(im); }));
    document.body.appendChild(d); });
  await pg.waitForTimeout(600); await shot('maisons_vignettes', { x: 0, y: 300, width: 1280, height: 200 });
  if (errs.length) console.log('erreurs :', errs.slice(0, 3).join(' | '));
  await b.close();
})();
