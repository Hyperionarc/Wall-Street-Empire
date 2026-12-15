// Cycle 1 de la boucle gameplay (cible n°1) : le RÉSULTAT EN CASH de l'usine et sa cause sont affichés dans la vue par défaut de l'usine, dans le carnet
// et dans « Mes établissements », à la place du vert trompeur « Marge nette 3 $/u » ; les cartes « Fabriquer ici » disent « estimation » et préviennent quand aucun magasin ne vend le produit.
// Cas reproduit : Outillage à main (famille « bricolage ») lancé d'un clic dans une usine alors que seul un Petit marché existe : tout part à l'export (~66 % du prix), matières importées.
exports.name = 'Résultat en cash de l\'usine et cause (cycle 1)';

const SETUP = `(() => {
  const W = window.WSE, S = W.S; S.unlockAll = true;
  const f = T.inP('f1'); T.inP('port'); const sh = T.inC('s1');
  window.B = { W, S, f, sh };
  const sg = W.mk.suggest().find(x => x.pk === 'handtools');
  window.SG0 = sg ? { route: sg.route, noShop: !!sg.make.noShop, profit: Math.round(sg.profit) } : null;
  try { const h = sg ? W.mk.card(sg, true) : '', d = document.createElement('div'); d.innerHTML = h; window.SG0.card = d.textContent.replace(/\\s+/g, ' '); window.SG0.wn = !!d.querySelector('.sgwn'); } catch (e) { window.SG0.err = String(e); }
  W.easyLaunch(f, 'handtools'); f.wage = 2;
  for (let i = 0; i < 32; i++) { T.frz(); W.step(); }
})()`;

exports.run = async (t, L) => {
  const pg = await L.newPage({ w: 1280, h: 720, wait: 600 }); await L.setup(pg, { cash: 10e6 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel,#win,#endscr{display:none!important}' });
  await pg.evaluate(SETUP);
  const s0 = await pg.evaluate(() => window.SG0);
  t.check('« Fabriquer ici » : la recommandation avant lancement est signalée comme sans magasin qui vend le produit (noShop), route « fabriquer »', !!s0 && s0.route === 'make' && s0.noShop === true, JSON.stringify(s0));
  t.check('carte « Outillage à main » : libellée « estimation, pas une mesure » avec l\'avertissement « aucun de tes magasins ne le met en rayon »', !!s0 && s0.wn === true && /estimation, pas une mesure/.test(s0.card) && /Aucun de tes magasins ne le met en rayon/.test(s0.card), s0 && (s0.err || s0.card.slice(0, 260)));
  // 1. mesure : résultat en cash = mesure réelle (export + ventes - importations - salaires - entretien), même signe et même ordre de grandeur que le résultat net du jeu
  const m = await pg.evaluate(() => { const { W, S, f } = window.B, b = W.fac.book(f), cs = b.cs, net = S.fin.net;
    return { cs: cs && { cash: cs.cash, neg: cs.neg, head: cs.head, why: cs.why, imp: cs.imp }, net, exp: b.exp, sold: b.sold, xPct: b.xPct, tip: b.tip.t, profit: f.profit, inImp: f.inImp }; });
  t.check('usine déficitaire : résultat en cash négatif (« Perd … /j ») avec une cause chiffrée (export, aucun magasin, importations)', !!m.cs && m.cs.neg && /^Perd /.test(m.cs.head) && /surplus vendu à l'étranger à \d+ % du prix local/.test(m.cs.why) && !/au cours|export à/.test(m.cs.why) && /aucun magasin ne le vend|n'en vendent que/.test(m.cs.why), JSON.stringify(m.cs));
  const q = m.cs ? m.cs.cash / m.net : NaN;
  t.check('le résultat en cash de l\'usine est du même signe et de l\'ordre du résultat net du jeu (0,7 à 1,3 ×), pas de la marge interne (c.profit)', m.net < 0 && q > 0.7 && q < 1.3 && m.cs.cash < 3 * m.profit, JSON.stringify({ cash: m.cs && Math.round(m.cs.cash), net: Math.round(m.net), profit: Math.round(m.profit) }));
  t.check('le conseil du bureau ne dit plus « rien à changer » quand l\'usine perd de l\'argent', !/Rien à changer/.test(m.tip), m.tip);
  // 2. vue par défaut de l'usine : bloc rouge + marge unitaire non verte
  await pg.evaluate(async () => { const { W, f } = window.B; W.openBuilding(f.x, f.y); await new Promise(r => setTimeout(r, 1000)); });
  await pg.waitForTimeout(400);
  const v = await pg.evaluate(() => { const k = document.querySelector('#bvit .kcv'), col = k ? getComputedStyle(k.querySelector('b')).color : '', mg = [...document.querySelectorAll('#bvit .kr')].find(r => /Marge nette/i.test(r.textContent)), mgc = mg ? getComputedStyle(mg.querySelector('b')).color : '';
    return { has: !!k, neg: !!(k && k.classList.contains('neg')), txt: k ? k.textContent.replace(/\s+/g, ' ') : '', col, mgc, all: (document.getElementById('bvit').textContent || '').replace(/\s+/g, ' ') }; });
  const rgb = c => (c.match(/\d+/g) || []).map(Number), [r, g, b] = rgb(v.col), [mr, mg2, mb] = rgb(v.mgc);
  t.check('vue par défaut de l\'usine : bloc « Perd X $ /j en cash » rouge avec la cause', v.has && v.neg && /Perd [\d\s  ]+ \$ \/j en cash/.test(v.txt) && /étranger/.test(v.txt) && r > 200 && r > g + 60 && r > b + 40, v.col + ' · ' + v.txt);
  t.check('la ligne « Marge nette » (valeur interne) n\'est plus verte quand l\'usine perd de l\'argent, et sans jargon « au cours »', /Marge nette \/u/i.test(v.all) && !/au cours/i.test(v.all) && !(mg2 > mr && mg2 > mb), v.mgc);
  t.check('vue par défaut : « Ventes / demande » et « jours de ventes » toujours présents', /Ventes \/ demande/i.test(v.all) && /jours de ventes/i.test(v.all), v.all.slice(0, 160));
  // 3. carnet de commandes
  const cn = await pg.evaluate(() => { const { W, f } = window.B; return W.fac.carnet(f).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '); });
  t.check('carnet de commandes : « Résultat en cash : Perd … /j » en tête, avec la cause', /Résultat en cash : Perd [\d\s  ]+ \$ \/j/.test(cn) && /matières importées/.test(cn) && /Écart/.test(cn), cn.slice(0, 220));
  // 4. Mes établissements
  await pg.evaluate(() => { window.WSE.closeBuilding(); window.WSE.vn.go('myb'); }); await pg.waitForTimeout(600);
  const e = await pg.evaluate(() => { const rows = [...document.querySelectorAll('#vnMyb .myr')].map(r => ({ t: r.textContent.replace(/\s+/g, ' '), bad: !!r.querySelector('small.bad.cash'), v: r.querySelector('.v').textContent, neg: r.querySelector('.v').classList.contains('neg') })), note = (document.querySelector('#vnMyb .note') || {}).textContent || '', f = window.B.f;
    return { rows, note, cash: window.WSE.fac.book(f).cs.cash * 30 }; });
  const fr = e.rows.find(r => /Outillage/.test(r.t));
  t.check('« Mes établissements » : la ligne de l\'usine donne le verdict rouge (« Perd … /j : export … ») et le résultat mensuel en cash', !!fr && fr.bad && fr.neg && /Perd [\d\s  ]+ \$ \/j : surplus vendu à l'étranger à \d+ % du prix local/.test(fr.t) && /en cash/.test(fr.v), fr ? fr.t.slice(0, 200) : 'ligne absente');
  const num = x => parseInt(x.replace(/[^\d−-]/g, '').replace('−', '-'), 10), shown = fr ? Math.abs(num(fr.v.replace(/\/.*$/, '').trim())) : 0;
  t.check('le montant mensuel affiché pour l\'usine = résultat en cash × 30 (à l\'arrondi près)', Math.abs(shown - Math.abs(e.cash)) <= 31, shown + ' vs ' + Math.round(e.cash));
  t.check('le total des établissements précise que les usines sont comptées en cash', /usines : en cash/.test(e.note), e.note.slice(0, 120));
  // 5. usine rentable : pas de verdict rouge (calcul direct sur des chiffres connus)
  const pr = await pg.evaluate(() => { const { W, f } = window.B, base = { isP: true, ready: true, prodTot: 100, mine: 100, price: 10, xRev: 0, sold: 80, exp: 0, dem: 100, xPct: null };
    const saved = [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport]; f.days = 5; f.profit = 1; f.inImp = 100; f.wages = 50; f.upk = 10; f.transport = 0;
    const win = W.fac.cash(f, base), shared = W.fac.cash(f, Object.assign({}, base, { mine: 50 })), unready = W.fac.cash(f, Object.assign({}, base, { ready: false })), comp = W.fac.cash(f, Object.assign({}, base, { isP: false }));
    const svl = f.inLoc; f.inLoc = 300; const loc = W.fac.cash(f, base); f.inLoc = 5000; const locBig = W.fac.cash(f, Object.assign({}, base, { sold: 10 })); f.inLoc = svl;   // changement 5 : matière prise à tes propres usines (c.inLoc)
    [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport] = saved; return { win, shared, unready, comp, loc, locBig }; });
  t.check('usine rentable (800 $ de ventes - 160 $ de coûts) : « Gagne 640 $ /j », pas rouge, sans cause', pr.win && !pr.win.neg && pr.win.head === 'Gagne 640 $ /j' && pr.win.why === '', JSON.stringify(pr.win));
  t.check('matière prise à tes propres usines (changement 5) : retranchée du verdict sans toucher aux importations (800 - 100 importé - 300 de tes usines - 60 = 340 $), et nommée comme cause quand elle domine', pr.loc && Math.round(pr.loc.cash) === 340 && Math.round(pr.loc.loc) === 300 && Math.round(pr.loc.imp) === 100 && pr.locBig.neg && /matières de tes propres usines/.test(pr.locBig.why), JSON.stringify([pr.loc && pr.loc.cash, pr.locBig && pr.locBig.why]));
  t.check('deux usines du même produit : la part de ventes suit la part de production (50 % : 400 - 160 = 240)', pr.shared && Math.round(pr.shared.cash) === 240, JSON.stringify(pr.shared));
  t.check('pas de verdict avant le premier jour simulé ni pour un composant (produits finis seulement)', pr.unready === null && pr.comp === null, JSON.stringify([pr.unready, pr.comp]));
  // 5b. vente en gros aux commerces de la ville (S.prod[g].b2b / b2bV) et référencements nommés (S.bsh) : comptés une fois, au prorata, sans double compte avec le rayon ni l'export (changement 3)
  const wh = await pg.evaluate(() => { const { W, S, f } = window.B, g = 'handtools', ps = S.prod[g], base = { isP: true, ready: true, g, prodTot: 100, mine: 100, price: 10, xRev: 0, sold: 0, exp: 0, dem: 10, xPct: null, st: 'over' };
    const sv = [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport, ps.b2b, ps.b2bV, S.bsh]; f.days = 5; f.profit = 1; f.inImp = 100; f.wages = 50; f.upk = 10; f.transport = 0;
    ps.b2b = 100; ps.b2bV = 900; S.bsh = null;
    const gros = W.fac.cash(f, base), part = W.fac.cash(f, Object.assign({}, base, { mine: 50 })), tout = W.fac.cash(f, Object.assign({}, base, { xRev: 200, sold: 80 }));
    ps.b2b = 0; ps.b2bV = 777; const stale = W.fac.cash(f, base);   // b2bV périmé d'un jour sans vente en gros : ignoré
    S.bsh = { L: { '1,1': { n: 'boulangerie', ls: { [g]: { px: 10, vol: 30, q: 30, f: 1, t0: 0, h: [], s: 0 } } } }, rel: {}, rf: {} }; const nomme = W.fac.cash(f, base);
    ps.b2b = 80; ps.b2bV = 800; f.inImp = 2000; S.bsh = null; const abs = W.fac.cash(f, base);   // le gros absorbe presque tout : pas de « surproduction »
    [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport, ps.b2b, ps.b2bV, S.bsh] = sv;
    f.days = 5; f.inImp = 100; f.wages = 50; f.upk = 10; f.transport = 0; ps.b2b = 0; const rien = W.fac.cash(f, Object.assign({}, base, { dem: null, st: 'na', ready: true })); [f.days, f.inImp, f.wages, f.upk, f.transport] = [sv[0], sv[2], sv[3], sv[4], sv[5]];
    return { gros, part, tout, stale, nomme, abs, rien }; });
  t.check('vente en gros seule (900 $ - 160 $) : « Gagne 740 $ /j », pas rouge, sans cause', wh.gros && !wh.gros.neg && wh.gros.head === 'Gagne 740 $ /j' && wh.gros.why === '' && Math.round(wh.gros.wh) === 900, JSON.stringify(wh.gros));
  t.check('vente en gros avec deux usines du même produit : au prorata de la production (50 % : 450 - 160 = 290)', wh.part && Math.round(wh.part.cash) === 290, JSON.stringify(wh.part));
  t.check('gros + rayon + export s\'additionnent une seule fois (200 + 800 + 900 - 160 = 1 740 $)', wh.tout && Math.round(wh.tout.cash) === 1740 && Math.round(wh.tout.exp) === 200 && Math.round(wh.tout.shop) === 800 && Math.round(wh.tout.wh) === 900, JSON.stringify(wh.tout));
  t.check('un jour sans vente en gros ignore le b2bV d\'hier (300 $ de référencements seuls : 300 - 160 = 140)', wh.stale && wh.stale.wh === 0 && wh.nomme && Math.round(wh.nomme.cash) === 140 && Math.round(wh.nomme.wh) === 300, JSON.stringify([wh.stale && wh.stale.wh, wh.nomme && wh.nomme.cash]));
  t.check('si le gros absorbe l\'offre, la cause d\'une perte n\'est pas « surproduction » (matières importées à la place)', wh.abs && wh.abs.neg && !/surproduction/.test(wh.abs.why) && /matières importées/.test(wh.abs.why), JSON.stringify(wh.abs));
  t.check('aucune vente du tout : perte = coûts, avec une cause', wh.rien && wh.rien.neg && Math.round(wh.rien.cash) === -160 && wh.rien.why !== '' && wh.rien.wh === 0, JSON.stringify(wh.rien));
  // 6. produits vendus en gros (changement 3) : le verdict est comparé à un recalcul INDÉPENDANT depuis l'état du jeu (export S._xv, rayon ps.sold × prix, gros ps.b2bV, référencements S.bsh,
  // moins importations, salaires, entretien, transport) et au résultat avant impôt du jeu (S.fin) corrigé de ce qui n'est pas à l'usine (autres bâtiments, ventes de rayon).
  const REC = `(p) => { const W = window.WSE, S = W.S, f = window.B2.f, ps = S.prod[p], b = W.fac.book(f), F = S.fin, pr = W.prodPrice(p), sh = b.prodTot > 0.01 ? Math.min(1, b.mine / b.prodTot) : 1;
    let bsh = 0; Object.keys((S.bsh && S.bsh.L) || {}).forEach(k => { const l = S.bsh.L[k].ls[p]; if (l) bsh += l.q * l.px; });
    const ind = ((S._xv[p] || 0) + (ps.b2b > 0 ? ps.b2bV : 0) + bsh + (ps.sold || 0) * pr) * sh - (f.inImp || 0) - (f.wages || 0) - (f.upk || 0) - (f.transport || 0);
    const pre = F.revRetail + F.revExport + F.revTech + F.revBank - F.wages - F.upkeep - F.transport - F.adv - F.interest - F.imports; let oth = 0; T.bldgs().forEach(c => { if (c !== f) oth += (c.wages || 0) + (c.upk || 0) + (c.transport || 0); });
    const model = b.cs.cash + F.revRetail - (ps.sold || 0) * pr - oth - (F.imports - (f.inImp || 0));
    return { cs: { cash: b.cs.cash, neg: b.cs.neg, head: b.cs.head, why: b.cs.why, wh: b.cs.wh }, ind, pre, model, b2b: ps.b2b > 0 ? ps.b2bV : 0, tip: b.tip.t, cn: W.fac.carnet(f).replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' '), st: b.st }; }`;
  const mk = async pk => { const pgx = await L.newPage({ w: 1280, h: 720, wait: 600 }); await L.setup(pgx, { cash: 10e6 }); await L.inject(pgx); await pgx.addStyleTag({ content: '#modesel,#win,#endscr{display:none!important}' });
    await pgx.evaluate(p => { const W = window.WSE, S = W.S; S.unlockAll = true; const f = T.inP('f1'); T.inP('port'); T.inC('s1'); window.B2 = { f }; W.easyLaunch(f, p); f.wage = 2; for (let i = 0; i < 32; i++) { T.frz(); W.step(); } }, pk);
    const r = await pgx.evaluate(`(${REC})('${pk}')`); return { pgx, r }; };
  const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
  const { pgx: pg2, r: o } = await mk('bread');
  t.check('pain (vente en gros de ~17 000 $/j) : le verdict est « Gagne … » (avant : « Perd 14 669 $ /j » à tort), sans cause rouge', o.b2b > 10000 && !o.cs.neg && /^Gagne /.test(o.cs.head) && o.cs.why === '' && o.cs.wh > 10000, JSON.stringify(o.cs));
  t.check('pain : le résultat en cash = recalcul indépendant depuis l\'état du jeu (± 1 %) et même signe que le résultat net du jeu', near(o.cs.cash, o.ind, 0.01) && o.cs.cash > 0 && o.pre > 0, JSON.stringify({ cash: Math.round(o.cs.cash), ind: Math.round(o.ind), pre: Math.round(o.pre) }));
  t.check('pain : le résultat en cash colle au résultat avant impôt du jeu, corrigé des autres bâtiments (± 5 %)', near(o.model, o.pre, 0.05), JSON.stringify({ model: Math.round(o.model), pre: Math.round(o.pre) }));
  t.check('pain : le carnet affiche « Résultat en cash : Gagne » (plus de « Perd »)', /Résultat en cash : Gagne [\d\s  ]+ \$ \/j/.test(o.cn) && !/Résultat en cash : Perd/.test(o.cn), o.cn.slice(0, 160));
  await pg2.evaluate(async () => { const W = window.WSE; W.openBuilding(window.B2.f.x, window.B2.f.y); await new Promise(r => setTimeout(r, 900)); }); await pg2.waitForTimeout(300);
  const vv = await pg2.evaluate(() => { const k = document.querySelector('#bvit .kcv'); return { has: !!k, pos: !!k && !k.classList.contains('neg'), txt: k ? k.textContent.replace(/\s+/g, ' ') : '' }; });
  t.check('pain : la vue par défaut de l\'usine affiche le bloc « Gagne … en cash » (non rouge)', vv.has && vv.pos && /Gagne [\d\s  ]+ \$ \/j en cash/.test(vv.txt), vv.txt);
  const { pgx: pg3, r: o3 } = await mk('tshirt');
  t.check('T-shirts (surproduction + un peu de gros + export) : verdict « Perd » avec cause « surproduction … en gros » et export, égal au recalcul indépendant (± 1 %)', o3.cs.neg && near(o3.cs.cash, o3.ind, 0.01) && /^surproduction : tu fabriques [\d\s  ]+ \/j, la ville en demande [\d\s  ]+ \/j en magasin et [\d\s  ]+ \/j en gros/.test(o3.cs.why) && /étranger/.test(o3.cs.why) && o3.cs.wh > 500, JSON.stringify(o3.cs) + ' ind=' + Math.round(o3.ind));
  t.check('T-shirts : le résultat en cash colle au résultat avant impôt du jeu corrigé des autres bâtiments (± 5 %)', near(o3.model, o3.pre, 0.05), JSON.stringify({ model: Math.round(o3.model), pre: Math.round(o3.pre) }));
  t.check('T-shirts : le conseil et le carnet disent la même chose que le verdict (surproduction)', /produis plus qu'on ne te demande/.test(o3.tip) && /Résultat en cash : Perd [^.]*surproduction/.test(o3.cn), o3.tip + ' | ' + o3.cn.slice(0, 200));
  const { pgx: pg4, r: o4 } = await mk('utensils');
  t.check('Ustensiles (presque aucune vente en rayon, export) : verdict « Perd », égal au recalcul indépendant (± 1 %) et au résultat avant impôt du jeu corrigé (± 5 %)', o4.cs.neg && near(o4.cs.cash, o4.ind, 0.01) && near(o4.model, o4.pre, 0.05) && /n'en vendent que/.test(o4.cs.why), JSON.stringify({ cs: o4.cs, ind: Math.round(o4.ind), model: Math.round(o4.model), pre: Math.round(o4.pre) }));
  await pg2.context().close(); await pg3.context().close(); await pg4.context().close();
  t.check('aucune erreur de page', [pg, pg2, pg3, pg4].every(x => x.errs.length === 0), [pg, pg2, pg3, pg4].reduce((a, x) => a.concat(x.errs), []).slice(0, 2).join(' | '));
  await pg.context().close();
};
