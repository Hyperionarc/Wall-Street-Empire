// Demande de Rémy du 2 janvier : « les mines il faut simplifier : grande ou petite mine (1 case ou 4 cases) », « optimiser le stockage et les engins », « plus on a de quais, plus ça écoule vite ».
exports.name = 'Mines : deux tailles, chaîne d\'engins, stockage et quais';
exports.run = async (t, L) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const pg = await L.newPage({ w: 1440, h: 900, wait: 700 }); await L.setup(pg, { cash: 5e8 }); await L.inject(pg);
  const r = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, o = {}; S.pop = Math.max(S.pop, 400000);
    const key = {}; Object.keys(W.TYPES).forEach(k => { const T = W.TYPES[k]; if (T.ext && !T.live && !T.alg) key[T.ext] = k; });
    const at = (x, y) => S.grid[y * N + x], dep = (x, y) => S.dep[y * N + x];
    const find = (k, need) => { for (let y = 2; y < S.dep.length / N - 3; y++) for (let x = 2; x < N - 3; x++) { const d = dep(x, y); if (!d || d.k !== k || at(x, y)) continue; const p = W.mq.plan(x, y, key[k]); if (!need || p) return [x, y, p]; } return null; };
    const a = find('limestone', 1) || find('iron', 1); o.ka = dep(a[0], a[1]).k; const c0 = S.cash; W.place(a[0], a[1], 'xp'); const m = at(a[0], a[1]); o.small = { t: m && m.t, w: m.w, mq: Object.assign({}, W.mq.of(m)), cost: c0 - S.cash };
    W.place(a[0], a[1], 'link'); m.linked = true;
    const run = (c, n) => { let s = 0; for (let d = 0; d < n; d++) { W.step(); s += c.out / Math.max(0.01, W.mq.fill(c)); } return s / n; };
    run(m, 30); o.base = run(m, 30); o.rate = W.TYPES[m.t].rate; o.fl = W.mq.flow(m.mq); o.tas = m.tas; o.C = m.mq.s * 3 * o.rate;
    // un quai de plus : ça sort plus vite ; un stockage de plus ne change presque rien ici
    W.openBuilding(m.x, m.y); W.renderBuilding && W.renderBuilding(true); o.lim = W.mq.lim(m.mq); const c1 = S.cash; W.bAct('mq+:k'); o.paid = c1 - S.cash; run(m, 30); o.quai = run(m, 30);
    for (let i = 0; i < 12; i++) W.place(m.x, m.y, 'up'); run(m, 30); o.max = run(m, 30); o.mqMax = Object.assign({}, m.mq);
    const c2 = S.cash; W.bAct('mq-:k'); o.arm = S.cash === c2; W.bAct('mq-:k'); o.sold = S.cash - c2; W.bAct('mq+:k');
    // passage en grande mine puis grande mine posée d'un coup
    const r0 = [0, 1, 2, 3].length; o.grow = W.mq.grow(m); o.big = { w: m.w, h: m.h, big: m.big, parts: S.grid.filter(q => q && q.t === 'part' && q.ai === m.y * N + m.x).length, mq: Object.assign({}, m.mq), nd: m.nd, r: dep(m.x, m.y).r };
    const b = find('iron', 1) || find('coal', 1); const c3 = S.cash; const q = W.xauto.plan(b[0], b[1], b[0], b[1], 1); W.place(b[0], b[1], 'xg'); const g = at(b[2].ax, b[2].ay); o.gros = { t: g && g.t, w: g && g.w, mq: g && Object.assign({}, g.mq), pay: c3 - S.cash, quote: q.total }; g.linked = true; W.place(g.x, g.y, 'link'); run(g, 30); o.grosOut = run(g, 30) / W.TYPES[g.t].rate;
    // ancienne mine de niveau 3 : au moins la même production
    const e = find('gravel', 0) || find('clay', 0) || find('coal', 0); W.place(e[0], e[1], 'xp'); const z = at(e[0], e[1]); z.mq = null; z.lvl = 2; z.linked = true; o.old = { f: W.mq.flow(W.mq.of(z)), mq: Object.assign({}, z.mq), lvl: z.lvl };
    o.out = W.mq.w(m.mq); W.save(); const S2 = W.load(); const n2 = S2 && S2.grid[m.y * N + m.x]; o.load = n2 && { w: n2.w, big: n2.big, mq: n2.mq, tas: Math.round(n2.tas || 0), nd: n2.nd }; o.tas2 = Math.round(m.tas);
    o.fams = [...document.querySelectorAll('.tool')].length; W.openBuilding(m.x, m.y); window.M = m; window.G = g; for (const k of ['mkview', 'caste', 'modesel', 'hint']) { const e = document.getElementById(k); if (e) e.hidden = true; } return o;
  });
  t.check('petite mine : 1 case, 2 pelleteuses, 1 concasseur, 1 stock, 2 quais', r.small.w === 1 && JSON.stringify(r.small.mq) === '{"p":2,"b":1,"s":1,"k":2}', JSON.stringify(r.small));
  t.check('débit de départ : égal à l\'ancien (base 1)', Math.abs(r.fl - 1) < 0.03, JSON.stringify({ fl: r.fl, base: r.base, rate: r.rate }));
  t.check('le stock se remplit et ne déborde pas', r.tas > 0 && r.tas <= r.C + 1, r.tas + ' / ' + r.C);
  t.check('ce sont les quais qui bloquent au départ ; un quai de plus fait sortir au moins 25 % de plus', r.lim === 'k' && r.quai > r.base * 1.25 && r.paid > 0, JSON.stringify({ lim: r.lim, avant: r.base, apres: r.quai, prix: r.paid }));
  t.check('petite mine au complet : environ deux fois le départ, 4 quais au plus', r.max > r.base * 1.7 && r.max < r.base * 2.2 && r.mqMax.k <= 4, JSON.stringify({ max: r.max, mq: r.mqMax }));
  t.check('revendre un engin : le premier clic demande confirmation, le second rend de l\'argent', r.arm && r.sold > 0, r.sold);
  t.check('agrandir : 4 cases, réserves réunies', r.grow && r.big.w === 2 && r.big.parts === 3 && r.big.r > 0, JSON.stringify(r.big));
  t.check('grande mine posée d\'un clic, au prix du devis', r.gros.w === 2 && r.gros.mq.k === 8 && Math.abs(r.gros.pay - r.gros.quote) < r.gros.quote * 0.1 + 2e5, JSON.stringify(r.gros));
  t.check('grande mine : environ quatre fois une petite', r.grosOut > 2, r.grosOut);
  t.check('ancienne mine agrandie : production au moins égale (×2,4)', r.old.f >= 2.39 && r.old.lvl === 0, JSON.stringify(r.old));
  t.check('sauvegarde : taille, engins et stock relus', r.load && r.load.w === 2 && r.load.big === 1 && JSON.stringify(r.load.mq) === JSON.stringify(r.big.mq) && Math.abs(r.load.tas - r.tas2) <= 1, JSON.stringify(r.load) + ' ' + r.tas2);
  await sleep(900); const tx = await pg.evaluate(() => document.getElementById('bview').innerText);
  t.check('fiche : la chaîne en mots simples, sans jargon', /Pelleteuses/.test(tx) && /Concasseurs/i.test(tx) && /Stockage/.test(tx) && /Expédition/.test(tx) && !/INTRANTS|ATELIER|EBE|goulot/i.test(tx), tx.slice(0, 900));
  if (process.env.VUES) { await pg.evaluate(() => { const b = document.querySelector('.mqc'); if (b) b.scrollIntoView({ block: 'center' }); }); await sleep(300); await pg.screenshot({ path: process.env.VUES + '/mine_fiche.png' }); await pg.evaluate(() => { const W = window.WSE; document.querySelector('[data-act="close"],#bclose') && document.querySelector('[data-act="close"],#bclose').click(); W.mq.center(window.G.x, window.G.y); }); await sleep(1500); await pg.screenshot({ path: process.env.VUES + '/mine_carte.png' }); }
  const menu = await pg.evaluate(() => { const c = document.querySelector('.cat[data-c="extr"]'); c && c.click(); const f = document.querySelector('.tool.fam[data-f="0"]'); f && f.click(); return [...document.querySelectorAll('#flyout .tool')].map(b => b.dataset.k + ':' + b.innerText.replace(/\s+/g, ' ')); });
  t.check('menu : deux boutons, petite et grande', menu.length === 2 && /xp/.test(menu[0]) && /xg/.test(menu[1]), JSON.stringify(menu)); if (process.env.VUES) await pg.screenshot({ path: process.env.VUES + '/mine_menu.png' });
  t.check('aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close();
  const ph = await L.newPage({ w: 390, h: 844, wait: 700 }); await L.setup(ph, { cash: 5e8 }); await L.inject(ph);
  const o = await ph.evaluate(() => { for (const k of ['mkview', 'caste', 'modesel', 'hint']) { const e = document.getElementById(k); if (e) e.hidden = true; } const W = window.WSE, S = W.S, N = W.N; let m = null; S.dep.forEach((d, i) => { if (!m && d && d.k === 'iron' && !S.grid[i] && W.place(i % N, Math.floor(i / N), 'xp')) m = S.grid[i]; }); window.WSE.openBuilding(m.x, m.y); for (let d = 0; d < 12; d++) window.WSE.step(); window.WSE.renderBuilding && window.WSE.renderBuilding(true); const b = document.querySelector('.mqc'); if (b) b.scrollIntoView({ block: 'start' }); const w = b && [...b.querySelectorAll('*')].every(e => e.getBoundingClientRect().right <= 391); return { ok: !!b, w }; }); await sleep(400);
  if (process.env.VUES) await ph.screenshot({ path: process.env.VUES + '/mine_tel.png' });
  t.check('téléphone : la fiche tient dans l\'écran', o.ok && o.w, JSON.stringify(o)); await ph.close();
};
