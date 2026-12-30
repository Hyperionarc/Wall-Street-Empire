// Économie de marché, lot 2 (retour de Rémy : « un supermarché ne peut pas vendre seulement 167 bouts de pain ; 100 000 habitants sont bien obligés d'aller quelque part »).
//  1. unité = article de consommation (baguette, boîte de 6 œufs, litre de lait) à un prix de rayon réaliste ;
//  2. besoin par habitant et par jour réaliste (pain 0,2-0,45 baguette, œufs, lait) ; la dépense de ces biens reste une part raisonnable du revenu (Engel) ;
//  3. la demande de la ville se partage entre tous les vendeurs (tes magasins, les concurrents, les commerces de la ville et le Mall) : les parts font 100 % ;
//  4. un supermarché écoule des centaines, un hypermarché des milliers d'articles par jour ; une boulangerie industrielle sort des dizaines de milliers de baguettes,
//     vendues à tes magasins puis en gros aux commerces de la ville ;
//  6. volumes de vente des magasins (docs/journal/volumes_magasins.md) : à conditions identiques, supermarché ≈ 4-6 petits marchés, hypermarché 4-10 supermarchés,
//     méga-centre au-dessus ; capacité et part « destination » croissantes avec la surface ; la demande adressée à une référence ne dépend pas du nombre de références ;
//  5. valeur neutre : changer l'unité ne change pas la valeur d'une journée de vente (chiffre d'affaires d'un supermarché du même ordre qu'avant).
exports.name = 'Échelle de la demande : articles, besoins par habitant, partage entre vendeurs';
const START = `window.__st = () => { const W = window.WSE; W.startMode('round', { start: 'moyenne' }); const S = W.S; S.rs = 7001; S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); ['caste', 'hint', 'endscr', 'modesel'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); };
  window.__nearMall = t => { const W = window.WSE, S = W.S, N = W.N; let m = null; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'mon' && c.m === 'mall') { m = [window.WSE.iX(i), window.WSE.iY(i)]; break; } }
    for (let r = 2; r < 18; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { const x = m[0] + dx, y = m[1] + dy; if (!W.footprintError(x, y, t) && W.place(x, y, t)) { try { W.autoConnect(x, y); } catch (e) {} return S.grid[y * N + x]; } } return null; };`;
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 700 }); await L.inject(pg); await pg.evaluate(START);
  const r = await pg.evaluate(() => {
    window.__st(); const W = window.WSE, S = W.S, E = W.eco, o = {};
    const s2 = window.__nearMall('s2'), s3 = window.__nearMall('s3'), ks = ['bread', 'eggs', 'chicken', 'drinkmilk', 'pasta', 'yogurt'];
    ks.forEach((k, i) => { W.shopUI.act(s2, 'mkput:' + i + ':' + k); W.shopUI.act(s3, 'mkput:' + i + ':' + k); });
    let rev = 0; for (let d = 0; d < 30; d++) { W.step(); if (d >= 20) rev += s2._rev || 0; }
    const pe = W.popE(); o.pe = pe; o.pc = {}; ['bread', 'eggs', 'drinkmilk', 'chicken'].forEach(k => { o.pc[k] = E.dem(k) / pe; });
    o.retail = {}; ['bread', 'eggs', 'drinkmilk', 'chicken'].forEach(k => { o.retail[k] = W.prodPrice(k) * 1.76; });
    o.art = E.artName('bread'); o.sh = S._nd.sh.bread; o.inc = S._nd.val / S._nd.inc;
    o.s2 = { bread: s2.sales.bread || 0, tot: ks.reduce((a, k) => a + (s2.sales[k] || 0), 0), rev: rev / 10 };
    o.s3 = { bread: s3.sales.bread || 0, tot: ks.reduce((a, k) => a + (s3.sales[k] || 0), 0) };
    o.bud = ks.map(k => ({ k, sold: S.prod[k].sold || 0, D: E.dem(k) }));
    o.D = E.dem('bread'); o.served = (s2.sales.bread || 0) + (s3.sales.bread || 0);
    return o;
  });
  t.range('pain : besoin de la ville par habitant (baguettes/j)', r.pc.bread, 0.2, 0.45, '', 3);
  t.range('œufs : boîtes de 6 par habitant et par jour (≈ 0,3 à 1,2 œuf)', r.pc.eggs, 0.05, 0.2, '', 3);
  t.range('lait de boisson : litres par habitant et par jour', r.pc.drinkmilk, 0.08, 0.25, '', 3);
  t.range('poulet entier : par habitant et par jour', r.pc.chicken, 0.005, 0.03, '', 4);
  t.check('l\'unité du pain est l\'article « baguette »', /baguette/.test(r.art), r.art);
  t.range('prix de rayon d\'une baguette ($)', r.retail.bread, 0.8, 2.5, ' $', 2);
  t.range('prix de rayon d\'un litre de lait ($)', r.retail.drinkmilk, 0.7, 2.5, ' $', 2);
  t.range('prix de rayon d\'un poulet entier ($)', r.retail.chicken, 4, 16, ' $', 2);
  t.range('dépense des biens de consommation courante / revenu disponible (Engel, %)', 100 * r.inc, 2, 12, ' %');
  t.check('les parts de la demande de pain font 100 % (toi + concurrents + commerces de la ville et Mall)', Math.abs(r.sh.me + r.sh.riv + r.sh.npc - 1) < 1e-6, JSON.stringify(r.sh));
  t.check('les commerces de la ville et le Mall servent l\'essentiel de la ville (> 50 %), tes deux magasins une part', r.sh.npc > 0.5 && r.sh.me > 0 && r.sh.me < 0.1, JSON.stringify(r.sh));
  t.check('la demande de pain de la ville dépasse de loin ce que vendent tes magasins (les habitants vont ailleurs)', r.D > 20 * r.served, `${Math.round(r.D)} baguettes/j contre ${Math.round(r.served)}`);
  t.range('supermarché près du Mall : baguettes vendues par jour', r.s2.bread, 300, 2000, '', 0);
  t.range('hypermarché (là où t111 le pose, loin du Mall) : baguettes vendues par jour (des milliers)', r.s3.bread, 1500, 6000, '', 0);
  t.range('hypermarché : articles de base vendus par jour (6 produits)', r.s3.tot, 3000, 30000, '', 0);
  t.range('même placé loin du Mall, l\'hypermarché vend au moins 3 fois le supermarché voisin du Mall (articles)', r.s3.tot / Math.max(1, r.s2.tot), 3, 10, '', 2);
  t.range('valeur neutre : chiffre d\'affaires quotidien du supermarché (6 produits de base, ≈ 4 200 $)', r.s2.rev, 3300, 5200, ' $', 0);
  t.check('budget fermé : pour chaque produit, tes ventes ≤ la demande de la ville', r.bud.every(x => x.sold <= x.D + 1e-6), JSON.stringify(r.bud.map(x => [x.k, Math.round(x.sold), Math.round(x.D)])));
  // Volumes de vente des magasins : chaque format posé au MÊME endroit (3×3 dégagé près du Mall), mêmes six produits, partie neuve à chaque fois
  const VOL = {}; for (const f of ['s1', 's2', 's3', 's4']) {
    const p = await L.newPage({ wait: 700 }); await L.inject(p); await p.evaluate(START);
    VOL[f] = await p.evaluate(({ f, only }) => { window.__st(); const W = window.WSE, S = W.S, N = W.N; S.cash = 5e8; let m = null; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'mon' && c.m === 'mall') { m = [window.WSE.iX(i), window.WSE.iY(i)]; break; } }
      let sp = null; for (let r = 3; r < 30 && !sp; r++) for (let dy = -r; dy <= r && !sp; dy++) for (let dx = -r; dx <= r; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; if (!W.footprintError(m[0] + dx, m[1] + dy, 's4', true)) { sp = [m[0] + dx, m[1] + dy]; break; } }
      for (let oy = 0; oy < 3; oy++) for (let ox = 0; ox < 3; ox++) { const i = (sp[1] + oy) * N + sp[0] + ox, o = S.grid[i]; if (o && o.t === 'npc' && o.k !== 'mon') S.grid[i] = null; }
      if (!W.place(sp[0], sp[1], f)) return { err: W.footprintError(sp[0], sp[1], f) }; try { W.autoConnect(sp[0], sp[1]); } catch (e) {} const c = S.grid[sp[1] * N + sp[0]], ks = only ? ['bread'] : ['bread', 'eggs', 'chicken', 'drinkmilk', 'pasta', 'yogurt'];
      ks.forEach((k, i) => W.shopUI.act(c, 'mkput:' + i + ':' + k)); let tot = 0, bread = 0, rev = 0, n = 0, over = 0;
      for (let d = 0; d < 30; d++) { W.step(); if (d >= 20) { n++; ks.forEach(k => { tot += (c.sales[k] || 0); }); bread += c.sales.bread || 0; rev += c._rev || 0; ks.forEach(k => { if ((S.prod[k].sold || 0) > W.eco.dem(k) + 1e-6) over++; }); } }
      return { tot: tot / n, bread: bread / n, rev: rev / n, over, m2: W.TYPES[f].ret.m2, cap: W.TYPES[f].ret.cap, cost: W.TYPES[f].cost, dst: c._vol && c._vol.dst, nan: !isFinite(c._V) };
    }, { f, only: false });
    t.check(`${f} : 0 erreur de page, aucune vente au-delà de la demande de la ville, aucun NaN`, !VOL[f].err && p.errs.length === 0 && VOL[f].over === 0 && !VOL[f].nan, (VOL[f].err || '') + p.errs.slice(0, 2).join(' | ') + ' over ' + VOL[f].over);
    await p.context().close();
  }
  t.info('à conditions identiques (articles/j, 6 produits) : ' + ['s1', 's2', 's3', 's4'].map(f => `${f} ${Math.round(VOL[f].tot)} (pain ${Math.round(VOL[f].bread)}, ${Math.round(VOL[f].rev)} $/j, ${VOL[f].m2} m², capacité ${VOL[f].cap}, destination ${Math.round(100 * (VOL[f].dst || 0))} %)`).join(' · '));
  t.range('à conditions identiques : supermarché / petit marché (articles)', VOL.s2.tot / VOL.s1.tot, 3.5, 7, '', 2);
  t.range('à conditions identiques : hypermarché / supermarché (articles, 4 à 10)', VOL.s3.tot / VOL.s2.tot, 4, 10, '', 2);
  t.range('à conditions identiques : hypermarché / supermarché (baguettes)', VOL.s3.bread / VOL.s2.bread, 4, 10, '', 2);
  t.range('à conditions identiques : méga-centre / hypermarché (nettement au-dessus)', VOL.s4.tot / VOL.s3.tot, 1.8, 5, '', 2);
  t.check('la capacité suit la surface de vente (petit marché < supermarché < hypermarché < méga-centre)', VOL.s1.cap < VOL.s2.cap && VOL.s2.cap < VOL.s3.cap && VOL.s3.cap < VOL.s4.cap && VOL.s1.m2 < VOL.s2.m2 && VOL.s3.m2 < VOL.s4.m2, ['s1', 's2', 's3', 's4'].map(f => VOL[f].m2 + ' m² → ' + VOL[f].cap).join(', '));
  t.check('la part de clientèle venue en voiture (destination) croît avec le format', VOL.s1.dst < VOL.s2.dst && VOL.s2.dst < VOL.s3.dst && VOL.s3.dst < VOL.s4.dst, ['s1', 's2', 's3', 's4'].map(f => (VOL[f].dst || 0).toFixed(2)).join(' < '));
  // plus de références ne divise plus la demande adressée à chacune : part de la demande de pain captée par le supermarché, pain seul ou parmi six produits (avant : ×4,3 seul)
  const shOf = async ks => { const p = await L.newPage({ wait: 700 }); await L.inject(p); await p.evaluate(START);
    const o = await p.evaluate(ks => { window.__st(); const W = window.WSE, S = W.S; const s2 = window.__nearMall('s2'); ks.forEach((k, i) => W.shopUI.act(s2, 'mkput:' + i + ':' + k)); let b = 0, s = 0; for (let d = 0; d < 30; d++) { W.step(); if (d >= 20) { b += s2.sales.bread || 0; s += S._nd.sh.bread.me; } } return { b: b / 10, s: s / 10, lim: s2.limit }; }, ks);
    await p.context().close(); return o; };
  { const one = await shOf(['bread']), six = await shOf(['bread', 'eggs', 'chicken', 'drinkmilk', 'pasta', 'yogurt']);
    t.range('la demande de pain adressée au supermarché ne dépend pas du nombre de ses références (part pain seul / parmi six ; à la notoriété près, qui suit la clientèle servie)', one.s / Math.max(1e-9, six.s), 0.8, 1.25, '', 3);
    t.info(`baguettes vendues : seul ${Math.round(one.b)}, parmi six ${Math.round(six.b)} (goulot du magasin à six références : ${six.lim} ; quand les caisses saturent, chaque référence est servie au prorata de sa demande)`); }
  // boulangerie industrielle : production en articles, vente en gros aux commerces de la ville
  const pg2 = await L.newPage({ wait: 700 }); await L.inject(pg2); await pg2.evaluate(START);
  const b = await pg2.evaluate(() => { window.__st(); const W = window.WSE, S = W.S, T = window.T; S.cash = 5e7; T.onDep('fwheat', 'wheat'); T.inP('f1'); const f = T.inP('f1'); W.easyLaunch(f, 'bread'); const s = window.__nearMall('s2'); W.shopUI.act(s, 'put:0:bread');
    let out = 0, b2b = 0, sold = 0, exp = 0; for (let d = 0; d < 50; d++) { W.step(); if (d >= 30) { out += f.out || 0; b2b += S.prod.bread.b2b || 0; sold += (s.sales && s.sales.bread) || 0; exp += S.prod.bread.exp || 0; } }
    return { out: out / 20, b2b: b2b / 20, sold: sold / 20, exp: exp / 20, px: W.prodPrice('bread'), std: W.stdPrice('bread') }; });
  t.range('petite boulangerie industrielle : baguettes par jour', b.out, 5000, 40000, '', 0);
  t.check('sa production se vend d\'abord à tes magasins puis en gros aux commerces de la ville (pas d\'abord à l\'export)', b.sold > 0 && b.b2b > 0.5 * b.out && b.exp < 0.3 * b.out, JSON.stringify(b));
  t.check('0 erreur de page', pg.errs.length + pg2.errs.length === 0, pg.errs.concat(pg2.errs).slice(0, 3).join(' | '));
  await pg.context().close(); await pg2.context().close();
};
