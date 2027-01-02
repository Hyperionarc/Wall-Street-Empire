// Demande de Rémy : « si on a 4 sites de vente et un seul de stockage, ça écoule plus rapidement » ; « plus les achats sont bons, plus ils achètent au bon moment ».
exports.name = 'Usine : quais de vente et lignes d\'achat servent à quelque chose';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 700 }); await L.setup(pg, { cash: 5e8 }); await L.inject(pg);
  const r = await pg.evaluate(() => {
    const W = window.WSE, S = W.S; S.noEv = true; const f = window.T.inP('f2'); window.F = f; W.easyLaunch(f, 'bread'); const f2 = window.T.inP('f2'); W.easyLaunch(f2, 'bread'); for (let d = 0; d < 25; d++) W.step();   // deux usines : plus de pain que la ville n'en commande
    const mes = n => { let ex = 0, rv = 0, wh = 0, st = 0, out = 0, pr = 0, ic = 0; for (let d = 0; d < n; d++) { W.step(); wh += S.prod.bread.b2bW || 0; ex += S.prod.bread.exp || 0; rv += (S.prod.bread.b2bV || 0); st += S.prod.bread.stock; out += f.out; pr += f.profit; ic += (f._impCost || 0) / Math.max(1, f.out); } return { export: ex / n, gros: rv / n, ordres: wh / n, stock: st / n, out: out / n, ic: ic / n }; };
    const o = { f0: [W.dk.sales('bread'), W.dk.buy(f)], a: mes(20) };
    const c0 = S.cash, px = W.dk.next(f, 'sell').cost; W.dk.add(f, 'sell'); o.paye = [c0 - S.cash, px]; for (const u of [f, f2]) while (W.dk.next(u, 'sell')) if (!W.dk.add(u, 'sell')) break;
    o.n = W.planOf(f).filter(x => x === 'sell').length; for (let d = 0; d < 5; d++) W.step(); o.b = mes(20); o.f1 = W.dk.sales('bread');
    W.step(); const i0 = f._impCost / f.out; while (W.dk.next(f, 'buy')) if (!W.dk.add(f, 'buy')) break; W.step(); o.ach = f._impCost / f.out / i0; o.c = mes(20); o.f2 = W.dk.buy(f); return o;
  });
  t.check('usine de départ : rien ne change (force 1)', r.f0[0] === 1 && r.f0[1] === 1, JSON.stringify(r.f0));
  t.check('le prix affiché est le prix payé', Math.abs(r.paye[0] - r.paye[1]) < 2, JSON.stringify(r.paye));
  t.check('3 quais : au moins 40 % de commandes en plus', r.n === 3 && r.b.ordres > r.a.ordres * 1.4, JSON.stringify(r));
  t.check('3 quais : la production en trop s\'écoule (moins de stock ou moins de surplus bradé, plus de recettes)', r.a.export + r.a.stock > 1 && r.b.export + r.b.stock < (r.a.export + r.a.stock) * 0.8 && r.b.gros > r.a.gros, `stock ${Math.round(r.a.stock)} → ${Math.round(r.b.stock)} ; export ${Math.round(r.a.export)} → ${Math.round(r.b.export)} ; gros ${Math.round(r.a.gros)} → ${Math.round(r.b.gros)} $`);
  t.check('3 lignes d\'achat : matières 3 à 5 % moins chères', r.ach < 0.975 && r.ach >= 0.95, `facture du lendemain ×${r.ach.toFixed(3)}`);
  t.check('aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close();
  for (const [nom, o] of [['ordinateur', { w: 1440, h: 900 }], ['téléphone', { w: 390, h: 844 }]]) {
    const p = await L.newPage({ ...o, wait: 700 }); await L.setup(p, { cash: 5e8 }); await L.inject(p);
    await p.evaluate(() => { for (const k of ['mkview', 'caste', 'modesel', 'hint']) { const e = document.getElementById(k); if (e) e.hidden = true; } const W = window.WSE, f = window.T.inP('f2'); window.F = f; W.easyLaunch(f, 'bread'); for (let d = 0; d < 12; d++) W.step(); W.openBuilding(f.x, f.y); });
    if (!await p.evaluate(() => document.body.classList.contains('imm-on'))) await p.click('#bimmbtn').catch(() => {}); await new Promise(z => setTimeout(z, 1500));
    await p.click('#bcam [data-ang="plan"]'); await new Promise(z => setTimeout(z, 700)); await p.click('#bp2d [aria-label="VENTE"]'); await new Promise(z => setTimeout(z, 500));
    const tx = await p.evaluate(() => document.getElementById('bpop').innerText); await p.screenshot({ path: (process.env.VUES || '/tmp') + '/quais_' + nom + '.png' });
    const n0 = await p.evaluate(() => window.WSE.planOf(window.F).filter(x => x === 'sell').length); await p.click('#bpop [data-act="plantile:+sell"]'); await new Promise(z => setTimeout(z, 400));
    const n1 = await p.evaluate(() => window.WSE.planOf(window.F).filter(x => x === 'sell').length);
    t.check(nom + ' : le panneau VENTE dit où part la production et un clic ajoute un quai', /Quais de vente : 1 sur 3/.test(tx) && /Tes magasins/.test(tx) && /Étranger/.test(tx) && !/undefined|NaN/.test(tx) && n1 === n0 + 1, tx.replace(/\n/g, ' / ').slice(0, 420));
    t.check(nom + ' : aucune erreur', !p.errs.length, p.errs.slice(0, 2).join(' | ')); await p.close();
  }
};
