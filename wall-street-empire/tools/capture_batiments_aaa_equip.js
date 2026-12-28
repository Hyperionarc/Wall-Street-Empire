#!/usr/bin/env node
// Captures des équipements, tours et bâtiments spéciaux AAA (?batiments=aaa) : équipements PNJ (hôtel de ville, hôpital, lycée…), tours de la ville, et bâtiments posés par le joueur
// (supermarchés, siège, banque, usines, port, centrales, puits, stations…). Même graine fixe que capture_batiments_aaa.js ; « avant » = sans l'interrupteur, mêmes cases (spots.json).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_batiments_aaa_equip.js <dossier> <prefixe> [aaa|defaut]   (serveur : python3 -m http.server 8765 depuis la racine)
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '/tmp/bat_aaa_eq', PRE = process.argv[3] || 'apres', MODE = process.argv[4] || (PRE === 'apres' ? 'aaa' : 'defaut');
const base = process.env.WSE_URL || 'http://127.0.0.1:8765/wall-street-empire/city.html';
process.env.WSE_URL = base + (MODE === 'aaa' ? (base.includes('?') ? '&' : '?') + 'batiments=aaa' : '');
const L = require('./tests/lib.js');
fs.mkdirSync(OUT, { recursive: true });
const KEYS = ['s2', 's3', 'hq', 'bank', 'imo', 'rd', 'wh', 'ewh', 'f1', 'f2', 'f3', 'port', 'plant', 'nuclear', 'solar', 'wind', 'pylon', 'sfuel', 'scharge', 'tv', 'sport', 'dc'];
(async () => {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { let t = 123456789; Math.random = () => { t = (t + 0x6D2B79F5) | 0; let r = Math.imul(t ^ (t >>> 15), 1 | t); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; });
  const pg = await L.newPage({ ctx, wait: 2500, w: 1280, h: 900 });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste,#hint,.toast,#evcard,#recap,#cine{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); W.S.cash = 5e9; W.S.unlockAll = true;
    ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await L.inject(pg); await pg.waitForTimeout(3500);
  const sf = path.join(OUT, 'spots_eq.json'); const known = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')) : null;
  const spots = known || await pg.evaluate((KEYS) => {
    const W = window.WSE, S = W.S, N = W.N, out = {}, c0 = { x: 31, y: 31 }; const seen = new Set(), mon = {}, tall = [];
    for (let i = 0; i < N * N; i++) { const a = S.grid[i]; if (!a || a.t !== 'npc' || seen.has(a)) continue; seen.add(a);
      if (a.k === 'mon' && a.m !== 'mall' && !mon[a.m]) mon[a.m] = [a.mx != null ? a.mx : a.x, a.my != null ? a.my : a.y];
      else if (a.k !== 'mon' && !a.lm && a.floors >= 12) tall.push([a.x, a.y, a.floors, Math.hypot(a.x - c0.x, a.y - c0.y)]); }
    Object.keys(mon).forEach(m => { out['mon_' + m] = mon[m]; }); tall.sort((p, q) => p[3] - q[3]); const done = {};
    tall.forEach(t => { const k = t[2] < 20 ? 't12' : t[2] < 31 ? 't25' : t[2] < 51 ? 't40' : 't60'; if (!done[k] && out[k] == null) { done[k] = 1; out[k] = [t[0], t[1]]; } });
    // bâtiments du joueur posés en bande dans la campagne libre, loin de la ville
    let k0 = 0; const used = new Set(); const free = (x, y, key) => { for (let dy = -1; dy < 8; dy++) for (let dx = -1; dx < 8; dx++) if (used.has((x + dx) + ',' + (y + dy))) return false; return !W.footprintError(x, y, key); };
    KEYS.filter(k => W.TYPES[k]).forEach(key => { let ok = false; for (let r = 6; r < 30 && !ok; r++) for (let a = 0; a < 40 && !ok; a++) { const x = Math.round(c0.x + r * Math.cos(a * 0.157 + k0)), y = Math.round(c0.y + r * Math.sin(a * 0.157 + k0)); if (x < 3 || y < 3 || x > N - 8 || y > N - 8) continue;
      if (free(x, y, key) && W.place(x, y, key)) { try { W.autoConnect(x, y); } catch (e) {} const c = S.grid[y * N + x]; out['pl_' + key] = [x, y]; for (let dy = -1; dy < 8; dy++) for (let dx = -1; dx < 8; dx++) used.add((x + dx) + ',' + (y + dy)); ok = true; } } k0 += 0.7; });
    return out;
  }, KEYS);
  if (known) await pg.evaluate((sp) => { const W = window.WSE; Object.keys(sp).filter(k => k.startsWith('pl_')).forEach(k => { const key = k.slice(3), s = sp[k]; if (W.TYPES[key] && W.place(s[0], s[1], key)) { try { W.autoConnect(s[0], s[1]); } catch (e) {} } }); }, spots);   // spots déjà connus : on repose les bâtiments du joueur aux mêmes cases
  if (!known) fs.writeFileSync(sf, JSON.stringify(spots)); console.log('spots', JSON.stringify(spots));
  await pg.waitForTimeout(2500);
  const shot = async (n, z, x, y, wait) => { await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.setTool('view'); W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x, y }); await pg.waitForTimeout(wait || 2200);
    const f = path.join(OUT, `${PRE}_${n}.png`); await pg.screenshot({ path: f }); console.log(f); };
  const zl = await pg.evaluate(() => window.WSE.zlv()); const zz = Math.min(Math.max(...zl), 1.6);
  for (const k of Object.keys(spots)) { const s = spots[k]; await shot(k, k.startsWith('t') ? 1.0 : zz, s[0] + 0.5, s[1] + 0.5, 2500); }
  console.log(pg.errs.length ? 'erreurs : ' + pg.errs.slice(0, 5).join(' ; ') : '0 erreur de page');
  await L.closeBrowser();
})();
