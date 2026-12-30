// Carte carrée 142 × 142 (30/12 ; mêmes contrôles que la carte 100 : ville, port et baie n'ont pas bougé).
// Carte 100 × 100 (Rémy : « 100x100 go ») : la grille passe de 96 × 96 à 100 × 100 cases. Une ancienne sauvegarde 96 × 96 se recharge intacte (jour, trésorerie,
// rivaux, bâtiments du joueur aux mêmes coordonnées), ré-indexée, avec la baie de plaisance et le port municipal ouverts et l'aéroport dans l'angle du haut ;
// une nouvelle partie 100 × 100 a sa ville, son port, sa mer, sa baie, son aéroport d'angle et sa minicarte, sans erreur de page.
// Fixtures (tools/tests/fixtures, générées par gen_save_96.js) : save_v8_96_ancienne.json (build d'avant la baie, aéroport au sud, un logement du joueur
// posé là où la baie s'ouvre), save_v8_96_baie.json (build 96 × 96 d'avant la carte 100 : baie, front de mer, aéroport en (10, 7)).
// Captures (deviceScaleFactor 1) si WSE_SHOTS est défini : minicarte, coin de l'aéroport, baie et port de plaisance, côte et port, bord sud.
exports.name = 'Carte 100 × 100 : migration des sauvegardes 96, baie, aéroport d\'angle, nouvelle partie';
const fs = require('fs'), path = require('path');
const OUT = process.env.WSE_SHOTS || '';
const FX = n => fs.readFileSync(path.join(__dirname, 'fixtures', n), 'utf8');

// état observé dans la page (après chargement)
const STATE = () => { const W = window.WSE, S = W.S, N = W.N, T = window.T, Z = W.ZONE, o = { N, len: S.grid.length, day: S.day, cash: S.cash, mig: S.mig || null };
  o.bl = T.bldgs().map(c => [c.x, c.y, c.t]).sort((a, b) => a[1] * N + a[0] - b[1] * N - b[0]);
  o.riv = (S.rivals || []).map(r => [r.id, Math.round(r.cash || 0), r.caste]);
  const air = []; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'mon' && c.m === 'air') air.push([W.iX(i), W.iY(i)]); }
  o.air = { n: air.length, x: air.length ? Math.min(...air.map(a => a[0])) : -1, y: air.length ? Math.min(...air.map(a => a[1])) : -1 };
  // route de l'aéroport : depuis la case qui prolonge la route de façade à l'est (x + 6, y + 4), de route en route, jusqu'au réseau (la route du nord x 30 ou la ville)
  { const s = [o.air.x + 6, o.air.y + 4], seen = new Set(), q = [], isR = (x, y) => x >= W.GX0 && y > 0 && x < W.GX1 && y < N && S.grid[y * N + x] && S.grid[y * N + x].t === 'road';
    if (isR(s[0], s[1])) { q.push(s); seen.add(s[1] * N + s[0]); } let far = 0;
    while (q.length && seen.size < 4000) { const [x, y] = q.pop(); far = Math.max(far, Math.abs(x - s[0]) + Math.abs(y - s[1])); [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([dx, dy]) => { const X = x + dx, Y = y + dy; if (isR(X, Y) && !seen.has(Y * N + X)) { seen.add(Y * N + X); q.push([X, Y]); } }); }
    o.air.road = seen.size; o.air.far = far; }
  const B = W.nav.BAY, BX = W.nav.BAY_X, TM = W.nav.TOWN_MAR; o.bay = { on: B.on, wet: 0, wetN: 0, dep: 0, bld: 0 };
  Object.keys(BX).forEach(k => { const y = +k; for (let x = BX[y]; x < 86; x++) { const i = y * N + x; o.bay.wetN++; if (Z[i] === 3) o.bay.wet++; if (S.dep[i]) o.bay.dep++; if (S.grid[i]) o.bay.bld++; } });
  o.bay.mar = [TM.x0, TM.x1].every(x => !S.grid[TM.y * N + x] && Z[TM.y * N + x] === 0); o.bay.road = !!S.grid[25 * N + 72] && S.grid[25 * N + 72].t === 'road' && !!S.grid[23 * N + 75] && S.grid[23 * N + 75].t === 'road';
  o.zone = { south: Z[98 * N + 40], east: Z[50 * N + 98], corner: Z[99 * N + 99], port: Z[70 * N + 86], rural: S.grid[99 * N + 30] && S.grid[99 * N + 30].t };
  let land = 0; for (let y = 1; y < N; y++) for (let x = W.GX0; x < 80; x++) if (x < 0 || y >= 96) if (Z[y * N + x] === 0) land++; o.zone.newLand = land; o.zone.west = Z[60 * N - 20];
  o.blk = W.cityBlockState(5, 16); o.nan = T.scan(); o.mpc = S.mig && S.mig.mp ? S.mig.mp.cash : 0; return o; };

async function loadFix(L, b, name, shots) {
  const save = FX(name), ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  await ctx.addInitScript(s => { try { if (!localStorage.getItem('wse_fx')) { localStorage.setItem('wse-city-v8', s); localStorage.setItem('wse_fx', '1'); } } catch (e) { } }, save);
  const pg = await L.newPage({ ctx, wait: 1500 }); await L.inject(pg); await pg.evaluate(() => window.WSE.setSpeed(0));
  return { pg, ctx, old: JSON.parse(save) };
}
const oldBuildings = d => { const o = [], O = 96; d.g.forEach((r, i) => { if (r && r[0] !== 'part' && r[0] !== 'road') o.push([i % O, (i / O) | 0, r[0]]); }); return o; };

exports.run = async (t, L) => {
  if (OUT) fs.mkdirSync(OUT, { recursive: true });
  const b = await L.browser();
  const shot = async (pg, n, f) => { if (!OUT) return; await pg.evaluate(f); await pg.waitForTimeout(900); await pg.screenshot({ path: path.join(OUT, 'carte100_' + n + '.jpg'), type: 'jpeg', quality: 72 }); };
  const view = (x, y, lv) => `(() => { const W = window.WSE; W.zoomTo(W.zlv()[${lv}]); W.centerOn(${x}, ${y}); setTimeout(() => window.WSE.centerOn(${x}, ${y}), 300); })()`;

  // ---- 1. Ancienne partie avancée (96 × 96, avant la baie, aéroport au sud, 50 M$)
  { const { pg, ctx, old } = await loadFix(L, b, 'save_v8_96_ancienne.json');
    const s = await pg.evaluate(STATE), ob = oldBuildings(old), refund = s.mig && s.mig.bay ? s.mig.bay : { n: 0, cash: 0 };
    t.check('ancienne sauvegarde 96 × 96 : chargée et ré-indexée en 142 × 142 (même jour), 0 erreur de page', s.N === 142 && s.len === 20164 && s.day === old.day && s.mig && s.mig.m96 === 1 && pg.errs.length === 0, `N ${s.N}, ${s.len} cases, jour ${s.day}/${old.day} · ${pg.errs.slice(0, 2).join(' | ')}`);
    const key = a => a.join(','), now = new Set(s.bl.map(key)), lost = ob.filter(a => !now.has(key(a)));
    const inBay = a => old.g && W_BAY.some(([x0, x1, y]) => a[1] === y && a[0] >= x0 && a[0] <= x1);
    t.check('bâtiments du joueur : tous aux mêmes coordonnées et du même type, sauf celui posé dans l\'eau de la baie (remboursé)', lost.length === refund.n && lost.every(inBay) && s.bl.length === ob.length - refund.n, `${ob.length} avant, ${s.bl.length} après, perdus ${JSON.stringify(lost)}, remboursés ${refund.n}`);
    t.check('trésorerie intacte (+ remboursement exact du bâtiment noyé et de ses routes)', Math.abs(s.cash - (old.cash + refund.cash + s.mpc)) < 1 && refund.cash > 0, `${Math.round(old.cash)} + ${Math.round(refund.cash)} + routes du joueur retirées de la plage ${s.mpc} = ${Math.round(s.cash)}`);
    t.check('rivaux intacts (mêmes rivaux, même trésorerie, même caste)', JSON.stringify(s.riv) === JSON.stringify(old.rivals.map(r => [r.id, Math.round(r.cash || 0), r.caste])), JSON.stringify(s.riv).slice(0, 160));
    t.check('baie de plaisance ouverte : rive reculée (mer), plus aucun gisement ni bâtiment dans l\'eau, port municipal et chemin d\'accès', s.bay.on === 1 && s.bay.wet === s.bay.wetN && s.bay.dep === 0 && s.bay.bld === 0 && s.bay.mar && s.bay.road, JSON.stringify(s.bay));
    t.check('aéroport déplacé dans l\'angle du haut (24 cases, coin ≤ (2, 2)), relié au réseau par sa route d\'accès', s.air.n === 24 && s.air.x <= 2 && s.air.y <= 2 && s.air.road >= 5 && s.air.far >= 5, JSON.stringify(s.air));
    t.check('cases ajoutées : campagne au sud-ouest (rangées 96-99, route du sud prolongée), mer à l\'est (colonnes 96-99) ; la ville peut s\'y étendre', s.zone.south === 0 && s.zone.east === 3 && s.zone.corner === 3 && s.zone.rural === 'road' && s.zone.newLand >= 8000 && s.blk !== 'hors', JSON.stringify(s.zone) + ' bloc(5,16) ' + s.blk);
    // simulation, sauvegarde, rechargement
    const r = await pg.evaluate(() => { const W = window.WSE, S = W.S, T = window.T; T.stepN(30, true); const bad = T.scan(); W.save(); const sv = JSON.parse(localStorage.getItem('wse-city-v8'));
      return { bad, day: S.day, cash: Math.round(S.cash), nb: T.bldgs().length, len: sv.g.length, bay: sv.bay, airR: Array.isArray(sv.airR) ? sv.airR.length : 0, ndep: sv.dep.length }; });
    t.check('30 jours simulés sans NaN ; réenregistrée en 142 × 142 avec la baie et la route de l\'aéroport (clé wse-city-v8)', r.bad.length === 0 && r.len === 20164 && r.bay === 1 && r.airR > 0, JSON.stringify(r).slice(0, 200));
    await pg.waitForTimeout(500); const p2 = await L.newPage({ ctx, wait: 1500 }); await L.inject(p2);   // nouvel onglet du même navigateur : la sauvegarde réenregistrée est relue (la fixture n'est posée qu'une fois) ;
    // l'ancien onglet reste ouvert le temps que son localStorage soit transmis (un rechargement du même onglet en file:// relisait parfois la fixture : échec intermittent)
    const s2 = await p2.evaluate(STATE);
    t.check('rechargée telle quelle : même jour, même trésorerie, mêmes bâtiments, aéroport et route au même endroit, pas de seconde migration', ((s2.day === r.day && Math.abs(s2.cash - r.cash) < 2) || s2.day === r.day + 1 /* le jeu reprend en vitesse normale au chargement : un jour (2 s) a pu passer avant la mesure */) && s2.bl.length === r.nb && s2.air.x === s.air.x && s2.air.y === s.air.y && s2.air.road === s.air.road && !(s2.mig && s2.mig.m96) && !(s2.mig && s2.mig.bay) && p2.errs.length === 0, `jour ${s2.day}/${r.day}, trésorerie ${s2.cash}/${r.cash}, ${s2.bl.length}/${r.nb} bâtiments, mig ${JSON.stringify(s2.mig)}, aéroport (${s2.air.x}, ${s2.air.y}) route ${s2.air.road}/${s.air.road} · ${p2.errs.slice(0, 2).join(' | ')}`);
    await ctx.close(); }

  // ---- 2. Partie 96 × 96 récente (baie, front de mer, aéroport en (10, 7))
  { const { pg, ctx, old } = await loadFix(L, b, 'save_v8_96_baie.json');
    const s = await pg.evaluate(STATE), ob = oldBuildings(old), now = new Set(s.bl.map(a => a.join(',')));
    const fdm = await pg.evaluate(() => { const S = window.WSE.S, N = window.WSE.N; let n = 0; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (c && c.t === 'npc' && c.k === 'fdm') n++; } return n; });
    t.check('partie 96 récente : même jour et trésorerie, tous les bâtiments aux mêmes coordonnées, baie et front de mer gardés, rien à rembourser', s.day === old.day && Math.abs(s.cash - old.cash - s.mpc) < 1 && ob.every(a => now.has(a.join(','))) && s.bl.length === ob.length && s.bay.on === 1 && s.mig.bay === null && fdm >= 5 && pg.errs.length === 0, `${ob.length}/${s.bl.length} bâtiments, commerces du quai ${fdm}, trésorerie ${Math.round(s.cash)}/${Math.round(old.cash)} + ${s.mpc}, mig ${JSON.stringify(s.mig)} · ${pg.errs.slice(0, 2).join(' | ')}`);
    t.check('partie 96 récente : l\'aéroport (10, 7) rejoint l\'angle extrême, route d\'accès reliée', s.air.n === 24 && s.air.x <= 2 && s.air.y <= 2 && s.air.road >= 5, JSON.stringify(s.air));
    await ctx.close(); }

  // ---- 3. Nouvelle partie 100 × 100
  { const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    const pg = await L.newPage({ ctx, wait: 1500 }); await L.setup(pg); await L.inject(pg);
    await pg.addStyleTag({ content: '#modesel{display:none !important}' });
    const s = await pg.evaluate(STATE);
    const c = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, Z = W.ZONE; let npc = 0, quai = 0, port = 0, sea = 0, seaG = 0; for (let i = 0; i < N * N; i++) { const q = S.grid[i]; if (q && q.t === 'npc') npc++; if (Z[i] === 4) quai++; if (Z[i] === 2) port++; if (Z[i] === 3) sea++; if (Z[i] === 3 && W.iX(i) >= 96 && W.iY(i) < 100) seaG++; }
      return { npc, quai, port, sea, seaG, pop: S.pop }; });
    t.check('nouvelle partie 142 × 142 : ville (immeubles, population), zone portuaire et quais, mer (dont les colonnes 96-99), 0 erreur de page', s.N === 142 && c.npc > 300 && c.pop > 10000 && c.quai > 60 && c.port > 200 && c.seaG === 400 && pg.errs.length === 0, JSON.stringify(c) + ' · ' + pg.errs.slice(0, 2).join(' | '));
    t.check('nouvelle partie : baie de plaisance et port municipal, aéroport dans l\'angle (0, 0) relié par sa route, terres neuves au sud-ouest', s.bay.on === 1 && s.bay.wet === s.bay.wetN && s.bay.mar && s.air.n === 24 && s.air.x === 0 && s.air.y === 0 && s.air.road >= 5 && s.zone.newLand >= 8000 && s.blk !== 'hors', JSON.stringify({ bay: s.bay, air: s.air, land: s.zone.newLand, blk: s.blk }));
    // minicarte : 2 pixels par case (284 × 284), terre des rangées neuves, mer à l'est, aéroport dans le coin
    await pg.addStyleTag({ content: '#mmwrap{display:block !important}' });
    const mm = await pg.evaluate(async () => { await new Promise(r => setTimeout(r, 1600)); const cv = document.getElementById('mm'); if (!cv || !cv.offsetParent) return { vis: false };
      const g = cv.getContext('2d'), px = (x, y) => Array.from(g.getImageData((x + 42) * 2 + 1, y * 2 + 1, 1, 1).data.slice(0, 3)); return { vis: true, w: cv.width, land: px(40, 98), sea: px(98, 50), air: px(3, 2), port: px(86, 70) }; });
    const blue = p => p && p[2] > p[0] + 40, green = p => p && p[1] > p[2] && p[1] > p[0];
    t.check('minicarte 284 × 284 (2 px par case) : terre au sud-ouest, mer à l\'est, aéroport dans le coin', mm.vis && mm.w === 284 && green(mm.land) && blue(mm.sea) && !green(mm.air) && !blue(mm.air), JSON.stringify(mm));
    if (OUT) {
      await shot(pg, '1_minicarte', () => {});
      await shot(pg, '2_aeroport', new Function(view(5, 5, 1)));
      await shot(pg, '3_baie', new Function(view(79, 20, 1)));
      await shot(pg, '4_port', new Function(view(84, 68, 2)));
      await shot(pg, '5_sud', new Function(view(40, 96, 2)));
      await shot(pg, '6_satellite', new Function(view(50, 50, 3)));
    }
    await ctx.close(); }
};
const W_BAY = [[85, 88, 17], [82, 88, 18], [78, 88, 19], [77, 88, 20], [77, 88, 21], [78, 88, 22], [79, 81, 23], [84, 88, 23]];   // cases d'eau de la baie et port municipal (79-81, 23)
