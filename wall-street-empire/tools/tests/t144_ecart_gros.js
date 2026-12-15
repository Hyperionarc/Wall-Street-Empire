// Cycle 1 de la boucle gameplay (changement n°4) : l'« Écart » du carnet de commandes, son message et le conseil de l'usine tiennent compte de la VENTE EN GROS
// (b2b anonyme S.prod[g].b2b + référencements nommés S.bsh). Avant : le pain (99 % vendu en gros) affichait « Écart +22 830 /j » et « s'accumule en stock » alors que le stock ne bougeait pas,
// et une usine qui « Gagne » se voyait conseiller de « baisser le prix ». Affichage seulement : aucune règle de simulation.
// Retouches de texte : « Très peu de ventes en magasin pour « Outillage à main » » (plus de « de « Outillage »), milliers séparés, « avant impôt », plus de « palier ».
exports.name = 'Écart et conseil de l\'usine : la vente en gros est comptée (cycle 1, changement 4)';

// Mesure réelle d'un produit fini : usine + port + Petit marché, 34 jours ; recalcul INDÉPENDANT de l'écart et du flux de stock depuis l'état du jeu.
const MESURE = `(pk) => {
  const W = window.WSE, S = W.S; S.unlockAll = true;
  const f = T.inP('f1'); T.inP('port'); T.inC('s1'); window.B = { W, S, f, pk };
  W.easyLaunch(f, pk); f.wage = 2; const st = [];
  for (let i = 0; i < 34; i++) { T.frz(); W.step(); if (i >= 30) st.push(S.prod[pk].stock); }
  const b = W.fac.book(f), ps = S.prod[pk]; let wh = ps.b2b > 0 ? ps.b2b : 0;
  Object.keys((S.bsh && S.bsh.L) || {}).forEach(k => { const l = S.bsh.L[k].ls && S.bsh.L[k].ls[pk]; if (l && l.q > 0 && l.px > 0) wh += l.q; });
  const d = document.createElement('div'); d.innerHTML = W.fac.carnet(f);
  const ec = [...d.querySelectorAll('.cbg')].find(x => /^Écart/.test(x.textContent.trim())), txt = ec ? ec.textContent.replace(/\\s+/g, ' ').trim() : '';
  const num = (/Écart ([+−])([\\d\\s\\u202f\\u00a0]+(?:,\\d)?)/.exec(txt) || []), shown = num[2] ? (num[1] === '−' ? -1 : 1) * parseFloat(num[2].replace(/[\\s\\u202f\\u00a0]/g, '').replace(',', '.')) : null;
  return { pk, wh, prodTot: b.prodTot, dem: b.dem, indGap: b.prodTot - b.dem - wh, shown, txt, tip: b.tip.t, cs: b.cs && { neg: b.cs.neg, head: b.cs.head }, dStock: (st[st.length - 1] - st[0]) / (st.length - 1), bwh: b.wh, st: b.st, exp: b.exp, ovK: b.ovK };
}`;

exports.run = async (t, L) => {
  const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
  const mk = async pk => { const pg = await L.newPage({ w: 1280, h: 720, wait: 500 }); await L.setup(pg, { cash: 10e6 }); await L.inject(pg);
    await pg.addStyleTag({ content: '#modesel,#win,#endscr{display:none!important}' }); const r = await pg.evaluate(`(${MESURE})('${pk}')`); return { pg, r }; };
  const sep = /\d[\s  ]\d{3}/;

  // 1. pain (vente en gros ≈ 99 % de la production)
  const { pg, r: o } = await mk('bread');
  t.check('pain : l\'écart affiché = production − demande − vente en gros (recalcul indépendant, ± 1 %), et non plus « +22 000 /j »', o.wh > 1000 && o.shown != null && near(o.shown, o.indGap, 0.01) && Math.abs(o.shown) < 0.1 * o.prodTot && near(o.bwh, o.wh, 0.001), JSON.stringify({ wh: Math.round(o.wh), prodTot: Math.round(o.prodTot), ind: Math.round(o.indGap), shown: o.shown, txt: o.txt }));
  t.check('pain : plus de « s\'accumule en stock » alors que le stock ne bouge pas (variation réelle < 5 % de la production)', !/s'accumule en stock/.test(o.txt) && Math.abs(o.dStock) < 0.05 * o.prodTot, JSON.stringify({ dStock: Math.round(o.dStock), txt: o.txt }));
  t.check('pain : un seul message cohérent : « Gagne » et le conseil ne dit pas « baisse le prix »', o.cs && !o.cs.neg && /^Gagne /.test(o.cs.head) && !/baisse le prix/.test(o.tip), o.cs && o.cs.head + ' | ' + o.tip);

  // 2. cas construits sur le carnet réel (même fonction que l'affichage) : écart, message, conseil
  const S2 = await pg.evaluate(() => {
    const { W, f } = window.B, b = W.fac.book(f), rec = W.recOf(f), base = Object.assign({}, b, { lim: '', st: 'over', gap: 60, tol: 5, exp: 0, dSt: 50, ovK: 'stock', isP: true, dem: 100, sold: 100, prodTot: 160, wh: 0, days: 1, cs: { neg: false, cash: 500, head: 'Gagne 500 $ /j', why: '' } });
    const pos = base.cs, neg = { neg: true, cash: -500, head: 'Perd 500 $ /j', why: 'surproduction : x' };
    const V = o => Object.assign({}, base, o);
    return {
      stock: W.fac.gapTxt(V({ ovK: 'stock', dSt: 50 })), none: W.fac.gapTxt(V({ ovK: 'none', dSt: 0 })), exp: W.fac.gapTxt(V({ ovK: 'exp', exp: 40 })), big: W.fac.gapTxt(V({ ovK: 'stock', gap: 22830.4, dSt: 22830.4 })),
      adGagne: W.fac.advice(f, V({ ovK: 'stock', cs: pos }), rec).t, adGagneExp: W.fac.advice(f, V({ ovK: 'exp', exp: 40, cs: pos }), rec).t, adPerd: W.fac.advice(f, V({ ovK: 'stock', cs: neg }), rec).t,
      adNone: W.fac.advice(f, V({ ovK: 'none', dSt: 0, cs: pos }), rec).t, adNoneNeg: W.fac.advice(f, V({ ovK: 'none', dSt: 0, cs: neg }), rec).t,
      shGagne: W.fac.advice(f, V({ st: 'ok', gap: 0, ovK: '', sold: 2, dem: 100, prodTot: 100, cs: pos }), rec).t, shPerd: W.fac.advice(f, V({ st: 'ok', gap: 0, ovK: '', sold: 2, dem: 100, prodTot: 100, cs: neg }), rec).t,
    };
  });
  t.check('surproduction avec stock qui grossit (+50 /j réels) : « s\'accumule en stock » reste affiché, avec le flux réel', /s'accumule en stock/.test(S2.stock) && /\+50\/j/.test(S2.stock), S2.stock);
  t.check('surproduction sans stock qui grossit ni export : plus de « s\'accumule en stock »', !/s'accumule/.test(S2.none) && /ne grossit pas/.test(S2.none), S2.none);
  t.check('surproduction exportée : message « part à l\'export » inchangé', /40\/j part à l'export/.test(S2.exp), S2.exp);
  t.check('grands nombres avec séparateur de milliers (« 22 830 », pas « 22830,4 »)', sep.test(S2.big) && !/22830/.test(S2.big), S2.big);
  t.check('usine qui gagne : jamais « baisse le prix » (ni stock qui grossit, ni export) ; le conseil dit qu\'elle gagne', !/baisse le prix/.test(S2.adGagne) && /gagne de l'argent/.test(S2.adGagne) && !/baisse le prix/.test(S2.adGagneExp) && /gagne de l'argent/.test(S2.adGagneExp), S2.adGagne + ' | ' + S2.adGagneExp);
  t.check('usine qui perd avec une vraie surproduction : le conseil « baisse le prix ou mets le produit en rayon » est conservé', /baisse le prix/.test(S2.adPerd), S2.adPerd);
  t.check('pas de surplus réel : le conseil ne parle ni de surproduction ni de baisse de prix ; une usine qui perd reçoit sa cause, une qui gagne « Rien à changer »', !/Tu produis plus|baisse le prix/.test(S2.adNone + S2.adNoneNeg) && /Rien à changer/.test(S2.adNone) && /perd de l'argent/.test(S2.adNoneNeg), S2.adNone + ' | ' + S2.adNoneNeg);
  t.check('magasins qui vendent peu : usine qui gagne = information sans « baisser le prix » ni « part à l\'export » ; usine qui perd = conseil conservé', /gagne de l'argent, mais tes magasins ne vendent que 2 \/j/.test(S2.shGagne) && !/Baisser le prix|part à l'export/.test(S2.shGagne) && /^Tes magasins ne vendent que 2 \/j/.test(S2.shPerd), S2.shGagne + ' | ' + S2.shPerd);

  // 3. libellé « avant impôt » (carnet, vue de l'usine), plus de « palier » dans les consignes, grammaire de la consigne « très peu »
  const cn = await pg.evaluate(() => { const { W, f } = window.B; return W.fac.carnet(f).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '); });
  t.check('carnet : « Résultat en cash : Gagne … $ /j avant impôt »', /Résultat en cash : Gagne [\d\s  ]+ \$ \/j avant impôt/.test(cn), cn.slice(0, 140));
  await pg.evaluate(async () => { const W = window.WSE; W.openBuilding(window.B.f.x, window.B.f.y); await new Promise(r => setTimeout(r, 900)); }); await pg.waitForTimeout(300);
  const vv = await pg.evaluate(() => { const k = document.querySelector('#bvit .kcv'); return k ? k.textContent.replace(/\s+/g, ' ') : ''; });
  t.check('vue de l\'usine : « Gagne … $ /j en cash, avant impôt »', /Gagne [\d\s  ]+ \$ \/j en cash, avant impôt/.test(vv), vv);
  await pg.context().close();
  // la consigne « Prochaine étape » n'existe qu'en Round : départ réel d'un Round (comme t143), puis usine d'outillage sans magasin qui le vend
  const pr = await L.newPage({ w: 1280, h: 720, wait: 1200 });
  await pr.click('[data-mode="round"]'); await pr.waitForTimeout(400); await pr.click('[data-cview="industriel"]'); await pr.click('[data-caste="industriel"]'); await pr.waitForTimeout(800);
  await L.inject(pr); await pr.evaluate(() => { const W = window.WSE, S = W.S; S.unlockAll = true; S.noEv = true; W.setSpeed(0); }); await pr.waitForTimeout(500);
  const ns = await pr.evaluate(() => {
    const W = window.WSE, S = W.S, T0 = window.T; S.cash = 10e6; T0.inC('s1');
    const g = T0.inP('f1'); T0.inP('port'); W.easyLaunch(g, 'handtools'); g.wage = 2; for (let i = 0; i < 8; i++) { T0.frz(); W.step(); }
    const b = W.fac.book(g), s0 = [b.sold, b.dem, b.cs]; b.sold = 2; b.dem = 1121.2; b.cs = Object.assign({}, b.cs, { neg: true });
    const n = W.nextStep(); b.sold = s0[0]; b.dem = s0[1]; b.cs = s0[2];
    const src = [...document.scripts].map(s => s.textContent).join('\n');
    return { t: n && n.t, palier: /ce palier en demande/.test(src), faut: /il en faut 3 pour avancer/.test(src) };
  });
  t.check('consigne « très peu » : plus de « de « Outillage à main » », nombres avec séparateur (« 1 121 »), « 2 /j »', ns.t && /Très peu de ventes en magasin pour « Outillage à main »/.test(ns.t) && !/de « Outillage/.test(ns.t) && /1[\s  ]121 \/j demandés/.test(ns.t) && /\(2 \/j/.test(ns.t), ns.t);
  t.check('consignes « commerce de plus » et « élargis ta gamme » : plus de mot « palier », « il en faut 3 pour avancer »', !ns.palier && ns.faut, JSON.stringify(ns));
  await pr.context().close();

  // 4. produits réels vendus en gros : 0 incohérence (écart recalculé, pas de faux « stock », pas de « baisse le prix » à côté d'un « Gagne »)
  const KEYS = ['yogurt', 'soda', 'beer', 'eggs', 'beefmeat', 'porkmeat', 'tablewine'];
  const res = []; const pgs = [];
  for (const k of KEYS) { try { const { pg: p, r } = await mk(k); pgs.push(p); res.push(r); await p.context().close(); } catch (e) { res.push({ pk: k, err: String(e).slice(0, 80) }); } }
  const bad = res.map(r => {
    if (r.err) return r.pk + ' : ' + r.err;
    const why = [];
    if (r.shown == null || !near(r.shown, r.indGap, 0.01)) why.push('écart ' + r.shown + ' ≠ ' + Math.round(r.indGap));
    const m = /([\d\s  ]+(?:,\d)?)\/j s'accumule en stock/.exec(r.txt); if (m && Math.abs(r.dStock) < 0.2 * parseFloat(m[1].replace(/[\s  ]/g, '').replace(',', '.'))) why.push('faux « s\'accumule » (' + Math.round(r.dStock) + ' /j)');
    if (r.cs && !r.cs.neg && /baisse le prix/.test(r.tip)) why.push('« baisse le prix » + Gagne');
    return why.length ? r.pk + ' : ' + why.join(', ') : '';
  }).filter(Boolean);
  t.check('produits vendus en gros (yaourt, soda, bière, œufs, bœuf, porc, vin de table) : 0 incohérence écart / stock / conseil / verdict', res.length === KEYS.length && res.every(r => !r.err && r.wh > 0) && bad.length === 0, bad.join(' ; ') || res.map(r => r.pk + ' wh=' + Math.round(r.wh || 0)).join(', '));
  t.check('aucune erreur de page', pg.errs.length === 0 && pr.errs.length === 0, pg.errs.concat(pr.errs).slice(0, 2).join(' | '));
};
