// Isométrie v2 (interrupteur ?iso=v2, désactivé par défaut) : (1) preuve sur vérité terrain (rendus synthétiques à pente source / pente 0,5), (2) outil d'audit tools/factory_ai/iso_audit.py,
// (3) rendu par défaut inchangé (aucun sprite remplacé sans l'interrupteur), (4) avec l'interrupteur : sprites remappés, volumes plus hauts, flanc de terre effacé, aucune erreur de page.
exports.name = 'Isométrie v2 (?iso=v2) : preuve, audit, défaut inchangé';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const RACINE = path.resolve(__dirname, '..', '..', '..');
const py = (args, opt = {}) => cp.spawnSync('python3', args, Object.assign({ cwd: RACINE, encoding: 'utf8', maxBuffer: 64 << 20 }, opt));
exports.run = async (t, L) => {
  // ---- 1. Vérité terrain
  const r = py([path.join('tools', 'factory_ai', 'test_iso_synth.py'), '--json']);
  let S = null; try { S = JSON.parse(r.stdout); } catch (e) { }
  t.check('vérité terrain : le script de preuve s\'exécute et conclut (code 0)', r.status === 0 && !!S, (r.stderr || '').slice(0, 160));
  if (S) {
    t.check('vérité terrain : IoU de silhouette contre le rendu à pente 0,5 : v2 > actuel + 0,10', S.iou_v2 > S.iou_actuel + 0.10, `actuel ${S.iou_actuel} → v2 ${S.iou_v2} sur ${S.n} volumes`);
    t.check('vérité terrain : erreur moyenne d\'ombrage v2 < 60 % de l\'actuelle', S.err_v2 < S.err_actuel * 0.6, `actuel ${S.err_actuel} → v2 ${S.err_v2}`);
    t.check('vérité terrain : aucun volume où v2 est moins bon que l\'écrasement actuel', S.cas_ou_v2_pire === 0, `${S.cas_ou_v2_pire} cas ; pire IoU v2 ${S.pires_v2}`);
    const hc = S.hors_calibrage; t.check('vérité terrain hors calibrage (pentes 0,64 / 0,72, volumes jamais vus) : v2 > actuel + 0,08, aucun cas pire', hc.iou_v2 > hc.iou_actuel + 0.08 && hc.cas_ou_v2_pire === 0, `actuel ${hc.iou_actuel} → v2 ${hc.iou_v2}`);
  }

  // ---- 2. Outil d'audit
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'isoaudit-'));
  const a = py([path.join('tools', 'factory_ai', 'iso_audit.py'), '--out', tmp]);
  t.check('iso_audit.py : s\'exécute sans erreur', a.status === 0, (a.stderr || a.stdout || '').slice(-200));
  let rows = [];
  try { const lines = fs.readFileSync(path.join(tmp, 'iso_audit.csv'), 'utf8').trim().split('\n'), head = lines[0].split(','); rows = lines.slice(1).map(l => { const v = l.split(','), o = {}; head.forEach((h, i) => o[h] = v[i]); return o; }); } catch (e) { }
  t.check('iso_audit.py : ≥ 60 couples (type, sprite) mesurés, dont l\'éolienne, la banque, l\'entrepôt, la centrale, la mine, l\'usine', rows.length >= 60 && ['wind', 'bank', 'wh', 'plant', 'miron', 'f2'].every(k => rows.some(x => x.type === k)), rows.length + ' lignes');
  t.check('iso_audit.py : classement par impact décroissant, rangs 1..n', rows.every((x, i) => +x.rang === i + 1 && (i === 0 || +rows[i - 1].impact >= +x.impact)), '');
  const wh = rows.find(x => x.type === 'wh'), pl = rows.find(x => x.type === 'plant');
  t.check('iso_audit.py : l\'entrepôt (pente 0,65) et la centrale (0,79) sont mesurés hors tolérance, hauteur v2 > hauteur actuelle', !!wh && !!pl && +wh.pente > 0.58 && +pl.pente > 0.58 && +wh.h_v2_m > +wh.h_actuelle_m && +pl.h_v2_m > +pl.h_actuelle_m * 1.5, wh && pl ? `wh ${wh.h_actuelle_m}→${wh.h_v2_m} m ; plant ${pl.h_actuelle_m}→${pl.h_v2_m} m` : '');
  t.check('iso_audit.py : liste priorisée (Markdown) écrite avec au moins une action rerendu_blender', fs.existsSync(path.join(tmp, 'iso_audit.md')) && rows.some(x => x.action === 'rerendu_blender'), '');

  // ---- 2 bis. Gabarit de caméra Blender : même caméra appliquée en numpy à un cube de n cases
  const gb = py([path.join('tools', 'factory_ai', 'blender_iso_gabarit.py'), '--sans-blender']);
  t.check('gabarit Blender : caméra ortho 60° / 45° => pente de dalle 0,500, largeur de losange = (l+p)/2 × ppc, 8,091 px/m vertical, pour 5 emprises (1×1, 2×1, 2×2, 3×3, 5×4)', gb.status === 0 && (gb.stdout.match(/ OK /g) || []).length === 5, (gb.stdout || gb.stderr || '').slice(-160));

  // ---- 3. Rendu par défaut inchangé
  const p0 = await L.newPage({ wait: 3500, query: 'rendu=ancien' });   // le défaut du jeu est maintenant ?rendu=aaa (iso reste éteint de toute façon : jamais audité) ; ?rendu=ancien = ancien rendu à l'identique
  const D = await p0.evaluate(() => { const W = window.WSE, T = W.iso2.T, ks = Object.keys(T), P = W.p2;
    return { on: W.iso2.on, n: ks.length, toutImg: ks.every(k => !P.img[k] || !P.img[k].ok || P.img[k].im instanceof HTMLImageElement), dims: ks.filter(k => P.dim[k] && P.dim[k].length !== 12).length, aSy: ks.filter(k => (P.dim[k][9] || 1) < 1).length }; });
  t.check('défaut : interrupteur éteint, table ISO2 embarquée (≥ 30 sprites)', D.on === false && D.n >= 30, `${D.n} sprites`);
  t.check('défaut : aucun sprite remplacé (tous restent des images d\'origine), entrées P2DIM d\'origine (12 valeurs), écrasement sy < 1 toujours appliqué', D.toutImg && D.dims === 0 && D.aSy >= 25, `sy<1 : ${D.aSy}`);
  // mesure du flanc dans l'image d'origine (défaut) : pixels sous l'arête basse de la dalle (pente vraie) avec la même géométrie que iso_geom
  const flankPx = (pg, name) => pg.evaluate(({ name }) => { const W = window.WSE, q = W.iso2.T[name], e = W.p2.img[name].im, nw = e.naturalWidth || e.width, nh = e.naturalHeight || e.height; if (!q) return null;
    const c = document.createElement('canvas'); c.width = nw; c.height = nh; const g = c.getContext('2d'); g.drawImage(e, 0, 0); const D = g.getImageData(0, 0, nw, nh).data;
    const d = W.p2.dim[name]; let yc, p, a = q.mw / 2 * (nw / q.w), cx = q.cx * (nw / q.w), tot = 0, bad = 0;
    if (W.iso2.on) { yc = d[8] * (nw / q.w); p = 0.5; } else { yc = q.yc * (nw / q.w); p = q.p; }
    for (let y = 0; y < nh; y++) for (let x = 0; x < nw; x++) { if (D[(y * nw + x) * 4 + 3] <= 40) continue; tot++; const edge = yc + p * (a - Math.abs(x - cx)); if (y > Math.max(yc, edge) + 3) bad++; }
    return { tot, bad, frac: bad / tot }; }, { name });
  const f0 = await flankPx(p0, 'mine_fer');
  t.check('défaut : la mine de fer garde son flanc de terre (> 1 % des pixels sous l\'arête basse)', f0 && f0.frac > 0.01, f0 ? (f0.frac * 100).toFixed(2) + ' %' : 'absent');
  t.check('défaut : aucune erreur de page', p0.errs.length === 0, p0.errs.slice(0, 2).join(' ; '));

  // ---- 4. Avec l'interrupteur
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }), p1 = await ctx.newPage(); p1.errs = [];
  p1.on('pageerror', e => p1.errs.push('pageerror: ' + e.message)); p1.on('console', m => { if (m.type() === 'error') p1.errs.push('console: ' + m.text()); }); p1.on('dialog', d => d.dismiss());
  await p1.goto(L.URL + (L.URL.includes('?') ? '&' : '?') + 'iso=v2', { timeout: 120000 }); await p1.waitForTimeout(3500);
  const V = await p1.evaluate(() => { const W = window.WSE, T = W.iso2.T, P = W.p2, ks = Object.keys(T);
    const rep = ks.filter(k => P.img[k] && P.img[k].ok && P.img[k].im instanceof HTMLCanvasElement), bad = rep.filter(k => { const d = P.dim[k], q = T[k]; return d.slice(0, 10).join() !== q.dim.slice(0, 10).join() || d[9] !== 1; });
    return { on: W.iso2.on, n: ks.length, rep: rep.length, bad: bad.length, nat: rep.every(k => P.img[k].im.naturalWidth > 0) }; });
  t.check('v2 : interrupteur allumé, ≥ 30 sprites remappés en canevas, P2DIM = table du build (sy = 1)', V.on === true && V.rep >= 30 && V.bad === 0 && V.nat, `${V.rep}/${V.n} remappés, ${V.bad} entrées fausses`);
  const H = await p1.evaluate(() => { const T = window.WSE.iso2.T, o = {}; ['centrale_charbon', 'centrale_nucleaire', 'usine_f4_mega', 'banque', 'entrepot', 'usine_moyenne_f2', 'mine_fer'].forEach(k => { const q = T[k]; o[k] = { p: q.p, sy: q.sy, su: q.su }; }); return o; });
  // hauteur du volume au-dessus du centre de dalle, en px d'origine et à l'échelle de l'écran : v2 / actuel = su / sy
  const gains = Object.keys(H).map(k => [k, H[k].su / H[k].sy]);
  t.check('v2 : volume au-dessus de la dalle plus haut qu\'avec l\'écrasement actuel (rapport su / sy) : centrale ≥ 1,7, nucléaire ≥ 1,5, usine moyenne ≥ 1,25, entrepôt ≥ 1,2', H.centrale_charbon.su / H.centrale_charbon.sy >= 1.7 && H.centrale_nucleaire.su / H.centrale_nucleaire.sy >= 1.5 && H.usine_moyenne_f2.su / H.usine_moyenne_f2.sy >= 1.25 && H.entrepot.su / H.entrepot.sy >= 1.2, gains.map(([k, g]) => k + ' ×' + g.toFixed(2)).join(' · '));
  const f1 = await flankPx(p1, 'mine_fer');
  t.check('v2 : le flanc de terre de la mine de fer est effacé (< 0,1 % des pixels sous l\'arête basse 0,5)', f1 && f1.frac < 0.001, f1 ? (f1.frac * 100).toFixed(3) + ' %' : 'absent');
  // jeu réel : poser une centrale, une usine, une mine et une banque, laisser tourner, aucune erreur
  await L.setup(p1, { cash: 5e10 }); await L.inject(p1);
  const placed = await p1.evaluate(() => { const T = window.T, W = window.WSE; const a = T.put('plant', 20, 40, 20, 40) || T.inP('plant'), b = T.inP('f2'), c = T.inC('bank'); for (let i = 0; i < 3; i++) W.step(); return [!!a, !!b, !!c]; });
  await p1.waitForTimeout(1200);
  t.check('v2 : centrale, usine et banque posées et dessinées avec les sprites remappés, sans erreur de page', placed.every(Boolean) && p1.errs.length === 0, placed.join(',') + ' ' + p1.errs.slice(0, 2).join(' ; '));
  await ctx.close();
  try { fs.rmSync(tmp, { recursive: true, force: true }); } catch (e) { }
};
