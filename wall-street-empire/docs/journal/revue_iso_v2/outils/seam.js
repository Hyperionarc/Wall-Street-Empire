const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async () => { const b = await chromium.launch(); const P = process.argv[2];
  const pg = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); await pg.goto('http://127.0.0.1:' + P + '/city_head.html?iso=v2'); await pg.waitForTimeout(5000);
  const R = await pg.evaluate(() => { const W = window.WSE, T = W.iso2.T, out = [];
    for (const k of Object.keys(T)) { const e = W.p2.img[k]; if (!e || !(e.im instanceof HTMLCanvasElement)) { out.push({ k, skip: true }); continue; } const c = e.im, g = c.getContext('2d'), w = c.width, h = c.height, d = g.getImageData(0, 0, w, h).data, q = T[k];
      const ycp = Math.round(q.dim[8] * (w / q.w)); const cnt = y => { let n = 0; for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 40) n++; return n; };
      const rows = []; for (let y = ycp - 3; y <= ycp + 3; y++) rows.push(y >= 0 && y < h ? cnt(y) : -1);
      // dip : rangée du milieu comparée à la moyenne de ses voisines à ±3
      let worst = 0; for (let y = Math.max(3, ycp - 3); y <= Math.min(h - 4, ycp + 3); y++) { const m = (cnt(y - 2) + cnt(y + 2)) / 2; if (m > 50) worst = Math.max(worst, (m - cnt(y)) / m); }
      // semi-transparence : part de pixels alpha entre 40 et 215 dans la rangée
      out.push({ k, w, h, ycp, rows, dip: +worst.toFixed(3) }); }
    return out; });
  R.filter(r => !r.skip).sort((a, b) => b.dip - a.dip).slice(0, 8).forEach(r => console.log(r.k, r.w + 'x' + r.h, 'ycp', r.ycp, 'dip', r.dip, r.rows.join(',')));
  console.log('skipped', R.filter(r => r.skip).map(r => r.k).join(','));
  await b.close(); })();
