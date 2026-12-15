// Cycle 1 de la boucle gameplay (changement n°5) : le verdict en cash d'une usine compte la matière qu'elle achète à SES PROPRES usines (c.inLoc, au prix de cession du jeu), et la CHAÎNE entière
// (usine finale + usines amont à toi jusqu'à la ferme, la mine ou le puits) a son propre résultat, avec sa cause principale, dans le carnet, la vue de l'usine et « Mes établissements ».
// Cas qui échouait avant : chaîne du pain (blé -> farine -> pain) : la boulangerie affichait « Gagne 13 948 $ /j » pour +2 430 réels, et la chaîne perd ≈ 6 400 $ /j.
// Petites réserves du relecteur du changement 4 : « Écart −0 /j », « ajoute une machine » conseillé à une usine qui perd, « ne vendent que 0 /j ». Affichage seulement : aucune règle de simulation.
exports.name = 'Chaîne intégrée : verdict de l\'usine finale et de la chaîne, réserves du changement 4 (cycle 1, changement 5)';

// Chaîne réelle complète (usines amont posées par « Construire cette chaîne », tout) : port seul, aucun magasin, donc tout le compte de résultat du jeu est la chaîne (sauf le port).
const MESURE = `(pk) => {
  const W = window.WSE, S = W.S, T = window.T; S.unlockAll = true; S.cash = 1e9; T.inP('port');
  const ok = W.quickProduce(pk, { scope: 'all' }); for (let i = 0; i < 45; i++) { T.frz(); W.step(); }
  const f = T.bldgs().find(c => W.recOf(c) && W.recOf(c).out === pk); window.B = { W, S, f, pk };
  const b = W.fac.book(f), ch = b.chain, ps = S.prod[pk], F = S.fin, sh = b.prodTot > 0.01 ? Math.min(1, b.mine / b.prodTot) : 1, pr = W.prodPrice(pk);
  let bsh = 0; Object.keys((S.bsh && S.bsh.L) || {}).forEach(k => { const l = S.bsh.L[k].ls[pk]; if (l) bsh += l.q * l.px; });
  // recalcul INDÉPENDANT de l'usine finale : recettes en cash (export, gros, rayon) moins TOUS les coûts du jeu (c.inCost = importé + prélevé sur le stock, salaires, entretien, transport), sans passer par facCash / c.inLoc
  const ind = ((S._xv[pk] || 0) + (ps.b2b > 0 ? ps.b2bV : 0) + bsh + (ps.sold || 0) * pr) * sh - (f.inCost || 0) - (f.wages || 0) - (f.upk || 0) - (f.transport || 0);
  // résultat du jeu avant impôt (S.fin), corrigé des bâtiments qui ne sont pas dans la chaîne (le port) : c'est la chaîne seule
  const pre = F.revRetail + F.revExport + F.revTech + F.revBank - F.wages - F.upkeep - F.transport - F.adv - F.interest - F.imports; const mem = new Set((ch ? ch.rows : []).map(r => r.b)); let oth = 0;
  T.bldgs().forEach(c => { if (!mem.has(c)) oth += (c.wages || 0) + (c.upk || 0) + (c.transport || 0) + (c.inImp || 0); });
  const d = document.createElement('div'); d.innerHTML = W.fac.carnet(f);
  return { ok, n: ch ? ch.n : 0, cs: { cash: b.cs.cash, neg: b.cs.neg, head: b.cs.head, loc: b.cs.loc }, ind, inLoc: f.inLoc, inCost: f.inCost, inImp: f.inImp, chain: ch && { total: ch.total, neg: ch.neg, own: ch.rows.map(r => Math.round(r.own)), worst: ch.worst && ch.worst.name, head: W.fac.chainTxt(ch, 1, ' /j').head },
    pre, oth, tip: b.tip.t, cn: d.textContent.replace(/\\s+/g, ' '), profit: f.profit };
}`;

exports.run = async (t, L) => {
  const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
  const mk = async pk => { const pg = await L.newPage({ w: 1280, h: 720, wait: 600 }); await L.setup(pg, { cash: 1e9 }); await L.inject(pg);
    await pg.addStyleTag({ content: '#modesel,#win,#endscr{display:none!important}' }); const r = await pg.evaluate(`(${MESURE})('${pk}')`); return { pg, r }; };
  const sep = /\d[\s  ]\d{3}/;
  const pgs = [];

  // 1. chaîne du pain : blé -> farine -> pain (ferme + moulin + boulangerie)
  const { pg, r: o } = await mk('bread'); pgs.push(pg);
  t.check('pain : la chaîne est montée (ferme de blé + moulin + boulangerie = 3 maillons)', o.ok === true && o.n === 3 && o.inLoc > 5000 && !(o.inImp > 0.05 * o.inCost), JSON.stringify({ ok: o.ok, n: o.n, inLoc: Math.round(o.inLoc), inImp: Math.round(o.inImp) }));
  t.check('pain : le verdict de la boulangerie compte la farine de SON moulin = recalcul indépendant (± 1 %) ; avant : « Gagne 13 948 $ /j »', near(o.cs.cash, o.ind, 0.01) && near(o.cs.cash, o.profit, 0.05) && o.cs.cash < 0.3 * (o.cs.cash + o.cs.loc), JSON.stringify({ cash: Math.round(o.cs.cash), ind: Math.round(o.ind), profit: Math.round(o.profit), loc: Math.round(o.cs.loc) }));
  t.check('pain : le résultat de la CHAÎNE = résultat avant impôt du jeu (S.fin) corrigé du port (± 5 %), et la chaîne perd alors que la boulangerie gagne', !!o.chain && o.chain.neg && !o.cs.neg && near(o.chain.total, o.pre + o.oth, 0.05), JSON.stringify({ chaine: o.chain && Math.round(o.chain.total), fin: Math.round(o.pre), oth: Math.round(o.oth), own: o.chain && o.chain.own }));
  t.check('pain : le carnet affiche « Chaîne … : Perd … avant impôt » avec la cause (quelle usine perd), sans contredire « Résultat en cash : Gagne »', /Résultat en cash : Gagne [\d\s  ]+ \$ \/j/.test(o.cn) && /Chaîne « Pain » : Perd [\d\s  ]+ \$ \/j avant impôt/.test(o.cn) && /Cause : c'est « Ferme de blé » qui perd [\d\s  ]+ \$ \/j/.test(o.cn) && /pas l'usine finale/.test(o.cn), o.cn.slice(0, 520));
  t.check('pain : le conseil ne dit plus « Rien à changer » à une usine dont la chaîne perd : il nomme la chaîne et la cause', !/Rien à changer/.test(o.tip) && /chaîne « Pain » perd/.test(o.tip) && /Ferme de blé/.test(o.tip), o.tip);
  await pg.evaluate(async () => { const { W, f } = window.B; W.openBuilding(f.x, f.y); await new Promise(r => setTimeout(r, 900)); }); await pg.waitForTimeout(300);
  const vv = await pg.evaluate(() => { const k = document.querySelector('#bvit .kcv'); return { has: !!k, pos: !!k && !k.classList.contains('neg'), txt: k ? k.textContent.replace(/\s+/g, ' ') : '' }; });
  t.check('pain : la vue de l\'usine dit son résultat propre (« Gagne … en cash ») puis celui de la chaîne (« Chaîne « Pain » : Perd … »)', vv.has && vv.pos && /Gagne [\d\s  ]+ \$ \/j en cash, avant impôt/.test(vv.txt) && /Chaîne « Pain » : Perd [\d\s  ]+ \$ \/j/.test(vv.txt), vv.txt);
  await pg.evaluate(() => { window.WSE.closeBuilding(); window.WSE.vn.go('myb'); }); await pg.waitForTimeout(600);
  const e = await pg.evaluate(() => { const rows = [...document.querySelectorAll('#vnMyb .myr')].map(r => ({ t: r.textContent.replace(/\s+/g, ' '), v: r.querySelector('.v').textContent, neg: r.querySelector('.v').classList.contains('neg'), bad: !!r.querySelector('small.bad.cash') })), { W, f } = window.B, b = W.fac.book(f);
    return { rows, ch: b.chain.total * 30, cash: b.cs.cash * 30 }; });
  const num = x => parseInt(x.replace(/\/.*$/, '').replace(/[^\d−-]/g, '').replace('−', '-'), 10);
  const cr = e.rows.find(r => /Chaîne « Pain »/.test(r.t)), fr = e.rows.find(r => /Pain/.test(r.t) && !/Chaîne/.test(r.t) && /en cash/.test(r.v));
  t.check('« Mes établissements » : une ligne « Chaîne « Pain » » en rouge avec la cause et le résultat mensuel de la chaîne (× 30, à l\'arrondi près)', !!cr && cr.neg && cr.bad && /Ferme de blé/.test(cr.t) && /Cause/.test(cr.t) && Math.abs(Math.abs(num(cr.v)) - Math.abs(e.ch)) <= 31 && num(cr.v) < 0, cr ? cr.t.slice(0, 260) + ' | ' + cr.v : 'ligne absente');
  t.check('« Mes établissements » : la ligne de la boulangerie dit son résultat propre (positif, × 30), pas celui de la chaîne', !!fr && !fr.neg && Math.abs(num(fr.v) - Math.round(e.cash)) <= 31, fr ? fr.v + ' vs ' + Math.round(e.cash) : 'ligne absente');

  // 2. T-shirts (coton -> tissu -> T-shirts) et jouets en bois (planches : une usine importe du bois ET en prend à la scierie : pas de double compte importations / matières locales)
  const { pg: pg2, r: o2 } = await mk('tshirt'); pgs.push(pg2);
  t.check('T-shirts : verdict de l\'usine finale = recalcul indépendant (± 1 %) et chaîne (coton -> tissu -> T-shirts) = résultat avant impôt du jeu corrigé du port (± 5 %)', o2.n === 3 && near(o2.cs.cash, o2.ind, 0.01) && !!o2.chain && near(o2.chain.total, o2.pre + o2.oth, 0.05), JSON.stringify({ n: o2.n, cash: Math.round(o2.cs.cash), ind: Math.round(o2.ind), chaine: o2.chain && Math.round(o2.chain.total), fin: Math.round(o2.pre + o2.oth), own: o2.chain && o2.chain.own }));
  t.check('T-shirts : la cause de la perte de la chaîne est la plantation de coton (le maillon qui perd le plus), dite dans le carnet', !!o2.chain && o2.chain.neg && /Plantation de coton/.test(o2.chain.worst) && /Cause : c'est « Plantation de coton » qui perd/.test(o2.cn), (o2.chain && o2.chain.worst) + ' | ' + o2.cn.slice(0, 300));
  const { pg: pg3, r: o3 } = await mk('woodtoys'); pgs.push(pg3);
  t.check('Jouets en bois (planches importées en partie et en partie du camp de bûcherons) : verdict final = recalcul (± 1 %), chaîne = résultat du jeu (± 5 %), importations non comptées deux fois', o3.n === 4 && o3.inLoc > 5000 && near(o3.cs.cash, o3.ind, 0.01) && !!o3.chain && near(o3.chain.total, o3.pre + o3.oth, 0.05), JSON.stringify({ n: o3.n, cash: Math.round(o3.cs.cash), ind: Math.round(o3.ind), chaine: o3.chain && Math.round(o3.chain.total), fin: Math.round(o3.pre + o3.oth), inLoc: Math.round(o3.inLoc) }));
  const { pg: pg4, r: o4 } = await mk('toys'); pgs.push(pg4);
  t.check('Jouets en plastique (deux usines de plastique + un puits) : une chaîne gagnante est affichée « Gagne » (la cause n\'apparaît qu\'en cas de perte), égale au résultat du jeu (± 5 %)', o4.n === 4 && !!o4.chain && !o4.chain.neg && near(o4.chain.total, o4.pre + o4.oth, 0.05) && /Chaîne « Jouets en plastique » : Gagne [\d\s  ]+ \$ \/j avant impôt/.test(o4.cn) && !/Cause :/.test(o4.cn), JSON.stringify({ n: o4.n, chaine: o4.chain && Math.round(o4.chain.total), fin: Math.round(o4.pre + o4.oth), neg: o4.chain && o4.chain.neg }));

  // 3. sans usine amont à toi (farine importée) : aucune chaîne affichée, verdict inchangé
  const pg5 = await L.newPage({ w: 1280, h: 720, wait: 600 }); await L.setup(pg5, { cash: 10e6 }); await L.inject(pg5); pgs.push(pg5);
  const o5 = await pg5.evaluate(() => { const W = window.WSE, S = W.S; S.unlockAll = true; const f = T.inP('f1'); T.inP('port'); T.inC('s1'); W.easyLaunch(f, 'bread'); f.wage = 2; for (let i = 0; i < 20; i++) { T.frz(); W.step(); }
    const b = W.fac.book(f), d = document.createElement('div'); d.innerHTML = W.fac.carnet(f); return { chain: b.chain, cs: !!b.cs, cn: d.textContent.replace(/\s+/g, ' '), loc: b.cs && b.cs.loc, imp: f.inImp, cost: f.inCost }; });
  t.check('une usine sans usine amont à toi n\'a pas de bloc « Chaîne » (matière achetée au port : c.inImp seul, aucune matière « de tes propres usines »)', o5.chain === null && o5.cs && !/Chaîne «/.test(o5.cn) && o5.loc < 0.05 * o5.cost, JSON.stringify({ chain: o5.chain, loc: Math.round(o5.loc), cost: Math.round(o5.cost) }));

  // 4. petites réserves : « Écart −0 /j », « ajoute une machine » à une usine qui perd, « ne vendent que 0 /j » (cas construits sur le vrai carnet, même fonction que l'affichage)
  const S2 = await pg.evaluate(() => {
    const { W, f } = window.B, b = W.fac.book(f), rec = W.recOf(f), pos = { neg: false, cash: 500, head: 'Gagne 500 $ /j', why: '' }, neg = { neg: true, cash: -500, head: 'Perd 500 $ /j', why: 'matières importées 40 000 $ /j' };
    const base = Object.assign({}, b, { lim: '', st: 'short', gap: -300, tol: 5, exp: 0, dSt: 0, ovK: '', isP: true, dem: 400, sold: 100, prodTot: 100, wh: 0, days: 1, chain: null, cs: pos });
    const V = o => Object.assign({}, base, o);
    const sv = { gap: b.gap, st: b.st, ov: b.ovK }; const ecart = g => { b.gap = g; b.st = 'ok'; b.ovK = ''; const d = document.createElement('div'); d.innerHTML = W.fac.carnet(f); const x = [...d.querySelectorAll('.cbg')].find(y => /^Écart/.test(y.textContent.trim())); return x ? x.textContent.replace(/\s+/g, ' ').trim() : ''; };
    const e0 = ecart(-0.3), e1 = ecart(0.2), e2 = ecart(-2.6), e3 = ecart(1250); b.gap = sv.gap; b.st = sv.st; b.ovK = sv.ov;
    return { e0, e1, e2, e3, shortPerd: W.fac.advice(f, V({ cs: neg }), rec).t, shortGagne: W.fac.advice(f, V({}), rec).t, shortPerdBtn: W.fac.advice(f, V({ cs: neg }), rec).a,
      rien: W.fac.advice(f, V({ st: 'ok', gap: 0, sold: 0.2, dem: 100, prodTot: 100, cs: neg }), rec).t, rienG: W.fac.advice(f, V({ st: 'ok', gap: 0, sold: 0.2, dem: 100, prodTot: 100, cs: pos }), rec).t, peu: W.fac.advice(f, V({ st: 'ok', gap: 0, sold: 2, dem: 100, prodTot: 100, cs: neg }), rec).t };
  });
  t.check('« Écart » : un écart inférieur à 0,5 /j s\'écrit « Écart 0 /j » (plus de « −0 » ni « +0 »), un vrai écart garde son signe', /^Écart 0 \/j/.test(S2.e0) && /^Écart 0 \/j/.test(S2.e1) && !/[−+]0 \/j/.test(S2.e0 + S2.e1) && /^Écart −2,6 \/j/.test(S2.e2) && /^Écart \+1 250 \/j/.test(S2.e3), [S2.e0, S2.e1, S2.e2, S2.e3].map(x => x.slice(0, 24)).join(' | '));
  t.check('usine qui perd mais dont la demande dépasse la production : plus de « ajoute une machine » ni de bouton d\'ajout ; le conseil donne la cause', !/ajoute une machine|ajouter une machine/i.test(S2.shortPerd) && /perd de l'argent/.test(S2.shortPerd) && /matières importées/.test(S2.shortPerd) && !S2.shortPerdBtn, S2.shortPerd + ' | bouton=' + S2.shortPerdBtn);
  t.check('usine qui gagne et dont la demande dépasse la production : le conseil « ajoute une machine » est conservé', /La demande dépasse ta production : ajoute une machine/.test(S2.shortGagne), S2.shortGagne);
  t.check('magasins qui ne vendent rien (0,2 /j) : « ne vendent rien », jamais « ne vendent que 0 /j » (usine qui perd ou qui gagne) ; avec 2 /j : « ne vendent que 2 /j » conservé', /^Tes magasins ne vendent rien sur une demande de 100 \/j/.test(S2.rien) && /gagne de l'argent, mais tes magasins ne vendent rien/.test(S2.rienG) && !/que 0 \/j/.test(S2.rien + S2.rienG) && /^Tes magasins ne vendent que 2 \/j sur une demande de 100 \/j/.test(S2.peu), S2.rien + ' | ' + S2.rienG + ' | ' + S2.peu);

  t.check('aucune erreur de page', pgs.every(x => x.errs.length === 0), pgs.reduce((a, x) => a.concat(x.errs), []).slice(0, 2).join(' | '));
  for (const p of pgs) await p.context().close();
};
