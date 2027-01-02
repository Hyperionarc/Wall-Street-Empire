// Nuit du 2 janvier 2027 (audits « débutant », « économie », « interface ») : ce que le jeu annonce est ce qui arrive.
exports.name = 'Annonces justes';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 2500 }); await L.setup(pg, { cash: 5e9, caste: 'agriculteur' }); await L.inject(pg);
  // 1. fermes : gain annoncé contre résultat réel, conjoncture libre (sécheresses, cours, maladies), moyenne de deux ans, avec un port pour nourrir les bêtes
  const r = await pg.evaluate(async () => {
    const W = window.WSE, S = W.S, N = W.N, o = {}; let port = 0;
    for (let y = 0; y < N && !port; y++) for (let x = 0; x < N && !port; x++) if (!W.footprintError(x, y, 'port') && W.place(x, y, 'port')) { port = 1; W.autoConnect(x, y); }
    W.step();
    for (const k of ['fwheat', 'fcorn', 'frapeseed', 'fvine', 'fcotton', 'fchicken', 'fpig', 'fcattle', 'fsheep']) { const T = W.TYPES[k], L = [];
      for (let y = 0; y < N; y++) for (let x = 50; x < N; x++) if (!W.footprintError(x, y, k)) L.push([W.fertility(x, y, T.ext), x, y]);
      L.sort((a, b) => b[0] - a[0]); const q = L[Math.floor(L.length * 0.15)]; if (!q || !W.place(q[1], q[2], k)) continue; W.autoConnect(q[1], q[2]); const b = S.grid[q[2] * N + q[1]]; W.step();
      o[k] = { b, p: 0, r: 0, an: W.farmFore(k, W.fertility(b.x, b.y, T.ext), b.haul).net * 30 }; }
    for (let d = 0; d < 720; d++) { S.cash = Math.max(S.cash, 1e9); W.step(); for (const k in o) { o[k].p += o[k].b.profit || 0; o[k].r += o[k].b.pRev || 0; } if (d % 40 === 0) await new Promise(f => setTimeout(f, 0)); }
    const R = {}; for (const k in o) R[k] = { an: o[k].an, re: o[k].p / 24, ca: o[k].r / 24, lie: o[k].b.linked }; return R; });
  t.check('neuf fermes posées et reliées', Object.keys(r).length === 9 && Object.values(r).every(v => v.lie), Object.keys(r).join(' '));
  for (const k in r) t.check(`${k} : gain annoncé = gain réel sur deux ans (écart ≤ 12 % des ventes)`, Math.abs(r[k].an - r[k].re) <= 0.12 * r[k].ca, `annoncé ${Math.round(r[k].an / 1e3)} k$, réel ${Math.round(r[k].re / 1e3)} k$, ventes ${Math.round(r[k].ca / 1e3)} k$`);
  // 1 bis. l'encart de survol porte sur la case où la ferme se posera (emprise recalée), et un élevage sans blé ni port le dit
  const h = await pg.evaluate(async () => { const W = window.WSE, S = W.S, N = W.N, o = {}; for (const k of ['mkview', 'caste', 'modesel']) document.getElementById(k).hidden = true; W.setTool('fwheat'); let best = null;
    for (let y = 30; y < N - 8; y++) for (let x = 60; x < N - 8; x++) { if (S.grid[y * N + x]) continue; const a = W.snapAt(x, y, 'fwheat'); if (W.footprintError(a.x, a.y, 'fwheat')) continue; const d = W.fertility(x, y, 'wheat') - W.fertility(a.x, a.y, 'wheat'); if (!best || d > best.d) best = { x, y, a, d }; }
    W.occ.hover(best.x, best.y); await new Promise(f => setTimeout(f, 900)); const tx = document.getElementById('sitetip').textContent; o.f = Math.round(W.fertility(best.a.x, best.a.y, 'wheat') * 100); o.sous = Math.round(W.fertility(best.x, best.y, 'wheat') * 100); o.tx = (tx.match(/Gain estimé ici.*?Fertilité du sol(\d+) %/) || [])[1]; W.occ.hover(null); return o; });
  t.check('encart de survol : fertilité de la case de pose, pas de celle sous la souris', +h.tx === h.f && h.sous !== h.f, JSON.stringify(h));
  // 2. emprunter n'augmente pas la valeur ; 3. prix de la barre = prix payé ; 4. délais ; 5. démolition en deux temps ; 6. liste du fournisseur gardée
  const q = await pg.evaluate(async () => {
    const W = window.WSE, S = W.S, N = W.N, T = window.T, o = {}, $ = s => document.querySelector(s);
    const w0 = S.stats.worth; S.loan = (S.loan || 0) + 4e7; S.cash += 4e7; T.inC('res'); o.w = [Math.round(w0), Math.round(S.stats.worth)]; S.loan -= 4e7; S.cash -= 4e7;
    o.dec = W.decDays(20);
    const c = T.inC('s1'); W.openBuilding(c.x, c.y); await new Promise(f => setTimeout(f, 300));
    const sel = $('#bview select'); if (sel) { sel.focus(); W.setSpeed(1); await new Promise(f => setTimeout(f, 2500)); W.setSpeed(0); o.sel = sel.isConnected; sel.blur(); }
    const fk = Object.keys(S.grid).map(i => S.grid[i]).find(z => z && z.t === 'fwheat'); W.openBuilding(fk.x, fk.y); await new Promise(f => setTimeout(f, 300));
    const b = () => $('#bview [data-act="bull"]'); if (b()) { b().click(); await new Promise(f => setTimeout(f, 200)); o.b1 = !!S.grid[fk.y * N + fk.x]; o.txt = b() && b().textContent; if (b()) b().click(); await new Promise(f => setTimeout(f, 200)); o.b2 = !!S.grid[fk.y * N + fk.x]; }
    return o; });
  t.check('emprunter 40 M$ n\'augmente pas la valeur de l\'entreprise', q.w[1] - q.w[0] < 5e6, q.w.join(' → '));
  t.check('une offre laisse au moins une minute réelle', q.dec >= 20, q.dec + ' jours');
  t.check('liste du fournisseur ouverte : jamais détruite pendant que le jeu tourne', q.sel === true, String(q.sel));
  t.check('démolir depuis la fiche demande une confirmation', q.b1 === true && /définitif/.test(q.txt || '') && q.b2 === false, `${q.b1} « ${q.txt} » ${q.b2}`);
  // 6 bis. un élevage nourri par sa ferme de blé, sans port, où que soit la ferme sur la carte (avant : 4 % nourri si elle était plus bas)
  for (const pos of ['au-dessus', 'en dessous']) { const p3 = await L.newPage({ wait: 1000 }); await L.setup(p3, { cash: 5e9 }); await L.inject(p3);
    const e = await p3.evaluate(pos => { const W = window.WSE, S = W.S, N = W.N, dy = pos === 'au-dessus' ? -5 : 9; let b, f;
      for (let y = 40; y < N - 20 && !b; y++) for (let x = 70; x < N - 20 && !b; x++) if (!W.footprintError(x, y, 'fcattle') && !W.footprintError(x, y + dy, 'fwheat')) { W.place(x, y, 'fcattle'); W.place(x, y + dy, 'fwheat'); b = S.grid[y * N + x]; f = S.grid[(y + dy) * N + x]; }
      W.autoConnect(b.x, b.y); W.autoConnect(f.x, f.y); for (let i = 0; i < 3; i++) W.step(); const fd = W.farmFore('fcattle', 1, b.haul).fd; let s = 0; for (let i = 0; i < 120; i++) { S.cash = 1e9; W.step(); s += b._feed; } return { nourri: s / 120, prevu: fd }; }, pos);
    await p3.context().close(); t.check(`ferme de blé ${pos} de l'élevage, sans port : bêtes nourries, et l'annonce le sait`, e.nourri > 0.95 && e.prevu > 0.9, JSON.stringify(e)); }
  // 7. images à la demande : le premier chantier posé se voit, même si son image arrive après la pose
  const p2 = await pg.context().browser().newPage(); await p2.goto(L.URL.replace(/[?&]images=tout/, ''), { timeout: 120000 }); await p2.waitForTimeout(1500); await L.setup(p2, { cash: 5e7 }); await L.inject(p2);
  const ch = await p2.evaluate(async () => { const W = window.WSE, c = window.T.inC('s2'); const a = W.ch ? !!W.ch.siteOf(c) : null; await new Promise(f => setTimeout(f, 1500)); return { a, b: W.ch ? !!W.ch.siteOf(c) : null, sd: c.sd }; }); await p2.close();
  t.check('images à la demande : le chantier du premier bâtiment posé est visible', ch.b === true, JSON.stringify(ch));
  t.check('0 erreur', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | ')); await pg.context().close();
};
