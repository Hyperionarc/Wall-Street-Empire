#!/usr/bin/env node
// Banc de mesure des VOLUMES DE VENTE par format de magasin (responsable Volumes de vente des magasins).
// Chaque format est posé dans une partie neuve (même graine, même ville), au MÊME coin de carte, avec les MÊMES produits en rayon (achetés sur le réseau : port,
// grossiste), puis la partie tourne 30 jours ; on mesure les 10 derniers jours : articles vendus par jour (par produit et au total), chiffre d'affaires,
// rotation (ventes / stock moyen), taux de service (disponibilité en rayon), goulot (limit), capacité nominale et utilisation.
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/bench_magasins.js [mall|peri|both] [formats séparés par des virgules]
//   (construire d'abord : python3 wall-street-empire/tools/build.py)
// Positions : « mall » = premier coin libre pour un 3×3 à 5 cases ou plus du Mall (centre dense) ; « peri » = coin libre pour un 3×3 à 12 cases ou plus du centre-ville
// (là où le barème conseille l'hypermarché). La position est cherchée UNE fois (pour un 3×3, le plus grand format) puis réutilisée pour tous les formats.
const lib = require('./tests/lib.js');
const where = (process.argv[2] || 'both');
const FORMATS = (process.argv[3] || 's1,s2,s3,s4,spharma,smode,stech,shome,ssport,sbrico,slux,sauto').split(',');
const BASE6 = ['bread', 'eggs', 'chicken', 'drinkmilk', 'pasta', 'yogurt'];
const FAM = { spharma: ['soap', 'toothpaste', 'shampoo', 'hygiene', 'headache', 'vitamins'], smode: ['tshirt', 'socks', 'jeans', 'sneakers', 'dress', 'sweater'],
  stech: ['phone', 'tv', 'laptop', 'headphones', 'tablet', 'console'], shome: ['chair', 'table', 'lamp', 'utensils', 'cookware', 'tableware'],
  ssport: ['toys', 'bike', 'sportswear', 'tent', 'books', 'dolls'], sbrico: ['handtools', 'powertools', 'solarpanel'], slux: ['watch', 'jewelry', 'perfume', 'handbag', 'spirits', 'skincare'],
  sauto: ['scooter', 'ebike', 'tyres', 'lube', 'car'] };
const START = `window.__st = () => { const W = window.WSE; W.startMode('round', { start: 'moyenne' }); const S = W.S; S.rs = 7001; S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); S.cash = 5e8; ['caste', 'hint', 'endscr', 'modesel'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); };
  window.__spot = (mode) => { const W = window.WSE, S = W.S, N = W.N; let m = null; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'mon' && c.m === 'mall') { m = [i % N, (i / N) | 0]; break; } }
    for (let r = (mode === 'peri' ? 10 : 3); r < 40; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; const x = m[0] + dx, y = m[1] + dy;
      if (mode === 'peri' && !(W.vol ? W.vol.periDist(x, y, 3, 3) >= W.vol.PERI_R : r >= 16)) continue; if (!W.footprintError(x, y, 's4', true)) return [x, y]; } return null; };
  window.__clear = sp => { const W = window.WSE, S = W.S, N = W.N; for (let oy = 0; oy < 3; oy++) for (let ox = 0; ox < 3; ox++) { const i = (sp[1] + oy) * N + sp[0] + ox, o = S.grid[i]; if (o && o.t === 'npc' && o.k !== 'mon') S.grid[i] = null; } };`;   // le 3×3 est dégagé (maisons de la ville rasées) pour TOUS les formats : même voisinage
async function one(fmt, mode) {
  const pg = await lib.newPage({ wait: 700 }); await lib.inject(pg); await pg.evaluate(START);
  const r = await pg.evaluate(({ fmt, mode, ks, auto }) => {
    window.__st(); const W = window.WSE, S = W.S, N = W.N; const sp = window.__spot(mode); if (!sp) return { err: 'pas de place' }; window.__clear(sp);
    if (!W.place(sp[0], sp[1], fmt)) return { err: 'pose refusée ' + W.footprintError(sp[0], sp[1], fmt) }; try { W.autoConnect(sp[0], sp[1]); } catch (e) {}
    const c = S.grid[sp[1] * N + sp[0]]; if (!auto) ks.forEach((k, i) => W.shopUI.act(c, 'mkput:' + i + ':' + k));   // auto : rayons par défaut (marchandises de la ville, toute la gamme)
    const acc = { d: 0, sales: {}, rev: 0, stock: 0, av: 0, pRev: 0, cogs: 0, wag: 0, oth: 0, art: 0 };
    for (let d = 0; d < 30; d++) { W.step(); if (d >= 20) { acc.d++; ks.forEach(k => { acc.sales[k] = (acc.sales[k] || 0) + ((c.sales && c.sales[k]) || 0); }); acc.rev += c._rev || 0; acc.pRev += c.pRev || 0; acc.cogs += c.inCost || 0; acc.wag += c.wages || 0; acc.oth += (c.upk || 0) + (c.transport || 0) + (c.adCost || 0); acc.art += Object.keys(c.sales || {}).reduce((a, k) => a + (c.sales[k] || 0), 0); acc.stock += ks.reduce((a, k) => a + (S.prod[k].stock || 0), 0); } }
    const o = { fmt, name: W.TYPES ? W.TYPES[fmt].name : fmt, sp, sales: {}, tot: 0, rev: acc.rev / acc.d, capNom: c._capNom, cap: c._cap, df: c._df, ci: c.ci, pw: c.pw, adF: c.adF, util: c.util, limit: c.limit, av: c._av,
      lost: c._lostU, V: c._V, vol: c._vol, trf: c.traffic, cost: W.TYPES[fmt].cost, upk: W.TYPES[fmt].upkeep, jobs: W.TYPES[fmt].jobs, m2: W.TYPES[fmt].ret.m2, rcap: W.TYPES[fmt].ret.cap, profit: c.profit, ebitda: c.ebitda };
    ks.forEach(k => { o.sales[k] = acc.sales[k] / acc.d; o.tot += o.sales[k]; }); if (auto) o.tot = acc.art / acc.d;
    const R = x => x / acc.d; o.eco = { pRev: R(acc.pRev), gm: acc.pRev > 0 ? (acc.pRev - acc.cogs) / acc.pRev : 0, eb: acc.pRev > 0 ? (acc.pRev - acc.cogs - acc.wag - acc.oth) / acc.pRev : 0, ebd: R(acc.pRev - acc.cogs - acc.wag - acc.oth), wag: R(acc.wag), oth: R(acc.oth) }; o.eco.payback = o.eco.ebd > 0 ? W.TYPES[fmt].cost / (o.eco.ebd * 360) : null;
    o.D = {}; ks.forEach(k => { o.D[k] = W.eco.isArt(k) ? W.eco.dem(k) : null; });
    o.rot = acc.stock > 0 ? o.tot * acc.d / acc.stock : null; o.ps = {}; ks.forEach(k => { const ps = S.prod[k]; o.ps[k] = { st: ps.st, stock: ps.stock }; });
    return o;
  }, { fmt, mode, ks: FAM[fmt] || BASE6, auto: !!process.env.BENCH_AUTO });
  r.errs = pg.errs.slice(0, 3); await pg.context().close(); return r;
}
(async () => {
  const modes = where === 'both' ? ['mall', 'peri'] : [where], out = {};
  for (const mode of modes) {
    out[mode] = [];
    console.log(`\n== Position « ${mode} » (même coin de carte pour tous les formats, mêmes produits)`);
    console.log('format              | articles/j | CA $/j  | pain/j | cap.nom | ci   | limite   | service | détail par produit');
    for (const f of FORMATS) {
      const r = await one(f, mode); out[mode].push(r);
      if (r.err) { console.log(f.padEnd(20) + '| ' + r.err); continue; }
      const det = Object.keys(r.sales).map(k => `${k} ${Math.round(r.sales[k])}`).join(', ');
      console.log(`${(f + ' ' + (r.name || '')).slice(0, 19).padEnd(20)}| ${String(Math.round(r.tot)).padStart(10)} | ${String(Math.round(r.rev)).padStart(7)} | ${String(Math.round(r.sales.bread || 0)).padStart(6)} | ${String(Math.round(r.capNom || 0)).padStart(7)} | ${(r.ci || 0).toFixed(2)} | ${String(r.limit).padEnd(8)} | ${((r.av == null ? 1 : r.av) * 100).toFixed(0).padStart(5)} % | ${det}${r.errs.length ? ' ERR ' + r.errs.join(' | ') : ''}`);
    }
    console.log('économie (sur 10 jours) : ' + out[mode].filter(r => r.eco).map(r => `${r.fmt} CA ${Math.round(r.eco.pRev)} $/j · MB ${(100 * r.eco.gm).toFixed(0)} % · EBITDA ${(100 * r.eco.eb).toFixed(0)} % · capex ${(r.cost / 1e6).toFixed(2)} M$ · retour ${r.eco.payback ? r.eco.payback.toFixed(1) + ' an' : '—'}`).join('\n   '));
    const g = k => (out[mode].find(x => x.fmt === k) || {}).tot || 0;
    if (g('s2') > 0) console.log(`rapports (articles) : s2/s1 ${(g('s2') / Math.max(1e-9, g('s1'))).toFixed(2)} · s3/s2 ${(g('s3') / g('s2')).toFixed(2)} · s4/s3 ${(g('s4') / Math.max(1e-9, g('s3'))).toFixed(2)}`);
  }
  if (process.env.BENCH_JSON) require('fs').writeFileSync(process.env.BENCH_JSON, JSON.stringify(out, null, 1));
  await lib.closeBrowser();
})();
