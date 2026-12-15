// Cycle 1 de la boucle gameplay (cible n°3) : UNE consigne visible au départ d'un Round (« Prochaine étape », ligne du HUD), déduite de l'état réel,
// et la même dans l'aide « ? » et le conseiller du menu (plus de quatre conseils qui se contredisent). Affichage seulement : aucune règle d'économie.
exports.name = 'Prochaine étape : une consigne unique et cohérente (cycle 1)';

const OLD = /Prochaine mission|Phase \d\/4|Commence par un petit marché|Prochain jalon|Clique sur le Mall central/;   // les pistes qui se contredisaient dans l'ancienne aide

exports.run = async (t, L) => {
  const pg = await L.newPage({ w: 1280, h: 720, wait: 1200 });
  // départ réel d'un Round : écran Nouvelle partie > Round > caste industriel
  await pg.click('[data-mode="round"]'); await pg.waitForTimeout(400);
  await pg.click('[data-cview="industriel"]'); await pg.click('[data-caste="industriel"]'); await pg.waitForTimeout(800);
  await L.inject(pg);
  await pg.evaluate(() => { const W = window.WSE, S = W.S; S.unlockAll = true; S.noEv = true; W.setSpeed(0); });
  await pg.waitForTimeout(700);
  // 1. départ : ligne visible, bandeau toujours masqué, texte = première boutique
  const a = await pg.evaluate(() => { const n = document.getElementById('nextstep'), r = n.getBoundingClientRect(), o = document.getElementById('objbar'), ns = window.WSE.nextStep();
    return { vis: !n.hidden && r.width > 50 && r.height > 10, top: r.top, left: r.left, txt: n.textContent.replace(/\s+/g, ' '), obj: o.getBoundingClientRect().width > 0 && getComputedStyle(o).display !== 'none', mode: window.WSE.S.mode.k, id: ns && ns.id, nst: ns && ns.t }; });
  t.check('Round au départ : la ligne « Prochaine étape » est visible en haut à gauche (écran) alors que le bandeau d\'objectifs reste masqué', a.mode === 'round' && a.vis && a.top < 90 && a.left < 500 && /Prochaine étape/.test(a.txt), JSON.stringify(a));
  t.check('aucun établissement : la consigne est « Construis ta première boutique » (une action, texte court en français simple)', a.id === 'first' && /première boutique/.test(a.nst) && /famille « Magasins »/.test(a.nst) && a.nst.length < 130, a.nst);
  // 2. aide « ? » : la même consigne, une seule, sans les pistes d'avant
  await pg.click('#helpBtn'); await pg.waitForTimeout(400);
  const h = await pg.evaluate(() => { const p = document.getElementById('helpp'); return { txt: p.innerText.replace(/\s+/g, ' '), n: p.querySelectorAll('.hpn').length, ns: window.WSE.nextStep().t }; });
  t.check('aide « ? » : un seul bloc « Prochaine étape » avec exactement la consigne de la ligne du HUD', h.n === 1 && h.txt.indexOf(h.ns) >= 0 && h.txt.split(h.ns).length === 2, h.txt.slice(0, 240));
  t.check('aide « ? » : plus de pistes qui se contredisent (jalon du conseiller, « prochaine mission », « commence par un petit marché », « clique le Mall »)', !OLD.test(h.txt), h.txt.slice(0, 260));
  await pg.click('#helpp [data-xclose]'); await pg.waitForTimeout(200);
  // 3. matrice des règles, sur l'état réel du jeu
  const R = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, T = window.T, out = {}, one = () => { const n = W.nextStep(); return n ? { id: n.id, t: n.t, tip: W.advisorTips()[0] } : null; };
    const sh = T.inC('s1'); out.shop = one();
    sh.limit = 'noshelf'; out.noshelf = one(); sh.limit = 'stock'; out.nostock = one(); sh.limit = undefined;
    sh._imp = 1; out.shopImp = one();
    const f = T.inP('f1'); T.inP('port'); out.empty = one();
    W.easyLaunch(f, 'handtools'); f.wage = 2; for (let i = 0; i < 8; i++) { T.frz(); W.step(); } out.unsold = one();
    { const b = W.fac.book(f), s0 = b.sold, cs0 = b.cs; b.sold = 2; out.few = one(); b.sold = s0; b.cs = Object.assign({}, cs0, { neg: false }); out.rich = one(); b.cs = cs0; }   // cycle 1, changement 3 : « très peu » si ses magasins en vendent un peu ; plus de « sans débouché » si l'usine gagne
    S.cash = 800; out.block = one(); S.cash = 10e6;
    return out;
  });
  t.check('règle 1 : après la première boutique, la consigne n\'est plus « première boutique » (jalon du conseiller)', R.shop && R.shop.id !== 'first' && R.shop.id !== 'empty', JSON.stringify(R.shop));
  t.check('règle 4 : un magasin sans rien en rayon → « Remplis les rayons de ton magasin »', R.noshelf && R.noshelf.id === 'shelf' && /Remplis les rayons/.test(R.noshelf.t), R.noshelf && R.noshelf.t);
  t.check('règle 4 : un magasin en rupture → « Import par le port »', R.nostock && R.nostock.id === 'stock' && /Import par le port/.test(R.nostock.t), R.nostock && R.nostock.t);
  t.check('règle 3 : une usine sans produit → « Ouvre ton usine et choisis ce qu\'elle fabrique »', R.empty && R.empty.id === 'empty' && /choisis ce qu'elle fabrique/.test(R.empty.t), R.empty && R.empty.t);
  t.check('règle 4 : usine d\'outillage sans magasin qui le vend → consigne nommée « Outillage à main » (au lieu de « ouvre un commerce de plus »)', R.unsold && R.unsold.id === 'unsold' && /Outillage à main/.test(R.unsold.t) && !/commerce de plus/.test(R.unsold.t), R.unsold && R.unsold.t);
  t.check('règle 4 : si les magasins en vendent très peu (2 /j), la consigne dit « très peu » et non « Aucun de tes magasins »', R.few && R.few.id === 'unsold' && /[Tt]rès peu/.test(R.few.t) && !/^Aucun/.test(R.few.t) && /Outillage à main/.test(R.few.t), R.few && R.few.t);
  t.check('règle 4 : une usine dont le verdict en cash est positif (vente en gros comprise) n\'est plus signalée « sans débouché »', R.rich && R.rich.id !== 'unsold', JSON.stringify(R.rich));
  t.check('règle 0 : plus d\'argent → blocage prioritaire (« Plus d\'argent », emprunte)', R.block && R.block.id === 'block' && /Plus d'argent/.test(R.block.t), R.block && R.block.t);
  t.check('le conseiller du menu Empire commence par la même consigne dans tous ces états (aucune contradiction)', ['shop', 'noshelf', 'nostock', 'empty', 'unsold', 'block'].every(k => R[k] && R[k].tip === R[k].t), JSON.stringify(['shop', 'noshelf', 'nostock', 'empty', 'unsold', 'block'].map(k => R[k] && R[k].tip === R[k].t)));
  // 5. masquage : la croix cache la ligne (choix mémorisé), la consigne reste dans « ? »
  await pg.evaluate(() => { window.WSE.S.cash = 10e6; });
  await pg.waitForTimeout(600);
  const v0 = await pg.evaluate(() => !document.getElementById('nextstep').hidden);
  await pg.click('#nsX'); await pg.waitForTimeout(500);
  const v1 = await pg.evaluate(() => ({ hid: document.getElementById('nextstep').hidden, ls: (() => { try { return localStorage.getItem('wse-nsoff'); } catch (e) { return 'x'; } })() }));
  await pg.click('#helpBtn'); await pg.waitForTimeout(400);
  const v2 = await pg.evaluate(() => document.getElementById('helpp').querySelectorAll('.hpn').length);
  t.check('la croix masque la ligne (choix mémorisé) et l\'aide « ? » garde la consigne', v0 === true && v1.hid === true && v1.ls === '1' && v2 === 1, JSON.stringify([v0, v1, v2]));
  await pg.click('#helpp [data-xclose]');
  t.check('aucune erreur de page (départ Round)', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | '));
  await pg.context().close();

  // 6. au-delà de 10 minutes de jeu la ligne disparaît (l'aide reste) ; en scénario 1 la consigne est l'étape du tutoriel
  const pg2 = await L.newPage({ w: 1280, h: 720, wait: 1200 });
  await pg2.click('[data-mode="round"]'); await pg2.waitForTimeout(400);
  await pg2.click('[data-cview="industriel"]'); await pg2.click('[data-caste="industriel"]'); await pg2.waitForTimeout(800);
  await pg2.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.S.noEv = true; });
  await pg2.waitForTimeout(600);
  const m0 = await pg2.evaluate(() => !document.getElementById('nextstep').hidden);
  // règle 5 : une boutique qui importe déjà, jour 120, trésorerie > 50 % de la valeur : « ta trésorerie dort » + un investissement chiffré
  await pg2.evaluate(() => { window.WSE.S.unlockAll = true; });
  await L.inject(pg2);
  const D = await pg2.evaluate(() => { const W = window.WSE, S = W.S, T = window.T, sh = T.inC('s1'); sh._imp = 1; S.cash = 10e6; S.day = 120; T.frz(); W.step(); const n = W.nextStep(); return n ? { id: n.id, t: n.t, ratio: +(S.cash / Math.max(1, S.stats.worth)).toFixed(2) } : null; });
  t.check('règle 5 : trésorerie qui dort (jour ≥ 90, > 50 % de la valeur) : « ta trésorerie dort » + un investissement chiffré (coût)', !!D && D.id === 'cash' && /dort/.test(D.t) && /Coût : [\d\s  ]+ \$/.test(D.t) && !/\)[^()]*\([^()]*\)\s*\(/.test(D.t) && !/\)\s*\(/.test(D.t) && !/\d sur 3/.test(D.t), JSON.stringify(D));
  await pg2.evaluate(() => { const W = window.WSE; W.S.day = 900; });   // 900 jours × 750 ms = 11,25 min à vitesse normale
  await pg2.waitForTimeout(800);
  const m1 = await pg2.evaluate(() => ({ hid: document.getElementById('nextstep').hidden, ns: window.WSE.nextStep() && window.WSE.nextStep().t }));
  t.check('la ligne est affichée pendant les 10 premières minutes de jeu, puis disparaît (la consigne reste disponible via « ? »)', m0 === true && m1.hid === true && !!m1.ns, JSON.stringify([m0, m1]));
  await pg2.context().close();
  const pg3 = await L.newPage({ w: 1280, h: 720, wait: 1200 });
  await pg3.evaluate(() => { document.getElementById('modesel').hidden = false; });
  await pg3.click('[data-mode="s1"]').catch(() => {}); await pg3.waitForTimeout(500);
  await pg3.click('[data-cview="industriel"]').catch(() => {}); await pg3.click('[data-caste="industriel"]').catch(() => {}); await pg3.waitForTimeout(800);
  const s1 = await pg3.evaluate(() => { const W = window.WSE; W.setSpeed(0); const n = W.nextStep(), b = document.getElementById('nextstep'); return { mode: W.S.mode && W.S.mode.k, id: n && n.id, t: n && n.t, shown: !b.hidden }; });
  t.check('scénario 1 : la consigne est l\'étape 1/5 du tutoriel (même texte que l\'aide), affichée', s1.mode === 's1' && s1.id === 'tuto' && /^Étape 1\/5 : Pose un Petit marché/.test(s1.t) && s1.shown, JSON.stringify(s1));
  t.check('aucune erreur de page (scénario 1)', pg3.errs.length === 0, pg3.errs.slice(0, 2).join(' | '));
  await pg3.context().close();
};
