const L = require('./lib.js');
const SETUP = `() => { const W = window.WSE, T = window.T; T.inP('port'); T.inC('s1'); T.inC('s2'); T.inC('s3'); ['bread','tshirt','yogurt','toys','pasta','sweater'].forEach(p => W.quickProduce(p, { scope: 'all' })); return T.bldgs().length; }`;
const DUMP = `() => { const S = window.WSE.S, seen = new WeakSet(); const out = {}; (function w(o, p, d) { if (d > 14) return; if (o && typeof o === 'object') { if (seen.has(o)) return; seen.add(o); if (o instanceof Set) o = [...o]; if (o instanceof Map) o = [...o]; for (const k in o) { if (typeof o[k] === 'function') continue; w(o[k], p + '.' + k, d + 1); } } else if (typeof o === 'number') out[p] = isFinite(o) ? o : 'NaN'; else if (typeof o === 'string' || typeof o === 'boolean') out[p] = o; })(S, 'S', 0); return out; }`;
async function run(display, nd) {
  const pg = await L.open(); const n = await pg.evaluate(`(${SETUP})()`);
  for (let d = 0; d < nd; d++) {
    await pg.evaluate(([display, d]) => { const W = window.WSE, T = window.T; T.frz(); W.step();
      if (display) { T.bldgs().forEach(c => { try { const r = W.recOf(c); if (r && r.out && W.PRODUCTS[r.out]) { const bk = W.fac.book(c); W.fac.carnet(c); W.fac.advice(c, bk, r); W.fac.gapTxt && 0; if (bk.chain) W.fac.chainTxt(bk.chain, 30, ' / mois'); } } catch (e) { throw e; } }); if (d % 7 === 3) W.vn.go('myb'); } }, [display, d]);
    if (display && d % 7 === 3) await pg.waitForTimeout(100);
  }
  const dump = await pg.evaluate(`(${DUMP})()`); const errs = pg.errs.slice(); await pg.b.close(); return { dump, n, errs };
}
(async () => { const ND = +process.argv[2] || 60; const [a, b, b2] = [await run(true, ND), await run(false, ND), await run(false, ND)];
  const diff = (x, y) => Object.keys(x).filter(k => x[k] !== y[k] && !(typeof x[k] === 'number' && typeof y[k] === 'number' && Math.abs(x[k] - y[k]) <= 1e-9 * Math.max(1, Math.abs(x[k])))).concat(Object.keys(y).filter(k => !(k in x)));
  const noise = new Set(diff(b.dump, b2.dump)); const real = diff(a.dump, b.dump).filter(k => !noise.has(k));
  console.log('batiments', a.n, 'chemins', Object.keys(a.dump).length, 'bruit B/B2', noise.size, 'diff A/B hors bruit', real.length, real.slice(0, 25).map(k => k + ' ' + a.dump[k] + ' | ' + b.dump[k]));
  console.log('cash A', a.dump['S.cash'], 'B', b.dump['S.cash'], 'B2', b2.dump['S.cash'], 'jour', a.dump['S.day'], b.dump['S.day']); console.log('noise sample', [...noise].slice(0, 8)); console.log('err', a.errs.length, b.errs.length);
})();
