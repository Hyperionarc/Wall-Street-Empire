#!/usr/bin/env node
// Preuve « interrupteur éteint = rendu identique à avant » : deux HTML (avant / après) rendus image par image avec une horloge synthétique et un Math.random à graine fixe,
// mêmes cadrages, mêmes nombres d'images ; les captures sont comparées pixel à pixel (PIL). Troisième rendu optionnel : le HTML « après » avec ?vie=1 (il DOIT différer : le test est muet sinon).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/compare_vie_off.js avant.html apres.html [sortie_dossier] [terrain=aaa]
const fs = require('fs'), path = require('path'), cp = require('child_process');
const { chromium } = require('playwright');
const [A, B, OUT, TER] = [process.argv[2], process.argv[3], process.argv[4] || '/dev/shm/vie/cmp', process.argv[5]]; fs.mkdirSync(OUT, { recursive: true });
const INIT = () => {
  let seed = 123456789; Math.random = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const q = []; window.__tt = 0; window.requestAnimationFrame = cb => { q.push(cb); return q.length; };
  window.__run = n => { for (let i = 0; i < n; i++) { const c = q.splice(0); window.__tt += 16.7; c.forEach(f => f(window.__tt)); } };
  performance.now = () => window.__tt; Date.now = () => 1.7e12 + window.__tt;
};
const VIEWS = [['centre', 1.3, 30, 18], ['mall', 1.0, 30, 30], ['large', 0.5, 30, 30], ['sud', 1.3, 36, 40]];
async function shots(file, query, tag) {
  const b = await chromium.launch(), res = [];
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }); await ctx.addInitScript(INIT);
  const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.goto('file://' + path.resolve(file) + '?' + [TER ? 'terrain=aaa' : '', query].filter(Boolean).join('&')); await pg.waitForTimeout(3000);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(1); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.waitForTimeout(1500); await pg.evaluate(() => window.__run(60)); await pg.waitForTimeout(2500); await pg.evaluate(() => window.__run(5));
  for (const [n, z, x, y] of VIEWS) {
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); window.__run(40); }, { z, x, y }); await pg.waitForTimeout(2500);
    await pg.evaluate(() => window.__run(240)); await pg.waitForTimeout(1500);   // 4 s de jeu simulé : voitures, ombres, animations
    await pg.addStyleTag({ content: 'body *{visibility:hidden!important} canvas{visibility:visible!important}' });
    const f = path.join(OUT, `${tag}_${n}.png`); await pg.screenshot({ path: f }); res.push(f);
    await pg.addStyleTag({ content: 'body *{visibility:visible!important}' });
  }
  await b.close(); if (errs.length) console.log(tag, 'erreurs de page', errs.slice(0, 2)); return res;
}
const diff = (a, b) => { const r = cp.spawnSync('python3', ['-I', '-c', 'import sys\nfrom PIL import Image, ImageChops\na=Image.open(sys.argv[1]).convert("RGB"); b=Image.open(sys.argv[2]).convert("RGB"); d=ImageChops.difference(a,b); bb=d.getbbox(); n=sum(1 for p in d.getdata() if p!=(0,0,0)) if bb else 0; print(n, bb)', a, b], { encoding: 'utf8' }); return r.stdout.trim(); };
(async () => {
  const a = await shots(A, '', 'avant'), b = await shots(B, '', 'apres_off'), c = await shots(B, 'vie=1', 'apres_on');
  let same = 0; VIEWS.forEach((v, i) => { const d0 = diff(a[i], b[i]), d1 = diff(b[i], c[i]); if (d0.startsWith('0 ')) same++; console.log(`${v[0]} : avant/après (interrupteur éteint) pixels différents = ${d0} ; après éteint / allumé = ${d1}`); });
  console.log(`${same}/${VIEWS.length} vues identiques pixel pour pixel (interrupteur éteint)`); process.exit(same === VIEWS.length ? 0 : 1);
})();
