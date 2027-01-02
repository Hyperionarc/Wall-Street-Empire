// Demande de Rémy (2 janvier) : relier une centrale = un seul bouton à payer ; la centrale à charbon doit être approvisionnée par le joueur.
exports.name = 'Centrales : liaison payée et charbon à la charge du joueur';
exports.run = async (t, L) => {
  for (const [w, h, mob] of [[1440, 900, 0], [390, 844, 1]]) {
    const pg = await L.newPage({ w, h, wait: 2000 }), P = mob ? 'téléphone' : 'ordinateur'; await L.setup(pg, { cash: 5e8 }); await L.inject(pg);
    await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N; for (const k of ['mkview', 'caste', 'modesel']) { const e = document.getElementById(k); if (e) e.hidden = true; } S.stock.coal = 0;
      let c = null; for (let y = 10; y < N - 10 && !c; y++) for (let x = 8; x < N - 8 && !c; x++) if (!W.footprintError(x, y, 'plant') && W.place(x, y, 'plant')) { W.autoConnect(x, y); c = S.grid[y * N + x]; }
      window.C = c; W.step(); });
    const open = () => pg.evaluate(() => { const c = window.C; window.WSE.openBuilding(c.x, c.y); return new Promise(f => setTimeout(f, 700)); });
    const clic = async a => { const b = pg.locator(`#bview [data-act="${a}"]`).first(); if (!await b.count()) return null; const tx = await b.textContent(); await b.scrollIntoViewIfNeeded(); await b.click(); await pg.waitForTimeout(500); return tx; };
    await open(); const a0 = await pg.evaluate(() => ({ ok: window.C.gridOk, ck: window.C.ck || 0, cash: window.WSE.S.cash, tools: [...document.querySelectorAll('.tool')].map(e => e.dataset.k).filter(k => k === 'pylon' || k === 'cable') }));
    t.check(`${P} : centrale neuve non reliée, parc vide, plus d'outil pylône ni câble`, a0.ok === false && a0.ck === 0 && !a0.tools.length, JSON.stringify(a0));
    if (process.env.VUES) await pg.screenshot({ path: `${process.env.VUES}/c_${P}_1.png` });
    const tx = await clic('gridpay'), a1 = await pg.evaluate(() => ({ ok: window.C.gridOk, cash: window.WSE.S.cash, lim: window.C.limit }));
    t.check(`${P} : un clic sur « Payer » relie la centrale et débite le prix`, /Payer/.test(tx || '') && a1.ok === true && a1.cash < a0.cash, `« ${tx} » ${Math.round(a0.cash - a1.cash)} $`);
    const e = await pg.evaluate(() => { const W = window.WSE; for (let i = 0; i < 3; i++) W.step(); return { out: window.C.out, lim: window.C.limit, mwh: window.C._mwh }; });
    t.check(`${P} : sans charbon elle ne produit rien et le dit`, e.out === 0 && e.lim === 'coal' && e.mwh === 0, JSON.stringify(e)); await open();
    if (process.env.VUES) await pg.screenshot({ path: `${process.env.VUES}/c_${P}_2.png` });
    const c0 = await pg.evaluate(() => window.WSE.S.cash), tb = await clic('coal:30'), b = await pg.evaluate(() => ({ cash: window.WSE.S.cash, ck: window.C.ck, lim: window.C.limit }));
    t.check(`${P} : commander 30 jours de charbon remplit le parc`, b.ck === 12000 && b.cash < c0 && !b.lim, `« ${tb} » ${JSON.stringify(b)}`);
    const r = await pg.evaluate(() => { const W = window.WSE, S = W.S, c = window.C, o = []; for (let d = 0; d < 35; d++) { S.stock.coal = 0; W.step(); o.push([c.out, c.limit, Math.round(c._mwh), Math.round(c.profit), Math.round(S.fin.net)]); } return { d1: o[0], d30: o[29], d31: o[30], n: o.filter(q => q[0] > 399).length, ch: o.every(q => q.every(v => v === null || typeof v === 'string' || isFinite(v))), cb: c.cb }; });
    t.check(`${P} : trente jours de marche, puis arrêt`, r.n === 30 && r.ch && r.d1[2] > 0 && r.d31[1] === 'coal' && Math.abs(r.cb) < 1, JSON.stringify(r));
    await open(); if (process.env.VUES) await pg.screenshot({ path: `${process.env.VUES}/c_${P}_3.png` });
    await clic('coal:999'); const s = await pg.evaluate(async () => { const W = window.WSE, c = window.C, k = [c.eg, Math.round(c.ck), Math.round(c.cb), c.x, c.y]; W.save(); const d = W.load ? W.load() : null, N = W.N, q = d && d.grid && d.grid[k[4] * N + k[3]]; return { k, q: q ? [q.eg, Math.round(q.ck), Math.round(q.cb)] : null }; });
    t.check(`${P} : liaison et charbon gardés après sauvegarde`, s.q && s.q.join() === s.k.slice(0, 3).join(), JSON.stringify(s));
    const m = await pg.evaluate(() => { const W = window.WSE, S = W.S, c = window.C; c.ck = 400; c.cb = 0; let n = 0; for (let d = 0; d < 20; d++) { S.stock.coal += 500; W.step(); if (c.out > 399) n++; } return { n, j: c.ck / 400, own: c._cOwn }; });
    t.check(`${P} : une mine assez grosse la fait tourner sans commande`, m.n === 20 && m.j > 1, JSON.stringify(m));
    const v2 = await pg.evaluate(() => { const W = window.WSE, S = W.S, c = window.C; c.lvl = 1; c.ck = 0; c.cb = 0; c.cko = 0; S.stock.coal = 0; let n = 0, need = 0; for (let d = 0; d < 25; d++) { S.stock.coal += 1600; W.step(); need = c.ck / W.coalDays(c); if (c.limit !== 'coal' && c.out > need - 1) n++; } return { n, need, own: c._cOwn, j: W.coalDays(c) }; });
    t.check(`${P} : centrale agrandie, servie en entier par sa mine`, v2.n >= 24 && v2.need > 500 && v2.j > 1, JSON.stringify(v2));
    if (!mob) { const g = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, c = window.C, o = { pose: W.place(c.x + 6, c.y, 'pylon') || W.place(c.x + 6, c.y, 'cable'), rd: !!(W.TECH || []).find(q => q.id === 'cables') };
        // ancienne partie : une ligne de pylônes de la ville jusqu'à la centrale
        o.c0 = S.cash; c.eg = 0; c.gridOk = false; let n = 0; for (let y = 0; y < N; y++) for (let x = c.x - 12; x < c.x + 14; x++) { const i = y * N + x; if (x >= 0 && Math.abs(y - c.y) <= 12 && S.grid[i] === null) { S.grid[i] = { t: 'pylon', x, y, lvl: 0, owner: 'me' }; n++; } }
        o.n = n; o.r = W.gridClean(); W.step(); o.reste = S.grid.filter(q => q && (q.t === 'pylon' || q.t === 'cable')).length; o.ok = c.gridOk; return o; });
      t.check('pylônes et câbles : impossibles à poser, recherche retirée', !g.pose && !g.rd, JSON.stringify(g));
      t.check('ancienne partie : pylônes retirés et remboursés, centrale toujours branchée', g.n > 0 && g.r === g.n * 400 && g.reste === 0 && g.ok === true, JSON.stringify(g)); }
    t.check(`${P} : aucune erreur`, pg.errs.length === 0, pg.errs.slice(0, 2).join(' | ')); await pg.context().close();
  }
};
