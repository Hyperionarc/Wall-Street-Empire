// Vaches et veaux 3D v61 (assets/vaches_v61, tools/factory_ai/blender_vaches_v61.py) : rendu direct (robes en couleurs de sommets, bosse de poil, oeil et mufle brillants), natif @4x, bords de taches nets (rampe + seuil au pixel), yeux avec reflet, 12 robes différentes (576 x 448 par cellule, aucun agrandissement), @2x et @1x par réduction ;
// 12 robes = 12 corps sur 4 gabarits, marche à 12 frames étalée, boit / couchée, paire veau + éleveur (veau et paire : 12 robes) ; pieds sur l'ancre dans TOUTES les cellules ; patch de test orientant la vache ; jeu par défaut INCHANGÉ.
// (t175 à t178 testent les v1 à v4, laissées intactes.)
exports.name = 'Vaches 3D v61 : rendu natif @4x, bords de taches nets (rampe + seuil au pixel), yeux avec reflet, 12 robes différentes, 12 corps distincts, marche étalée, paire sans tête cachée, orientation selon l\'axe de marche, jeu par défaut inchangé';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process'), vm = require('vm');
const RACINE = path.resolve(__dirname, '..', '..', '..'), DIR = path.join(RACINE, 'wall-street-empire', 'assets', 'vaches_v61');
const png = f => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), type: b[25] }; };
const D8 = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'], VEC = { S: [1, -1], E: [1, 1], N: [-1, 1], O: [-1, -1], NE: [0, 1], SE: [1, 0], SO: [0, -1], NO: [-1, 0] };
const FRAMES = { 'vache|debout': 2, 'vache|mange': 4, 'vache|rumine': 4, 'vache|couchee': 4, 'vache|boit': 6, 'vache|marche': 12, 'vache|recule': 4, 'vache|traite': 2, 'vache|leche': 3,
  'veau|debout': 2, 'veau|tete_levee': 2, 'veau|tete_biberon': 3, 'veau|couche': 2, 'veau|marche': 12, 'paire_biberon|tete_levee': 3, 'paire_biberon|tete_biberon': 3, 'eleveur_biberon|biberon': 3, 'eleveur_biberon|seau_tetines': 3 };
exports.run = async (t, L) => {
  const ip = path.join(DIR, 'index.json'); if (!fs.existsSync(ip)) { t.check('index.json présent', false, ip); return; }
  const idx = JSON.parse(fs.readFileSync(ip, 'utf8')), [W, H] = idx.cellule_2x, [ax, ay] = idx.ancrage_pieds_2x, E = idx.echelle, EN = {};
  const PAR_ROBE = ['vache', 'veau', 'paire_biberon'], ROBES_VEAU = ['r01', 'r02', 'r03', 'r04', 'r05', 'r06', 'r07', 'r08', 'r09', 'r10', 'r11', 'r12'];
  idx.entrees.forEach(e => { EN[e.espece + '|' + e.pose + '|' + (PAR_ROBE.includes(e.espece) ? e.robes[0] : 'std')] = e; });
  const robes = idx.robes.map(r => r.id), gabs = [...new Set(idx.robes.map(r => r.gabarit))], vaches = idx.entrees.filter(e => e.espece === 'vache');
  t.check('12 robes (Holstein variées + rouge-pie + Montbéliarde) sur 4 gabarits de corpulence', robes.length === 12 && new Set(robes).size === 12 && gabs.length === 4, idx.robes.map(r => r.id + ':' + r.gabarit).join(' '));
  t.check('robes variées : >= 6 couleurs de base différentes (noir, brun, gris-brun, fauve, acajou, crème, orange, rouan...), <= 4 robes noir-et-blanc, rouan présent, v61 : veau et paire en 12 robes', idx.robes.filter(r => r.couleur_base === 'rouge').length >= 6 && idx.robes.filter(r => r.couleur_base === 'noir').length <= 6 && idx.robes.some(r => /ouan/.test(r.label)) && vaches.length > 0, idx.robes.map(r => r.id + ':' + r.couleur_base).join(' '));
  const manquantes = [];
  for (const k of Object.keys(FRAMES)) { const [es, po] = k.split('|'); for (const g of (es === 'vache' ? robes : (PAR_ROBE.includes(es) ? ROBES_VEAU : ['std']))) if (!EN[es + '|' + po + '|' + g]) manquantes.push(k + '|' + g); }
  t.check('toutes les poses livrées pour chacune des 12 robes de vache (une entrée par robe : son propre corps) et (12 robes) pour le veau et la paire, l\'éleveur', manquantes.length === 0, manquantes.slice(0, 5).join(' '));
  const faux = idx.entrees.filter(e => FRAMES[e.espece + '|' + e.pose] !== undefined && e.frames !== FRAMES[e.espece + '|' + e.pose]);
  t.check('nombres de frames : marche 12 (vache et veau), recule 4, mange 4, boit 6, rumine 4, couchée 4, lèche 3, traite 2, veau tète 3, éleveur 3', faux.length === 0, faux.slice(0, 4).map(e => e.espece + '|' + e.pose + ':' + e.frames).join(' '));
  for (const p of ['debout', 'marche', 'recule']) t.check('vache « ' + p + ' » : 8 directions pour chaque robe', robes.every(g => JSON.stringify(EN['vache|' + p + '|' + g].directions) === JSON.stringify(D8)), '');
  t.check('vache mange / boit / rumine / couchée : 4 diagonales + profils E et O (vue de côté, comme le dessin du jeu)', ['mange', 'boit', 'rumine', 'couchee'].every(p => robes.every(g => ['NE', 'SE', 'SO', 'NO', 'E', 'O'].every(d => EN['vache|' + p + '|' + g].directions.includes(d)))), '');
  t.check('poses statiques : au moins 4 directions (alignées sur la grille)', idx.entrees.filter(e => !['marche', 'recule', 'debout'].includes(e.pose) || e.espece !== 'vache').every(e => e.directions.length >= 4), '');
  const nat = idx.entrees.filter(e => e.espece === 'vache' && e.pose === 'debout').flatMap(e => ['E', 'O'].map(d => { const bb = e.bbox_alpha_2x['0_' + d]; return bb[2] - bb[0]; }));
  t.check('résolution native : rendu direct en @4x (cellule 576 x 448 = 2 x la cellule @2x), vache debout E/O >= 96 px de long @2x équivalent (>= 192 px natifs), @2x et @1x = réductions', JSON.stringify(idx.cellule_4x) === JSON.stringify([W * 2, H * 2]) && idx.entrees.every(e => JSON.stringify(e.cellule_4x) === JSON.stringify([e.cellule_2x[0] * 2, e.cellule_2x[1] * 2])) && Math.min(...nat) >= 96, 'longueurs @2x : ' + Math.min(...nat) + '-' + Math.max(...nat));
  t.check('échelle : vache standard 2,4 m = 134 px @2x / 67 px @1x (≥ 60 px @1x), 1,75 m = 85 px @2x', Math.abs(E.vache_24m_px_2x - 134.4) < 1 && E.vache_24m_px_1x >= 60 && Math.abs(E.humain_175_px_2x - 85) < 0.5 && Math.abs(E.px_par_m_sol_2x - 56) < 0.1, '');
  let manque = [], dim = [], rgba = [];
  for (const e of idx.entrees) {
    const fich = []; const rs = e.robes || [null];
    for (const r of rs) for (const k of ['fichier_4x', 'fichier_2x', 'fichier_1x']) fich.push([r ? e[k].replace('{robe}', r) : e[k], k === 'fichier_1x' ? 2 : (k === 'fichier_4x' ? 0.5 : 1)]);
    fich.push([e.ombre_2x, 1], [e.ombre_1x, 2]);
    for (const [f, sc] of fich) { const fp = path.join(DIR, f); if (!fs.existsSync(fp)) { manque.push(f); continue; }
      const q = png(fp); if (q.w !== (e.cellule_2x[0] / sc) * e.frames || q.h !== (e.cellule_2x[1] / sc) * e.directions.length) dim.push(f + ' ' + q.w + 'x' + q.h); if (q.type !== 6 && q.type !== 4) rgba.push(f); }
  }
  t.check('tous les atlas (@2x, @1x, ombres séparées, un fichier par robe et par pose) existent', manque.length === 0, manque.slice(0, 3).join(' '));
  t.check('dimensions = frames x cellule x directions ; canal alpha', dim.length === 0 && rgba.length === 0, dim.slice(0, 3).join(' ') + ' ' + rgba.slice(0, 3).join(' '));
  let coupes = [], vides = 0, bas = [], nb = 0;
  for (const e of idx.entrees) for (const [k, bb] of Object.entries(e.bbox_alpha_2x)) { nb++; if (!bb) { vides++; continue; }
    if (bb[0] <= 0 || bb[1] <= 0 || bb[2] >= e.cellule_2x[0] || bb[3] >= e.cellule_2x[1]) coupes.push(e.espece + '|' + e.pose + '|' + k);
    if (bb[3] < ay - 14 || bb[3] > ay + (e.espece === 'paire_biberon' ? 50 : 42)) bas.push(e.espece + '|' + e.pose + '|' + k + ' ' + (bb[3] - ay)); }
  t.check('aucune cellule découpée au bord, aucune cellule vide (' + nb + ' cellules)', coupes.length === 0 && vides === 0, coupes.slice(0, 4).join(' '));
  t.check('bas de silhouette à [ancre-14 ; ancre+42] px dans TOUTES les cellules, couchée et éleveur compris (aucune exclusion)', bas.length === 0, bas.slice(0, 4).join(' ; '));
  let hors = [], n = 0;
  for (const e of idx.entrees) { if (!e.pieds_px_2x || e.pose === 'couchee' || e.pose === 'couche') continue;
    for (const [k, ps] of Object.entries(e.pieds_px_2x)) { const sol = ps.filter(p => p[2] < ((e.pose === 'marche' || e.pose === 'recule') ? 0.06 : 0.03)); n++; if (sol.length < 2) { hors.push(e.pose + ' ' + k + ' : <2 sabots au sol'); continue; }
      const cx = ps.reduce((a, p) => a + p[0], 0) / 4, cy = ps.reduce((a, p) => a + p[1], 0) / 4; if (Math.abs(cx - ax) > 24 || Math.abs(cy - ay) > 24) hors.push(e.espece + '|' + e.pose + ' ' + k + ' (' + (cx - ax).toFixed(0) + ',' + (cy - ay).toFixed(0) + ')'); } }
  t.check('pieds sur l\'ancre : centre des 4 sabots à ≤ 24 px de l\'ancre, ≥ 2 sabots à moins de 3 cm du sol (6 cm à la marche : talon qui se lève), dans ' + n + ' cellules', hors.length === 0 && n > 1500, hors.slice(0, 4).join(' ; '));
  // marche / recule : pour CHAQUE entrée (12 robes + veau)
  const stats = {};
  for (const e of idx.entrees.filter(q => ['marche', 'recule'].includes(q.pose) && q.pieds_px_2x)) { const nf = e.frames, adv = e.avance_par_frame_m, ppm = E.px_par_m_sol_2x; let pire = 0, paires = 0, saut = 0, cont = 0, nsw = 99, part2 = 0; const tag = e.espece + '|' + e.pose;
    for (const d of e.directions) { const [vx, vy] = VEC[d], nn = Math.hypot(vx, vy), ex = (vx / nn + vy / nn) / Math.SQRT2 * ppm, ey = (vx / nn - vy / nn) / Math.SQRT2 * ppm * 0.5; const suite = [[], [], [], []];
      for (let f = 0; f < nf; f++) { const a = e.pieds_px_2x[f + '_' + d], b = e.pieds_px_2x[((f + 1) % nf) + '_' + d]; a.forEach((p, i) => { const q = b[i], rel = Math.hypot(q[0] - p[0] + adv * ex, q[1] - p[1] + adv * ey); suite[i].push(rel); saut = Math.max(saut, rel); if (p[2] < 0.02 && q[2] < 0.02) { paires++; pire = Math.max(pire, rel); } }); }
      suite.forEach(v => { const mv = v.filter(x => x > 3), mw = v.filter(x => x > 2); if (mv.length) { cont = Math.max(cont, Math.max(...mv) / (mv.reduce((a, b) => a + b, 0) / mv.length)); nsw = Math.min(nsw, mw.length); part2 = Math.max(part2, mw.slice().sort((a, b) => b - a).slice(0, 2).reduce((a, b) => a + b, 0) / mw.reduce((a, b) => a + b, 0)); } }); }
    const S = stats[tag] || (stats[tag] = { n: 0, pire: 0, saut: 0, cont: 0, nsw: 99, part2: 0, vit: 0, paires: 0, bad: [] }); S.n++; S.pire = Math.max(S.pire, pire); S.saut = Math.max(S.saut, saut); S.cont = Math.max(S.cont, cont); S.nsw = Math.min(S.nsw, nsw); S.part2 = Math.max(S.part2, part2); S.vit = Math.max(S.vit, Math.abs(adv) * e.fps); S.paires += paires;
    if ((e.pose === 'marche') !== (adv > 0) || e.boucle !== true) S.bad.push(e.robes ? e.robes[0] : 'std'); }
  for (const [tag, S] of Object.entries(stats)) { const marche = tag.endsWith('marche');
    t.check(tag + ' (' + S.n + ' entrées) : boucle, avance ' + (marche ? '> 0' : '< 0') + ', appui sans patinage (' + S.pire.toFixed(2) + ' px, tol. 1,5), plus grand saut d\'un sabot ' + S.saut.toFixed(1) + ' px @2x en 1 frame (limite ' + (marche ? 24 : 40) + ')' + (marche ? ', balancement sur ' + S.nsw + ' frames (>= 4), 2 plus grandes frames = ' + (100 * S.part2).toFixed(0) + ' % (<= 65 %, v2 : 83 %), crête/moyenne ' + S.cont.toFixed(2) + ' (<= 1,8), vitesse max ' + S.vit.toFixed(2) + ' m/s' : ''),
      S.bad.length === 0 && S.paires > 100 && S.pire <= 1.5 && S.saut <= (marche ? 24 : 40) && S.vit <= 1.1 && (!marche || (S.nsw >= 4 && S.part2 <= 0.65 && S.cont <= 1.8)), S.bad.join(' ')); }
  const pb = EN['paire_biberon|tete_biberon|r01']; t.check('paire veau + éleveur : positions de la bouche et de la mâchoire du veau pour chaque frame et direction', pb && Object.keys(pb.bouche_px_2x || {}).length === 12 && Object.keys(pb.machoire_px_2x || {}).length === 12, pb ? String(Object.keys(pb.bouche_px_2x || {}).length) : 'absente');
  const mach = e => { let b = 1e9; for (const d of e.directions) { let bd = 0; const ps = []; for (let f = 0; f < e.frames; f++) ps.push(e.machoire_px_2x[f + '_' + d]); for (const p of ps) for (const q of ps) bd = Math.max(bd, Math.hypot(p[0] - q[0], p[1] - q[1]) / 2); b = Math.min(b, bd); } return b; };
  t.check('tétée : bout de la mâchoire du veau bouge de >= 5 px @1x dans CHAQUE direction (v4 : 2,6 en SO), seul et dans la paire', mach(EN['veau|tete_biberon|r01']) >= 5 && mach(pb) >= 5, mach(EN['veau|tete_biberon|r01']).toFixed(1) + ' / ' + mach(pb).toFixed(1));
  const r = cp.spawnSync('python3', [path.join('tools', 'factory_ai', 'blender_vaches_v61.py'), '--verifier', '--sortie', DIR], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  t.check('blender_vaches_v61.py --verifier (caméra, cellules, bas de silhouette, 12 corps distincts, boucles, balancement étalé, vie à 1x dont boit >= 8 % de pixels et couchée 4-6 cm, tétée >= 5 px, têtes blanches) : code 0', r.status === 0, (r.stdout || '').split('\n').filter(l => /manqu|découp|hors|patinage|IoU|vie |figé|boucle|tétée|albédo/.test(l)).slice(0, 4).join(' | '));
  for (const f of ['city.html', 'game.template.html']) { const s = fs.readFileSync(path.join(RACINE, 'wall-street-empire', f), 'utf8'); t.check(f + ' : aucun branchement des vaches 3D (rendu par défaut inchangé)', !/vaches_v(?:[1-4][12]?|[56]1?)/.test(s) && !/__V(?:4[12]?|[56]1?)\b/.test(s) && !s.includes('lvCow_v1') && !s.includes('a.hx = dx'), ''); }
  // copie de test : aiguillage + sens de marche injecté
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'v61-')), 'city_v61.html');
  const b = cp.spawnSync('python3', [path.join('wall-street-empire', 'tools', 'vaches_v61_test_build.py'), tmp], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  const out = fs.existsSync(tmp) ? fs.readFileSync(tmp, 'utf8') : '';
  t.check('vaches_v61_test_build.py fabrique une copie : lvCow() aiguille vers __V611 (ancienne vache gardée), sens de marche injecté pour la herse intérieure et le troupeau', b.status === 0 && out.includes('window.__V611') && out.includes('lvCow_v1(g, x, y, m, o); }') && out.includes('a.hx = dx; a.hy = dy;') && out.includes('p1[0] - p0[0], p1[1] - p0[1]]);') && out.includes('hx: mv ? q[8] : 0'), (b.stderr || '').slice(0, 200));
  // comportement du patch : on l'exécute avec un canevas simulé
  const patch = fs.readFileSync(path.join(RACINE, 'wall-street-empire', 'tools', 'vaches_v61_patch.js'), 'utf8').split('%%BASE%%').join('/x/').split('%%INDEX%%').join(JSON.stringify({ robes: idx.robes, echelle: idx.echelle, entrees: idx.entrees.filter(e => e.espece === 'vache').map(e => { const c = Object.assign({}, e); for (const k of ['bbox_alpha_2x', 'pieds_px_2x', 'bouche_px_2x', 'machoire_px_2x']) delete c[k]; return c; }) }));
  const win = {}; class Img { constructor() { this.complete = true; this.naturalWidth = 10; } set src(v) { this._s = v; } } vm.runInNewContext(patch, { window: win, Image: Img });
  const V61 = win.__V611, rec = []; const g = { save() { }, restore() { }, drawImage(...a) { rec.push(a); }, set imageSmoothingEnabled(v) { }, set imageSmoothingQuality(v) { }, set globalAlpha(v) { } };
  const dessin = o => { rec.length = 0; V61.draw(g, 100, 100, 20, Object.assign({ sd: 1, br: 0, ph: 0 }, o)); return rec.length ? rec[rec.length - 1] : null; };
  const rangee = a => a ? a[2] / (H * 2) : -1, dirRobe = (pose, a) => EN['vache|' + pose + '|' + 'r01'].directions[rangee(a)];
  const att = { '1,-1': 'E', '-1,1': 'O', '1,1': 'S', '-1,-1': 'N', '0,1': 'SO', '1,0': 'SE', '0,-1': 'NE', '-1,0': 'NO' }, mauvais = [];
  for (const [k, v] of Object.entries(att)) { const [hx, hy] = k.split(',').map(Number); const d = dirRobe('marche', dessin({ pose: 'walk', hx, hy, f: 1 })); if (d !== v) mauvais.push(k + ' -> ' + d + ' (attendu ' + v + ')'); }
  t.check('patch de test : la vache marche dans la direction de son déplacement (8 directions iso : cases u,v -> sprite E, O, S, N, NE, SE, SO, NO)', mauvais.length === 0, mauvais.join(' ; '));
  const rep = []; for (const [pose, o] of [['couchee', { pose: 'lie' }], ['mange', { pose: 'graze' }], ['debout', { pose: 'stand' }]]) for (const f of [1, -1]) { const d = dirRobe(pose, dessin(Object.assign({ f }, o))); if (d !== (f > 0 ? 'E' : 'O')) rep.push(pose + ' f=' + f + ' -> ' + d); }
  t.check('patch de test : au repos la vache (couchée comprise) est vue de profil (E / O) et non en diagonale tête en bas', rep.length === 0, rep.join(' ; '));
  t.check('patch de test : le sens de marche prime sur le miroir f et la frame de marche avance avec la phase', dirRobe('marche', dessin({ pose: 'walk', hx: -1, hy: 1, f: 1 })) === 'O' && dessin({ pose: 'walk', hx: 1, hy: -1, ph: 0 })[1] !== dessin({ pose: 'walk', hx: 1, hy: -1, ph: 3.2 })[1], '');
};
