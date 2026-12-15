const L = require('./lib.js'); const SC = require('./batch.js');
(async () => { const names = process.argv.slice(2);
 for (const nm of names) for (const w of [1280, 800, 390]) {
  const pg = await L.open({ w, h: w === 390 ? 800 : 800 }); await pg.evaluate(SC[nm]);
  for (let d = 0; d < 40; d++) await pg.evaluate(() => { window.T.frz(); window.WSE.step(); });
  await pg.evaluate(() => { window.WSE.vn.go('myb'); }); await pg.waitForTimeout(700);
  const r = await pg.evaluate(() => { const d = document.getElementById('vnMyb'); const rows = [...d.querySelectorAll('.myr')].map(r => ({ t: r.textContent.replace(/\s+/g, ' ').trim().slice(0, 700), v: r.querySelector('.v') ? r.querySelector('.v').textContent.replace(/\s+/g, ' ') : '' }));
    const heads = [...d.querySelectorAll('.mybg h4')].map(h => h.textContent.replace(/\s+/g, ' ')); const top = d.textContent.replace(/\s+/g, ' ').slice(0, 300);
    return { rows, heads, top, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, dsw: d.scrollWidth, dcw: d.clientWidth, vis: d.offsetParent !== null }; });
  console.log('##', nm, w, 'scrollW', r.sw, '/', r.cw, 'vnMyb', r.dsw, '/', r.dcw, 'vis', r.vis, 'errs', pg.errs.length, pg.errs.slice(0, 2));
  if (w === 1280) { console.log('HEADS', JSON.stringify(r.heads)); r.rows.forEach(x => console.log('  ROW', x.t.slice(0, 520), '||', x.v)); }
  await pg.screenshot({ path: `shots/${nm}_${w}.png` }); await pg.b.close(); } })();
