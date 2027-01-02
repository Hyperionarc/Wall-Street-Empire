// Retour de Rémy : « l'humain doit comprendre tout de suite ». Vrais clics sur les points relevés par l'auditeur des boutons.
exports.name = 'Premiers gestes : boutons qui répondent, prix visibles, confirmations';
exports.run = async (t, L) => {
  const show = pg => pg.evaluate(() => { for (const k of ['mkview', 'caste', 'modesel']) { const e = document.getElementById(k); if (e) e.hidden = true; } });
  const w = ms => new Promise(r => setTimeout(r, ms));
  for (const [nom, o] of [['ordinateur', { w: 1440, h: 900 }], ['téléphone', { w: 390, h: 844 }]]) {
    const pg = await L.newPage({ ...o, wait: 700 }); await L.setup(pg, { cash: 5e8 }); await L.inject(pg); await show(pg);
    // 1. usine plein écran : « Gérer » ouvre la fiche complète, avec Agrandir et Démolir
    await pg.evaluate(() => { const W = window.WSE, f = window.T.inP('f2'); window.F = f; W.easyLaunch(f, 'bread'); W.step(); W.openBuilding(f.x, f.y); });
    if (!await pg.evaluate(() => document.body.classList.contains('imm-on'))) await pg.click('#bimmbtn').catch(() => {}); await w(1500);
    const on = await pg.evaluate(() => document.body.classList.contains('imm-on'));
    await pg.click('#bimm [data-imm="manage"]'); await w(500);
    const g = await pg.evaluate(() => ({ imm: document.body.classList.contains('imm-on'), ouvert: !document.getElementById('bview').hidden, dem: [...document.querySelectorAll('#bview button')].filter(b => b.getClientRects().length && /D[ée]molir|Agrandir/i.test(b.textContent)).map(b => b.textContent.trim().slice(0, 30)) }));
    await pg.screenshot({ path: (process.env.VUES || '/tmp') + '/gerer_' + nom + '.png' });
    t.check(nom + ' : usine plein écran, « Gérer » donne la fiche complète (agrandir, démolir)', on && !g.imm && g.ouvert && g.dem.length > 0, JSON.stringify(g));
    // 2. ajouter un produit : le prix est sur le bouton ; retirer demande confirmation
    const l = await pg.evaluate(() => { const W = window.WSE, c = window.F; const b = document.querySelector('#bview [data-act^="lineadd:"]'); if (!b) return null; const txt = b.textContent, n0 = (c.lines || [c.prod]).length, $0 = W.S.cash; b.click(); const n1 = (c.lines || [c.prod]).length, pay = $0 - W.S.cash; const q = () => [...document.querySelectorAll('#bview [data-act^="linedel:"]')].pop(); const r = q(); if (!r) return { txt, n0, n1, pay }; r.click(); const n2 = (c.lines || [c.prod]).length, conf = q().textContent; q().click(); return { txt, n0, n1, pay, n2, conf, n3: (c.lines || [c.prod]).length }; });
    t.check(nom + ' : ajouter un produit, prix écrit sur le bouton ; retirer demande confirmation', l && /\$/.test(l.txt) && l.n1 === l.n0 + 1 && l.n2 === l.n1 && /Confirmer/.test(l.conf) && l.n3 === l.n0, JSON.stringify(l));
    await pg.evaluate(() => window.WSE.closeBuilding && window.WSE.closeBuilding());
    t.check(nom + ' : aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close();
    // 3. début de partie : la bulle ne bloque pas, « Montre-moi » ouvre le bon menu
    const p2 = await L.newPage({ ...o, wait: 1200 }); await p2.click('[data-mode="round"]'); await w(500); await p2.click('[data-cview="industriel"]').catch(() => {}); await p2.click('[data-caste="industriel"]'); await w(900); await L.inject(p2);
    await p2.evaluate(() => { const W = window.WSE; W.S.noEv = true; W.setSpeed(0); document.getElementById('hint').hidden = false; }); await w(900);
    const ns = await p2.evaluate(() => { const b = document.getElementById('nextstep'); return b.hidden ? null : [b.dataset.id, document.getElementById('nsT').textContent]; });
    await p2.screenshot({ path: (process.env.VUES || '/tmp') + '/debut_' + nom + '.png' });
    if (ns) { await p2.click('#nsGo'); await w(300); }
    const d = await p2.evaluate(() => ({ hint: document.getElementById('hint').hidden, cat: (document.querySelector('.cat[aria-pressed="true"],[data-c][aria-pressed="true"]') || {}).textContent, tool: [...document.querySelectorAll('.tool')].filter(b => b.getClientRects().length).map(b => b.textContent).join('|').slice(0, 200), fiche: !document.getElementById('bview').hidden }));
    t.check(nom + ' : « Montre-moi » répond et la bulle d\'accueil se ferme au premier geste', ns && d.hint && (d.fiche || ns[0] !== 'first' || /March/i.test(d.tool || '')), JSON.stringify([ns, d]));
    await p2.close();
  }
};
