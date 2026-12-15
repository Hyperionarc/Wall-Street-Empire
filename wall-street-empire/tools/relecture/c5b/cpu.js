const L = require('./lib.js');
(async () => { const pg = await L.open();
 const n = await pg.evaluate(() => { const W = window.WSE, T = window.T; T.inP('port'); T.inC('s1'); T.inC('s2'); T.inC('s3'); T.inC('s4'); ['bread','tshirt','yogurt','toys','pasta','sweater','beefmeat','eggs','woodtoys','biscuits','cheese','lambmeat','headache','dolls'].forEach(p => W.quickProduce(p, { scope: 'all' })); return T.bldgs().length; });
 for (let d = 0; d < 30; d++) await pg.evaluate(() => { window.T.frz(); window.WSE.step(); });
 const r = await pg.evaluate(() => { const W = window.WSE, T = window.T; const fs = T.bldgs().filter(c => W.recOf(c) && W.PRODUCTS[W.recOf(c).out]); const first = [], other = [], stepT = [], myb = [], mybWarm = [];
   for (let d = 0; d < 40; d++) { T.frz(); let t0 = performance.now(); W.step(); stepT.push(performance.now() - t0);
     t0 = performance.now(); W.fac.book(fs[0]); first.push(performance.now() - t0);
     t0 = performance.now(); for (let i = 1; i < fs.length; i++) W.fac.book(fs[i]); other.push((performance.now() - t0) / (fs.length - 1));
     t0 = performance.now(); W.fac.book(fs[0]); const again = performance.now() - t0; other.push(again); }
   const med = a => a.slice().sort((x, y) => x - y)[a.length >> 1], mean = a => a.reduce((x, y) => x + y, 0) / a.length;
   return { nb: T.bldgs().length, nf: fs.length, step: [med(stepT), mean(stepT)], first: [med(first), mean(first)], other: [med(other), mean(other)] }; });
 // vnMyb render cost, cold (first after step) vs warm
 const m = await pg.evaluate(() => { const W = window.WSE, T = window.T, a = [], c = []; for (let d = 0; d < 20; d++) { T.frz(); W.step(); let t0 = performance.now(); W.vn.go('myb'); a.push(performance.now() - t0); t0 = performance.now(); W.vn.go('myb'); c.push(performance.now() - t0); } const med = x => x.slice().sort((p, q) => p - q)[x.length >> 1]; return { cold: med(a), warm: med(c) }; });
 console.log('batiments', r.nb, 'finales', r.nf, JSON.stringify(r), JSON.stringify(m), 'errs', pg.errs.length); await pg.b.close(); })();
