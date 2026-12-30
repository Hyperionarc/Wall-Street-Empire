// Rivaux visibles (décision de Rémy : « TRANSPARENCE TOTALE ») : les fermes des rivaux et des producteurs locaux sont de vrais bâtiments de ferme posés sur la carte
// (cellule avec owner), ouvrables en lecture seule dans la fenêtre des fermes du joueur ; la chaîne de chaque rival (bâtiments, produits, fournisseurs, clients, stocks,
// BFR, trésorerie, dette) se lit dans Menu > Concurrents ; on achète à une ferme rivale (fournisseur nommé, payé comptant) ; ses usines fournissent tes magasins ;
// sauvegarde et rechargement intacts, ancienne sauvegarde (parcelles peintes S.npcFarm) migrée sans rien perdre ; 0 erreur de page.
// Captures (deviceScaleFactor 2) si WSE_SHOTS est défini : ferme rivale sur la carte, sa fenêtre, la chaîne d'un rival, la carte fournisseur d'un rival dans un magasin.
exports.name = 'Rivaux visibles : vraies fermes rivales, lecture seule, chaîne, achat';
const OUT = process.env.WSE_SHOTS || '';
exports.run = async (t, L) => {
  if (OUT) require('fs').mkdirSync(OUT, { recursive: true });
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: OUT ? 2 : 1 });
  const shot = async (pg, n) => { if (OUT) await pg.screenshot({ path: OUT + '/rivaux_' + n + '.jpg', type: 'jpeg', quality: 70 }); };
  const pg = await L.newPage({ ctx, wait: 900 }); await L.setup(pg, { cash: 5e8 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  // ---- 1. Après N jours, le rival agriculteur possède de vrais bâtiments de ferme
  const a = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N; const n0 = window.T.owned().length; for (let d = 0; d < 130; d++) W.step();
    const r = S.rivals.find(x => x.caste === 'agriculteur'), fs = W.rvis.of(r.id), c = fs[0]; if (!c) return { n: 0 };
    let parts = 0; for (let i = 0; i < N * N; i++) { const q = S.grid[i]; if (q && q.t === 'part' && q.ai === c.y * N + c.x) parts++; }
    const mine = W.rvis.mine().some(q => q.owner && q.owner !== 'me');
    return { n: fs.length, rid: r.id, name: r.name, t: c.t, x: c.x, y: c.y, w: c.w, h: c.h, owner: c.owner, on: c.ownerName, parts, out: c.out, mine, own0: n0, own1: window.T.owned().length, painted: Object.keys(S.npcFarm || {}).length, all: W.rvis.all().length, lab: W.mapLabel(c.x, c.y) }; });
  t.check('après 130 jours, le rival agriculteur possède de vrais bâtiments de ferme (cellule avec owner, emprise, cases annexes)', a.n >= 1 && a.owner === a.rid && /^f/.test(a.t) && a.parts === a.w * a.h - 1 && a.on === a.name, JSON.stringify({ n: a.n, t: a.t, w: a.w, h: a.h, owner: a.owner, parts: a.parts, all: a.all }));
  t.check('les fermes rivales ne sont pas à toi (ni dans tes bâtiments, ni dans ta production)', !a.mine && a.own0 === a.own1, `tes bâtiments ${a.own0} → ${a.own1}`);
  t.check('plus de champs peints sans bâtiment pour les nouvelles fermes ; production réelle', a.painted === 0 && a.out > 0, `parcelles peintes ${a.painted}, récolte ${Math.round(a.out)} u/j`);
  t.check('survol : propriétaire, type, activité en une ligne', a.lab && /^Ferme de .+ · Rival IA$/.test(a.lab.t) && /ha · [\d,]+ u\/j/.test(a.lab.s) && a.lab.open, JSON.stringify(a.lab));
  if (!a.n) return;
  // élevage d'un producteur local (lait) : vrai bâtiment fcattle, sur une prairie libre, propriétaire « Producteur local », production réelle
  const lv = await pg.evaluate(() => { const W = window.WSE, c = W.rvis.live('milk'); if (!c) return { ok: false }; W.rvis.step(); return { ok: true, x: c.x, y: c.y, t: c.t, owner: c.owner, w: c.w, h: c.h, out: c.out, lab: W.mapLabel(c.x, c.y), dep: !!W.S.dep[c.y * W.N + c.x] }; });
  t.check('éleveur local : vrai élevage (fcattle) avec propriétaire, sur une prairie libre, production réelle', lv.ok && lv.t === 'fcattle' && lv.owner === 'lc:milk' && !lv.dep && lv.out > 0 && /· Producteur local$/.test(lv.lab.t), JSON.stringify(lv));
  if (OUT && lv.ok) { await pg.evaluate(p => { window.WSE.centerOn(p.x + 1, p.y + 1); }, lv); await pg.waitForTimeout(700); await shot(pg, '6_elevage'); }
  await pg.evaluate(p => { window.WSE.centerOn(p.x + 1, p.y + 1); }, a); await pg.waitForTimeout(700); await shot(pg, '1_carte');
  // ---- 2. Ouvrir : même fenêtre que les fermes du joueur, lecture seule
  await pg.evaluate(p => window.WSE.rvis.open(p.x, p.y), a); await pg.waitForTimeout(700);
  const o = await pg.evaluate(p => { const W = window.WSE, bv = document.getElementById('bview'), txt = bv.innerText, S = W.S, c0 = S.grid[p.y * W.N + p.x];
    const vis = [...bv.querySelectorAll('.btabs button')].filter(x => x.offsetParent).map(x => x.dataset.act);
    const forb = ['fgrow', 'bull', 'crew+', 'qual', 'eff', 'irr'].filter(k => bv.querySelector(`[data-act="${k}"]`)); W.bAct('bull'); W.bAct('crew+');
    const c1 = S.grid[p.y * W.N + p.x];
    return { open: !bv.hidden, ro: bv.classList.contains('rvro'), name: document.getElementById('bname').textContent, sub: document.getElementById('bsub').textContent, txt: txt.slice(0, 900), vis, forb, still: c1 === c0 && c1.crew === c0.crew && (c1.crew || 1) === 1, scene: W.scene && W.scene.kind }; }, a);
  t.check('« Ouvrir » : la fenêtre des fermes (scène avec employés, indicateurs, ligne de production) ; en-tête « Ferme de X · Rival IA »', o.open && o.ro && o.name.indexOf(a.name.toUpperCase()) >= 0 && /Ferme de .+ · Rival IA · lecture seule/.test(o.sub) && /PRODUCTION/i.test(o.txt) && /EFFECTIF/i.test(o.txt) && /INTRANTS/i.test(o.txt) && /SORTIES/i.test(o.txt), o.name + ' | ' + o.sub);
  t.check('lecture seule : aucun levier de gestion (agrandir, démolir, effectif, qualité) ni onglet de gestion ; une action forcée est sans effet', !o.forb.length && o.vis.every(x => x === 'tab:int') && o.still, `leviers ${o.forb.join(',') || 'aucun'} · onglets ${o.vis.join(',')}`);
  t.check('propriétaire et chaîne lisibles dans la fenêtre (amont, aval, acheter, voir sa chaîne)', /Propriétaire : /.test(o.txt) && /Amont/.test(o.txt) && /Aval/.test(o.txt) && /Acheter sa récolte/.test(o.txt) && /Voir sa chaîne/.test(o.txt), o.txt.replace(/\s+/g, ' ').slice(0, 200));
  await shot(pg, '2_ferme');
  // ---- 3. Chaîne du rival (usine construite par sa décision habituelle) : bâtiments, produits, fournisseurs, clients, stocks, BFR, trésorerie, dette
  const ch = await pg.evaluate(p => { const W = window.WSE, S = W.S, r = S.rivals.find(x => x.id === p.rid), d0 = S.day; W.closeBuilding();
    S.day = 600; r.cash = Math.max(r.cash, 40e6); r.vs = { basic: 900, std: 300, lux: 20, estate: 0 }; r.pf = Math.max(r.pf || 0, 5000); W.riv.fab.decide(r); S.day = d0;
    for (let i = 0; i < 3; i++) W.step(); const f = (r.fab || [])[0];
    return { fab: f ? { pk: f.pk, cls: f.cls, x: f.x, y: f.y } : null, html: W.rvis.chain(r.id) }; }, a);
  const H = ch.html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  t.check('chaîne du rival : ses bâtiments (fermes, usines, immeubles) localisables (Voir / Ouvrir)', /Ferme de/.test(H) && (!ch.fab || /Usine/.test(H)) && (ch.html.match(/data-rvfab=/g) || []).length >= 1 + (ch.fab ? 1 : 0) && /data-rvopen=/.test(ch.html), H.slice(0, 220));
  t.check('chaîne du rival : produits (prix, qualité, marque, ventes/j), fournisseurs, clients, stocks, BFR, trésorerie, dette', /Produit Prix Qualité Marque Ventes\/j/.test(H) && /Fournisseurs/.test(H) && /Clients/.test(H) && /Stocks/.test(H) && /BFR/.test(H) && /Trésorerie/.test(H) && /Dette/.test(H), H.slice(H.indexOf('Produits'), H.indexOf('Produits') + 260));
  // par le menu : Concurrents, clic sur « Chaîne et production », « Voir » centre la carte
  const ui = await pg.evaluate(async p => { const W = window.WSE; W.setPanel(true); W.setPtab('rivals'); W.updateHUD && W.updateHUD(); await new Promise(r => setTimeout(r, 200));
    const bt = document.querySelector(`#rivals [data-rvch="${p.rid}"]`); if (!bt) return { bt: false }; bt.click(); await new Promise(r => setTimeout(r, 250));
    const card = document.querySelector(`#rivals [data-riv="${p.rid}"]`); if (card && card.scrollIntoView) card.scrollIntoView({ block: 'start' });
    const sec = card ? card.querySelector('.rvch.open') : null, v = sec && sec.querySelector('[data-rvfab]'), cam0 = JSON.stringify(W.rvis.cam()); if (v) v.click(); await new Promise(r => setTimeout(r, 100));
    return { bt: true, open: !!sec, txt: sec ? sec.innerText.slice(0, 300) : '', moved: JSON.stringify(W.rvis.cam()) !== cam0 }; }, a);
  t.check('Menu > Concurrents : « Chaîne et production » s\'ouvre dans la fiche du rival (sans pop-up) ; « Voir » centre la carte', ui.bt && ui.open && ui.moved, JSON.stringify({ bt: ui.bt, open: ui.open, moved: ui.moved }) + ' ' + (ui.txt || '').replace(/\s+/g, ' ').slice(0, 160));
  await pg.waitForTimeout(300); await shot(pg, '3_chaine');
  await pg.evaluate(() => { window.WSE.setPanel(false); });
  // ---- 4. Acheter à la ferme rivale : fournisseur nommé (prix, qualité, capacité), livré, payé comptant au rival
  const buy = await pg.evaluate(p => { const W = window.WSE, S = W.S, T = window.T, g = W.TYPES[p.t].ext, r = S.rivals.find(x => x.id === p.rid);
    const rec = Object.keys(W.RECIPES).find(k => W.RECIPES[k].in && W.RECIPES[k].in[g] && (W.RECIPES[k].lvl || 1) <= 1); if (!rec) return { rec: null, g };
    const f = T.inP('f1'); if (!f) return { rec, f: false }; f.prod = rec; f.src = {}; const c0 = r.cash, cash0 = S.cash;
    const sup = W.rvis.sups(g).find(s => s.rf === p.rid), cards = W.rvis.cards(f.x, f.y, g).filter(x => x.type === 'riv').map(x => ({ id: x.id, name: x.name, px: x.o.unit, q: x.o.q, cap: x.rv && x.rv.cap }));
    W.rvis.buyHere(S.grid[p.y * W.N + p.x]); const src = f.src[g]; let got = 0, paid = 0;
    for (let i = 0; i < 4; i++) { T.frz(); W.step(); got += (f._supT || {})[g + ':rf:' + p.rid] || 0; }
    paid = r.cash - c0; const M = (S._rvfM || {})[p.rid];
    return { rec, g, src, sup: sup ? { pf: sup.pf, q: sup.q, cf: sup.cf } : null, cards, got, paid, mv: M ? M.v : 0, me: (W.S.grid[p.y * W.N + p.x]._rv || {}).me || 0, fx: f.x, fy: f.y }; }, a);
  t.check('la ferme rivale apparaît comme fournisseur dans les cartes fournisseurs (prix, qualité, capacité disponible)', buy.cards && buy.cards.length >= 1 && buy.cards[0].px > 0 && buy.cards[0].q > 0 && buy.cards[0].cap > 0 && /Fermes de/.test(buy.cards[0].name), JSON.stringify(buy.cards || buy).slice(0, 220));
  t.check('acheter ici : ton usine s\'approvisionne à la ferme rivale, livrée, payée comptant au rival', buy.src === 'co:rf:' + a.rid && buy.got > 1 && buy.paid > 0 && buy.mv > 0 && buy.me > 0, `${buy.rec} · ${Math.round(buy.got)} u livrées en 4 jours · rival payé ${Math.round(buy.paid)} $ · part de sa récolte chez toi ${(buy.me || 0).toFixed(0)} u/j`);
  // ---- 5. Usine rivale : ouvrable en lecture seule ; fournisseur des magasins du joueur
  if (ch.fab && ch.fab.x != null) {
    const fo = await pg.evaluate(p => { const W = window.WSE; W.rvis.open(p.fab.x, p.fab.y); const bv = document.getElementById('bview'); return { open: !bv.hidden, ro: bv.classList.contains('rvro'), name: document.getElementById('bname').textContent, txt: bv.innerText, lab: W.mapLabel(p.fab.x, p.fab.y) }; }, ch);
    t.check('usine du rival : survol « Usine de X · Rival IA », ouverture en lecture seule (intrants, produit, clients)', fo.open && fo.ro && /^USINE DE /.test(fo.name) && /INTRANTS/i.test(fo.txt) && /Clients/.test(fo.txt) && /^Usine de .+ · Rival IA$/.test(fo.lab.t), fo.name + ' | ' + fo.lab.t + ' | ' + fo.lab.s + ' | ' + fo.ro + ' ' + fo.txt.replace(/\s+/g, ' ').slice(0, 300));
    await pg.waitForTimeout(500); await shot(pg, '5_usine');
    const sh = await pg.evaluate(p => { const W = window.WSE, S = W.S, T = window.T; W.closeBuilding(); const cls = p.fab.cls, key = { basic: 's1', std: 's2', lux: 's4' }[cls] || 's1'; const s = T.inC(key); if (!s) return { s: false };
      const cards = W.rvis.cards(s.x, s.y, cls).filter(x => x.type === 'riv'); W.centerOn(s.x, s.y); W.openBuilding(s.x, s.y); W.rvis.openSup(s.x, s.y, cls);
      const sv = document.getElementById('supview'); const sel = sv.querySelector('[data-sf="type"]'); if (sel) { sel.value = 'riv'; sel.dispatchEvent(new Event('change', { bubbles: true })); }
      return { s: true, cls, cards: cards.map(x => x.name + ' ' + x.o.unit.toFixed(2) + ' Q' + x.o.q), txt: sv.innerText, vis: !sv.hidden }; }, ch);
    t.check('les usines du rival apparaissent comme fournisseur dans la fiche d\'un de tes magasins (prix, qualité, capacité)', sh.s && sh.cards.length >= 1 && sh.vis && /Usines de/.test(sh.txt) && /Capacité/.test(sh.txt), (sh.cards || []).join(' · ') + ' | ' + (sh.txt || '').replace(/\s+/g, ' ').slice(0, 600));
    await pg.waitForTimeout(400); await shot(pg, '4_fournisseur');
    await pg.evaluate(() => { document.getElementById('supview').hidden = true; window.WSE.closeBuilding(); });
  } else t.check('le rival agriculteur a construit une usine (décision fabPlan habituelle)', false, 'aucune usine');
  // ---- 6. Sauvegarde / rechargement : fermes rivales intactes, aucune ne devient à toi
  const sv = await pg.evaluate(() => { const W = window.WSE, S = W.S; W.save(); const d = JSON.parse(localStorage.getItem('wse-city-v8')); return { rvb: (d.rvb || []).length, all: W.rvis.all().map(c => [c.x, c.y, c.t, c.w, c.h, c.owner].join(',')).sort(), own: window.T.owned().length }; });
  await pg.reload(); await pg.waitForTimeout(1200); await L.inject(pg); await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  const rl = await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); return { all: W.rvis.all().map(c => [c.x, c.y, c.t, c.w, c.h, c.owner].join(',')).sort(), own: window.T.owned().length, nm: W.rvis.all().map(c => c.ownerName) }; });
  t.check('sauvegarde (champ facultatif rvb) et rechargement : mêmes fermes rivales, mêmes propriétaires, tes bâtiments inchangés', sv.rvb === sv.all.length && JSON.stringify(rl.all) === JSON.stringify(sv.all) && rl.own === sv.own && rl.nm.every(Boolean), `${sv.rvb} fermes rivales, tes bâtiments ${sv.own} → ${rl.own}`);
  // ---- 7. Ancienne sauvegarde : parcelles peintes S.npcFarm, sans rvb : rechargée intacte, parcelles migrées en vraies fermes ou gardées peintes, rien de perdu
  const old = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N; W.save(); const d = JSON.parse(localStorage.getItem('wse-city-v8')); delete d.rvb; const nf = {}; let n = 0;
    const r = S.rivals.find(x => x.caste === 'agriculteur'), free = i => { const q = d.g[i]; return !q && !(S.grid[i]) && W.ZONE[i] === 0; };
    for (let i = 0; i < N * N && n < 12; i++) { const dd = S.dep[i]; if (!dd || dd.k !== 'corn' || !free(i)) continue; const x = window.WSE.iX(i), y = window.WSE.iY(i); let ok = true; for (let v = 0; v < 4 && ok; v++) for (let u = 0; u < 3; u++) { const j = (y + v) * N + x + u; if (x + u >= window.WSE.GX1 || y + v >= N || !free(j) || !S.dep[j] || S.dep[j].k !== 'corn') { ok = false; break; } } if (!ok) continue;
      for (let v = 0; v < 4; v++) for (let u = 0; u < 3; u++) { nf[(y + v) * N + x + u] = { o: r.name, g: 'corn' }; n++; } }
    d.npcFarm = nf; localStorage.setItem('wse-city-v8', JSON.stringify(d)); W.setSpeed(0); Storage.prototype.setItem = function () {}; /* la page qui part ne réécrit plus la sauvegarde */ return { n, own: window.T.owned().length, all: W.rvis.all().length }; });
  await pg.reload(); await pg.waitForTimeout(1200); await L.inject(pg);
  const mg = await pg.evaluate(() => { const W = window.WSE, S = W.S; W.setSpeed(0); const fs = W.rvis.all(), painted = Object.keys(S.npcFarm || {}).length; let cells = 0; fs.forEach(c => { if (c.t === 'fcorn') cells += c.w * c.h; });
    for (let i = 0; i < 3; i++) W.step(); return { all: fs.length, corn: fs.filter(c => c.t === 'fcorn').length, cells, painted, own: window.T.owned().length, nan: window.T.scan().length }; });
  t.check('ancienne sauvegarde (parcelles peintes, sans rvb) : rechargée intacte, parcelles devenues de vraies fermes, rien de perdu', old.n === 12 && mg.corn >= 1 && mg.cells + mg.painted >= old.n && mg.own === old.own && mg.nan === 0, `${old.n} parcelles → ${mg.corn} ferme(s) de maïs (${mg.cells} cases) + ${mg.painted} parcelles peintes ; tes bâtiments ${old.own} → ${mg.own}`);
  // ---- 8. Partie en marche (vitesse 3) : les rivaux bâtissent, aucune erreur
  await pg.evaluate(() => { const W = window.WSE; W.S.noEv = true; W.setSpeed(3); }); await pg.waitForTimeout(4000); await pg.evaluate(() => window.WSE.setSpeed(0));
  t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' | '));
  await ctx.close();
};
