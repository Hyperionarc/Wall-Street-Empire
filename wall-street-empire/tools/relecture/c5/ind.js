// Relecteur : recalcul INDEPENDANT du resultat des chaines (script de mon cru). Lecture de l'etat du jeu uniquement.
const { chromium } = require('playwright'); const fs = require('fs');
const URL = process.env.URL || 'http://localhost:8765/city.html';
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
const ANALYZE = `(pks) => {
  const W = window.WSE, S = W.S, T = window.T, TY = W.TYPES || (window.TYPES), R = W.recOf;
  const fin = S.fin, pre = fin.revRetail + fin.revExport + fin.revTech + fin.revBank - fin.wages - fin.upkeep - fin.transport - fin.adv - fin.interest - fin.imports;
  const all = T.bldgs().filter(b => b.conn);
  const prodOf = b => { const r = R(b); return r ? r.out : null; };
  const inputs = b => { const r = R(b); if (r) return Object.keys(r.in); const t = TY[b.t]; const o = []; if (t && t.ext && t.live) o.push('wheat'); if (t && t.ext && b.fert) o.push('fert'); return o; };
  const makes = (b, g) => prodOf(b) === g || (TY[b.t] && TY[b.t].ext === g) || !!(b._cq && b._cq[g] > 0);
  const walk = f => { const seen = [f]; for (let i = 0; i < seen.length; i++) inputs(seen[i]).forEach(g => all.forEach(b => { if (!seen.includes(b) && makes(b, g)) seen.push(b); })); return seen; };
  const cost = b => (b.wages || 0) + (b.upk || 0) + (b.transport || 0) + (b.inImp || 0) + (b.adCost || 0);
  const res = []; const union = new Set();
  pks.forEach(pk => {
    const fs = all.filter(b => prodOf(b) === pk && (W.FLEVEL ? true : true));
    fs.forEach(f => {
      const mem = walk(f); mem.forEach(m => union.add(m));
      const bk = W.fac.book(f), ch = bk.chain, cs = bk.cs, ps = S.prod[pk], pr = W.prodPrice(pk);
      const nf = all.filter(b => prodOf(b) === pk).length; const sh = bk.prodTot > 0.01 ? Math.min(1, bk.mine / bk.prodTot) : 1;
      let bsh = 0; Object.keys((S.bsh && S.bsh.L) || {}).forEach(k => { const l = S.bsh.L[k].ls[pk]; if (l) bsh += l.q * l.px; });
      const rev = ((S._xv[pk] || 0) + (ps.b2b > 0 ? ps.b2bV : 0) + bsh + (ps.sold || 0) * pr) * sh;
      const own = rev - (f.inCost || 0) - (f.wages || 0) - (f.upk || 0) - (f.transport || 0) - (f.adCost || 0);
      res.push({ pk, x: f.x, y: f.y, nMem: mem.length, memNames: mem.map(m => m.t + (m.prod ? ':' + m.prod : '')), chN: ch ? ch.n : 0, chTot: ch ? ch.total : null, chNeg: ch ? ch.neg : null, chRows: ch ? ch.rows.map(r => Math.round(r.own)) : null, worst: ch && ch.worst ? ch.worst.name : null,
        csCash: cs.cash, indOwn: own, profit: f.profit, inCost: f.inCost, inImp: f.inImp, inLoc: f.inLoc, wages: f.wages, nf, sh,
        chainMemCost: mem.reduce((a, m) => a + cost(m), 0), chText: ch ? W.fac.chainTxt(ch, 1, ' /j').head : null });
    });
  });
  let oth = 0, othN = []; all.forEach(b => { if (!union.has(b)) { oth += cost(b); othN.push(b.t); } });
  // double compte : pour toute usine, inCost doit valoir inImp + inLoc ; inLoc <= valeur de la consommation aux prix du stock
  const dc = all.filter(b => R(b) && R(b).out).map(b => { const r = R(b); let cons = 0; Object.keys(r.in).forEach(g => { cons += (b.out || 0) / Math.max(1, r.qty || 1) * r.in[g] * (S.price[g] || 0); });
    return { t: b.t, pk: R(b).out, inCost: b.inCost, inImp: b.inImp, inLoc: b.inLoc, sum: (b.inImp || 0) + (b.inLoc || 0), consVal: cons, impliedBuy: b.inCost / Math.max(1, cons) }; });
  return { day: S.day, pre, oth, othN, res, dc, fin: { revRetail: fin.revRetail, revExport: fin.revExport, imports: fin.imports, wages: fin.wages, upkeep: fin.upkeep, transport: fin.transport, adv: fin.adv, interest: fin.interest } };
}`;
async function scenario(name, setup, pks, days, snaps) {
  const b = await chromium.launch(); const pg = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.goto(URL); await pg.waitForTimeout(800);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.unlockAll = true; W.S.cash = 1e10; ['caste', 'hint', 'endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.evaluate(HELP + '; 0'); 
  const ok = await pg.evaluate(setup);
  const out = [];
  for (let d = 1; d <= days; d++) { await pg.evaluate(() => { window.T.frz(); window.WSE.step(); }); if (d > days - snaps) out.push(await pg.evaluate(`(${ANALYZE})(${JSON.stringify(pks)})`)); }
  await b.close(); return { name, ok, out, errs };
}
module.exports = { scenario, ANALYZE };
if (require.main === module) (async () => {
  const sc = JSON.parse(process.argv[2]);
  const r = await scenario(sc.name, sc.setup, sc.pks, sc.days || 45, sc.snaps || 8);
  const pct = (a, b) => (100 * Math.abs(a - b) / Math.max(1, Math.abs(b))).toFixed(2);
  console.log('==', r.name, 'setup ok=', JSON.stringify(r.ok), 'erreurs=', r.errs.length, r.errs.slice(0, 2).join(' | '));
  let maxS = 0, maxO = 0;
  r.out.forEach((o, i) => {
    const chains = o.res.filter(x => x.chTot != null); const sumCh = chains.reduce((a, x) => a + x.chTot, 0); const ref = o.pre + o.oth;
    const fac = o.res.reduce((a, x) => a + (x.chTot != null ? 0 : x.csCash), 0);
    const tot = o.res.reduce((a, x) => a + (x.chTot != null ? x.chTot : x.csCash), 0);   // somme des chaines (ou usine seule) = tout ce qui est dans l'union
    const dev = pct(tot, ref); maxS = Math.max(maxS, +dev);
    if (i === r.out.length - 1) { console.log(' jour', o.day, 'S.fin avant impot', Math.round(o.pre), '+ hors chaines', Math.round(o.oth), '(', o.othN.join(','), ') =', Math.round(ref), '| somme affichee', Math.round(tot), 'ecart', dev + ' %');
      o.res.forEach(x => console.log('  ', x.pk, '@' + x.x + ',' + x.y, 'maillons(mine)=', x.nMem, 'maillons(jeu)=', x.chN, x.memNames.join('+'), '| chaine', x.chTot == null ? 'AUCUNE' : Math.round(x.chTot) + ' ' + x.chText, '| usine finale cash', Math.round(x.csCash), 'recalcul', Math.round(x.indOwn), 'ecart', pct(x.csCash, x.indOwn) + ' %', 'c.profit', Math.round(x.profit), '| rows', JSON.stringify(x.chRows), 'pire', x.worst, '| inImp', Math.round(x.inImp), 'inLoc', Math.round(x.inLoc))); }
    o.res.forEach(x => { maxO = Math.max(maxO, +pct(x.csCash, x.indOwn)); });
  });
  console.log(' max ecart chaine(s) vs S.fin sur', r.out.length, 'jours:', maxS.toFixed(2), '% ; max ecart usine finale vs recalcul:', maxO.toFixed(2), '%');
  const last = r.out[r.out.length - 1]; last.dc.filter(d => d.inLoc > 0 || d.inImp > 0).forEach(d => console.log('  DC', d.t, d.pk, 'inCost', Math.round(d.inCost), '= inImp', Math.round(d.inImp), '+ inLoc', Math.round(d.inLoc), '(somme', Math.round(d.sum) + ')', 'conso valorisee au stock', Math.round(d.consVal), 'ratio inCost/conso', d.impliedBuy.toFixed(2)));
})();
