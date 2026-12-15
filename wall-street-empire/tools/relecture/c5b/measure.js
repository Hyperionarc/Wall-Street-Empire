// Mesure independante du relecteur n2 : somme des chaines affichees (+ batiments hors chaine) contre S.fin avant impot, plusieurs jours.
const L = require('./lib.js');
const ANALYZE = `() => {
  const W = window.WSE, S = W.S, T = window.T, R = W.recOf, TY = W.TYPES, fin = S.fin;
  const pre = fin.revRetail + fin.revExport + fin.revTech + fin.revBank - fin.wages - fin.upkeep - fin.transport - fin.adv - fin.interest - fin.imports;
  const bl = T.bldgs(), conn = bl.filter(b => b.conn);
  const cost = b => (b.wages || 0) + (b.upk || 0) + (b.transport || 0) + (b.inImp || 0) + (b.adCost || 0);
  const finals = conn.filter(b => R(b) && R(b).out && W.PRODUCTS[R(b).out] && TY[b.t] && TY[b.t].lvl !== undefined || (R(b) && R(b).out && W.PRODUCTS[R(b).out]));
  const prodOf = b => { const r = R(b); return r ? r.out : null; };
  const inputs = b => { const r = R(b); if (r) return Object.keys(r.in || {}); const t = TY[b.t]; const o = []; if (t && t.ext && t.live) o.push('wheat'); if (t && t.ext && b.fert) o.push('fert'); return o; };
  const makes = (b, g) => prodOf(b) === g || (TY[b.t] && TY[b.t].ext === g) || !!(b._cq && b._cq[g] > 0);
  const walk = f => { const seen = [f]; for (let i = 0; i < seen.length; i++) inputs(seen[i]).forEach(g => conn.forEach(b => { if (!seen.includes(b) && makes(b, g)) seen.push(b); })); return seen; };
  const uni = new Set(), kSum = new Map(), res = []; let tot = 0;
  finals.forEach(f => { const bk = W.fac.book(f), ch = bk.chain; const mine = walk(f); let tt;
    if (ch) { tt = ch.total; ch.rows.forEach(r => { uni.add(r.b); if (r.up) kSum.set(r.b, (kSum.get(r.b) || 0) + r.k); }); } else { tt = bk.cs ? bk.cs.cash : 0; uni.add(f); }
    tot += tt;
    const rowSet = new Set(ch ? ch.rows.map(r => r.b) : [f]);
    res.push({ pk: prodOf(f), t: f.t, chain: ch ? Math.round(ch.total) : null, cs: bk.cs ? Math.round(bk.cs.cash) : null, nRows: ch ? ch.rows.length : 1, nMine: mine.length, missingFromRows: mine.filter(m => !rowSet.has(m)).map(m => m.t + (m.prod ? ':' + m.prod : '')), extraInRows: [...rowSet].filter(m => !mine.includes(m)).map(m => m.t + (m.prod ? ':' + m.prod : '')), head: ch ? W.fac.chainTxt(ch, 1, ' /j').head : null, worst: ch && ch.worst ? ch.worst.name + ' ' + Math.round(ch.worst.own) : null, rows: ch ? ch.rows.map(r => [r.name, Math.round(r.own), +(r.k || 0).toFixed(3)]) : null }); });
  let oth = 0, othN = {}; bl.forEach(b => { if (!uni.has(b)) { oth += cost(b); othN[b.t] = (othN[b.t] || 0) + 1; } });
  let kmax = 0, kn = 0, kbad = []; kSum.forEach((v, b) => { kn++; const d = Math.abs(v - 1); if (d > kmax) kmax = d; if (d > 0.02) kbad.push(b.t + ':' + v.toFixed(3)); });
  // phantom: chain on a final whose BFS has no upstream member
  const phantom = res.filter(r => r.chain != null && r.nMine < 2).map(r => r.pk);
  const gross = fin.revRetail + fin.revExport + fin.revTech + fin.revBank + fin.wages + fin.upkeep + fin.transport + fin.adv + fin.imports;
  return { day: S.day, gross, pre, oth, othN, tot, ref: pre + oth, res, kmax, kn, kbad, phantom, nFinals: finals.length };
}`;
async function scenario(name, setup, days, snaps, opts = {}) {
  const pg = await L.open(opts); const ok = await pg.evaluate(setup);
  const out = [];
  for (let d = 1; d <= days; d++) { await pg.evaluate(() => { window.T.frz(); window.WSE.step(); }); if (d > days - snaps) out.push(await pg.evaluate(`(${ANALYZE})()`)); }
  const errs = pg.errs.slice(); await pg.b.close(); return { name, ok, out, errs };
}
function report(r) {
  const pct = (a, b) => 100 * Math.abs(a - b) / Math.max(1, Math.abs(b));
  const devs = r.out.map(o => pct(o.tot, o.ref)); const mx = Math.max(...devs), mean = devs.reduce((a, b) => a + b, 0) / devs.length;
  const last = r.out[r.out.length - 1];
  const kmax = Math.max(...r.out.map(o => o.kmax)); const abs = r.out.map(o => Math.round(o.tot - o.ref)); const relG = Math.max(...r.out.map(o => 100 * Math.abs(o.tot - o.ref) / Math.max(1, o.gross)));
  console.log(`== ${r.name} | setup=${JSON.stringify(r.ok)} err=${r.errs.length} | ${r.out.length} j: ecart somme-chaines/S.fin max ${mx.toFixed(2)} % moy ${mean.toFixed(2)} % | jour a jour: ${devs.map(d => d.toFixed(2)).join(' ')} | ecart abs $/j: ${abs.join(' ')} | ecart/flux brut max ${relG.toFixed(2)} % | conserv. part max ${kmax.toFixed(3)} (n=${last.kn}) ${last.kbad.join(',')}`);
  console.log(`   j${last.day}: S.fin avant impot ${Math.round(last.pre)} + hors chaines ${Math.round(last.oth)} (${JSON.stringify(last.othN)}) = ${Math.round(last.ref)} | somme chaines ${Math.round(last.tot)}`);
  last.res.forEach(x => console.log(`   ${x.pk} chaine=${x.chain} usine=${x.cs} rows=${x.nRows} bfs=${x.nMine} manque[${x.missingFromRows}] enplus[${x.extraInRows}] pire=${x.worst}`));
  if (last.phantom.length) console.log('   FANTOME ?', last.phantom);
  if (r.errs.length) console.log('   ERREURS', r.errs.slice(0, 3));
  return { name: r.name, mx, mean, kmax, devs, relG };
}
module.exports = { scenario, report, ANALYZE };
if (require.main === module) (async () => { const sc = JSON.parse(process.argv[2]); const r = await scenario(sc.name, sc.setup, sc.days || 45, sc.snaps || 10); report(r); })();
