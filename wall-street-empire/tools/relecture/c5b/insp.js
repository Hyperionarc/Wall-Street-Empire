const L = require('./lib.js');
(async () => { const pk = process.argv[2]; const pg = await L.open();
 await pg.evaluate(`(()=>{const W=window.WSE,T=window.T;T.inP('port');W.quickProduce('${pk}',{scope:'all'});})()`);
 for (let d = 0; d < 36; d++) await pg.evaluate(() => { window.T.frz(); window.WSE.step(); });
 const r = await pg.evaluate(() => { const W = window.WSE, S = W.S, T = window.T, R = W.recOf, TY = W.TYPES; const fin = S.fin;
   return { fin: { rx: fin.revExport, rr: fin.revRetail }, xv: Object.fromEntries(Object.entries(S._xv || {}).filter(([k, v]) => v > 1).map(([k, v]) => [k, Math.round(v)])), loc: Object.fromEntries(Object.entries(S.locSold || {}).filter(([k, v]) => v > 1).map(([k, v]) => [k, Math.round(v)])), perish: Object.fromEntries(Object.entries(S._perish || {}).map(([k, v]) => [k, Math.round(v.sv)])),
    bl: T.bldgs().map(b => { const r = R(b); return b.t + (b.prod ? ':' + b.prod : '') + ' conn=' + b.conn + ' out=' + Math.round(b.out || 0) + (r ? ' in=' + Object.keys(r.in || {}).join('+') : '') + ' inLoc=' + Math.round(b.inLoc || 0) + (b._cq ? ' cq=' + JSON.stringify(b._cq) : ''); }) }; });
 console.log(JSON.stringify(r.fin), 'xv', JSON.stringify(r.xv), 'loc', JSON.stringify(r.loc), 'perish', JSON.stringify(r.perish)); r.bl.forEach(x => console.log('  ', x)); await pg.b.close(); })();
