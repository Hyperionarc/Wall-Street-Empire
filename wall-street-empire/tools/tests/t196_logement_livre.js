// Un logement construit par un joueur qui n'est pas promoteur est livré à la date prévue (avant : proStep sortait avant proStepWorks, le chantier ne finissait jamais).
exports.name = 'Logement livré à l\'heure pour un joueur non promoteur';
exports.run = async (t, L) => {
  const ctx = await (await L.browser()).newContext(), pg = await L.newPage({ ctx, wait: 1200 }); await L.setup(pg, { cash: 5e9 });
  const r = await pg.evaluate(() => { const W = window.WSE, S = W.S; W.setSpeed(0); S.noEv = true; S.unlockAll = true; let i = -1; for (let j = 0; j < W.N * W.NY && i < 0; j++) if (!W.footprintError(W.iX(j), W.iY(j), 'res') && W.place(W.iX(j), W.iY(j), 'res')) i = j;
    const c = S.grid[i], due = c.works ? c.works.due - S.day : null, pro = !!S.pro && W.S.caste === 'promoteur'; for (let k = 0; k < due - 1; k++) W.step(); const avant = !!c.works; W.step(); W.step(); return { i, due, pro, avant, apres: !!c.works }; });
  t.check('en chantier jusqu\'à l\'échéance, puis livré', r.due > 1 && r.avant && !r.apres, JSON.stringify(r)); t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | ')); await ctx.close();
};
