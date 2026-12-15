const { chromium } = require('playwright'); const fs = require('fs'); const L = require('./lib.js');
(async () => { for (const fx of process.argv.slice(2)) {
  const sv = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/fixtures/' + fx, 'utf8'), old = JSON.parse(sv);
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(s => { try { if (!sessionStorage.getItem('wse_fx')) { localStorage.setItem('wse-city-v8', s); sessionStorage.setItem('wse_fx', '1'); } } catch (e) { } }, sv);
  const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push('pageerror ' + e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); pg.on('dialog', d => d.dismiss());
  await pg.goto('http://localhost:8765/city.html'); await pg.waitForTimeout(1500);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.S.noEv = true; ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); }); await pg.evaluate(L.HELP + '; 0');
  const r0 = await pg.evaluate(() => { const W = window.WSE, T = window.T; return { day: W.S.day, nb: T.bldgs().length, fin: T.bldgs().filter(c => W.recOf(c) && W.PRODUCTS[W.recOf(c).out]).length }; });
  const r = await pg.evaluate(() => { const W = window.WSE, T = window.T; const o = { ch: [], err: [] };
    for (let d = 0; d < 30; d++) { T.frz(); W.step(); T.bldgs().forEach(c => { try { const rc = W.recOf(c); if (rc && rc.out && W.PRODUCTS[rc.out]) { const bk = W.fac.book(c); W.fac.carnet(c); W.fac.advice(c, bk, rc); if (bk.chain) { const t = W.fac.chainTxt(bk.chain, 30, ' / mois'); if (d === 29) o.ch.push(t.head + ' | ' + t.parts.slice(0, 160)); } } } catch (e) { o.err.push(String(e)); } }); }
    W.vn.go('myb'); o.bad = T.scan(); o.day = W.S.day; return o; });
  await pg.waitForTimeout(800); r.my = await pg.evaluate(() => { const d = document.getElementById('vnMyb'); return d ? d.textContent.replace(/\s+/g, ' ').slice(0, 500) : null; });
  console.log(fx, JSON.stringify(r0), 'apres 30 j: jour', r.day, 'chaines', r.ch.length, 'exc', r.err.length, r.err.slice(0, 2), 'NaN', r.bad.length, 'errs page', errs.length, errs.slice(0, 2)); r.ch.slice(0, 3).forEach(x => console.log('   ', x)); console.log('   MYB', r.my);
  await b.close(); } })();
