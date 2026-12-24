#!/usr/bin/env node
// Chantier naval v2 : planche avant/après en jeu réel (docs/journal/chantier_naval_v2.md). Même partie, même instant, deux URL : rendu par défaut et ?cn=v2.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_chantier_v2.js <dossier> [--page=city.html] [--dpr=1] [--w=1280] [--h=800] [--only=normal,proche_ville] [--idle=1] [--ancrage=1] [--tag=apres]
//   Écrit <dossier>/avant_<vue>.png et apres_<vue>.png ; 2 chantiers : celui de la ville (85, 33) et celui du joueur (86, 27) avec deux commandes forcées (cargo 30 %, yacht 75 %).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const args = process.argv.slice(2), OUT = args[0] || 'captures_cn2', opt = k => (args.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3);
const PAGE = path.resolve(__dirname, '..', opt('page') || 'city.html'), DPR = +(opt('dpr') || 1), VW = +(opt('w') || 1280), VH = +(opt('h') || 800), ONLY = opt('only').split(',').filter(Boolean);
const VIEWS = [['normal', 0.85, 87.4, 31.0], ['moyen', 1.25, 88.4, 31.0], ['proche_ville', 1.7, 90.6, 33.6], ['proche_joueur', 2.0, 91.4, 29.0], ['bassin_joueur', 1.6, 92.4, 30.4]];   // cadrés sur le bassin (la coque et le remorqueur sont à 5-9 cases à l'est du chantier)
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch(); const info = {};
  for (const [tag, qs] of [['avant', ''], ['apres', '?cn=v2']].filter(([t]) => !opt('tag') || opt('tag') === t)) {
    const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: DPR }); ctx.setDefaultTimeout(180000); const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('dialog', d => d.dismiss());
    await pg.goto('file://' + PAGE + qs); await pg.waitForTimeout(2500);
    await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.cash = 5e10; W.S.unlockAll = true; ['caste', 'hint', 'endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
    await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
    await pg.waitForFunction(() => Object.values(window.WSE.gfx ? window.WSE.gfx.P2_IMG : {}).every(e => e.ok), null, { timeout: 30000 }).catch(() => {});
    info[tag] = await pg.evaluate(() => { const W = window.WSE, S = W.S, o = {}; o.yard = !W.footprintError(86, 27, 'shipyd') && !!W.place(86, 27, 'shipyd'); for (let d = 0; d < 40; d++) W.step(); W.setSpeed(0); S._mpDf = 0;
      const A = S.nav, yi = 27 * W.N + 86; A.ord = A.ord.filter(q => q.y !== yi); [['cargo', 0.3], ['yacht', 0.75]].forEach(([k, pr], i) => A.ord.push({ id: 9000 + i, k, y: yi, pr, due: S.day + 30, b: 'test' })); o.day = S.day; return o; });
    for (const [nm, zz, cx, cy] of VIEWS) { if (ONLY.length && !ONLY.includes(nm)) continue;
      await pg.evaluate(({ zz, cx, cy }) => { window.WSE.zoomTo(zz, 640, 400, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400);
      await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(1500);
      await pg.screenshot({ path: path.join(OUT, `${tag}_${nm}.png`) }); }
    if (tag === 'apres' && opt('idle')) {   // aucun navire à flot au chantier du joueur : le remorqueur attend au large, sans aussière
      await pg.evaluate(() => { const W = window.WSE, A = W.S.nav, yi = 27 * W.N + 86; A.ord = A.ord.filter(q => q.y !== yi); });
      for (const [nm, zz, cx, cy] of VIEWS.filter(v => v[0] === 'bassin_joueur')) { await pg.evaluate(({ zz, cx, cy }) => { window.WSE.zoomTo(zz, 640, 400, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400); await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(1500); await pg.screenshot({ path: path.join(OUT, `repos_${nm}.png`) }); } }
    if (opt('ancrage') && tag === 'avant') {   // contour de l'emprise 3 × 3 (losange au sol) superposé : le sprite doit y être calé au pixel
      for (const [nm, zz, cx, cy] of [['proche_joueur', 2.0, 89.0, 29.0], ['proche_ville', 2.0, 87.2, 34.6]]) { await pg.evaluate(({ zz, cx, cy }) => { window.WSE.zoomTo(zz, 640, 400, { x: cx, y: cy }); }, { zz, cx, cy }); await pg.waitForTimeout(400); await pg.evaluate(({ cx, cy }) => window.WSE.centerOn(cx - 0.5, cy - 0.5), { cx, cy }); await pg.waitForTimeout(1200);
        await pg.evaluate(() => { const W = window.WSE; const o = document.createElement('canvas'); o.id = 'ovl'; o.width = innerWidth; o.height = innerHeight; o.style.cssText = 'position:fixed;left:0;top:0;pointer-events:none;z-index:99'; document.body.appendChild(o); const g = o.getContext('2d'); g.strokeStyle = '#ff00cc'; g.lineWidth = 2;
          [[86, 27], [85, 33]].forEach(([x, y]) => { const q = (u, v) => W.tileToScreen(u - 0.5, v - 0.5); const P = [q(x, y), q(x + 3, y), q(x + 3, y + 3), q(x, y + 3)]; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)); g.closePath(); g.stroke(); }); });
        await pg.screenshot({ path: path.join(OUT, `ancrage_${nm}.png`) }); await pg.evaluate(() => document.getElementById('ovl').remove()); } }
    if (errs.length) console.log(tag, 'erreurs :', errs.slice(0, 3).join(' ; ')); await ctx.close();
  }
  console.log(JSON.stringify(info)); await b.close();
})();
