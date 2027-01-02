// Retours de Rémy du 2 janvier : « je clique sur achats et ça ne fait rien », « vue du dessus ce n'est pas la vraie vue 2D », « l'humain doit comprendre tout de suite ».
exports.name = 'Usine et magasin : boutons qui font ce qu\'ils disent';
exports.run = async (t, L) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  for (const [P, w, h] of [['ordinateur', 1440, 900], ['panneau', 780, 1130], ['téléphone', 390, 844]]) {
    const pg = await L.newPage({ w, h, wait: 700 }); await L.setup(pg, { cash: 5e7 }); await L.inject(pg);
    await pg.evaluate(() => { const W = window.WSE, T = window.T, f = T.inP('f1'); window.F = f; window.F2 = T.inP('f2'); W.easyLaunch(f, 'bread'); for (let d = 0; d < 3; d++) W.step(); W.openBuilding(f.x, f.y);  });
    await sleep(1600); await pg.evaluate(() => ['mkview', 'caste', 'modesel', 'hint'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }));
    const shot = async n => { if (process.env.VUES) await pg.screenshot({ path: `${process.env.VUES}/u_${w}_${n}.png` }); };
    await shot('iso');
    const ban = async n => pg.evaluate(k => { const b = (window.WSE.scene.bans || []).find(q => q[0] === k), r = document.getElementById('bsw').getBoundingClientRect(); return b && [r.left + (b[1] + b[3]) / 2, r.top + (b[2] + b[4]) / 2]; }, n);
    const pop = () => pg.evaluate(() => { const b = document.getElementById('bpop'); return b && !b.hidden && b.getClientRects().length ? b.innerText : ''; });
    const a = await ban('ACHATS');
    if (a && P !== 'téléphone') { await pg.mouse.click(a[0], a[1]); await sleep(300); } else { await pg.evaluate(() => document.querySelector('#btiles [data-act="plantile:achats"]').scrollIntoView({ block: 'center' })); await pg.click('#btiles [data-act="plantile:achats"]'); await sleep(300); }   // téléphone : l'étiquette peut être hors de la vue, le bouton du bas est toujours là
    const s1 = await pop(); await shot('achats');
    t.check(`${P} : l'étiquette ACHATS montre matières, prix et fournisseurs`, /Ce que l'usine achète/.test(s1) && /par jour/.test(s1) && /Qui livre/.test(s1) && /port/.test(s1), JSON.stringify(s1.slice(0, 260)));
    const ch = await pg.evaluate(() => { const b = document.querySelector('#bpop [data-act^="fsrc:"][data-act$=":port"]'); if (!b) return null; b.scrollIntoView({ block: 'center' }); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
    if (ch) { await pg.mouse.click(ch[0], ch[1]); await sleep(200); }
    const src = await pg.evaluate(() => JSON.stringify(window.F.src || {})); t.check(`${P} : un clic change le fournisseur`, /port/.test(src) && /Ce que l'usine achète/.test(await pop()), src);
    await pg.evaluate(() => window.WSE.bAct('fx:close')); await pg.evaluate(() => window.WSE.renderBuilding && window.WSE.renderBuilding(true));
    // glisser ne déplace jamais une machine
    const pl0 = await pg.evaluate(() => window.WSE.planOf(window.F).join()); await pg.mouse.move(w * 0.5, h * 0.5); await pg.mouse.down(); await pg.mouse.move(w * 0.3, h * 0.42, { steps: 8 }); await pg.mouse.up(); await sleep(200);
    t.check(`${P} : glisser déplace la vue, pas les machines`, pl0 === await pg.evaluate(() => window.WSE.planOf(window.F).join()), pl0);
    await pg.click('#bcam [data-ang="plan"]'); await sleep(500); await shot('dessus');
    const pl = await pg.evaluate(() => { const s = document.querySelector('#bp2d svg.p2svg'), r = s && s.getBoundingClientRect(); return s ? { w: r.width, n: s.querySelectorAll('.p2c').length, z: s.querySelectorAll('.p2z').length } : null; });
    t.check(`${P} : la vue de dessus est un plan vu du ciel (12 emplacements, bureau, achats, ventes)`, pl && pl.n === 12 && pl.z === 3 && pl.w > 260, JSON.stringify(pl));
    await pg.click('#bp2d [aria-label="ACHATS"]'); await sleep(300); t.check(`${P} : ACHATS ouvre le même panneau dans la vue de dessus`, /Ce que l'usine achète/.test(await pop()), ''); await shot('dessus_achats');
    await pg.click('#bcam [data-ang="top"]'); await sleep(300);
    // changer de produit : la scène continue et les autres usines ne bougent pas
    const cp = await pg.evaluate(async () => { const W = window.WSE, f = window.F, p0 = window.F2.prod || ''; W.bAct('catalog'); await new Promise(r => setTimeout(r, 200)); let b = null, k = null; for (const x of [...document.querySelectorAll('#cview [data-cat^="sel:"]')].map(e => e.dataset.cat).filter((v, i, l) => l.indexOf(v) === i && v !== 'sel:' + f.prod)) { const e = document.querySelector(`#cview [data-cat="${x}"]`); if (!e) continue; e.click(); await new Promise(r => setTimeout(r, 60)); b = document.querySelector('#cview [data-cat^="easy:"]:not(:disabled)'); if (b && b.dataset.cat.slice(5) !== f.prod) break; b = null; } k = b && b.dataset.cat.slice(5); if (b) b.click(); await new Promise(r => setTimeout(r, 500)); const a = W.scene && W.scene.time; await new Promise(r => setTimeout(r, 700)); return { k, prod: f.prod, t0: a, t1: W.scene && W.scene.time, autre: (window.F2.prod || '') === p0, vis: !document.getElementById('bview').hidden }; });
    t.check(`${P} : changer de produit, l'usine repart à l'écran et les autres usines ne changent pas`, cp.k && cp.prod === cp.k && cp.vis && cp.t1 !== cp.t0 && cp.autre, JSON.stringify(cp)); await shot('apres_changement');
    const st = await pg.evaluate(async () => { const W = window.WSE, f = window.F; W.easyLaunch(f, 'bread'); W.bAct('studio'); await new Promise(r => setTimeout(r, 250)); const tx = document.getElementById('pdetail').innerText.slice(0, 200), o = !document.getElementById('pview').hidden; document.getElementById('pvclose').click(); await new Promise(r => setTimeout(r, 900)); return { o, tx, back: !document.getElementById('bview').hidden }; });
    t.check(`${P} : « Prix et marque » ouvre le produit de l'usine et y ramène`, st.o && /pain/i.test(st.tx) && st.back, JSON.stringify(st));
    t.check(`${P} : aucune erreur`, !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close();
  }
  const pg = await L.newPage({ wait: 700 }); await L.setup(pg, { cash: 5e7 }); await L.inject(pg);
  const m = await pg.evaluate(() => { const W = window.WSE, S = W.S, T = window.T, out = {}; for (const k of Object.keys(W.TYPES).filter(k => W.TYPES[k].ret && W.TYPES[k].ret.fam).concat('s2')) { const c = T.inP(k); W.openBuilding(c.x, c.y); W.bAct('autoslots'); out[k] = (c.slots || []).filter(Boolean).length; }
    const s = T.inP('s2'); W.openBuilding(s.x, s.y); W.bAct('autoslots'); const q = k => Object.values(s.sales || {}).reduce((a, b) => a + b, 0); for (let d = 0; d < 20; d++) W.step(); const v1 = q(), r1 = s._rev; s.pk = {}; s.slots.filter(Boolean).forEach(k => { s.pk[k] = 4; }); for (let d = 0; d < 60; d++) W.step(); return { out, v1, v4: q(), r1, r4: s._rev }; });
  t.check('« Remplir » ne laisse jamais un magasin vide', Object.values(m.out).every(v => v > 0), JSON.stringify(m.out));
  t.check('prix à 400 % : les clients s\'en vont', m.v4 < m.v1 * 0.25 && m.r4 < m.r1, JSON.stringify(m));
  await pg.close();
};
