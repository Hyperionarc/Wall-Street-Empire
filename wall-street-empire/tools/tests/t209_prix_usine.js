// t209 : partie chronométrée sans argent gratuit ; dans une usine, aucun ajout sans prix écrit ; le double-clic n'achète rien ; plan plein : l'ajout débloque un emplacement ; gain du pain crédible avec un magasin déjà ouvert.
exports.name = 'Usine : prix toujours écrit, double-clic sans achat, pas d\'argent gratuit en Round';
exports.run = async (t, L) => {
  const pg = await L.newPage({ w: 1440, h: 900, wait: 2500 });
  await pg.click('[data-mode="round"]'); await pg.waitForTimeout(500); await pg.click('[data-cview="industriel"]'); await pg.waitForTimeout(400); await pg.click('[data-caste="industriel"]'); await pg.waitForTimeout(900); await L.inject(pg);
  const r = await pg.evaluate(async () => {
    const W = window.WSE, S = W.S, o = {}, zz = q => new Promise(z => setTimeout(z, q)); S.noEv = true; S.cash = 3e7;
    const sh = window.T.inC('s1'); for (let d = 0; d < 3; d++) W.step(); W.openBuilding(sh.x, sh.y); W.bAct('autoslots'); for (let d = 0; d < 30; d++) W.step();
    document.getElementById('pn').click(); await zz(300); o.triche = ['mCash', 'mUnlock'].map(i => { const e = document.getElementById(i), v = S.cash; if (i === 'mCash') e.click(); return [getComputedStyle(e).display, S.cash - v]; }); document.getElementById('pn').click();
    const f = window.T.inP('f1'), a = W.facReco(f).find(x => x.key === 'bread'); o.prom = Math.round(a.day * 30); W.easyLaunch(f, 'bread'); let p = 0, n = 0;
    for (let d = 0; d < 60; d++) { W.step(); if (d >= 20) { const v = W.fac.book(f); p += v && v.cs ? v.cs.cash : 0; n++; } } o.reel = Math.round(p / n * 30);
    W.openBuilding(f.x, f.y); await zz(1500); window.F = f; return o;
  });
  t.check('Round : pas de bouton d\'argent gratuit', r.triche[0][0] === 'none' && r.triche[0][1] === 0 && r.triche[1][0] === 'none', JSON.stringify(r.triche));
  t.check('gain du pain crédible avec un magasin ouvert', Math.abs(r.prom - r.reel) < 90000, JSON.stringify({ prom: r.prom, reel: r.reel }));
  const b = await pg.evaluate(() => { const W = window.WSE, out = []; W.S.cash = 3e7; const c0 = W.S.cash, n0 = W.planOf ? W.planOf(window.F).join() : JSON.stringify(window.F.plan);
    const cv = document.getElementById('bscene'), q = cv.getBoundingClientRect(); for (let x = 0.3; x < 0.8; x += 0.08) for (let y = 0.3; y < 0.8; y += 0.08) { ['mousedown', 'mouseup', 'click', 'mousedown', 'mouseup', 'click', 'dblclick'].forEach(k => cv.dispatchEvent(new MouseEvent(k, { bubbles: true, clientX: q.left + q.width * x, clientY: q.top + q.height * y }))); }
    out.push(c0 - W.S.cash); return out; });
  t.check('double-clics partout dans l\'usine : aucun achat', b[0] === 0, b[0]);
  const g = await pg.evaluate(async () => { document.getElementById('spd0').click(); const W = window.WSE, S = W.S, zz = q => new Promise(z => setTimeout(z, q)), o = { lus: [], bad: [] }; W.openBuilding(window.F.x, window.F.y); await zz(500);
    for (let k = 0; k < 14; k++) { const e = document.querySelector('#bview [data-act="imm:manage"],#bview [data-imm="manage"]'); if (e && k === 0) { e.click(); await zz(500); }
      const bs = [...document.querySelectorAll('#bview button')].filter(x => /^(alr:addunit|planauto)/.test(x.dataset.act || '')); bs.forEach(x => { const s = x.textContent.trim(); if (o.lus.indexOf(s) < 0) o.lus.push(s); if (!/\$|plus de place|Rien à ajouter/.test(s) && o.bad.indexOf(s) < 0) o.bad.push(s); });
      const c0 = S.cash, B = bs[0]; if (!B) break; const m = B.textContent.replace(/[\u202f\u00a0 ]/g, '').match(/·(\d+)\$/); B.click(); await zz(250); const paid = Math.round(c0 - S.cash); (o.pay = o.pay || []).push([m ? +m[1] : B.textContent, paid]); if (!paid) break; await zz(250); } return o; });
  t.check('tous les boutons d\'ajout portent leur prix', g.lus.length > 0 && !g.bad.length, JSON.stringify(g));
  t.check('prix écrit = prix payé', (g.pay || []).some(x => x[1] > 0) && g.pay.every(x => typeof x[0] !== 'number' || x[0] === x[1]), JSON.stringify(g.pay));
  t.check('aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | '));
};
