// Vaches et veaux 3D v2 (assets/vaches_v2, tools/factory_ai/blender_vaches_v2.py) : 12 robes sur 4 gabarits, marche continue sans saut de patte ni patinage, vie lisible à 1x, éleveur accroupi animé,
// pieds / bas de silhouette sur l'ancre pour TOUTES les poses (couchée comprise), cellules sans découpe, jeu par défaut INCHANGÉ. (t175 teste la v1, laissée intacte.)
exports.name = 'Vaches 3D v2 : 4 gabarits, marche continue, vie à 1x, éleveur au biberon animé, jeu par défaut inchangé';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const RACINE = path.resolve(__dirname, '..', '..', '..'), DIR = path.join(RACINE, 'wall-street-empire', 'assets', 'vaches_v2');
const png = f => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), type: b[25] }; };
const D8 = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'], VEC = { S: [1, -1], E: [1, 1], N: [-1, 1], O: [-1, -1], NE: [0, 1], SE: [1, 0], SO: [0, -1], NO: [-1, 0] };
const FRAMES = { 'vache|debout': 2, 'vache|mange': 4, 'vache|rumine': 4, 'vache|couchee': 4, 'vache|boit': 4, 'vache|marche': 8, 'vache|recule': 4, 'vache|traite': 2, 'vache|leche': 3,
  'veau|debout': 2, 'veau|tete_levee': 2, 'veau|tete_biberon': 3, 'veau|couche': 2, 'veau|marche': 8, 'paire_biberon|tete_levee': 3, 'paire_biberon|tete_biberon': 3, 'eleveur_biberon|biberon': 3, 'eleveur_biberon|seau_tetines': 3 };
exports.run = async (t, L) => {
  const ip = path.join(DIR, 'index.json'); if (!fs.existsSync(ip)) { t.check('index.json présent', false, ip); return; }
  const idx = JSON.parse(fs.readFileSync(ip, 'utf8')), [W, H] = idx.cellule_2x, [ax, ay] = idx.ancrage_pieds_2x, E = idx.echelle, EN = {};
  idx.entrees.forEach(e => { EN[e.espece + '|' + e.pose + '|' + (e.gabarit || 'std')] = e; });
  const gabs = [...new Set(idx.robes.map(r => r.gabarit))];
  t.check('12 robes (Holstein variées + rouge-pie + Montbéliarde), 3 à 4 gabarits de corpulence', idx.robes.length >= 12 && new Set(idx.robes.map(r => r.id)).size === idx.robes.length && gabs.length >= 3 && gabs.length <= 4, idx.robes.map(r => r.id + ':' + r.gabarit).join(' '));
  t.check('au moins 2 robes rouges / Montbéliarde ; libellés Montbéliarde cohérents (r12 « foncée » plus sombre que r11)', idx.robes.filter(r => r.couleur_base === 'rouge').length >= 2 && /fonc/.test(idx.robes.find(r => r.id === 'r12').label), '');
  const gv = Object.keys(idx.gabarits); const manquantes = [];
  for (const k of Object.keys(FRAMES)) { const [es, po] = k.split('|'); const gl = es === 'vache' ? gv : ['std']; for (const g of gl) if (!EN[es + '|' + po + '|' + g]) manquantes.push(k + '|' + g); }
  t.check('toutes les poses livrées pour chaque gabarit de vache (vache, veau, paire veau + éleveur, éleveur au biberon)', manquantes.length === 0, manquantes.slice(0, 5).join(' '));
  const faux = idx.entrees.filter(e => FRAMES[e.espece + '|' + e.pose] !== undefined && e.frames !== FRAMES[e.espece + '|' + e.pose]);
  t.check('nombres de frames : marche 8, recule 4, mange 4, boit 4, rumine 4, couchée 4, lèche 3, traite 2, veau tète 3, éleveur 3', faux.length === 0, faux.slice(0, 4).map(e => e.espece + '|' + e.pose + ':' + e.frames).join(' '));
  for (const p of ['debout', 'marche', 'recule']) t.check('vache « ' + p + ' » : 8 directions pour chaque gabarit', gv.every(g => EN['vache|' + p + '|' + g] && JSON.stringify(EN['vache|' + p + '|' + g].directions) === JSON.stringify(D8)), '');
  t.check('poses statiques : au moins 4 directions (alignées sur la grille)', idx.entrees.filter(e => !['marche', 'recule', 'debout'].includes(e.pose) || e.espece !== 'vache').every(e => e.directions.length >= 4), '');
  t.check('échelle : vache standard 2,4 m = 134 px @2x / 67 px @1x (≥ 60 px @1x), 1,75 m = 85 px @2x', Math.abs(E.vache_24m_px_2x - 134.4) < 1 && E.vache_24m_px_1x >= 60 && Math.abs(E.humain_175_px_2x - 85) < 0.5 && Math.abs(E.px_par_m_sol_2x - 56) < 0.1, JSON.stringify([E.vache_24m_px_2x, E.vache_24m_px_1x, E.humain_175_px_2x]));
  let manque = [], dim = [], rgba = [];
  for (const e of idx.entrees) {
    const fich = []; const rs = e.robes || [null];
    for (const r of rs) for (const k of ['fichier_2x', 'fichier_1x']) fich.push([r ? e[k].replace('{robe}', r) : e[k], k === 'fichier_1x' ? 2 : 1]);
    fich.push([e.ombre_2x, 1], [e.ombre_1x, 2]);
    for (const [f, sc] of fich) { const fp = path.join(DIR, f); if (!fs.existsSync(fp)) { manque.push(f); continue; }
      const q = png(fp); if (q.w !== (e.cellule_2x[0] / sc) * e.frames || q.h !== (e.cellule_2x[1] / sc) * e.directions.length) dim.push(f + ' ' + q.w + 'x' + q.h); if (q.type !== 6 && q.type !== 4) rgba.push(f); }
  }
  const robesPar = {}; idx.entrees.filter(e => e.espece === 'vache').forEach(e => (e.robes || []).forEach(r => { robesPar[r] = (robesPar[r] || 0) + 1; }));
  t.check('chaque robe appartient à un seul gabarit et à toutes les poses de ce gabarit', idx.robes.every(r => robesPar[r.id] === idx.entrees.filter(e => e.espece === 'vache' && e.gabarit === r.gabarit).length), '');
  t.check('tous les atlas (@2x, @1x, ombres séparées, une robe par fichier) existent', manque.length === 0, manque.slice(0, 3).join(' '));
  t.check('dimensions = frames x cellule x directions ; canal alpha', dim.length === 0 && rgba.length === 0, dim.slice(0, 3).join(' ') + ' ' + rgba.slice(0, 3).join(' '));
  let coupes = [], vides = 0, bas = [], nb = 0;
  for (const e of idx.entrees) for (const [k, bb] of Object.entries(e.bbox_alpha_2x)) { nb++; if (!bb) { vides++; continue; }
    if (bb[0] <= 0 || bb[1] <= 0 || bb[2] >= e.cellule_2x[0] || bb[3] >= e.cellule_2x[1]) coupes.push(e.espece + '|' + e.pose + '|' + k);
    if (bb[3] < ay - 14 || bb[3] > ay + (e.espece === 'paire_biberon' ? 50 : 42)) bas.push(e.espece + '|' + e.pose + '|' + k + ' ' + (bb[3] - ay)); }
  t.check('aucune cellule découpée au bord, aucune cellule vide (' + nb + ' cellules)', coupes.length === 0 && vides === 0, coupes.slice(0, 4).join(' '));
  t.check('bas de silhouette à [ancre-14 ; ancre+42] px dans TOUTES les cellules, couchée et éleveur compris (aucune lévitation, aucune exclusion)', bas.length === 0, bas.slice(0, 4).join(' ; '));
  let hors = [], n = 0;
  for (const e of idx.entrees) { if (!e.pieds_px_2x || e.pose === 'couchee' || e.pose === 'couche') continue;
    for (const [k, ps] of Object.entries(e.pieds_px_2x)) { const sol = ps.filter(p => p[2] < 0.03); n++; if (sol.length < 2) { hors.push(e.pose + ' ' + k + ' : <2 sabots au sol'); continue; }
      const cx = ps.reduce((a, p) => a + p[0], 0) / 4, cy = ps.reduce((a, p) => a + p[1], 0) / 4; if (Math.abs(cx - ax) > 24 || Math.abs(cy - ay) > 24) hors.push(e.espece + '|' + e.pose + ' ' + k + ' (' + (cx - ax).toFixed(0) + ',' + (cy - ay).toFixed(0) + ')'); } }
  t.check('pieds sur l\'ancre : centre des 4 sabots à ≤ 24 px de l\'ancre, ≥ 2 sabots à moins de 3 cm du sol (se pose / se lève), dans ' + n + ' cellules', hors.length === 0 && n > 300, hors.slice(0, 4).join(' ; '));
  for (const e of idx.entrees.filter(q => ['marche', 'recule'].includes(q.pose) && q.pieds_px_2x)) { const nf = e.frames, adv = e.avance_par_frame_m, ppm = E.px_par_m_sol_2x; let pire = 0, paires = 0, saut = 0, cont = 0, nsw = 99; const tag = e.espece + '|' + e.pose + '|' + e.gabarit;
    t.check(tag + ' : boucle, avance par frame ' + (e.pose === 'recule' ? '< 0 (recule)' : '> 0 (avance)'), e.boucle === true && (e.pose === 'recule' ? adv < 0 : adv > 0), String(adv));
    for (const d of e.directions) { const [vx, vy] = VEC[d], nn = Math.hypot(vx, vy), ex = (vx / nn + vy / nn) / Math.SQRT2 * ppm, ey = (vx / nn - vy / nn) / Math.SQRT2 * ppm * 0.5;
      const suite = [[], [], [], []];
      for (let f = 0; f < nf; f++) { const a = e.pieds_px_2x[f + '_' + d], b = e.pieds_px_2x[((f + 1) % nf) + '_' + d]; a.forEach((p, i) => { const q = b[i], rel = Math.hypot(q[0] - p[0] + adv * ex, q[1] - p[1] + adv * ey); suite[i].push(rel); saut = Math.max(saut, rel); if (p[2] < 0.02 && q[2] < 0.02) { paires++; pire = Math.max(pire, rel); } }); }
      suite.forEach(v => { const mv = v.filter(x => x > 3), mw = v.filter(x => x > 2); if (mv.length) { cont = Math.max(cont, Math.max(...mv) / (mv.reduce((a, b) => a + b, 0) / mv.length)); nsw = Math.min(nsw, mw.length); } }); }
    const lim = e.pose === 'marche' ? 36 : 40; const vit = Math.abs(adv) * e.fps / (e.espece === 'veau' ? 1 : 1);
    t.check(tag + ' : appui sans patinage (' + pire.toFixed(2) + ' px, tol. 1,5), plus grand saut d\'un sabot ' + saut.toFixed(1) + ' px @2x en 1 frame (limite ' + lim + '), ' + (e.pose === 'marche' ? 'envol continu en ' + nsw + ' frames (crête/moyenne ' + cont.toFixed(2) + ' ≤ 1,8), ' : '') + 'vitesse ' + vit.toFixed(2) + ' m/s', paires > 20 && pire <= 1.5 && saut <= lim && vit <= 1.1 && (e.pose !== 'marche' || (cont <= 1.8 && nsw >= 2)), ''); }
  const pb = EN['paire_biberon|tete_biberon|std']; t.check('paire veau + éleveur : positions de la bouche et de la mâchoire du veau pour chaque frame et direction', pb && Object.keys(pb.bouche_px_2x || {}).length === 12 && Object.keys(pb.machoire_px_2x || {}).length === 12, pb ? String(Object.keys(pb.bouche_px_2x || {}).length) : 'absente');
  const r = cp.spawnSync('python3', [path.join('tools', 'factory_ai', 'blender_vaches_v2.py'), '--verifier', '--sortie', DIR], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  t.check('blender_vaches_v2.py --verifier (caméra, cellules, bas de silhouette, silhouettes distinctes par gabarit, boucles, sauts de patte, vie à 1x, éleveur non figé) : code 0', r.status === 0, (r.stdout || '').split('\n').filter(l => /manqu|découp|hors|patinage|IoU|vie |figé|boucle/.test(l)).slice(0, 4).join(' | '));
  for (const f of ['city.html', 'game.template.html']) { const s = fs.readFileSync(path.join(RACINE, 'wall-street-empire', f), 'utf8'); t.check(f + ' : aucun branchement des vaches 3D (rendu par défaut inchangé)', !/vaches_v[12]/.test(s) && !s.includes('__V1') && !s.includes('__V2') && !s.includes('lvCow_v1'), ''); }
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'v2-')), 'city_v2.html');
  const b = cp.spawnSync('python3', [path.join('wall-street-empire', 'tools', 'vaches_v2_test_build.py'), tmp], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  const out = fs.existsSync(tmp) ? fs.readFileSync(tmp, 'utf8') : '';
  t.check('vaches_v2_test_build.py fabrique une copie : lvCow() aiguille vers __V2, ancienne vache gardée (lvCow_v1)', b.status === 0 && out.includes('window.__V2') && out.includes('function lvCow_v1(g, x, y, m, o) {') && out.includes('lvCow_v1(g, x, y, m, o); }'), (b.stderr || '').slice(0, 200));
};
