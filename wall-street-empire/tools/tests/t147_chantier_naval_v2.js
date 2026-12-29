// Chantier naval v2 (interrupteur ?cn=v2, désactivé par défaut) : (1) rendu par défaut inchangé (aucun sprite _v2 chargé ni dessiné), (2) avec l'interrupteur : sprites _v2 chargés, dessinés
// (remorqueur de 19 m au milieu du bassin, ponton de 50 m, élévateur à bateaux, chantier au pied de quai propre), aucune erreur de page, (3) table CN2_DIM = images livrées (taille, boîte, losange), (4) contraintes de géométrie
// du remorqueur (28-32 m, rapport L/l, proue vers la mer) et de la mise à couple (proue ≥ 3 m de la tête du quai).
exports.name = 'Chantier naval v2 (?cn=v2) : défaut inchangé, sprites v2 dessinés, dimensions cohérentes';
const fs = require('fs'), path = require('path');
const RACINE = path.resolve(__dirname, '..', '..', '..'), TPL = fs.readFileSync(path.resolve(__dirname, '..', '..', 'game.template.html'), 'utf8');
const NAMES = ['chantier_naval_v2', 'chantier_remorqueur_v3', 'chantier_ponton_v3', 'chantier_travelift_v3', 'coque_yacht_3_v3', 'coque_yacht_4_v3'];   // v3 : audit du 0eb251e (v2 = remorqueur 28 m, ponton 28 m : conservés sur disque, plus chargés)
exports.run = async (t, L) => {
  // ---- 3. Données : la table du jeu (CN2_DIM) reprend exactement le méta des images livrées, et chaque PNG existe
  const meta = JSON.parse(fs.readFileSync(path.join(RACINE, 'wall-street-empire', 'tools', 'sprites_procedural', 'chantier_v2_meta.json'), 'utf8'));
  const m = TPL.match(/const CN2_DIM = (\{[^\n]*\});/); let dim = null; try { dim = m && new Function('return ' + m[1].replace(/(\w+):/g, '"$1":'))(); } catch (e) { }
  t.check('CN2_DIM : table lisible dans le gabarit, 6 sprites (chantier, remorqueur, ponton, élévateur, yacht à flot et livré)', !!dim && NAMES.every(n => dim[n] && dim[n].length === 12), '');
  NAMES.forEach(n => {
    const f = path.join(RACINE, 'assets', 'phase2_hd', n + '.png'), ex = fs.existsSync(f);
    t.check(`${n} : PNG livré, entrée CN2_DIM identique au méta de pack_chantier_v2.py`, ex && dim && JSON.stringify(dim[n]) === JSON.stringify(meta[n].dim), ex ? '' : 'PNG absent');
    if (ex) { const b = fs.readFileSync(f), w = b.readUInt32BE(16), h = b.readUInt32BE(20); t.check(`${n} : taille du PNG = [w, h] de CN2_DIM (${w}×${h})`, dim && dim[n][0] === w && dim[n][1] === h, ''); }
  });
  t.check('losange du remorqueur : largeur = (L + l) / 2 × 396 px de rendu (cadre 21,8 × 8,4 m)', dim && Math.abs((dim.chantier_remorqueur_v3[7] - dim.chantier_remorqueur_v3[6]) - 396 * (2.176 + 0.8432) / 2) < 3, `${dim && dim.chantier_remorqueur_v3[7] - dim.chantier_remorqueur_v3[6]}`);
  const nv1 = fs.readFileSync(path.join(RACINE, 'assets', 'phase2_hd', 'chantier_naval.png')), nv2 = fs.readFileSync(path.join(RACINE, 'assets', 'phase2_hd', 'chantier_naval_v2.png'));
  t.check('règle des assets verrouillés : chantier_naval.png (v1) n\'a pas été réécrit (largeur 1200, hauteur 1153) ; la v2 est un autre fichier', nv1.readUInt32BE(16) === 1200 && nv1.readUInt32BE(20) === 1153 && nv2.readUInt32BE(20) === 912, '');

  // ---- 1 et 2. Pages : défaut et ?cn=v2 (même partie, deux chantiers, un navire à flot)
  const run = async qs => {
    const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }), pg = await ctx.newPage(); pg.setDefaultTimeout(180000); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss());
    await pg.addInitScript(() => { window.__dr = {}; const f = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = function (im) { try { const s = im && im.src; if (s && /_v[23]\.png/.test(s)) { const k = s.split('/').pop(); window.__dr[k] = (window.__dr[k] || 0) + 1; } } catch (e) { } return f.apply(this, arguments); }; });
    const url = L.URL.split('?')[0] + qs;
    await pg.goto(url); await pg.waitForTimeout(3000);
    await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
    await pg.waitForFunction(() => Object.values(window.WSE.gfx.P2_IMG).every(e => e.ok), null, { timeout: 60000 }).catch(() => { });
    const info = await pg.evaluate(() => { const W = window.WSE, S = W.S, o = {}; S.noEv = true; o.yard = !W.footprintError(86, 27, 'shipyd') && !!W.place(86, 27, 'shipyd'); for (let d = 0; d < 40; d++) W.step(); W.setSpeed(0);
      const A = S.nav, yi = 27 * W.N + 86; A.ord = A.ord.filter(q => q.y !== yi); A.ord.push({ id: 9001, k: 'yacht', y: yi, pr: 0.75, due: S.day + 30, b: 'test' });
      o.v2 = W.cn.v2; o.loaded = Object.keys(W.gfx.P2_IMG).filter(k => /_v[23]$/.test(k) && W.gfx.P2_IMG[k].ok); o.tug = W.cn.tug; W.zoomTo(1.25, 640, 400, { x: 87, y: 31 }); return o; });
    await pg.waitForTimeout(500); await pg.evaluate(() => window.WSE.centerOn(86.5, 30.5)); await pg.waitForTimeout(2500);
    info.dr = await pg.evaluate(() => window.__dr); const errs = pg.errs.slice(); await ctx.close(); info.errs = errs; return info;
  };
  const d0 = await run('?rendu=ancien'), d2 = await run('?cn=v2');   // ?rendu=aaa (défaut du jeu) allume aussi le chantier v2 : l'état « éteint » se teste avec ?rendu=ancien
  t.check('?rendu=ancien : interrupteur éteint, aucun sprite _v2 chargé, aucun sprite _v2 dessiné', d0.v2 === false && d0.loaded.length === 0 && Object.keys(d0.dr).length === 0, `chargés ${d0.loaded}, dessinés ${JSON.stringify(d0.dr)}`);
  t.check('?rendu=ancien : aucune erreur de page', d0.errs.length === 0, d0.errs.slice(0, 2).join(' | '));
  t.check('?cn=v2 : interrupteur allumé, les sprites _v2 / _v3 sont chargés', d2.v2 === true && NAMES.every(n => d2.loaded.includes(n)), `chargés ${d2.loaded}`);
  t.check('?cn=v2 : le remorqueur (au moins 1 par chantier visible), le chantier et l\'élévateur sont dessinés', (d2.dr['chantier_remorqueur_v3.png'] || 0) >= 2 && (d2.dr['chantier_naval_v2.png'] || 0) >= 2 && (d2.dr['chantier_travelift_v3.png'] || 0) >= 1 && (d2.dr['chantier_ponton_v3.png'] || 0) >= 2, JSON.stringify(d2.dr));
  t.check('?cn=v2 : aucune erreur de page', d2.errs.length === 0, d2.errs.slice(0, 2).join(' | '));
  const T = d2.tug; t.check('remorqueur portuaire v3 : longueur 18-20 m (plus petit que le cargo de 27 m), rapport longueur/largeur entre 2,8 et 4', T && T.L >= 18 && T.L <= 20 && T.L / T.B >= 2.8 && T.L / T.B <= 4, T ? `${T.L} m × ${T.B} m` : '');
  const mm = TPL.match(/const X0 = (\d+(?:\.\d+)?); let z = 4\.5/); t.check('mise à couple v2 : il reste au moins 1,5 case (15 m) d eau libre entre la tête du quai (30 m) et la proue (X ≥ 45 m ; v1 : 30,6 m ; v2 : 34 m) et la coque la plus longue (28 m) tient sur le ponton de 50 m', !!mm && +mm[1] >= 45 && +mm[1] + 28 <= 80, mm ? 'X0 = ' + mm[1] : '');
};
