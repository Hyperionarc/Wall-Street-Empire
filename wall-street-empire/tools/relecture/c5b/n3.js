const M = require('./measure.js'); const [pk, sc] = process.argv.slice(2);
const setup = `(()=>{const W=window.WSE,T=window.T;T.inP('port');return W.quickProduce('${pk}',{scope:'${sc}'});})()`;
(async () => { const r = await M.scenario(pk + '@' + sc, setup, 42, 8); const o = r.out[r.out.length - 1]; const dev = r.out.map(x => 100 * Math.abs(x.tot - x.ref) / Math.max(1, Math.abs(x.ref)));
  console.log(pk, sc, 'max', Math.max(...dev).toFixed(2), '% | j:', dev.map(d => d.toFixed(1)).join(' '), '| abs j:', r.out.map(x => Math.round(x.tot - x.ref)).join(' '), 'ref j:', r.out.map(x => Math.round(x.ref)).join(' '), '| chaine', Math.round(o.tot), 'S.fin', Math.round(o.ref), 'err', r.errs.length); })();
