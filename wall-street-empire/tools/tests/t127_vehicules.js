// Responsable Véhicules (Rémy : « des voitures en CARTON […] qui roulent SUR LE CÔTÉ, ou en MARCHE ARRIÈRE, ou avec DEUX MOITIÉS DE VOITURE »).
// Jeu de véhicules 3D unifié (atlas, 4 sens par modèle, jamais de miroir) et audit VISUEL (pixels du canevas) : tools/audit_vehicules_visuel.js.
exports.name = 'Véhicules : atlas 3D à 4 sens, un sprite entier par véhicule dans le sens de sa trajectoire, ni doublon, ni morceaux, ni chevauchement (passe 127)';
exports.run = async (t, L) => {
  const A = require('../audit_vehicules_visuel.js');
  // 1. atlas : chaque modèle et chaque teinte ont leurs 4 sens ; anciens sprites de voitures non embarqués ; coût du dessin
  const pg = await L.newPage({ wait: 1500 });
  const r = await pg.evaluate(async () => {
    const W = window.WSE, T = W.traffic; W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.step(); W.setSpeed(0);
    await new Promise(res => setTimeout(res, 600));
    const M = T.meta(), miss = [], models = Object.keys(M.teintes || {});
    models.forEach(m => M.teintes[m].forEach(c => ['SE', 'SW', 'NW', 'NE'].forEach(d => { if (!M.frames[m + '_' + c + '_' + d]) miss.push(m + '_' + c + '_' + d); })));
    const same = []; models.forEach(m => { const a = M.frames[m + '_' + M.teintes[m][0] + '_SE'], b = M.frames[m + '_' + M.teintes[m][0] + '_SW']; if (a && b && a[0] === b[0] && a[1] === b[1]) same.push(m); });   // deux sens = deux images distinctes (pas de vue réutilisée)
    const old = ['veh_noir', 'veh_jaune', 'voiture_ville_a', 'camion_ville'].filter(n => W.gfx.P2_IMG[n]);
    // coût : dessiner toutes les voitures de la ville (géométrie + sprite) 50 fois
    T.refresh(); T.reset(); W.setSpeed(1); for (let i = 0; i < 100; i++) T.update(0.05); W.setSpeed(0);
    const cars = T.cars(), t0 = performance.now(); for (let k = 0; k < 50; k++) cars.forEach(c => W.gfx.car(c)); const ms = (performance.now() - t0) / 50;
    return { ok: T.ok(), models, miss, same, old, n: cars.length, ms, lens: cars.slice(0, 200).map(c => c.len) };
  });
  t.check('atlas des véhicules chargé (12 modèles rendus en 3D)', r.ok && r.models.length >= 12, r.models.join(', '));
  t.check('4 sens (SE, SW, NW, NE) dans l\'atlas pour chaque modèle et chaque teinte', !r.miss.length, r.miss.slice(0, 6).join(', ') || r.models.length + ' modèles complets');
  t.check('chaque sens est une image distincte (aucune vue réutilisée en miroir)', !r.same.length, r.same.join(', '));
  t.check('anciens sprites de voitures (avant seulement, miroir) non embarqués', !r.old.length, r.old.join(', '));
  t.check('dessin des véhicules ≤ 1 ms par image (toutes les voitures de la ville)', r.ms <= 1, `${r.ms.toFixed(3)} ms pour ${r.n} véhicules`);
  t.check('longueurs réelles des véhicules (0,25 à 0,9 case)', r.lens.every(l => l > 0.25 && l < 0.9), `${Math.min(...r.lens).toFixed(2)} à ${Math.max(...r.lens).toFixed(2)}`);
  t.check('aucune erreur de page (atlas)', !pg.errs.length, pg.errs.slice(0, 2).join(' ; '));
  await pg.context().close();
  // 2. audit visuel : 40 s de trafic aux deux paliers les plus proches
  const R = await A.run({ sec: +(process.env.T127_SEC || 40), zooms: [1, 2] }), S = A.total(R);
  const drawn = R.zooms.reduce((a, z) => a + (z.img.drawn || 0), 0), dirBad = R.zooms.reduce((a, z) => a + (z.img.dirBad || 0), 0);
  t.check('véhicules visibles : chacun dessiné avec le sprite du sens de sa trajectoire', drawn > 200 && dirBad === 0, `${dirBad} écarts sur ${drawn} dessins`);
  t.check('silhouettes dans l\'axe de la rue (aucun véhicule sur le côté), mesuré sur l\'image', S.cars > 200 && S.axisBad === 0, `${S.axisBad} sur ${S.cars} vues`);
  t.check('aucune marche arrière visible (feux arrière à l\'arrière du déplacement)', S.revBad === 0, `${S.revBad}`);
  t.check('jamais deux fois le même véhicule dans une image, jamais en morceaux ni tronqué sans obstacle devant', S.dup === 0 && S.split === 0 && S.trunc <= Math.ceil(0.01 * S.cars) /* fusion avec les abords du Mall : quelques véhicules masqués par les arbres et jardinières de l'esplanade, au zoom 0,68 */, `doublons ${S.dup}, morceaux ${S.split}, tronqués ${S.trunc}`);
  t.check('aucun chevauchement de deux véhicules au sol', S.collPairs === 0, `${S.collPairs} paires (${S.coll} pas)`);
  t.check('ni recul, ni crabe, ni pivot sur place, ni saut', S.back === 0 && S.side === 0 && S.pivot === 0 && S.jump === 0, `${S.back} / ${S.side} / ${S.pivot} / ${S.jump} sur ${S.mov} pas`);
  t.check('aucune erreur de page (audit)', !R.errs.length, R.errs.slice(0, 2).join(' ; '));
};
