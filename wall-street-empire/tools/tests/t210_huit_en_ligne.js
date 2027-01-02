// 8 joueurs en même temps dans une salle : 8 vraies pages sur le même serveur, les 6 castes + 2 castes prises deux fois, chacun joue (robot « bon joueur »),
// un joueur coupe sa connexion, un autre recharge sa page, puis fin de manche commune. WSE_MP_N = nombre de joueurs (8), WSE_MP_J = jours joués par chacun (120).
exports.name = 'Salle à 8 joueurs en même temps';
const path = require('path'), fs = require('fs'), net = require('net'), { spawn, execSync } = require('child_process');
const SRV = path.resolve(__dirname, '..', '..', 'server'), OUT = process.env.WSE_SHOTS || '/tmp';
const N = +process.env.WSE_MP_N || 8, M = Math.max(N, 6), DAYS = +process.env.WSE_MP_J || 120;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const freePort = () => new Promise(res => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
async function until(fn, ms = 60000, step = 300) { const t0 = Date.now(); for (;;) { let v; try { v = await fn(); } catch (e) { v = null; } if (v) return v; if (Date.now() - t0 > ms) return null; await sleep(step); } }
const CK = ['industriel', 'promoteur', 'banquier', 'negociant', 'agriculteur', 'innovateur', 'industriel', 'agriculteur'];
exports.run = async (t, L) => {
  if (!fs.existsSync(path.join(SRV, 'node_modules', 'ws'))) execSync('npm install --no-audit --no-fund', { cwd: SRV, stdio: 'ignore' });
  const port = await freePort(), base = `http://127.0.0.1:${port}/`, env = Object.assign({}, process.env, { PORT: String(port), HOST: '127.0.0.1' });
  if (/^file:/.test(process.env.WSE_URL || '')) env.CITY_HTML = decodeURI(process.env.WSE_URL.replace('file://', ''));
  // WSE_SITE = dossier du site publié (publier_page.py --site) : la salle passe alors par salle.php au lieu de server.js
  const site = process.env.WSE_SITE, proc = site ? spawn('php', ['-S', '127.0.0.1:' + port, '-t', site], { env: Object.assign({}, env, { PHP_CLI_SERVER_WORKERS: '8', WSE_SALLES: fs.mkdtempSync(path.join(require('os').tmpdir(), 'salles-')) }), stdio: 'ignore', detached: true }) : spawn(process.execPath, [path.join(SRV, 'server.js')], { env, stdio: 'ignore' }), P = [];
  try {
    await until(async () => (await fetch(base + (site ? 'salle.php' : 'healthz'))).ok, 15000);
    const br = await L.browser(), st = p => p.evaluate(() => window.MP.state());
    let code = '';
    for (let i = 0; i < N; i++) {
      const phone = i % 4 === 3, ctx = await br.newContext({ viewport: phone ? { width: 390, height: 700 } : { width: 900, height: 600 } }), p = await ctx.newPage();
      p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.nm = 'Joueur' + (i + 1); p.crashed = false; p.on('crash', () => { p.crashed = true; });
      await p.goto(base + (code ? '?salle=' + code : ''), { timeout: 180000 }); await p.waitForFunction(() => window.MP && window.WSE && window.WSE.S, null, { timeout: 180000 });
      await p.evaluate(() => { window.WSE.setSpeed(0); }); await p.evaluate(c => window.MP.open(c), code);
      await p.fill('#mpName', p.nm); await p.click(code ? '[data-mp="join"]' : '[data-mp="create"]');
      if (!code) code = (await until(async () => { const s = await st(p); return s.room && s.room.code; })) || '';
      else await until(async () => { const s = await st(p); return s.room && s.room.players.length === i + 1; });
      P.push(p);
    }
    await until(async () => (await st(P[0])).room.players.length === N);   // l'hôte apprend l'arrivée du dernier joueur au rafraîchissement suivant
    t.check(`${N} joueurs dans la même salle`, (await st(P[0])).room.players.length === N, code);
    for (let i = 0; i < N; i++) { await until(() => P[i].evaluate(k => !document.querySelector(`[data-mpc="${k}"]`).disabled, CK[i]), 8000); await P[i].click(`[data-mpc="${CK[i]}"]`); await until(async () => { const s = await st(P[i]); return s.room.players.find(x => x.pid === s.pid).caste === CK[i]; }, 8000); }
    await until(async () => (await st(P[0])).room.players.every(p => p.caste), 8000);
    const cs = (await st(P[0])).room.players.map(p => p.caste);
    t.check('les 6 castes sont jouées, deux castes par deux joueurs', JSON.stringify(cs) === JSON.stringify(CK.slice(0, N)), cs.join(','));
    if (N > 7) { await P[1].evaluate(() => { const b = document.querySelector('[data-mpc="industriel"]'); b.disabled = false; b.click(); }); const e = await until(async () => { const s = await st(P[1]); return /déjà prise/.test(s.err || '') ? s.err : null; }, 5000); t.check('un troisième joueur sur la même caste est refusé', !!e, e); }
    for (const p of P) await p.click('[data-mp="ready"]');
    await until(async () => (await st(P[0])).room.players.every(x => x.ready));
    await P[0].screenshot({ path: path.join(OUT, 't210_salle.png') }); await P[Math.min(3, N - 1)].screenshot({ path: path.join(OUT, 't210_salle_tel.png') });
    await P[0].click('[data-mp="start"]');
    const go = await until(async () => (await Promise.all(P.map(p => p.evaluate(() => { const S = window.WSE.S; return !!(S.mode && S.mode.mp && S.caste); })))).every(Boolean), 180000);
    t.check('la partie démarre pour tous', !!go);
    const f = await Promise.all(P.map(p => p.evaluate(() => { window.WSE.setSpeed(0); const S = window.WSE.S, x = window.MP.state().fp0 || {}; return { map: x.map, rs: x.rs, caste: S.caste, riv: S.rivals.length, ids: new Set(S.rivals.map(r => r.id)).size, cash: Math.round(S.cash / 1e6) }; })));
    t.check('même ville et même tirage pour tous, chacun avec sa caste', f.every((x, i) => x.map === f[0].map && x.rs === f[0].rs && x.caste === CK[i]), JSON.stringify(f.map(x => [x.map, x.caste, x.cash])));
    t.check(`chaque joueur affronte ${M - 1} concurrents distincts`, f.every(x => x.riv === M - 1 && x.ids === M - 1), f.map(x => x.riv + '/' + x.ids).join(' '));
    // chacun joue : robot « bon joueur », par tranches, tous en parallèle
    await Promise.all(P.map(async p => { await L.inject(p); await L.injectBot(p); await p.evaluate(() => Object.assign(window.BOT.P, { lev: 0.3, idle: 0.1 })); }));
    const play = (p, n) => p.evaluate(async n => { const W = window.WSE, S = W.S; for (let i = 0; i < n && !S.mode.done; i++) { W.step(); if (S.day % 4 === 0) window.BOT.tick(); if (i % 5 === 4) await new Promise(r => setTimeout(r, 0)); } return S.day; }, n);
    const half = Math.round(DAYS / 2); await Promise.all(P.map(p => play(p, half)));
    await P[Math.min(2, N - 1)].evaluate(() => window.MP.drop()); const off = await until(async () => { const b = (await st(P[0])).board, r = b && b.rows.find(x => x.name === P[Math.min(2, N - 1)].nm); return r && r.st === 'off'; }, 12000, 100);
    const back = await until(async () => { const b = (await st(P[0])).board, r = b && b.rows.find(x => x.name === P[Math.min(2, N - 1)].nm); return r && r.on && r.st !== 'off'; }, 30000);
    t.check('un joueur perd sa connexion puis revient tout seul', !!back, off ? 'coupure vue' : 'coupure trop brève pour être vue');
    const d0 = await P[Math.min(4, N - 1)].evaluate(() => { window.WSE.save(); return window.WSE.S.day; }); await P[Math.min(4, N - 1)].reload({ timeout: 180000 }); await P[Math.min(4, N - 1)].waitForFunction(() => window.MP && window.WSE && window.WSE.S, null, { timeout: 180000 });
    const rj = await until(async () => { const s = await st(P[Math.min(4, N - 1)]); return s.conn === 'on' && s.room && s.room.phase === 'play'; }), d1 = await P[Math.min(4, N - 1)].evaluate(() => { window.WSE.setSpeed(0); return [window.WSE.S.day, window.WSE.S.caste]; });
    t.check('un joueur recharge sa page : il retrouve sa partie et sa salle', !!rj && d1[0] >= d0 && d1[1] === CK[Math.min(4, N - 1)], `jour ${d0} → ${d1[0]}`);
    await L.inject(P[Math.min(4, N - 1)]); await L.injectBot(P[Math.min(4, N - 1)]); await P[Math.min(4, N - 1)].evaluate(() => Object.assign(window.BOT.P, { lev: 0.3, idle: 0.1 }));
    await Promise.all(P.map(p => play(p, DAYS - half))); await sleep(3500);
    const loc = await Promise.all(P.map(p => p.evaluate(() => { const W = window.WSE, S = W.S; return { v: Math.round(W.valuation()), cash: Math.round(S.cash), day: S.day, bad: window.T.scan().slice(0, 3), nb: S.grid.filter(c => c && c.owner == null && c.invest > 0 && c.t !== 'road' && c.t !== 'npc').length, done: S.mode.done || '' }; })));
    const bd = await Promise.all(P.map(async p => (await st(p)).board));
    t.check(`classement commun : ${M} lignes, le même ordre chez tous`, bd.every(b => b && b.rows.length === M && b.rows.map(r => r.pid).join() === bd[0].rows.map(r => r.pid).join()), bd[0] && bd[0].rows.map(r => r.name + ' ' + (r.w / 1e6).toFixed(1)).join(' · '));
    t.check('la valeur de chacun est celle affichée chez les autres', loc.every((x, i) => { const r = bd[(i + 1) % N].rows.find(q => q.name === P[i].nm); return r && Math.abs(r.w - x.v) <= Math.max(2, Math.abs(x.v) * 1e-6); }), loc.map(x => (x.v / 1e6).toFixed(1)).join(' '));
    t.check('chacun a vraiment joué (bâtiments construits, jours passés)', loc.every(x => x.nb > 0 && x.day >= DAYS), loc.map((x, i) => `${CK[i]} j${x.day} ${x.nb} bât.`).join(' · '));
    t.check('aucune valeur impossible chez personne', loc.every(x => !x.bad.length), loc.flatMap(x => x.bad).slice(0, 4).join(' '));
    await P[0].evaluate(() => { const S = window.WSE.S; window.WSE.vn.go('corp', 'corps'); S._t210 = 1; }); await P[0].waitForTimeout(800); await P[0].screenshot({ path: path.join(OUT, 't210_classement.png') });
    await P[N - 1].evaluate(() => { window.WSE.S.stats.raw = 2e9; });
    const end = await until(async () => { const r = await Promise.all(P.map(p => p.evaluate(() => { const e = document.getElementById('endscr'), S = window.WSE.S; return S.mode.done && !e.hidden && /Résultats de la salle/.test(e.textContent) ? S.mode.done : null; }))); return r.every(Boolean) ? r : null; }, 30000);
    t.check('fin de manche au même moment pour tous : un seul gagnant', !!end && end.filter(x => x === 'win').length === 1 && end[N - 1] === 'win', JSON.stringify(end));
    await P[Math.min(3, N - 1)].screenshot({ path: path.join(OUT, 't210_fin_tel.png') });
    t.check('aucune erreur ni page plantée', P.every(p => !p.errs.length && !p.crashed), P.flatMap(p => p.errs).slice(0, 3).join(' | '));
  } finally { for (const p of P) await p.context().close().catch(() => {}); try { if (site) process.kill(-proc.pid); else proc.kill(); } catch (e) { /* déjà arrêté */ } }
};
