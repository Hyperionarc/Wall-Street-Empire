const M = require('./measure.js'); const L = require('./lib.js');
(async () => { const scope = process.argv[2], part = +process.argv[3], nparts = +process.argv[4]; const b0 = await L.open(); const pks = await b0.evaluate(() => Object.keys(window.WSE.PRODUCTS)); await b0.b.close();
  const mine = pks.filter((_, i) => i % 3 === 1 && (Math.floor(i / 3) % nparts) === part); const out = [];
  for (const pk of mine) { const setup = `(()=>{const W=window.WSE,T=window.T;T.inP('port');return W.quickProduce('${pk}',{scope:'${scope}'});})()`;
    try { const r = await M.scenario(pk + '@' + scope, setup, 32, 5); const last = r.out[r.out.length - 1]; const devs = r.out.map(o => 100 * Math.abs(o.tot - o.ref) / Math.max(1, Math.abs(o.ref))); const ab = r.out.map(o => Math.abs(o.tot - o.ref));
      out.push({ pk, scope, ok: r.ok, maxPct: Math.max(...devs), maxAbs: Math.max(...ab), ref: last.ref, tot: last.tot, nRows: last.res.map(x => x.nRows), phantom: last.phantom, miss: last.res.map(x => x.missingFromRows.length + x.extraInRows.length), errs: r.errs.length });
      console.log(JSON.stringify(out[out.length - 1])); } catch (e) { console.log(JSON.stringify({ pk, exc: e.message.slice(0, 120) })); } }
})();
