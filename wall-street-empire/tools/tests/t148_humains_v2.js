// Acteurs humains 3D (assets/humains_v2, tools/factory_ai/blender_humains.py) : atlas, index, échelle, pieds au sol, et rendu par défaut du jeu INCHANGÉ (la copie de test seule utilise les sprites).
exports.name = 'Humains 3D v2 : atlas 8 directions, échelle 1,75 m, jeu par défaut inchangé';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const RACINE = path.resolve(__dirname, '..', '..', '..'), DIR = path.join(RACINE, 'wall-street-empire', 'assets', 'humains_v2');
const png = f => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), type: b[25] }; };
exports.run = async (t, L) => {
  const ip = path.join(DIR, 'index.json'); if (!fs.existsSync(ip)) { t.check('index.json présent', false, ip); return; }
  const idx = JSON.parse(fs.readFileSync(ip, 'utf8')), [W, H] = idx.cellule_2x, E = idx.echelle;
  const persos = Object.keys(idx.personnages), poses = new Set(idx.entrees.map(e => e.pose));
  t.check('≥ 12 personnages (sexes et corpulences variés)', persos.length >= 12, persos.length + ' : ' + persos.join(', '));
  t.check('sexes des deux types et au moins un enfant (< 1,4 m) et un gabarit fort (corpulence ≥ 1,15)', persos.some(p => idx.personnages[p].sexe === 'f') && persos.some(p => idx.personnages[p].sexe === 'm') && persos.some(p => idx.personnages[p].taille_m < 1.4) && persos.some(p => idx.personnages[p].corpulence >= 1.15), '');
  for (const p of ['marche', 'travail_penche', 'porte_caisse', 'brouette', 'tuyau', 'tablette', 'machine', 'assis']) t.check('pose d\'action « ' + p + ' » livrée', poses.has(p), '');
  t.check('8 directions N NE E SE S SO O NO', JSON.stringify(idx.directions) === JSON.stringify(['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO']), '');
  t.check('marche : 4 frames', idx.entrees.filter(e => e.pose === 'marche').every(e => e.frames === 4), '');
  t.check('échelle : 1,75 m = 85 px @2x (48,55 px/m vertical = 8,091 x 792 / 132) et 42,5 px @1x', Math.abs(E.humain_175_px_2x - 85) < 0.5 && Math.abs(E.px_par_m_vertical_2x - 8.091 * 792 / 132) < 0.1 && Math.abs(E.humain_175_px_1x - 42.5) < 0.3, JSON.stringify([E.humain_175_px_2x, E.px_par_m_vertical_2x]));
  let manque = [], dim = [], rgba = [];
  for (const e of idx.entrees) for (const [k, sc] of [['fichier_2x', 1], ['ombre_2x', 1], ['fichier_1x', 2], ['ombre_1x', 2]]) {
    const f = path.join(DIR, e[k]); if (!fs.existsSync(f)) { manque.push(e[k]); continue; }
    const q = png(f); if (q.w !== (W / sc) * e.frames || q.h !== (H / sc) * 8) dim.push(e[k] + ' ' + q.w + 'x' + q.h); if (q.type !== 6 && q.type !== 4) rgba.push(e[k]);
  }
  t.check('tous les atlas (@2x, @1x, ombres) existent', manque.length === 0, manque.slice(0, 3).join(' '));
  t.check('dimensions = frames x cellule, 8 lignes de directions ; canal alpha', dim.length === 0 && rgba.length === 0, dim.slice(0, 3).join(' ') + ' ' + rgba.slice(0, 3).join(' '));
  const r = cp.spawnSync('python3', [path.join('tools', 'factory_ai', 'blender_humains.py'), '--verifier', '--sortie', DIR], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  t.check('blender_humains.py --verifier (caméra du gabarit, pieds au sol, aucune cellule découpée, stature ±) : code 0', r.status === 0, (r.stdout || '').split('\n').filter(l => /découpées|pieds|stature|cellules/.test(l)).slice(0, 3).join(' | ') + (r.stderr || '').slice(-150));
  // le jeu par défaut ne change pas
  // (le bloc « VILLE VIVANTE » de l'interrupteur ?vie=1 charge assets/humains_v2 pour les piétons des rues : éteint par défaut, voir t191 ; hors de ce bloc, aucun branchement)
  for (const f of ['city.html', 'game.template.html']) { let s = fs.readFileSync(path.join(RACINE, 'wall-street-empire', f), 'utf8'); const a = s.indexOf('VILLE VIVANTE : interrupteur d\'URL ?vie=1'), z = s.indexOf('function drawSky(now)'); if (a >= 0 && z > a) s = s.slice(0, a) + s.slice(z);
    t.check(f + ' : aucun branchement des acteurs 3D hors de l\'interrupteur ?vie=1 (rendu par défaut inchangé)', !s.includes('__H2') && !s.includes('humains_v2') && !s.includes('person_v1'), ''); }
  // la copie de test se fabrique et ne touche que la copie
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'h2-')), 'city_h2.html');
  const b = cp.spawnSync('python3', [path.join('wall-street-empire', 'tools', 'humains_v2_test_build.py'), tmp], { cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 });
  const out = fs.existsSync(tmp) ? fs.readFileSync(tmp, 'utf8') : '';
  t.check('humains_v2_test_build.py fabrique une copie : person() aiguille vers __H2, ancienne poupée gardée (person_v1)', b.status === 0 && out.includes('window.__H2') && out.includes('function person_v1(g, x, y, o) {') && out.includes('return person_v1(g, x, y, o)'), (b.stderr || '').slice(-150));
};
