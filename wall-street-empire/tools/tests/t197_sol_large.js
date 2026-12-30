// Sol de la vue large livré déjà peint (tools/cuire_sol_large.js) : il doit correspondre à la carte de départ, sinon les carrés bruts reviennent. Échec : relancer l'outil puis reconstruire.
exports.name = 'Sol en vue large';
exports.run = async (t, L) => {
  const pg = await L.newPage({ wait: 1500 });
  const r = await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('free'); W.setSpeed(0); const d = W.sol.data; if (!d) return null; const k = Object.keys(d.s), bad = k.filter(q => { const [x, y] = q.split(',').map(Number); return W.sol.sig(x, y, 1) !== d.s[q]; }); let manque = 0; for (let y = 0; y < W.NY / 8; y++) for (let x = Math.floor(W.GX0 / 8); x < W.GX1 / 8; x++) if (W.sol.has(x, y) && !(`${x},${y}` in d.s)) manque++; return { n: k.length, bad: bad.length, ex: bad.slice(0, 5), manque }; });
  t.check('image livrée à jour : chaque bloc de la carte de départ a la même empreinte', !!r && r.bad === 0 && r.manque === 0 && r.n > 300, JSON.stringify(r));
};
