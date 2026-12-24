const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const crypto = require('crypto');
(async () => { const b = await chromium.launch(); const P = process.argv[2]; const out = {};
  for (const [lab, u] of [['parent', 'city_parent.html'], ['head', 'city_head.html'], ['head_iso_off', 'city_head.html?iso=off'], ['head_iso_V2', 'city_head.html?iso=V2'], ['head_iso_true', 'city_head.html?iso=1'], ['head_v2', 'city_head.html?iso=v2']]) {
    const pg = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); await pg.goto('http://127.0.0.1:' + P + '/' + u); await pg.waitForTimeout(3500);
    out[lab] = await pg.evaluate(async () => { const W = window.WSE, p = W.p2, ks = Object.keys(p.img).sort(); const dim = JSON.stringify(ks.map(k => [k, p.dim[k]]));
      const srcs = ks.map(k => { const e = p.img[k]; return [k, e.im instanceof HTMLImageElement ? e.im.src.length + ':' + e.im.src.slice(-40) : 'CANVAS']; });
      const h = async s => { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return Array.from(new Uint8Array(d)).map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 16); };
      return { n: ks.length, dimHash: await h(dim), srcHash: await h(JSON.stringify(srcs)), canvases: srcs.filter(s => s[1] === 'CANVAS').length, iso2on: W.iso2 ? W.iso2.on : null }; }); await pg.context().close(); }
  console.log(JSON.stringify(out, null, 1)); await b.close(); })();
