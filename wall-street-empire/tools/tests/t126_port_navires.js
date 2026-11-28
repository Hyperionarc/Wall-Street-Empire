// Responsable Port (passe 3). Rémy : « fais charger UN SEUL cargo, le plus en bas et le plus à gauche possible : quand il part, il ne tape pas dans l'autre,
// il ne dégomme pas les grues, ne mange pas un voilier, ne disparaît pas en touchant la digue » ; « les bateaux qui se croisent ont tendance à FUSIONNER » ;
// « laisse INERTE un bateau complètement rempli de conteneurs, en HAUTE QUALITÉ » ; « 3 FOIS PLUS GRANDE la bande marine » ; « une raffinerie ou d'énormes citernes
// le long du port, et un PIPELINE qui va dans la mer pour alimenter les pétroliers ».
//  1. un seul cargo en escale animée, au poste le plus au sud du quai ; 3 portiques devant lui (8 baies), aucun ailleurs ; flèches relevées pendant les manœuvres ;
//  2. audit du trafic (tools/audit_navires.js, 3 h d'animation) : 0 recouvrement de coques, 0 coque sur la terre, 0 traversée d'ouvrage ou de flèche, 0 saut,
//     0 disparition, 0 marche arrière ;
//  3. navire inerte complètement chargé, immobile, sprite HD procédural réellement dessiné ;
//  4. mer élargie : ≥ 24 colonnes d'eau devant le terminal (8 avant), navires de passage au large, eau dessinée au-delà du bord de carte ;
//  5. terminal pétrolier : dépôt compact sur un môle en mer (réservoirs, raffinerie ; passe 4), estacade et île dessinés ; pétrolier présent quand l'activité pétrolière existe, absent sinon ; survol ;
//  6. sauvegarde inchangée (aucun champ nouveau), chargement intact ; 0 erreur de page.
exports.name = 'Port : escale unique, navires sans collision, mer élargie, terminal pétrolier (passe 3)';
exports.run = async (t, L) => {
  const A = require('../audit_navires.js'), fs = require('fs'), path = require('path'), dir = process.env.WSE_SHOTS || require('os').tmpdir();
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const pg = await L.newPage({ ctx, wait: 1500 }); await L.setup(pg, { cash: 5e9 }); await L.inject(pg);
  await pg.addStyleTag({ content: '#modesel{display:none !important}' });
  await pg.evaluate(() => { const W = window.WSE; W.step(); W.port.act(); W.port.oilVis.clear(); });
  const sv0 = await pg.evaluate(() => { const W = window.WSE; W.save(); return Object.keys(JSON.parse(localStorage.getItem('wse-city-v8') || '{}')).sort().join(','); });   // champs de la sauvegarde avant tout rendu du port
  // ---- 1. escale unique, poste sud-ouest, portiques
  const e = await pg.evaluate(() => { const W = window.WSE, P = W.port, o = {}; o.berths = P.berths(); o.y1 = W.PORT.y1; o.HL = P.PL.HL; o.inert = P.INERT; o.park = P.CR_PARK.length;
    const T = P.SH.P, s0 = P.cycle(0, 0).s, at = f => P.cycle(0, ((f - s0 + 1) % 1) * T), ph = P.PH;
    o.upArr = at(ph.arrivee[1] * 0.6).up; o.upDep = at((ph.depart[0] + ph.depart[1]) / 2).up; o.upWork = at((ph.dechargement[0] + ph.dechargement[1]) / 2).up;
    o.moving = []; for (let f = 0; f < 1; f += 0.002) { const c = at(f); if (c.mv && c.up < 0.999) o.moving.push([+f.toFixed(3), c.ph, c.up]); }
    return o; });
  t.info(JSON.stringify(e));
  t.check('un seul cargo en escale animée, au poste le plus au sud du quai (sa poupe est à moins d\'une case du bout du quai)', e.berths.length === 1 && e.berths[0] > e.inert && e.berths[0] + e.HL <= e.y1 && e.berths[0] + e.HL >= e.y1 - 1, JSON.stringify(e.berths));
  t.check('flèches des portiques relevées pendant l\'arrivée et le départ, abaissées pendant le travail ; jamais de navire en mouvement sous une flèche abaissée', e.upArr === 1 && e.upDep === 1 && e.upWork === 0 && !e.moving.length, JSON.stringify({ arr: e.upArr, dep: e.upDep, work: e.upWork, bad: e.moving.slice(0, 3) }));
  await pg.evaluate(() => { const W = window.WSE, P = W.port, s0 = P.cycle(0, 0).s, f = (P.PH.dechargement[0] + P.PH.dechargement[1]) / 2; P.setClock(((f - s0 + 1) % 1) * P.SH.P); W.setTool('view'); W.zoomTo(0.55, innerWidth / 2, innerHeight / 2, { x: 88, y: 72 }); W.centerOn(88, 72); });
  await pg.waitForTimeout(2500);
  const cr = await pg.evaluate(() => { const P = window.WSE.port, L = P.cr().flatMap(([k, v]) => v), st = P.st(); return { n: L.length, cw: L.map(s => +s[0].toFixed(2)), park: L.filter(s => s[5]).length, v: st.v, hl: P.PL.HL, bays: P.SH.BAYS }; });
  t.check('portiques : exactement 3 (un par section de 8 baies), tous devant le cargo d\'escale, aucun ailleurs sur le quai', cr.n === 3 && cr.park === 0 && cr.cw.every(w => Math.abs(w - cr.v) < cr.hl - 0.5), JSON.stringify(cr));
  // ---- 2. audit du trafic
  const R = await pg.evaluate(A.PAGE, { hours: 3, dt: 0.25 });
  t.info(`audit : ${R.steps} pas, ${R.pairs} paires ; plus proches ${JSON.stringify(R.closest.slice(0, 4))}`);
  t.check('3 h de trafic : aucun recouvrement de coques (marge 0,15 case), cargo d\'escale, inerte, pétrolier, navires de passage et plaisance compris', R.overlap === 0 && R.ids.length >= 10, `${R.overlap} ${JSON.stringify(R.ex.overlap.slice(0, 2))} · ${R.ids.length} navires`);
  t.check('aucune coque sur la terre (digue, quai, rivage) ni au travers de l\'estacade, de l\'île ou des ducs-d\'albe ; aucune flèche traversée', R.land === 0 && R.works === 0 && R.boom === 0, JSON.stringify({ land: R.ex.land.slice(0, 2), works: R.ex.works.slice(0, 2), boom: R.ex.boom.slice(0, 2) }));
  t.check('aucun saut, aucune disparition en pleine mer, aucune marche arrière (proue toujours à l\'avant, hors accostage latéral aux propulseurs)', R.jump === 0 && R.vanish === 0 && R.back === 0, JSON.stringify({ jump: R.ex.jump[0], vanish: R.ex.vanish[0], back: R.ex.back[0] }));
  t.check('le cargo d\'escale parcourt toutes ses phases (arrivée, accostage, déchargement, escale, chargement, appareillage, départ)', ['arrivee', 'accostage', 'dechargement', 'escale', 'chargement', 'appareillage', 'depart'].every(k => R.escaleSeen[k]), Object.keys(R.escaleSeen).join(','));
  // ---- 3. navire inerte HD
  const iv = await pg.evaluate(() => { const W = window.WSE, P = W.port, F = [0, 50000, 150000, 250000].map(t => P.fleet(t).find(f => f.id === 'inerte')), im = W.gfx.P2_IMG.port_porte_conteneurs;
    return { still: F.every(f => f && f.mv === 0 && f.u === F[0].u && f.v === F[0].v), ok: !!(im && im.ok), w: im && im.im ? im.im.naturalWidth : 0, tiles: [...(P.tiles ? [] : [])] }; });
  const drawn = await pg.evaluate(async () => { const W = window.WSE, P = W.port; P.setClock(1000); W.zoomTo(0.9, innerWidth / 2, innerHeight / 2, { x: 88, y: 61 }); W.centerOn(88, 61); const seen = new Set(), g = CanvasRenderingContext2D.prototype, d0 = g.drawImage;
    g.drawImage = function (im, ...a) { if (im && (im._key || im._hd)) seen.add(im._key || im._hd); return d0.call(this, im, ...a); }; for (let i = 0; i < 4; i++) await new Promise(r => requestAnimationFrame(r)); g.drawImage = d0; return [...seen]; });
  t.check('navire inerte : porte-conteneurs complètement chargé, immobile, sprite HD procédural (port_porte_conteneurs) chargé et dessiné', iv.still && iv.ok && drawn.includes('port_porte_conteneurs'), JSON.stringify({ still: iv.still, ok: iv.ok, w: iv.w, drawn: drawn.filter(n => /port/.test(n)) }));
  await pg.waitForTimeout(1500); const fI = path.join(dir, 't126_navire_inerte.png'); await pg.screenshot({ path: fI });
  // ---- 4. mer élargie
  const sea = await pg.evaluate(() => { const W = window.WSE, P = W.port; let n = 0; for (let x = 80; x < 130; x++) if (P.zone(x, 70) === 3) n++; const lanes = W.ori.ships().map(s => s.x);
    W.zoomTo(0.4, innerWidth / 2, innerHeight / 2, { x: 100, y: 70 }); W.centerOn(100, 70); return { n, lanes, ext: P.SEA.EXT }; });
  await pg.waitForTimeout(3000);
  const fS = path.join(dir, 't126_mer_elargie.png'), buf = await pg.screenshot({ path: fS });
  const px = await pg.evaluate(async b64 => { const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0);
    const W = window.WSE; return [[103, 60], [108, 75], [100, 85]].map(([x, y]) => { const p = W.tileToScreen(x, y), d = g.getImageData(Math.round(p.x * 2), Math.round(p.y * 2), 1, 1).data; return [x, y, d[0], d[1], d[2]]; }); }, buf.toString('base64'));
  const blue = px.filter(([, , r, g, bb]) => bb > r + 25 && bb > 90);
  t.check('mer élargie : ≥ 24 colonnes d\'eau devant le terminal (8 avant la passe 3), couloirs de passage au large (x ≥ 100)', sea.n >= 24 && sea.lanes.every(x => x >= 100), JSON.stringify(sea));
  t.check('eau dessinée au-delà du bord de la carte (pixels de mer bleus à x 100-108, pas le ciel)', blue.length === px.length, JSON.stringify(px));
  // ---- 5. terminal pétrolier
  const oil = await pg.evaluate(async () => { const W = window.WSE, P = W.port, S = W.S, o = {}; o.on = P.oilOn(); o.act = P.oilAct(); o.lab = W.mapLabel(90, 86); o.F = P.OIL_F; o.water = [89, 90, 91].every(x => [85, 86, 87, 88, 89, 90, 91].every(y => P.zone(x, y) === 3)); o.lab2 = W.mapLabel(92, 88);
    const seen = new Set(), g = CanvasRenderingContext2D.prototype, d0 = g.drawImage; W.zoomTo(0.7, innerWidth / 2, innerHeight / 2, { x: 88, y: 87 }); W.centerOn(88, 87);
    const s0 = P.cycle(0, 0).s, f = (P.PL_T.ld[0] + 20) / P.PL_T.P; P.setClock(((f - s0 + 1) % 1) * P.SH.P);
    g.drawImage = function (im, ...a) { if (im && (im._key || im._hd)) seen.add(im._key || im._hd); return d0.call(this, im, ...a); }; for (let i = 0; i < 4; i++) await new Promise(r => requestAnimationFrame(r)); g.drawImage = d0; o.drawn = [...seen];
    o.tk = P.tkS(); o.lab3 = W.mapLabel(92, 88);   // passe 4 : la case x 91 est sous le môle ; l'estacade et l'île commencent à x 92
    // pétrolier présent quand l'activité existe (sur un cycle complet), absent sans activité
    const scan = () => { let n = 0; for (let t = 0; t < P.SH.P; t += 2000) if (P.fleet(t + 7e6).some(f => f.id === 'petrolier')) n++; return n; };
    P.oilVis.clear(); o.withAct = scan();
    const keep = [S.flow, S._xs]; S.flow = { want: { oil: 0 }, made: { oil: 0 } }; S._xs = {}; S.day += 1000; P.act(); P.oilVis.clear(); o.noAct = scan(); o.act0 = P.oilAct().v;
    S.flow = keep[0]; S._xs = keep[1]; S.day -= 1000; P.act(); P.oilVis.clear(); return o; });
  await pg.waitForTimeout(2500); const fO = path.join(dir, 't126_terminal_petrolier.png'); await pg.screenshot({ path: fO });
  t.info(JSON.stringify({ on: oil.on, act: Math.round(oil.act.v), tk: oil.tk && oil.tk.ph, drawn: oil.drawn.filter(n => /oil|petrol/.test(n)) }));
  t.check('dépôt pétrolier compact (réservoirs à toit flottant, raffinerie) sur un môle EN MER (passe 4 : aucune case constructible), estacade avec île de chargement dessinés', oil.on && oil.water && ['oil_depot', 'oil_jetty'].every(k => oil.drawn.includes(k) || oil.drawn.some(n => n.indexOf(k) === 0)), JSON.stringify(oil.drawn.filter(n => /oil/.test(n))));
  t.check('pétrolier présent et amarré quand l\'activité pétrolière existe (import / export de pétrole), poste vide sans activité', oil.act.v > 5000 && oil.withAct > 20 && oil.noAct === 0 && oil.act0 === 0 && oil.tk && oil.tk.on && oil.tk.ph === 'amarre' && oil.drawn.includes('port_navire_petrolier'), JSON.stringify({ act: Math.round(oil.act.v), withAct: oil.withAct, noAct: oil.noAct, tk: oil.tk && oil.tk.ph }));
  t.check('survol court : « Terminal pétrolier » sur le dépôt, « Poste pétrolier · occupé » quand le pétrolier est à quai', oil.lab && oil.lab.t === 'Terminal pétrolier' && oil.lab3 && /^Poste pétrolier · (occupé|libre)$/.test(oil.lab3.t) && oil.lab3.t.endsWith('occupé'), JSON.stringify([oil.lab, oil.lab3]));
  // ---- 6. sauvegarde
  const sv = await pg.evaluate(() => { const W = window.WSE; W.save(); const raw = localStorage.getItem('wse-city-v8') || '', k = Object.keys(JSON.parse(raw)).sort().join(','); let ok = false; try { ok = !!W.load(); } catch (e) {} return { k, ok, bad: /oilVis|tkS|"fleet"|"sea"/.test(raw) }; });
  t.check('sauvegarde wse-city-v8 inchangée (mêmes champs, rien du port ni de la mer), rechargement intact', sv.k === sv0 && sv.ok && !sv.bad, sv.k === sv0 ? 'mêmes champs' : sv.k + ' ≠ ' + sv0);
  t.check('captures écrites (navire inerte, mer élargie, terminal pétrolier)', [fI, fS, fO].every(f => fs.existsSync(f) && fs.statSync(f).size > 50000), [fI, fS, fO].join(' '));
  t.check('0 erreur de page', pg.errs.length === 0, pg.errs.slice(0, 2).join(' ; '));
  await ctx.close();
};
