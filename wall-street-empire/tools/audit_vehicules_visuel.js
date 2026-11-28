#!/usr/bin/env node
// Responsable Véhicules : audit VISUEL de la circulation (ce que voit le joueur, mesuré sur les pixels du canevas), en complément de tools/audit_orientation.js (logique).
// Simulation déterministe (horloge de circulation pilotée par pas de 50 ms, jeu en pause entre deux pas), aux zooms 1, 2 et 3 (le zoom maximal du jeu s'il est plus petit),
// centrée sur le carrefour le plus fréquenté du centre-ville. À chaque pas : contrôles géométriques de TOUTES les voitures ; toutes les `imgEvery` pas : rendu réel,
// puis rendu du même instant voitures écartées, différence des deux images = pixels de chaque voiture (ombre exclue). Mesures :
//   - sens du sprite : axe principal de la silhouette à l'écran comparé à l'axe du déplacement (voiture « sur le côté » / de profil si l'écart dépasse 45°, ligne droite seulement) ;
//   - avant / arrière : feux rouges (pixels rouges saturés) du côté de l'avant du déplacement = marche arrière apparente (carrosseries rouges exclues) ;
//   - doublons : un même véhicule dessiné deux fois dans une image (relevé du rendu) ; silhouette en deux morceaux disjoints (« deux moitiés ») ;
//   - tronqué : moins de 60 % de sa silhouette habituelle (même véhicule, même sens, même zoom) visible sans bâtiment ni arbre devant lui ;
//   - géométrie : chevauchement de deux véhicules au sol (rectangles orientés aux dimensions réelles), recul, crabe (> 50°), pivot sur place, saut (> 12 px monde).
// Usage : NODE_PATH=$(npm root -g) node wall-street-empire/tools/audit_vehicules_visuel.js [--md] [--sec=120] [--zooms=1,2,3]   (WSE_URL=… : autre version, p. ex. celle d'avant)
//   --md : réécrit la section mesurée de docs/journal/vehicules.md (version actuelle) ; --avant : écrit la ligne « avant » (avec WSE_URL de l'ancienne version).
const fs = require('fs'), path = require('path');
const L = require('./tests/lib.js');

const PAGE = async (o) => {
  const W = window.WSE, T = W.traffic, cv = document.getElementById('view'), g = cv.getContext('2d', { willReadFrequently: true });
  const raf = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const scr = W.ori.scr, HD = { SE: 0, SW: Math.PI / 2, NW: Math.PI, NE: -Math.PI / 2 }, isNew = !!T.rec, ORI = W.ori.ORI;
  const ang = (a, b) => { let d = Math.abs(a - b) % (2 * Math.PI); return d > Math.PI ? 2 * Math.PI - d : d; }, angP = (a, b) => { let d = Math.abs(a - b) % Math.PI; return d > Math.PI / 2 ? Math.PI - d : d; };
  const MD = T.meta ? T.meta() : null, geom = c => T.geom(c), lenOf = c => c.len || 0.42, widOf = c => (MD && c.vm && MD.dim[c.vm[0]] ? MD.dim[c.vm[0]][1] / 10 : 0.18);
  const stepSim = dt => { W.setSpeed(1); T.update(dt); W.setSpeed(0); };
  if (isNew) T.rec.on = true; ORI.on = true;
  const R = { zoom: o.z, steps: 0, mov: 0, back: 0, side: 0, quant: 0, pivot: 0, jump: 0, coll: 0, collPairs: 0, img: { frames: 0, cars: 0, axisBad: 0, revBad: 0, trunc: 0, split: 0, dup: 0 }, ex: { coll: [], back: [], side: [], axis: [], rev: [], trunc: [], split: [], dup: [], pivot: [] }, samples: [] };
  const prev = new Map(), pairSeen = new Set();
  // rectangles orientés au sol (cases) : SAT
  const corners = (m, hd, l, w) => { const cu = Math.cos(hd), cv2 = Math.sin(hd), ru = -cv2, rv = cu; return [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(s => [m[0] + cu * l / 2 * s[0] + ru * w / 2 * s[1], m[1] + cv2 * l / 2 * s[0] + rv * w / 2 * s[1]]); };
  const sat = (A, B) => { for (const P of [A, B]) for (let i = 0; i < 4; i++) { const p = P[i], q = P[(i + 1) % 4], nx = q[1] - p[1], ny = p[0] - q[0]; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; A.forEach(v => { const d = v[0] * nx + v[1] * ny; a0 = Math.min(a0, d); a1 = Math.max(a1, d); }); B.forEach(v => { const d = v[0] * nx + v[1] * ny; b0 = Math.min(b0, d); b1 = Math.max(b1, d); }); if (a1 <= b0 + 1e-6 || b1 <= a0 + 1e-6) return false; } return true; };
  const logic = () => {
    const cars = T.cars(), G = cars.map(c => { const q = geom(c); return { c, g: q, m: scr(q.px, q.py) }; });
    G.forEach(({ c, g: q, m }) => { const p = prev.get(c); prev.set(c, { q, m });
      if (!p) return; const dx = q.px - p.q.px, dy = q.py - p.q.py, d = Math.hypot(dx, dy);
      if (d < 0.3) { if (q.dir !== p.q.dir && c.px >= 0 && ang(q.hd, p.q.hd) > 0.35) { R.pivot++; if (R.ex.pivot.length < 4) R.ex.pivot.push({ x: c.x, y: c.y, de: p.q.dir, a: q.dir }); } return; }
      if (d > 12) { R.jump++; return; } R.mov++;
      const a = Math.atan2(m[1] - p.m[1], m[0] - p.m[0]), e = ang(a, HD[q.dir]);
      if (e > 100 * Math.PI / 180) { R.back++; if (R.ex.back.length < 4) R.ex.back.push({ x: c.x, y: c.y, dir: q.dir, mv: Math.round(a * 57.3) }); }
      else if (e > 50 * Math.PI / 180) { if (q.straight === false && ang(a, q.hd) < 35 * Math.PI / 180) R.quant++; else { R.side++; if (R.ex.side.length < 4) R.ex.side.push({ x: c.x, y: c.y, dir: q.dir, mv: Math.round(a * 57.3) }); } } });
    for (let i = 0; i < G.length; i++) for (let j = i + 1; j < G.length; j++) { const A = G[i], B = G[j], dl = (lenOf(A.c) + lenOf(B.c)) / 2; if (Math.abs(A.m[0] - B.m[0]) > dl || Math.abs(A.m[1] - B.m[1]) > dl) continue;
      if (sat(corners(A.m, A.g.hd, lenOf(A.c) * 0.94, widOf(A.c)), corners(B.m, B.g.hd, lenOf(B.c) * 0.94, widOf(B.c)))) { R.coll++; const k = Math.min(A.c._i, B.c._i) + ':' + Math.max(A.c._i, B.c._i); if (!pairSeen.has(k)) { pairSeen.add(k); R.collPairs++; if (R.ex.coll.length < 6) R.ex.coll.push({ a: [A.c.x, A.c.y, A.c.nx, A.c.ny, +A.c.t.toFixed(2), A.c.q, +A.m[0].toFixed(2), +A.m[1].toFixed(2), Math.round(A.g.hd * 57.3), lenOf(A.c)], b: [B.c.x, B.c.y, B.c.nx, B.c.ny, +B.c.t.toFixed(2), B.c.q, +B.m[0].toFixed(2), +B.m[1].toFixed(2), Math.round(B.g.hd * 57.3), lenOf(B.c)] }); } } }
  };
  const dpr = cv.width / cv.clientWidth, rect = cv.getBoundingClientRect();
  const toDev = (px, py) => { const m = scr(px, py), s = W.tileToScreen(m[0] - 0.5, m[1] - 0.5); return [(s.x - rect.left) * dpr, (s.y - rect.top) * dpr]; };
  let SNAP = null; const crop = (v) => { const r = v.rr * 1.3, x0 = Math.max(0, Math.round(v.p[0] - r)), y0 = Math.max(0, Math.round(v.p[1] - r * 1.1)), w = Math.min(cv.width - x0, Math.round(2 * r)), h = Math.min(cv.height - y0, Math.round(1.7 * r)); const c2 = document.createElement('canvas'); c2.width = w; c2.height = h; c2.getContext('2d').drawImage(SNAP, x0, y0, w, h, 0, 0, w, h); return c2.toDataURL('image/png'); };
  R.crops = [];
  const front = (x, y) => { const S = W.S, N = W.N; for (let i = 0; i <= 3; i++) for (let j = 0; j <= 3; j++) { if (!i && !j) continue; const X = x + i, Y = y + j; if (X >= N || Y >= N) continue; const c = S.grid[Y * N + X]; if ((c && c.t !== 'road') || (T.dec && T.dec(Y * N + X))) return true; } return false; };
  let AL = null; if (isNew && T.ok()) { const im = T.img(), c3 = document.createElement('canvas'); c3.width = im.width; c3.height = im.height; const x3 = c3.getContext('2d'); x3.drawImage(im, 0, 0); AL = { w: im.width, d: x3.getImageData(0, 0, im.width, im.height).data }; }
  const MD2 = isNew ? T.meta() : null;
  const image = async (si) => {
    await new Promise(r => requestAnimationFrame(r)); ORI.list = []; ORI.frame = si; await new Promise(r => requestAnimationFrame(r));   // relevé de la DERNIÈRE image seulement
    const snap = document.createElement('canvas'); snap.width = cv.width; snap.height = cv.height; snap.getContext('2d').drawImage(cv, 0, 0); SNAP = snap;
    const A = g.getImageData(0, 0, cv.width, cv.height).data, rec = isNew ? T.rec.list.slice() : [], oriL = ORI.list.filter(r => r.kind === 'voiture');
    const cars = T.cars(), saved = cars.map(c => [c.x, c.y, c.nx, c.ny, c.px, c.py]); cars.forEach(c => { c.x = c.nx = c.px = -4000; c.y = c.ny = c.py = -4000; });
    await raf(); const B = g.getImageData(0, 0, cv.width, cv.height).data; cars.forEach((c, i) => { [c.x, c.y, c.nx, c.ny, c.px, c.py] = saved[i]; });
    R.img.frames++;
    // doublons de dessin
    const cnt = new Map(); (isNew ? rec.filter(r => r.tag && typeof r.tag === 'object') .map(r => r.tag) : oriL.map(r => r.id)).forEach(k => cnt.set(k, (cnt.get(k) || 0) + 1));
    for (const v of cnt.values()) if (v > 1) { R.img.dup++; if (R.ex.dup.length < 4) R.ex.dup.push(v); }
    if (isNew) rec.forEach(r => { if (!r.tag || typeof r.tag !== 'object') return; R.img.drawn = (R.img.drawn || 0) + 1; if (r.dir !== geom(r.tag).dir) { R.img.dirBad = (R.img.dirBad || 0) + 1; } });   // sprite dessiné = sens de la tangente
    const Wd = cv.width, Hd = cv.height, V = [];
    cars.forEach(c => { const q = geom(c), p = toDev(q.px, q.py), rr = (lenOf(c) * 66 + 8) * W.zoomZ * dpr; if (p[0] < rr || p[1] < rr * 1.4 || p[0] > Wd - rr || p[1] > Hd - rr * 0.5) return; V.push({ c, q, p, rr, pix: [] }); });
    if (!V.length) return;
    // pixels de voiture (différence hors ombre), attribués au centre le plus proche
    const own = (x, y) => { let b = null, bd = 1e9; for (const v of V) { const dx = x - v.p[0], dy = (y - (v.p[1] - v.rr * 0.35)) * 1.4; const d = dx * dx + dy * dy; if (d < v.rr * v.rr && d < bd) { bd = d; b = v; } } return b; };
    const seen = new Uint8Array(Wd * Hd);
    V.forEach(v => { const x0 = Math.max(0, Math.floor(v.p[0] - v.rr)), x1 = Math.min(Wd - 1, Math.ceil(v.p[0] + v.rr)), y0 = Math.max(0, Math.floor(v.p[1] - v.rr * 1.2)), y1 = Math.min(Hd - 1, Math.ceil(v.p[1] + v.rr * 0.5));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const i = y * Wd + x; if (seen[i]) continue; const k = i * 4, d = Math.abs(A[k] - B[k]) + Math.abs(A[k + 1] - B[k + 1]) + Math.abs(A[k + 2] - B[k + 2]); if (d < 60) continue;
        const r0 = (A[k] + 1) / (B[k] + 1), r1 = (A[k + 1] + 1) / (B[k + 1] + 1), r2 = (A[k + 2] + 1) / (B[k + 2] + 1); if (Math.max(r0, r1, r2) < 0.92 && Math.max(r0, r1, r2) - Math.min(r0, r1, r2) < 0.12) continue;   // ombre : assombrissement uniforme
        seen[i] = 1; const o2 = own(x, y); if (o2) o2.pix.push(x, y, A[k], A[k + 1], A[k + 2]); } });
    if (AL) {   // version à atlas : pixels de CARROSSERIE (alpha du sprite > 0,9, ombre exclue) d'après le relevé du rendu ; visible = différent du fond
      const byCar = new Map(); rec.forEach(r => { if (r.tag && typeof r.tag === 'object') byCar.set(r.tag, r); });
      V.forEach(v => { const r = byCar.get(v.c); v.pix = []; v.hid = 0; v.body = 0; if (!r) { v.missing = 1; return; } const f = MD2.frames[r.m + '_' + r.t + '_' + r.dir] || MD2.frames[r.m + '_' + MD2.teintes[r.m][0] + '_' + r.dir], M = r.M;
        const X0 = M.a * r.x + M.e, Y0 = M.d * r.y + M.f, DW = M.a * r.w, DH = M.d * r.h;
        for (let y = Math.max(0, Math.floor(Y0)); y < Math.min(Hd, Math.ceil(Y0 + DH)); y++) for (let x = Math.max(0, Math.floor(X0)); x < Math.min(Wd, Math.ceil(X0 + DW)); x++) {
          const sx = f[0] + Math.floor((x + 0.5 - X0) / DW * f[2]), sy = f[1] + Math.floor((y + 0.5 - Y0) / DH * f[3]); if (AL.d[(sy * AL.w + sx) * 4 + 3] < 230) continue; v.body++; (v.all || (v.all = [])).push(x, y);
          const k = (y * Wd + x) * 4, d = Math.abs(A[k] - B[k]) + Math.abs(A[k + 1] - B[k + 1]) + Math.abs(A[k + 2] - B[k + 2]); if (d < 24) { v.hid++; continue; } v.pix.push(x, y, A[k], A[k + 1], A[k + 2]); } });
    }
    V.forEach(v => { const P = v.pix, n = P.length / 5; R.img.cars++; const pv = prev.get(v.c); let mv = null;
      if (pv && pv.q && v.q.straight !== false) { const dd = HD[v.q.dir]; mv = [Math.cos(dd) - Math.sin(dd), (Math.cos(dd) + Math.sin(dd)) / 2]; }   // axe écran du sens dessiné… remplacé ci-dessous par le déplacement réel
      const smp = { id: v.c._i, dir: v.q.dir, z: o.z, n, x: v.c.x, y: v.c.y, fr: front(Math.floor(scr(v.q.px, v.q.py)[0]), Math.floor(scr(v.q.px, v.q.py)[1])), si };
      if (AL) { smp.body = v.body; smp.vis = v.body ? (v.body - v.hid) / v.body : 0; if (v.missing) { R.img.missing = (R.img.missing || 0) + 1; } }
      R.samples.push(smp); if (n < 12) return;
      let cx = 0, cy = 0; for (let i = 0; i < P.length; i += 5) { cx += P[i]; cy += P[i + 1]; } cx /= n; cy /= n;
      const Q = v.all || P, sq = v.all ? 2 : 5, nq = Q.length / sq; let ax2 = 0, ay2 = 0; for (let i = 0; i < Q.length; i += sq) { ax2 += Q[i]; ay2 += Q[i + 1]; } ax2 /= nq; ay2 /= nq;   // silhouette DESSINÉE (toute la carrosserie du sprite, même masquée)
      let sxx = 0, syy = 0, sxy = 0; for (let i = 0; i < Q.length; i += sq) { const dx = Q[i] - ax2, dy = Q[i + 1] - ay2; sxx += dx * dx; syy += dy * dy; sxy += dx * dy; }
      const th = 0.5 * Math.atan2(2 * sxy, sxx - syy), tr = sxx + syy, det = sxx * syy - sxy * sxy, l1 = tr / 2 + Math.sqrt(Math.max(0, tr * tr / 4 - det)), l2 = tr / 2 - Math.sqrt(Math.max(0, tr * tr / 4 - det)), el = l1 / Math.max(1e-6, l2);
      // déplacement réel (écran) du dernier pas
      if (v.q.straight !== false && v.c.t > 0.08 && v.c.t < 0.75) { const hd = v.q.hd, mu = Math.cos(hd), mvv = Math.sin(hd); mv = [(mu - mvv), (mu + mvv) / 2]; const phi = Math.atan2(mv[1], mv[0]);
        if (el > 1.45 && angP(th, phi) > 45 * Math.PI / 180) { R.img.axisBad++; smp.axis = 1; if (R.crops.length < 24) R.crops.push(['axe', v.c.x + '_' + v.c.y + '_' + v.q.dir, crop(v)]); if (R.ex.axis.length < 6) R.ex.axis.push({ x: v.c.x, y: v.c.y, dir: v.q.dir, th: Math.round(th * 57.3), phi: Math.round(phi * 57.3), el: +el.toFixed(2) }); }
        // feux arrière rouges du côté de l'avant ?
        let rn = 0, rx = 0, ry = 0, ext = 0; const ml = Math.hypot(mv[0], mv[1]), ux = mv[0] / ml, uy = mv[1] / ml;
        for (let i = 0; i < P.length; i += 5) { const r = P[i + 2], gg = P[i + 3], b = P[i + 4]; const pr = (P[i] - cx) * ux + (P[i + 1] - cy) * uy; ext = Math.max(ext, Math.abs(pr)); if (r > 150 && r > 2.3 * gg && r > 2.3 * b) { rn++; rx += P[i]; ry += P[i + 1]; } }
        if (rn >= 3 && rn < n * 0.2 && W.zoomZ > 0.6 && !smp.fr) { const pr = ((rx / rn - cx) * ux + (ry / rn - cy) * uy) / Math.max(1, ext); smp.red = +pr.toFixed(2); if (pr > 0.25) { R.img.revBad++; smp.rev = 1; if (R.crops.length < 24) R.crops.push(['recul', v.c.x + '_' + v.c.y + '_' + v.q.dir, crop(v)]); if (R.ex.rev.length < 6) R.ex.rev.push({ x: v.c.x, y: v.c.y, dir: v.q.dir, pr: +pr.toFixed(2) }); } } }
      // morceaux disjoints (grille de 3 px)
      const cell = 3 * dpr, gx = new Map(); for (let i = 0; i < P.length; i += 5) gx.set(Math.floor(P[i] / cell) + ',' + Math.floor(P[i + 1] / cell), 1);
      const keys = [...gx.keys()], vis = new Set(); let comps = []; for (const k0 of keys) { if (vis.has(k0)) continue; let sz = 0; const st = [k0]; vis.add(k0); while (st.length) { const k = st.pop(); sz++; const [a, b] = k.split(',').map(Number); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const kk = (a + i) + ',' + (b + j); if (gx.has(kk) && !vis.has(kk)) { vis.add(kk); st.push(kk); } } } comps.push(sz); }
      comps = comps.filter(s => s >= keys.length * 0.2); if (comps.length >= 2) { smp.split = 1; if (R.crops.length < 24) R.crops.push(['morceaux', v.c.x + '_' + v.c.y + '_' + v.q.dir, crop(v)]); }
      smp.cr = null; if (R.samples.length % 7 === 0 && R.crops.length < 24) smp.cr = crop(v);
    });
  };
  for (let s = 0; s < o.samples; s++) { for (let k = 0; k < o.sub; k++) { stepSim(0.05); R.steps++; logic(); } if (s % o.imgEvery === 0) await image(s); }
  ORI.on = false; if (isNew) T.rec.on = false;
  return R;
};

async function run(opt = {}) {
  const sec = opt.sec || 120, zooms = opt.zooms || [1, 2, 3], imgEvery = opt.imgEvery || 5;
  const ctx = await (await L.browser()).newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const pg = await L.newPage({ ctx, wait: 1500 });
  await pg.addStyleTag({ content: '#modesel{display:none !important}#win,#endscr,#caste,#hint,.toast{display:none!important}' });
  await pg.evaluate(() => { const W = window.WSE; W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.step(); W.setTool('view'); W.setSpeed(0); });
  await pg.waitForTimeout(2500);
  const spot = await pg.evaluate(() => { const W = window.WSE, S = W.S, N = W.N, R = (x, y) => x >= 0 && y >= 0 && x < N && y < N && S.grid[y * N + x] && S.grid[y * N + x].t === 'road';
    const T = W.traffic; T.refresh(); T.reset(); W.setSpeed(1); for (let i = 0; i < 200; i++) T.update(0.05); W.setSpeed(0);   // circulation établie, même départ pour chaque version
    let best = null; for (let y = 2; y < N - 2; y++) for (let x = 2; x < N - 2; x++) { if (!R(x, y) || W.ZONE[y * N + x] !== 1) continue; const k = R(x + 1, y) + R(x - 1, y) + R(x, y + 1) + R(x, y - 1); if (k < 3) continue; const d = T.cars().filter(c => Math.abs(c.x - x) + Math.abs(c.y - y) <= 4).length * 10 + k; if (!best || d > best[2]) best = [x, y, d]; }
    return best; });
  const out = { spot, zooms: [], errs: [] };
  for (const z of zooms) {
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(W.zlv()[z - 1], innerWidth / 2, innerHeight / 2, { x, y }); }, { z, x: spot[0], y: spot[1] });   // zoom n = n-ième palier du jeu en partant du plus proche (1 = zoom maximal)
    await pg.waitForTimeout(700); const zz = await pg.evaluate(({ x, y }) => { const W = window.WSE; W.centerOn(x + 0.5, y + 0.5); return W.zoomZ; }, { x: spot[0], y: spot[1] }); await pg.waitForTimeout(300);
    const R = await pg.evaluate(PAGE, { z: zz, samples: Math.round(sec / 0.25), sub: 5, imgEvery });
    // tronqué : silhouette visible < 60 % de la plus grande vue du même véhicule, même sens, même zoom, sans rien devant
    const mx = new Map(); R.samples.forEach(s => { const k = s.id + s.dir; mx.set(k, Math.max(mx.get(k) || 0, s.n)); });
    R.samples.forEach(s => { const m = mx.get(s.id + s.dir) || 0; if (s.vis != null ? (s.body > 40 && s.vis < 0.6 && !s.fr) : (m > 40 && s.n < 0.6 * m && !s.fr)) { R.img.trunc++; if (R.ex.trunc.length < 6) R.ex.trunc.push({ x: s.x, y: s.y, dir: s.dir, n: s.n, max: m }); } if (s.split && !s.fr) { R.img.split++; if (R.ex.split.length < 6) R.ex.split.push({ x: s.x, y: s.y, dir: s.dir }); } });
    const dir = opt.crops; if (dir) { fs.mkdirSync(dir, { recursive: true }); R.crops.forEach((c, i) => fs.writeFileSync(path.join(dir, `z${z}_${c[0]}_${i}_${c[1]}.png`), Buffer.from(c[2].split(',')[1], 'base64')));
      R.samples.filter(s => s.n < 0.6 * (mx.get(s.id + s.dir) || 0) && !s.fr && s.cr).slice(0, 6).forEach((s, i) => fs.writeFileSync(path.join(dir, `z${z}_tronque_${i}_${s.x}_${s.y}.png`), Buffer.from(s.cr.split(',')[1], 'base64'))); }
    R.nCrops = R.crops.length; delete R.crops; R.zAsked = z; delete R.samples; out.zooms.push(R);
  }
  out.errs = pg.errs.slice(); await ctx.close(); return out;
}
module.exports = { run };

const total = R => { const t = { steps: 0, mov: 0, back: 0, side: 0, quant: 0, pivot: 0, jump: 0, coll: 0, collPairs: 0, frames: 0, cars: 0, axisBad: 0, revBad: 0, trunc: 0, split: 0, dup: 0 };
  R.zooms.forEach(z => { ['steps', 'mov', 'back', 'side', 'quant', 'pivot', 'jump', 'coll', 'collPairs'].forEach(k => t[k] += z[k]); t.frames += z.img.frames; ['cars', 'axisBad', 'revBad', 'trunc', 'split', 'dup'].forEach(k => t[k] += z.img[k]); }); return t; };
module.exports.total = total;
if (require.main === module) (async () => {
  const a = process.argv.slice(2), arg = k => { const x = a.find(s => s.startsWith('--' + k + '=')); return x ? x.split('=')[1] : null; };
  const R = await run({ sec: +(arg('sec') || 120), zooms: (arg('zooms') || '1,2,3').split(',').map(Number), crops: arg('crops') }); await L.closeBrowser();
  const t = total(R); console.log(JSON.stringify({ spot: R.spot, total: t, zooms: R.zooms.map(z => ({ z: z.zAsked, zz: +z.zoom.toFixed(2), img: z.img, coll: z.collPairs, back: z.back, side: z.side, pivot: z.pivot, ex: z.ex })), errs: R.errs }, null, 1));
  const f = path.join(__dirname, '..', 'docs', 'journal', 'vehicules.md');
  if ((a.includes('--md') || a.includes('--avant')) && fs.existsSync(f)) {
    const tag = a.includes('--avant') ? 'AVANT' : 'APRES', row = `| ${a.includes('--avant') ? 'Avant (version livrée précédente)' : 'Après (cette version)'} | ${R.zooms.map(z => z.zAsked).join(', ')} | ${t.frames} images, ${t.cars} véhicules vus | ${t.axisBad} | ${t.revBad} | ${t.dup} | ${t.split} | ${t.trunc} | ${t.collPairs} (${t.coll} pas) | ${t.back} / ${t.side} / ${t.pivot} / ${t.jump} | ${R.errs.length} |`;
    let s = fs.readFileSync(f, 'utf8'); const re = new RegExp(`<!-- ${tag}:debut -->[\\s\\S]*?<!-- ${tag}:fin -->`);
    s = s.replace(re, `<!-- ${tag}:debut -->\n${row}\n<!-- ${tag}:fin -->`); fs.writeFileSync(f, s); console.log('journal mis à jour :', tag);
  }
})();
