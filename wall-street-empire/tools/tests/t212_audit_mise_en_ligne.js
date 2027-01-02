// t212 : défauts bloquants de l'audit avant mise en ligne : réglages figés en partie chronométrée ; au téléphone, un double appui dans l'usine n'achète rien ; la carte ne se perd pas dans le ciel ; gain ou perte de l'usine lisible au téléphone.
exports.name = 'Réglages figés en Round, double appui sans achat, carte bornée';
exports.run = async (t, L) => {
  const ctx = await (await L.browser()).newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 }), sl = ms => new Promise(r => setTimeout(r, ms));
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.evaluate(() => { window.WSE.setCaste('industriel'); window.WSE.startMode('round'); document.querySelectorAll('#modesel,#mkview').forEach(e => { e.hidden = true; }); }); await sl(700); await L.inject(pg);
  const r = await pg.evaluate(() => { const W = window.WSE, S = W.S, o = { riv: (S.rivals || []).length, dia: S.dia }; o.opt = document.querySelectorAll('[data-opt],[data-unl]').length;
    ['n:0', 'lv:1', 'riv:0'].forEach(v => { const b = document.createElement('button'); b.dataset.opt = v; document.body.appendChild(b); b.click(); b.remove(); });   // même un ordre forcé ne change rien
    o.riv2 = (S.rivals || []).length; const d = document.getElementById('mDia'); o.diaVis = d ? getComputedStyle(d).display !== 'none' : false; return o; });
  t.check('Round : concurrents, niveau des IA et ressources non modifiables', r.opt === 0 && r.riv > 0 && r.riv2 === r.riv, JSON.stringify(r));
  const cdp = await ctx.newCDPSession(pg), tap = async (x, y) => { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
  await pg.evaluate(() => { const W = window.WSE, S = W.S; S.cash = 5e7; const c = window.T.inP('f1') || window.T.inC('f1'); window.F = c; W.easyLaunch(c, 'bread'); for (let d = 0; d < 5; d++) W.step(); const s = document.getElementById('spd0'); if (s) s.click(); W.openBuilding(c.x, c.y); }); await sl(1500);
  const gain = await pg.evaluate(() => { const e = document.querySelector('#bvit .vcs'); return e && e.getBoundingClientRect().height > 5 ? e.textContent : ''; });
  t.check('téléphone : gain ou perte de l\'usine lisible en haut', /(gagne|perd) .*\$/.test(gain), gain);
  let perdu = [], n = 0; const g0 = await pg.evaluate(() => window.WSE.planOf(window.F).join());
  for (const ms of [90, 200, 300]) for (let y = 250 + (ms % 7) * 6; y <= 590; y += 68) for (let x = 25; x <= 370; x += 86) { const c0 = await pg.evaluate(() => window.WSE.S.cash); await tap(x, y); await sl(ms); await tap(x + 2, y + 2); await sl(60); const c1 = await pg.evaluate(() => window.WSE.S.cash); n++; if (c1 < c0 - 1) perdu.push([x, y, ms, Math.round(c0 - c1)]);
    if (await pg.evaluate(() => { const p = document.getElementById('bpop'), on = p && !p.hidden; if (on) p.hidden = true; const cv = document.getElementById('cview'); if (cv && !cv.hidden) { cv.hidden = true; return true; } return on; })) await sl(20); }
  t.check('téléphone : ' + n + ' doubles appuis dans l\'usine, aucune dépense', !perdu.length, JSON.stringify(perdu.slice(0, 5))); t.check('plan de l\'usine inchangé', g0 === await pg.evaluate(() => window.WSE.planOf(window.F).join()));
  await pg.evaluate(() => { window.WSE.closeBuilding(); document.querySelectorAll('#cview,#pview').forEach(e => { e.hidden = true; }); }); await sl(300);
  const coin = []; for (const [dx, dy] of [[170, 300], [-170, 300], [170, -300], [-170, -300]]) { for (let k = 0; k < 14; k++) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 195, y: 400 }] }); for (let i = 1; i <= 3; i++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 195 + dx * i / 3, y: 400 + dy * i / 3 }] }); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    coin.push(await pg.evaluate(() => { const c = document.getElementById('view') || document.querySelector('canvas'), q = c.getBoundingClientRect(), W = window.WSE; return W.camTile ? W.camTile() : null; })); }
  t.check('glisser 14 fois dans chaque direction : le centre de l\'écran reste sur la carte', coin.every(c => c && c[0] >= -0.01 && c[0] <= 142.01 && c[1] >= -0.01 && c[1] <= 142.01), JSON.stringify(coin));
  t.check('aucune erreur', !pg.errs.length, pg.errs.slice(0, 2).join(' | '));
};
