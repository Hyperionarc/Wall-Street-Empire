// Terrain AAA v4 : le mobilier de rue (arbres d'alignement, lampadaires, abribus) n'est jamais sur la chaussée ni dans la voie.
// Test sur toute la carte : pour chaque case de route, terFurnPlan(x, y) donne les emplacements monde ; un arbre / lampadaire / abribus doit se trouver dans la bande de trottoir
// (0,05 à 0,25 ou 0,75 à 0,95 de la case, perpendiculairement à la route), jamais dans la voie (0,25 à 0,75), et du côté d'une parcelle de ville (pas de route, pas de campagne).
exports.name = 'Terrain AAA : mobilier de rue hors de la chaussée (v4)';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 2500, w: 1280, h: 800 });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setSpeed(0); });
  await pg.waitForTimeout(2500);
  const r = await pg.evaluate(() => {
    const W = window.WSE, N = W.N; if (!W.ter || typeof W.ter.furnPlan !== 'function') return { err: 'WSE.ter.furnPlan absent' }; const { furnPlan: terFurnPlan, isRoad, roadMask, ZONE, idx } = W.ter;
    let nTree = 0, nLamp = 0, nShel = 0, nLight = 0, bad = [];
    for (let y = 0; y < N; y++) for (let x = 0; x < window.WSE.GX1; x++) {
      if (!isRoad(x, y)) continue; const m = roadMask(x, y);
      terFurnPlan(x, y).forEach(f => {
        if (f.k === 'light') { nLight++; return; }
        if (f.k === 'tree') nTree++; else if (f.k === 'lamp') nLamp++; else nShel++;
        const cx = Math.floor(f.wx), cy = Math.floor(f.wy), perp = m === 3 ? f.wy - cy : f.wx - cx, par = m === 3 ? f.wx - cx : f.wy - cy;
        const inSidewalk = (perp >= 0.05 && perp <= 0.25) || (perp >= 0.75 && perp <= 0.95), onRoadCell = cx !== x || cy !== y;
        const nb = m === 3 ? (perp < 0.5 ? [x, y - 1] : [x, y + 1]) : (perp < 0.5 ? [x - 1, y] : [x + 1, y]), nbOk = ZONE[idx(nb[0], nb[1])] === 1 && !isRoad(nb[0], nb[1]);
        if (!(m === 3 || m === 12) || !inSidewalk || onRoadCell || !nbOk || par < 0.3 || par > 0.7) bad.push({ x, y, k: f.k, perp: +perp.toFixed(2), par: +par.toFixed(2), m, nbOk });
      });
    }
    return { nTree, nLamp, nShel, nLight, bad: bad.slice(0, 6), nBad: bad.length };
  });
  t.check('terFurnPlan disponible', !r.err, r.err || '');
  if (r.err) { await pg.context().close(); return; }
  t.check('des arbres, lampadaires et feux sont plantés', r.nTree > 0 && r.nLamp > 0 && r.nLight > 0, JSON.stringify({ a: r.nTree, l: r.nLamp, s: r.nShel, f: r.nLight }));
  t.check('aucun arbre / lampadaire / abribus sur la chaussée ou dans la voie', r.nBad === 0, JSON.stringify(r.bad));
  await pg.context().close();
};
