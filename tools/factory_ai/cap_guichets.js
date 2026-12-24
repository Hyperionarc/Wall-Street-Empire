// Capture des onglets Intérieur des 4 guichets dans une version du jeu : NODE_PATH=$(npm root -g) node tools/factory_ai/cap_guichets.js file:///.../city_apres.html <dossier> <préfixe>  (voir apercu_guichets.py)
// Capture des onglets Intérieur des 4 guichets dans une version du jeu (WSE_URL).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [html, out, pre] = process.argv.slice(2);
const TYPES = (process.env.TYPES || 'marina,shipyd,sfuel,scharge').split(',');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const pg = await ctx.newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss());
  await pg.goto(html); await pg.waitForTimeout(2500);
  await pg.evaluate(() => { const W = window.WSE, S = W.S; W.startMode && W.startMode('free'); W.setSpeed(0); W.setCaste('industriel'); S.noEv = true; S.cash = 5e10; S.unlockAll = true; ['caste', 'hint', 'endscr', 'modesel', 'win', 'mkview'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,#mkview,.toast{display:none!important}' });
  for (const t of TYPES) {
    const r = await pg.evaluate((t) => {
      const W = window.WSE, S = W.S, N = W.N;
      for (let i = 0; i < N * N; i++) { const x = i % N, y = (i / N) | 0; if (x < 4 || y < 4) continue; if (!W.footprintError(x, y, t) && W.place(x, y, t)) { const c = S.grid[y * N + x]; try { W.autoConnect(x, y); } catch (e) {} c.util = 0.8; return [x, y]; } }
      return null;
    }, t);
    console.log(t, JSON.stringify(r)); if (!r) continue;
    await pg.evaluate(() => { for (let i = 0; i < 3; i++) window.WSE.step(); });
    await pg.evaluate(([x, y]) => { window.WSE.openBuilding(x, y); }, r); await pg.waitForTimeout(600);
    await pg.evaluate(() => { const b = document.querySelector('[data-btab="int"],[data-tab="int"]'); if (b) b.click(); }); await pg.waitForTimeout(2500);
    const bv = await pg.$('#bview'); if (bv) await bv.screenshot({ path: path.join(out, `${pre}_${t}_panneau.png`) });
    const el = await pg.$('#bscene'); if (el) await el.screenshot({ path: path.join(out, `${pre}_${t}_scene.png`) });
    await pg.evaluate(() => { const W = window.WSE; W.closeBuilding && W.closeBuilding(); }); await pg.waitForTimeout(300);
  }
  if (pg.errs.length) console.log('erreurs:', pg.errs.slice(0, 3));
  await b.close();
})();
