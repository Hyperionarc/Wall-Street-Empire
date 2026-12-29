// Responsable de la cohérence architecturale du bâti résidentiel. Rémy : « Les maisons ne sont pas cohérentes et homogènes en termes de style. »
// (docs/journal/coherence_bati.md, charte docs/STYLE_BATIMENTS.md § 8.)
// Vérifie : plus aucun style exotique embarqué ni dessiné (chalet, maison japonaise, villa méditerranéenne, maison nordique, brownstone, art déco) ;
// quartier assigné par îlot de façon déterministe (centre autour du Mall, faubourg, pavillonnaire en périphérie, moderne hors de la ville d'origine) ;
// toutes les cases d'un îlot dans la même famille (palette, matière, toit) ; gabarit : maisons basses en pavillonnaire, R+2 au moins au centre ;
// re-teinte : pas de rouge vif ni de couleur saturée dans les sprites re-teintés ; dessin réel (sprite de l'îlot à l'écran) ;
// logements du joueur dans le style de leur îlot, échelle d'une case ; sauvegarde wse-city-v8 relue avec le même tissu ; 0 erreur de page.
exports.name = 'Cohérence du bâti résidentiel : quartiers, familles par îlot, palette';
exports.run = async (t, L) => {
  // palette du bâti d'origine (variantes re-teintées en canvas) : ?rendu=ancien ; avec ?rendu=aaa les variantes sont des sprites AAA (images) : voir t192 et tools/integrer_rendu.py (cohérence FLUX / Blender mesurée)
  const pg = await L.newPage({ wait: 2500, query: 'rendu=ancien' }); await L.setup(pg, { cash: 5e10 }); await L.inject(pg);
  await pg.evaluate(() => { const W = window.WSE; W.zoomTo(1, innerWidth / 2, innerHeight / 2, { x: 22, y: 22 }); W.centerOn(22, 22); });
  await pg.waitForTimeout(2500);
  const a = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, B = W.bati, CI = W.gfx.CITY_IMG, o = {};
    const EXO = ['chalet_savoyard', 'maison_japonaise', 'villa_mediterraneenne', 'maison_bois_nordique', 'brownstone_new_yorkais', 'immeuble_art_deco'];
    o.exoEmb = EXO.filter(n => CI[n]);
    const blocks = {}, used = {}; let n = 0, bad = [], tall = [];
    for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (!c || c.t !== 'npc' || c.x !== i % N || c.y !== ((i / N) | 0) || c.lm || !(c.k === 'house' || c.k === 'res' || c.k === 'off')) continue;
      const v = B.pick(c.x, c.y, c.k, c.k === 'house' ? 1 : c.floors, c.seed); if (!v) continue; n++; const q = B.q(c.x, c.y), F = B.FAM[q.k], base = B.V[v][0];
      used[base] = (used[base] || 0) + 1; if (F.v.indexOf(v) < 0 && !(F.o && F.o.indexOf(v) >= 0)) bad.push(c.x + ',' + c.y + ':' + v + '∉' + q.k);
      const bk = q.bx + ',' + q.by; (blocks[bk] || (blocks[bk] = new Set())).add(q.k);
      if (q.q === 'pavillon' && c.k === 'house' && B.V[v][3] > 2) tall.push(c.x + ',' + c.y + ':' + v);
      if (q.q === 'centre' && c.k === 'house' && B.V[v][3] < 3) tall.push(c.x + ',' + c.y + ':' + v); }
    o.n = n; o.bad = bad.slice(0, 5); o.exoUsed = Object.keys(used).filter(b => EXO.includes(b)); o.used = used; o.gab = tall.slice(0, 5);
    o.mixed = Object.keys(blocks).filter(k => blocks[k].size > 1);
    const qs = {}; Object.keys(blocks).forEach(k => blocks[k].forEach(x => { qs[x.split('/')[0]] = (qs[x.split('/')[0]] || 0) + 1; })); o.qs = qs;
    o.q = { pres: B.q(22, 28).q, coin: B.q(14, 14).q, ext: [B.q(60, 60).q, B.q(8, 30).q], det: JSON.stringify(B.q(40, 20)) === JSON.stringify(B.q(40, 20)) && B.pick(40, 20, 'house', 1, 0.3) === B.pick(40, 20, 'house', 1, 0.9) };
    // re-teinte : part de pixels vifs (S > 0,55) et de rouge vif (teinte < 14° ou > 340°, S > 0,5) dans chaque variante
    const st = {}; Object.keys(B.V).filter(v => !/^c:/.test(v)).forEach(v => { const e = B.img(v); if (!e) { st[v] = null; return; } const cv = e.im, w = cv.width, h = cv.height, g = cv.getContext('2d'), d = g.getImageData(0, 0, w, h).data; let op = 0, viv = 0, red = 0;
      for (let i = 0; i < d.length; i += 16) { if (d[i + 3] < 60) continue; op++; const r = d[i] / 255, gg = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, gg, b), mn = Math.min(r, gg, b), l = (mx + mn) / 2, s = mx === mn ? 0 : (mx - mn) / (l > 0.5 ? 2 - mx - mn : mx + mn); let hh = 0; if (mx !== mn) { hh = mx === r ? (gg - b) / (mx - mn) + (gg < b ? 6 : 0) : mx === gg ? (b - r) / (mx - mn) + 2 : (r - gg) / (mx - mn) + 4; hh *= 60; }
        if (s > 0.55 && l > 0.12 && l < 0.9) viv++; if ((hh < 14 || hh > 340) && s > 0.5 && l > 0.2 && l < 0.85) red++; }
      st[v] = [+(viv / op * 100).toFixed(2), +(red / op * 100).toFixed(2)]; });
    o.st = st;
    // logements du joueur : style de leur îlot à leur nombre d'étages ; échelle d'une case ; sans position : échelle des niveaux (t50)
    const pv = [1, 3, 5].map(f => B.player({ t: 'res', x: 16, y: 40, seed: 0.5 }, f)), fam = B.FAM[B.q(16, 40).k];
    o.player = { pv, ok: pv.every(v => v && fam.v.indexOf(v) >= 0), lad: W.vv.lvl({ t: 'res' }, 1), tower: B.player({ t: 'res', x: 16, y: 40 }, 15) };
    return o; });
  t.check('aucun style exotique embarqué (chalet, japonaise, villa, nordique, brownstone, art déco)', a.exoEmb.length === 0, a.exoEmb.join(','));
  t.check('aucun style exotique choisi pour une case de la ville', a.exoUsed.length === 0 && a.n > 150, a.n + ' cases ; ' + a.exoUsed.join(','));
  t.check('chaque case prend une variante de la famille de son îlot', a.bad.length === 0, a.bad.join(' '));
  t.check('un seul quartier et une seule matière par îlot', a.mixed.length === 0, a.mixed.join(' '));
  t.check('quartiers : centre autour du Mall, pavillonnaire en périphérie, moderne hors de la ville d\'origine ; déterministe (hash de l\'îlot, pas la graine)',
    a.q.pres === 'centre' && a.q.coin === 'pavillon' && a.q.ext.includes('moderne') && a.q.det && a.qs.centre >= 4 && a.qs.faubourg >= 4 && a.qs.pavillon >= 4, JSON.stringify({ q: a.q, qs: a.qs }));
  t.check('gabarit : maisons basses (≤ R+1) en pavillonnaire, maisons de ville R+2 au moins au centre', a.gab.length === 0, a.gab.join(' '));
  const st = Object.entries(a.st), miss = st.filter(x => !x[1]).map(x => x[0]), viv = st.filter(x => x[1] && x[1][0] > 2).map(x => x[0] + ':' + x[1][0] + '%'), red = st.filter(x => x[1] && x[1][1] > 0.5).map(x => x[0] + ':' + x[1][1] + '%');
  t.check('re-teinte : toutes les variantes prêtes, ≤ 2 % de pixels vifs et ≤ 0,5 % de rouge vif chacune', !miss.length && !viv.length && !red.length, 'manquantes ' + miss.join(',') + ' ; vives ' + viv.join(',') + ' ; rouges ' + red.join(','));
  const d = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N; let h = 0, bt = 0, other = []; for (let i = 0; i < N * N; i++) { const c = S.grid[i]; if (!c || c.t !== 'npc' || c.x !== i % N || c.y !== ((i / N) | 0) || c.k !== 'house' || c._spr === undefined) continue; h++; if (c._spr && /^bt:/.test(c._spr)) bt++; else other.push(c._spr); } return { h, bt, other: other.slice(0, 6) }; });
  t.check('dessin : les maisons à l\'écran sont dessinées avec le sprite de leur îlot (re-teinté) ou un service de quartier', d.h >= 10 && d.bt >= d.h * 0.85, JSON.stringify(d));
  t.check('logements du joueur : style de leur îlot à leur nombre d\'étages ; tour de logements au-delà ; échelle des niveaux sans position', a.player.ok && a.player.tower === null && a.player.lad === 'maison_n1', JSON.stringify(a.player));
  const re = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, B = W.bati, T = window.T; const c = T.put('res', 14, 20, 38, 44); if (!c) return { put: false };
    const sig = () => { let s = ''; for (let i = 0; i < N * N; i++) { const g = S.grid[i]; if (g && g.t === 'npc' && (g.k === 'house' || g.k === 'res') && g.x === i % N && g.y === ((i / N) | 0)) s += B.pick(g.x, g.y, g.k, g.k === 'house' ? 1 : g.floors, g.seed) || '-'; } return s; };
    W.save(); const sv = localStorage.getItem('wse-city-v8'); return { put: true, at: [c.x, c.y], sig: sig(), sv: !!sv && sv.indexOf('bt:') < 0 && sv.indexOf('bati') < 0 }; });
  const p2 = await pg.context().newPage(); p2.errs = []; p2.on('pageerror', x => p2.errs.push(x.message)); await p2.goto(L.URL + (L.URL.includes('?') ? '&' : '?') + 'rendu=ancien'); await p2.waitForTimeout(2000);
  const re2 = await p2.evaluate(at => { const W = window.WSE, S = W.S, N = W.N, B = W.bati; W.setSpeed(0); let s = ''; for (let i = 0; i < N * N; i++) { const g = S.grid[i]; if (g && g.t === 'npc' && (g.k === 'house' || g.k === 'res') && g.x === i % N && g.y === ((i / N) | 0)) s += B.pick(g.x, g.y, g.k, g.k === 'house' ? 1 : g.floors, g.seed) || '-'; }
    const c = at && S.grid[at[1] * N + at[0]]; return { sig: s, res: !!(c && c.t === 'res') }; }, re.at);
  t.check('sauvegarde wse-city-v8 : aucun champ nouveau ; partie rechargée avec le même tissu et ton immeuble', re.put && re.sv && re2.res && re2.sig === re.sig && re.sig.length > 300, JSON.stringify({ put: re.put, sv: re.sv, res: re2.res, same: re2.sig === re.sig, n: re.sig.length }));
  t.check('0 erreur de page', !pg.errs.length && !p2.errs.length, pg.errs.concat(p2.errs).slice(0, 3).join(' ; '));
};
