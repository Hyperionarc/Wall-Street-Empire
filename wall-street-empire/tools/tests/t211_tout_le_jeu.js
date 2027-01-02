// « à travers toutes les castes et tous les jeux et les assets possibles » : chaque caste dans chaque mode de jeu, puis chaque produit fabriqué, livré et mis en rayon.
// WSE_PART=i/n : ne joue qu'une part des castes et des produits (plusieurs processus en parallèle).
exports.name = 'Toutes les castes, tous les modes, tous les produits';
const [PI, PN] = (process.env.WSE_PART || '0/1').split('/').map(Number), DAYS = +process.env.WSE_J || 120;
const CASTES = ['industriel', 'promoteur', 'banquier', 'negociant', 'agriculteur', 'innovateur'], MODES = ['free', 'round', 's1', 's2', 's3', 's4', 's5'];
exports.run = async (t, L) => {
  for (const caste of CASTES.filter((c, i) => i % PN === PI)) {
    const pg = await L.newPage({ wait: 600 }); await L.inject(pg); await L.injectBot(pg); const out = [];
    for (const m of MODES) out.push(await pg.evaluate(([caste, m, D]) => {
      const W = window.WSE; try { W.startMode(m); W.setCaste(caste); W.setSpeed(0); } catch (e) { return { m, err: 'départ : ' + e.message }; }
      ['caste', 'hint', 'endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; });
      const S = W.S, r = { m, caste: S.caste, k: S.mode.k };
      try { for (let d = 0; d < D && !S.mode.done; d += 4) { for (let j = 0; j < 4; j++) W.step(); window.BOT.tick(); } } catch (e) { r.err = 'jour ' + S.day + ' : ' + e.message; }
      r.day = S.day; r.done = S.mode.done; r.bad = window.T.scan().slice(0, 3); r.n = window.T.bldgs().length; r.val = Math.round(W.valuation() / 1e5) / 10; r.riv = (S.rivals || []).length;
      document.getElementById('endscr').hidden = true; return r;
    }, [caste, m, DAYS]));
    t.info(caste + ' : ' + out.map(r => `${r.m} j${r.day} ${r.n} bât. ${r.val} M$`).join(' · '));
    const ko = out.filter(r => r.err || r.bad.length || r.caste !== caste || r.k !== r.m || (!r.done && r.day < DAYS) || !(r.n > 0) || !isFinite(r.val));
    t.check(`${caste} : les ${MODES.length} modes se jouent ${DAYS} jours, bâtiments construits, aucune valeur impossible`, !ko.length, JSON.stringify(ko).slice(0, 500));
    t.check(`${caste} : aucune erreur`, !pg.errs.length, [...new Set(pg.errs)].slice(0, 3).join(' | ').slice(0, 500)); await pg.context().close();
  }
  const pg = await L.newPage({ wait: 600 }); await L.setup(pg, { cash: 1e12 }); await L.inject(pg);
  const keys = (await pg.evaluate(() => Object.keys(window.WSE.PRODUCTS))).filter((k, i) => i % PN === PI), bad = []; let n = 0;
  for (const k of keys) {
    const r = await pg.evaluate(async k => { const W = window.WSE, S = W.S, T = window.T, P = W.PRODUCTS[k], o = { k, lvl: P.lvl | 0 }; if (P.cls === 'estate') return { k, skip: 1 };
      try { S.cash = 1e12; const id = ['f1', 'f2', 'f3', 'f4'].find((x, i) => i >= (P.lvl | 0) - 1 && i >= 0) || 'f4'; const f = window.FX && window.FX[id] || ((window.FX = window.FX || {})[id] = T.inP(id)); o.id = id; if (!f) { o.err = 'usine impossible à poser'; return o; }
        o.ok = W.easyLaunch(f, k) !== false; for (let d = 0; d < 1300 && S.prod[k].st === 'rnd'; d++) W.step(); if (f.prod !== k) W.easyLaunch(f, k); for (let d = 0; d < 12; d++) W.step(); o.st = S.prod[k].st; o.prod = f.prod; o.out = f.out || 0; o.lim = f.limit;
        W.openBuilding(f.x, f.y); await new Promise(r => setTimeout(r, 40)); const tx = document.getElementById('bview').innerText; o.nan = (tx.match(/.{0,30}(NaN|undefined|Infinity|\[object).{0,20}/) || [''])[0]; o.nom = tx.indexOf(P.name) >= 0; } catch (e) { o.err = e.message; } return o; }, k);
    if (r.skip) continue; n++; if (r.err || !r.ok || r.prod !== k || r.st !== 'on' || !(r.out > 0) || r.nan || !r.nom) bad.push(r);
  }
  t.check(`${n} produits : chacun se lance, sort de l'usine et s'affiche sans trou`, !bad.length, bad.length + ' : ' + JSON.stringify(bad).slice(0, 900));
  const im = await pg.evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth && i.src).map(i => i.src.slice(-50)).slice(0, 5));
  t.check('aucune image cassée, aucune erreur', !im.length && !pg.errs.length, im.join() + ' ' + [...new Set(pg.errs)].slice(0, 3).join(' | ').slice(0, 400));
  await pg.close();
};
