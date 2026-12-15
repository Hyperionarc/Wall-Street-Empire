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
  t.check('usine déficitaire : résultat en cash négatif (« Perd … /j ») avec une cause chiffrée (export, aucun magasin, importations)', !!m.cs && m.cs.neg && /^Perd /.test(m.cs.head) && /export à \d+ % du prix/.test(m.cs.why) && /aucun magasin ne le vend|n'en vendent que/.test(m.cs.why), JSON.stringify(m.cs));
  const q = m.cs ? m.cs.cash / m.net : NaN;
  t.check('le résultat en cash de l\'usine est du même signe et de l\'ordre du résultat net du jeu (0,7 à 1,3 ×), pas de la marge interne (c.profit)', m.net < 0 && q > 0.7 && q < 1.3 && m.cs.cash < 3 * m.profit, JSON.stringify({ cash: m.cs && Math.round(m.cs.cash), net: Math.round(m.net), profit: Math.round(m.profit) }));
  t.check('le conseil du bureau ne dit plus « rien à changer » quand l\'usine perd de l\'argent', !/Rien à changer/.test(m.tip), m.tip);
  // 2. vue par défaut de l'usine : bloc rouge + marge unitaire non verte
  await pg.evaluate(async () => { const { W, f } = window.B; W.openBuilding(f.x, f.y); await new Promise(r => setTimeout(r, 1000)); });
  await pg.waitForTimeout(400);
  const v = await pg.evaluate(() => { const k = document.querySelector('#bvit .kcv'), col = k ? getComputedStyle(k.querySelector('b')).color : '', mg = [...document.querySelectorAll('#bvit .kr')].find(r => /Marge nette/i.test(r.textContent)), mgc = mg ? getComputedStyle(mg.querySelector('b')).color : '';
    return { has: !!k, neg: !!(k && k.classList.contains('neg')), txt: k ? k.textContent.replace(/\s+/g, ' ') : '', col, mgc, all: (document.getElementById('bvit').textContent || '').replace(/\s+/g, ' ') }; });
  const rgb = c => (c.match(/\d+/g) || []).map(Number), [r, g, b] = rgb(v.col), [mr, mg2, mb] = rgb(v.mgc);
  t.check('vue par défaut de l\'usine : bloc « Perd X $ /j en cash » rouge avec la cause', v.has && v.neg && /Perd [\d\s  ]+ \$ \/j en cash/.test(v.txt) && /export/.test(v.txt) && r > 200 && r > g + 60 && r > b + 40, v.col + ' · ' + v.txt);
  t.check('la ligne « Marge nette » (valeur interne) n\'est plus verte quand l\'usine perd de l\'argent', /Marge nette/i.test(v.all) && !(mg2 > mr && mg2 > mb), v.mgc);
  t.check('vue par défaut : « Ventes / demande » et « jours de ventes » toujours présents', /Ventes \/ demande/i.test(v.all) && /jours de ventes/i.test(v.all), v.all.slice(0, 160));
  // 3. carnet de commandes
  const cn = await pg.evaluate(() => { const { W, f } = window.B; return W.fac.carnet(f).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '); });
  t.check('carnet de commandes : « Résultat en cash : Perd … /j » en tête, avec la cause', /Résultat en cash : Perd [\d\s  ]+ \$ \/j/.test(cn) && /matières importées/.test(cn) && /Écart/.test(cn), cn.slice(0, 220));
  // 4. Mes établissements
  await pg.evaluate(() => { window.WSE.closeBuilding(); window.WSE.vn.go('myb'); }); await pg.waitForTimeout(600);
  const e = await pg.evaluate(() => { const rows = [...document.querySelectorAll('#vnMyb .myr')].map(r => ({ t: r.textContent.replace(/\s+/g, ' '), bad: !!r.querySelector('small.bad.cash'), v: r.querySelector('.v').textContent, neg: r.querySelector('.v').classList.contains('neg') })), note = (document.querySelector('#vnMyb .note') || {}).textContent || '', f = window.B.f;
    return { rows, note, cash: window.WSE.fac.book(f).cs.cash * 30 }; });
  const fr = e.rows.find(r => /Outillage/.test(r.t));
  t.check('« Mes établissements » : la ligne de l\'usine donne le verdict rouge (« Perd … /j : export … ») et le résultat mensuel en cash', !!fr && fr.bad && fr.neg && /Perd [\d\s  ]+ \$ \/j : export/.test(fr.t) && /en cash/.test(fr.v), fr ? fr.t.slice(0, 200) : 'ligne absente');
  const num = x => parseInt(x.replace(/[^\d−-]/g, '').replace('−', '-'), 10), shown = fr ? Math.abs(num(fr.v.replace(/\/.*$/, '').trim())) : 0;
  t.check('le montant mensuel affiché pour l\'usine = résultat en cash × 30 (à l\'arrondi près)', Math.abs(shown - Math.abs(e.cash)) <= 31, shown + ' vs ' + Math.round(e.cash));
  t.check('le total des établissements précise que les usines sont comptées en cash', /usines : en cash/.test(e.note), e.note.slice(0, 120));
  // 5. usine rentable : pas de verdict rouge (calcul direct sur des chiffres connus)
  const pr = await pg.evaluate(() => { const { W, f } = window.B, base = { isP: true, ready: true, prodTot: 100, mine: 100, price: 10, xRev: 0, sold: 80, exp: 0, dem: 100, xPct: null };
    const saved = [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport]; f.days = 5; f.profit = 1; f.inImp = 100; f.wages = 50; f.upk = 10; f.transport = 0;
    const win = W.fac.cash(f, base), shared = W.fac.cash(f, Object.assign({}, base, { mine: 50 })), unready = W.fac.cash(f, Object.assign({}, base, { ready: false })), comp = W.fac.cash(f, Object.assign({}, base, { isP: false }));
    [f.days, f.profit, f.inImp, f.wages, f.upk, f.transport] = saved; return { win, shared, unready, comp }; });
  t.check('usine rentable (800 $ de ventes - 160 $ de coûts) : « Gagne 640 $ /j », pas rouge, sans cause', pr.win && !pr.win.neg && pr.win.head === 'Gagne 640 $ /j' && pr.win.why === '', JSON.stringify(pr.win));
  t.check('deux usines du même produit : la part de ventes suit la part de production (50 % : 400 - 160 = 240)', pr.shared && Math.round(pr.shared.cash) === 240, JSON.stringify(pr.shared));
  t.check('pas de verdict avant le premier jour simulé ni pour un composant (produits finis seulement)', pr.unready === null && pr.comp === null, JSON.stringify([pr.unready, pr.comp]));
  t.check('aucune erreur de page', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | '));
  await pg.context().close();
};
