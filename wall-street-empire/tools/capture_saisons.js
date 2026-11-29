#!/usr/bin/env node
// Agriculture visible : captures du cycle des cultures sur la carte et dans la fenêtre intérieure de la ferme (docs/journal/agriculture_saisons.md).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_saisons.js <dossier> [blé maïs colza …] [--int] [--size=N] [--dpr=2]
//   Pour chaque culture et chaque étape (prairie, labour, semis, levée, croissance, floraison, maturité, moisson, chaume), fixe la date du jeu au milieu de l'étape,
//   capture la ferme sur la carte (zoom rapproché) et, avec --int, la vue intérieure (fiche ouverte, onglet intérieur).
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');
const args = process.argv.slice(2), OUT = args[0] || '/tmp/saisons', INT = args.includes('--int'), SIZE = +((args.find(a => a.startsWith('--size=')) || '').slice(7) || 0), DPR = +((args.find(a => a.startsWith('--dpr=')) || '').slice(6) || 2);
const ONLY = args.slice(1).filter(a => a[0] !== '-'), FR = { 'blé': 'fwheat', mais: 'fcorn', 'maïs': 'fcorn', colza: 'frapeseed', coton: 'fcotton', canne: 'fsugar', vigne: 'fvine', hevea: 'frubber' };
const FARMS = ONLY.length ? ONLY.map(k => FR[k] || k) : ['fwheat', 'fcorn', 'frapeseed'];
const PH = ['vierge', 'labour', 'semis', 'levee', 'croissance', 'fleur', 'mur', 'recolte', 'chaume', 'dormance', 'automne'];
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: DPR });
  const pg = await L.newPage({ ctx, wait: 1200 });
  await pg.addStyleTag({ content: '#modesel{display:none !important} .toast{display:none!important}' });
  await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); window.WSE.setSpeed(0); });
  const spots = await pg.evaluate(({ FARMS, SIZE }) => { const W = window.WSE, S = W.S, o = {};
    FARMS.forEach((k, n) => { const g = W.TYPES[k].ext, c = window.T.onDep(k, g, 0); if (!c) return; if (SIZE && W.farmx) { let m = 0; while (c.w * c.h < SIZE && m++ < 60 && W.farmx.grow(c, 'free')); } o[k] = [c.x, c.y, c.w, c.h]; }); return o; }, { FARMS, SIZE });
  const files = [];
  for (const k of FARMS) {
    const sp = spots[k]; if (!sp) { console.log('pas de place pour', k); continue; }
    const days = await pg.evaluate(({ k, PH }) => { const W = window.WSE, g = W.TYPES[k].ext, out = {}; for (let d = 0; d < 360; d++) { const s = W.ag.stage({ g }, 720 + d); if (!out[s.k]) out[s.k] = []; out[s.k].push(d); }
      const r = {}; PH.forEach(p => { const L = out[p]; if (!L) return; r[p] = 720 + L[Math.floor(L.length * (p === 'recolte' || p === 'labour' || p === 'semis' ? 0.45 : 0.5))]; }); return r; }, { k, PH });
    for (const ph of PH) {
      if (days[ph] == null) continue;
      await pg.evaluate(({ d }) => { const W = window.WSE; W.S.day = d - 1; W.step(); W.S.day = d; }, { d: days[ph] });
      await pg.evaluate(({ sp }) => { const W = window.WSE, Z = W.zlv(); W.zoomTo(Z[0], 640, 430, { x: sp[0] + sp[2] / 2, y: sp[1] + sp[3] / 2 }); W.centerOn(sp[0] + sp[2] / 2 - 0.5, sp[1] + sp[3] / 2 - 0.5); }, { sp });
      await pg.waitForTimeout(500);
      const f = path.join(OUT, `${k}_${ph}_carte.png`); await pg.screenshot({ path: f, clip: SIZE ? { x: 40, y: 40, width: 1200, height: 780 } : { x: 290, y: 190, width: 700, height: 500 } }); files.push(f);
      if (INT) {
        await pg.evaluate(({ sp }) => { const W = window.WSE; W.openBuilding(sp[0], sp[1]); }, { sp }); await pg.waitForTimeout(400);
        await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(2200);
        const el = await pg.$('#bscene'); const fi = path.join(OUT, `${k}_${ph}_interieur.png`); if (el) { await el.screenshot({ path: fi }); files.push(fi); }
        await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(200);
      }
    }
  }
  console.log(files.length + ' captures dans ' + OUT); if (pg.errs.length) console.log('erreurs :', pg.errs.slice(0, 3).join(' ; '));
  await L.closeBrowser();
})();
