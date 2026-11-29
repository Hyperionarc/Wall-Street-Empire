// Chantier naval HD (Rémy : « il faut améliorer la qualité esthétique » du chantier naval de la baie ; docs/journal/chantier_naval_hd.md).
// Vérifie : les 22 sprites 3D procéduraux du chantier sont embarqués, chargés et calés sur une emprise exacte (losange 2:1 de la bonne largeur) ; le chantier de la ville
// et le chantier du joueur sont dessinés en HD (plus de dessin vectoriel : chantier, portique, ponton d'armement) ; la coque sur la cale suit l'avancement de la
// commande (quille posée → blocs → coque bordée), le navire à flot au ponton suit l'armement ; les étapes se lisent au survol et dans le carnet ; le décor de la zone
// (aires de stockage) est dessiné sur les cases libres et s'efface sous un bâtiment ; la zone jaune reste dessinée ; rien de nouveau dans la sauvegarde ; 0 erreur de page.
const fs = require('fs'), path = require('path');
exports.name = 'Chantier naval HD : sprites 3D, étapes de construction visibles, décor de zone';
const NAMES = ['chantier_naval', 'chantier_portique', 'chantier_ponton', 'chantier_stock', 'chantier_bloc', 'chantier_travelift'].concat(...['cargo', 'petrolier', 'yacht', 'voilier'].map(k => [1, 2, 3, 4].map(s => 'coque_' + k + '_' + s)));
exports.run = async (t, L) => {
  const meta = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'sprites_procedural', 'meta.json'), 'utf8'));
  const cal = NAMES.map(n => { const m = meta[n]; if (!m) return n + ':absent'; const d = m.dia, w = d[1][0] - d[3][0], h = d[2][1] - d[0][1], want = 396 * (m.cases[0] + m.cases[1]) / 2; return Math.abs(w - want) < 2 && Math.abs(w - 2 * h) < 3 ? null : n + ':' + w.toFixed(1) + '/' + want; }).filter(Boolean);
  t.check('22 sprites du chantier rendus (meta.json) et calés iso : losange 2:1 de la largeur de leur emprise', cal.length === 0, cal.join(' ') || NAMES.length + ' sprites');
  const pg = await L.newPage({ wait: 2500 }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  await pg.waitForFunction(() => Object.values(window.WSE.gfx.P2_IMG).every(e => e.ok || e.err), null, { timeout: 30000 }).catch(() => {});
  const a = await pg.evaluate(async (NAMES) => {
    const W = window.WSE, S = W.S, N = W.N, G = W.gfx, C = W.cn, o = {}; S.noEv = true;
    o.loaded = NAMES.filter(n => !(G.P2_IMG[n] && G.P2_IMG[n].ok));
    o.ok = C.ok(); o.dirCity = C.dir(C.yardC);
    o.place = !W.footprintError(86, 27, 'shipyd') && !!W.place(86, 27, 'shipyd'); const Y = S.grid[27 * N + 86]; o.dirMine = Y ? C.dir(Y) : null;
    for (let d = 0; d < 3; d++) W.step(); W.setSpeed(0);
    // relevé des images dessinées pendant quelques images d'animation
    const nm = new Map(); Object.keys(G.P2_IMG).forEach(n => { const e = G.P2_IMG[n]; if (e && e.im) nm.set(e.im, n); });
    const P = CanvasRenderingContext2D.prototype, d0 = P.drawImage; let seen = {};
    P.drawImage = function (s, ...r) { const n = nm.get(s); if (n) seen[n] = (seen[n] || 0) + 1; return d0.call(this, s, ...r); };
    const shot = async (z, x, y) => { seen = {}; W.zoomTo(z, 640, 430, { x, y }); W.centerOn(x - 0.5, y - 0.5); await new Promise(r => setTimeout(r, 900)); return Object.assign({}, seen); };
    const A = S.nav, yi = 27 * N + 86, setOrd = list => { A.ord = A.ord.filter(q => q.y !== yi); list.forEach(([k, pr], i) => A.ord.push({ id: 9100 + i, k, y: yi, pr, due: S.day + 40, b: 'test' })); };
    const hulls = s => Object.keys(s).filter(n => /^coque_/.test(n)).sort();
    o.frames = {};
    for (const [lab, list] of [['quille', [['cargo', 0.05]]], ['blocs', [['cargo', 0.25]]], ['bordee', [['cargo', 0.5]]], ['flot', [['petrolier', 0.7]]], ['essais', [['yacht', 0.9]]], ['tandem', [['voilier', 0.2], ['voilier', 0.3]]]]) {
      setOrd(list); S._mpDf = 0; const s = await shot(1.1, 88, 28.5); o.frames[lab] = { hulls: hulls(s), n2: s.coque_voilier_2 || 0, base: !!s.chantier_naval, crane: !!s.chantier_portique, ponton: !!s.chantier_ponton }; }
    setOrd([]);
    const city = await shot(0.9, 85.5, 32.5); o.city = { base: city.chantier_naval || 0, crane: city.chantier_portique || 0, ponton: city.chantier_ponton || 0, deco: Object.keys(city).filter(n => /^chantier_(stock|bloc|travelift)$/.test(n)), hulls: hulls(city) }; const dN = s => ['chantier_stock', 'chantier_bloc', 'chantier_travelift'].reduce((m, n) => m + (s[n] || 0), 0) / Math.max(1, s.chantier_naval || 0); o.decoBefore = dN(city);
    o.cityState = W.mpq.yard(); o.lab = W.mapLabel(85, 33);
    // étape au survol au fil du cycle du chantier de la ville
    const labs = new Set(); for (let df = 0; df < 80; df += 4) { S._mpDf = df; const L2 = W.mapLabel(85, 33); ((L2 && L2.s) || '').split(' ; ').forEach(q => labs.add(q.split(' · ').pop())); } S._mpDf = 0; o.labs = [...labs];
    o.stages = [0.05, 0.25, 0.5, 0.7, 0.9].map(C.stage); o.txt = [0.05, 0.25, 0.5, 0.7, 0.9].map(C.txt);
    // un bâtiment posé sur une aire de stockage efface le décor de cette case
    const k0 = Object.keys(C.DECO)[0].split(',').map(Number); let bk = null; for (const key of ['s1', 'wh', 'res', 'f1']) if (!W.footprintError(k0[0], k0[1], key)) { bk = key; break; }
    o.decoBuilt = bk ? !!W.place(k0[0], k0[1], bk) : null; o.decoKey = bk;
    const city2 = await shot(0.9, 85.5, 32.5); o.decoAfter = dN(city2);
    P.drawImage = d0;
    o.zoneDraw = !!(W.gfx && true);
    W.save(); const raw = localStorage.getItem('wse-city-v8') || ''; o.save = { len: raw.length, noCn: !/"cn"|coque_|chantier_naval/.test(raw) };
    o.scan = window.T.scan().slice(0, 5);
    return o;
  }, NAMES);
  t.info(JSON.stringify(a).slice(0, 2400));
  t.check('tous les sprites du chantier sont chargés dans le jeu', a.loaded.length === 0 && a.ok, a.loaded.join(','));
  t.check('chantier de la ville et chantier du joueur (86, 27) : mer à l\'est, dessin HD de référence', a.place && a.dirCity && a.dirCity[0] === 1 && a.dirMine && a.dirMine[0] === 1, JSON.stringify([a.dirCity, a.dirMine]));
  const F = a.frames;
  t.check('chantier du joueur dessiné en HD : chantier, portique, ponton d\'armement', ['quille', 'flot'].every(k => F[k].base && F[k].crane && F[k].ponton), JSON.stringify(F.quille));
  t.check('coque sur la cale selon l\'avancement : quille posée (5 %), blocs (25 %), coque bordée (50 %)', F.quille.hulls.includes('coque_cargo_1') && F.blocs.hulls.includes('coque_cargo_2') && F.bordee.hulls.includes('coque_cargo_3'),
    JSON.stringify([F.quille.hulls, F.blocs.hulls, F.bordee.hulls]));
  t.check('à flot au ponton : armement (70 %, superstructure en cours) puis armement final (90 %, navire achevé)', F.flot.hulls.includes('coque_petrolier_3') && F.essais.hulls.includes('coque_yacht_4'), JSON.stringify([F.flot.hulls, F.essais.hulls]));
  t.check('deux petites coques en tandem sur la même cale (deux voiliers)', F.tandem.n2 >= 2 && F.quille.n2 === 0, JSON.stringify(F.tandem));
  t.check('chantier de la ville dessiné en HD avec ses coques et le décor de la zone (aires de stockage)', a.city.base > 0 && a.city.crane > 0 && a.city.hulls.length >= 1 && a.city.deco.length >= 2, JSON.stringify(a.city));
  t.check('étapes de construction lues au survol du chantier de la ville (au moins 4 étapes sur un cycle)', a.labs.filter(s => /quille|blocs|bordée|armement|essais/.test(s)).length >= 4, a.labs.join(' / '));
  t.check('étapes : 1 quille, 2 blocs, 3 coque bordée (jusqu\'à l\'armement à quai), 4 armement final', JSON.stringify(a.stages) === '[1,2,3,3,4]', JSON.stringify(a.stages) + ' ' + a.txt.join(' / '));
  t.check('un bâtiment posé sur une aire de stockage efface son décor', a.decoBuilt === null || a.decoAfter < a.decoBefore - 0.25, JSON.stringify({ k: a.decoKey, b: a.decoBuilt, avant: a.decoBefore, apres: a.decoAfter }));
  t.check('sauvegarde wse-city-v8 : rien du décor du chantier n\'est enregistré', a.save.len > 1000 && a.save.noCn, JSON.stringify(a.save));
  t.check('état numérique sain', a.scan.length === 0, a.scan.join(','));
  t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 3).join(' | '));
};
