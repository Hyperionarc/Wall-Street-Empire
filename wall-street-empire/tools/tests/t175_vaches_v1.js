// Vaches et veaux 3D animés (assets/vaches_v1, tools/factory_ai/blender_vaches.py) : atlas, index, échelle, pieds sur l'ancre, cellules sans découpe, boucle de marche sans patinage, éleveur au biberon, jeu par défaut INCHANGÉ.
exports.name = 'Vaches 3D v1 : 12 robes, poses animées, pieds sur l\'ancre, boucle de marche, éleveur au biberon, jeu par défaut inchangé';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const RACINE = path.resolve(__dirname, '..', '..', '..'), DIR = path.join(RACINE, 'wall-street-empire', 'assets', 'vaches_v1');
const png = f => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), type: b[25] }; };
const D8 = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'], VEC = { S: [1, -1], E: [1, 1], N: [-1, 1], O: [-1, -1], NE: [0, 1], SE: [1, 0], SO: [0, -1], NO: [-1, 0] };
const FRAMES = { 'vache|debout': 2, 'vache|mange': 4, 'vache|rumine': 3, 'vache|couchee': 2, 'vache|boit': 3, 'vache|marche': 6, 'vache|recule': 4, 'vache|traite': 2, 'vache|leche': 3,
  'veau|debout': 2, 'veau|tete_levee': 2, 'veau|tete_biberon': 3, 'veau|couche': 2, 'veau|marche': 4, 'paire_biberon|tete_levee': 2, 'paire_biberon|tete_biberon': 3, 'eleveur_biberon|biberon': 2, 'eleveur_biberon|seau_tetines': 2 };
exports.run = async (t, L) => {
  const ip = path.join(DIR, 'index.json'); if (!fs.existsSync(ip)) { t.check('index.json présent', false, ip); return; }
  const idx = JSON.parse(fs.readFileSync(ip, 'utf8')), [W, H] = idx.cellule_2x, [ax, ay] = idx.ancrage_pieds_2x, E = idx.echelle, EN = {};
  idx.entrees.forEach(e => { EN[e.espece + '|' + e.pose] = e; });
  t.check('12 robes (Holstein noir et blanc variées + rouge-pie + Montbéliarde)', idx.robes.length >= 12 && new Set(idx.robes.map(r => r.id)).size === idx.robes.length, idx.robes.map(r => r.id).join(' '));
  t.check('au moins 2 robes rouges / Montbéliarde', idx.robes.filter(r => r.couleur_base === 'rouge').length >= 2, '');
  const manquantes = Object.keys(FRAMES).filter(k => !EN[k]); t.check('toutes les poses demandées sont livrées (vache, veau, paire veau + éleveur, éleveur au biberon)', manquantes.length === 0, manquantes.join(' '));
  t.check('nombres de frames : mange 4, rumine 3, couchée 2, marche 6, recule 4, traite 2, lèche 3, veau tète 3', Object.entries(FRAMES).every(([k, n]) => !EN[k] || EN[k].frames === n), Object.entries(FRAMES).filter(([k, n]) => EN[k] && EN[k].frames !== n).map(([k]) => k).join(' '));
  for (const p of ['debout', 'marche', 'recule']) t.check('vache « ' + p + ' » : 8 directions', EN['vache|' + p] && JSON.stringify(EN['vache|' + p].directions) === JSON.stringify(D8), '');
  for (const k of Object.keys(FRAMES)) if (EN[k] && !['vache|debout', 'vache|marche', 'vache|recule', 'veau|marche', 'eleveur_biberon|biberon', 'eleveur_biberon|seau_tetines'].includes(k)) t.check(k + ' : au moins 4 directions (alignées sur la grille)', EN[k].directions.length >= 4, '');
  t.check('échelle : vache de 2,4 m = 134 px @2x / 67 px @1x (≥ 60 px @1x), 1,75 m = 85 px @2x', Math.abs(E.vache_24m_px_2x - 134.4) < 1 && E.vache_24m_px_1x >= 60 && Math.abs(E.humain_175_px_2x - 85) < 0.5 && Math.abs(E.px_par_m_sol_2x - 56) < 0.1, JSON.stringify([E.vache_24m_px_2x, E.vache_24m_px_1x, E.humain_175_px_2x]));
  let manque = [], dim = [], rgba = [];
  for (const e of idx.entrees) {
    const fich = []; const rs = e.robes || [null];
    for (const r of rs) for (const k of ['fichier_2x', 'fichier_1x']) fich.push([r ? e[k].replace('{robe}', r) : e[k], k === 'fichier_1x' ? 2 : 1]);
    fich.push([e.ombre_2x, 1], [e.ombre_1x, 2]);
    for (const [f, sc] of fich) { const fp = path.join(DIR, f); if (!fs.existsSync(fp)) { manque.push(f); continue; }
      const q = png(fp); if (q.w !== (e.cellule_2x[0] / sc) * e.frames || q.h !== (e.cellule_2x[1] / sc) * e.directions.length) dim.push(f + ' ' + q.w + 'x' + q.h); if (q.type !== 6 && q.type !== 4) rgba.push(f); }
  }
  t.check('tous les atlas (@2x, @1x, ombres séparées, une robe par fichier) existent', manque.length === 0, manque.slice(0, 3).join(' '));
  t.check('dimensions = frames x cellule x directions ; canal alpha', dim.length === 0 && rgba.length === 0, dim.slice(0, 3).join(' ') + ' ' + rgba.slice(0, 3).join(' '));
  // cellules sans découpe : bbox alpha strictement à l'intérieur de la cellule
  let coupes = [], vides = 0; for (const e of idx.entrees) for (const [k, bb] of Object.entries(e.bbox_alpha_2x)) { if (!bb) { vides++; continue; } if (bb[0] <= 0 || bb[1] <= 0 || bb[2] >= e.cellule_2x[0] || bb[3] >= e.cellule_2x[1]) coupes.push(e.espece + '|' + e.pose + '|' + k); }
  t.check('aucune cellule découpée au bord, aucune cellule vide', coupes.length === 0 && vides === 0, coupes.slice(0, 4).join(' '));
  // pieds sur l'ancre : centre des 4 sabots (ou de ceux posés) près de l'ancre ; sabot au sol = hauteur < 3 cm (se pose / se lève), sans patinage = < 2 cm
  let hors = [], n = 0;
  for (const e of idx.entrees) { if (!e.pieds_px_2x || /couche/.test(e.pose)) continue;
    for (const [k, ps] of Object.entries(e.pieds_px_2x)) { const sol = ps.filter(p => p[2] < 0.03); if (sol.length < 2) { hors.push(e.pose + ' ' + k + ' : <2 sabots au sol'); continue; }   // 3 cm = 1,4 px @2x : sabot qui se pose ou qui se lève
      const cx = ps.reduce((a, p) => a + p[0], 0) / 4, cy = ps.reduce((a, p) => a + p[1], 0) / 4; n++; if (Math.abs(cx - ax) > 24 || Math.abs(cy - ay) > 24) hors.push(e.espece + '|' + e.pose + ' ' + k + ' (' + (cx - ax).toFixed(0) + ',' + (cy - ay).toFixed(0) + ')'); } }
  t.check('pieds sur l\'ancre : centre des 4 sabots à ≤ 24 px de l\'ancre, ≥ 2 sabots à moins de 3 cm du sol, dans ' + n + ' cellules', hors.length === 0 && n > 100, hors.slice(0, 4).join(' ; '));
  // boucle de marche : pas de glissement des sabots posés (déplacement du sprite = avance par frame), boucle fermée
  for (const k of ['vache|marche', 'vache|recule', 'veau|marche']) { const e = EN[k]; if (!e) continue; const nf = e.frames, adv = e.avance_par_frame_m, ppm = E.px_par_m_sol_2x; let pire = 0, paires = 0;
    t.check(k + ' : boucle, avance par frame ' + (adv > 0 ? '> 0 (avance)' : '< 0 (recule)'), e.boucle === true && (k.endsWith('recule') ? adv < 0 : adv > 0), String(adv));
    for (const d of e.directions) { const [vx, vy] = VEC[d], nn = Math.hypot(vx, vy), ex = (vx / nn + vy / nn) / Math.SQRT2 * ppm, ey = (vx / nn - vy / nn) / Math.SQRT2 * ppm * 0.5;
      for (let f = 0; f < nf; f++) { const a = e.pieds_px_2x[f + '_' + d], b = e.pieds_px_2x[((f + 1) % nf) + '_' + d]; a.forEach((p, i) => { const q = b[i]; if (p[2] < 0.02 && q[2] < 0.02) { paires++; pire = Math.max(pire, Math.hypot(q[0] - p[0] + adv * ex, q[1] - p[1] + adv * ey)); } }); } }
    t.check(k + ' : appui sans patinage (écart max d\'un sabot posé ' + pire.toFixed(2) + ' px @2x sur ' + paires + ' paires, tolérance 1,5)', paires > 20 && pire <= 1.5, ''); }
  // éleveur au biberon : bouche du veau atteinte, bouche renseignée
  const pb = EN['paire_biberon|tete_biberon']; t.check('paire veau + éleveur au biberon : position de la bouche du veau fournie pour chaque frame et direction', pb && Object.keys(pb.bouche_px_2x || {}).length === 12, pb ? String(Object.keys(pb.bouche_px_2x || {}).length) : 'absente');
  const r = cp.spawnSync('python3', [path.join('tools', 'factory_ai', 'blender_vaches.py'), '--verifier', '--sortie', DIR], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  t.check('blender_vaches.py --verifier (caméra du gabarit, pieds, cellules, boucle, 12 robes, ≥ 60 px @1x) : code 0', r.status === 0, (r.stdout || '').split('\n').filter(l => /manqu|découp|pieds|patinage|boucle/.test(l)).slice(0, 3).join(' | '));
  // le jeu par défaut ne change pas
  for (const f of ['city.html', 'game.template.html']) { const s = fs.readFileSync(path.join(RACINE, 'wall-street-empire', f), 'utf8'); t.check(f + ' : aucun branchement des vaches 3D (rendu par défaut inchangé)', !s.includes('vaches_v1') && !s.includes('__V1') && !s.includes('lvCow_v1'), ''); }
  // la copie de test se fabrique et ne touche que la copie
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'v1-')), 'city_v1.html');
  const b = cp.spawnSync('python3', [path.join('wall-street-empire', 'tools', 'vaches_v1_test_build.py'), tmp], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  const out = fs.existsSync(tmp) ? fs.readFileSync(tmp, 'utf8') : '';
  t.check('vaches_v1_test_build.py fabrique une copie : lvCow() aiguille vers __V1, ancienne vache gardée (lvCow_v1)', b.status === 0 && out.includes('window.__V1') && out.includes('function lvCow_v1(g, x, y, m, o) {') && out.includes('lvCow_v1(g, x, y, m, o); }'), (b.stderr || '').slice(0, 200));
};
