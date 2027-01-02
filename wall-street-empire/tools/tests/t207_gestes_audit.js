// Défauts bloquants relevés par l'auditeur : « Montre-moi » agit à chaque étape, la bulle d'accueil se voit, au doigt aucun bouton n'est pressé par erreur et le prix s'affiche avant de payer, gains du catalogue proches du réel.
exports.name = 'Gestes relevés par l\'audit';
exports.run = async (t, L) => {
  const V = process.env.VUES;
  { const pg = await L.newPage({ w: 1440, h: 900, wait: 3500 });
    await pg.click('[data-mode="round"]'); await pg.waitForTimeout(500); await pg.click('[data-cview="industriel"]'); await pg.waitForTimeout(300); await pg.click('[data-caste="industriel"]'); await pg.waitForTimeout(900);
    const h = await pg.evaluate(() => { const e = document.getElementById('hint'), r = e.getBoundingClientRect(); return !e.hidden && r.width > 50 && !!document.elementFromPoint(r.x + 20, r.y + 20); });
    t.check('la bulle d\'accueil s\'affiche une fois la ville visible', h); if (V) await pg.screenshot({ path: V + '/bulle.png' });
    await L.inject(pg);
    const et = await pg.evaluate(async () => { const W = window.WSE, S = W.S; S.noEv = true; S.ev = null; window.T.inC('s1'); S.cash = 3e7; for (let d = 0; d < 4; d++) W.step(); const o = [];
      const c = []; W.eachB && 0; for (const k of ['s1']) { for (let i = 0; i < S.grid.length; i++) { const b = S.grid[i]; if (b && b.t === k && b.slots) c.push(b); } } c.forEach(b => W.autoShelf ? W.autoShelf(b) : 0); return o; });
    for (let k = 0; k < 2; k++) {
      const av = await pg.evaluate(() => { const n = document.getElementById('nextstep'); return { id: n.dataset.id, hid: n.hidden, tool: window.WSE.tool && window.WSE.tool(), open: document.querySelectorAll('.pulse').length }; });
      if (av.hid) break; await pg.click('#nsGo'); await pg.waitForTimeout(500);
      const ap = await pg.evaluate(() => ({ pan: !document.getElementById('panel').hidden, bv: !document.getElementById('bview').hidden, sel: !!document.querySelector('#bar [aria-pressed="true"]:not([data-k="view"])'), obj: (r => r.width > 50 && r.height > 10)(document.getElementById('objbar').getBoundingClientRect()) }));
      t.check(`« Montre-moi » (étape ${av.id}) ouvre quelque chose`, ap.pan || ap.bv || ap.sel, JSON.stringify(ap)); await pg.keyboard.press('Escape'); await pg.evaluate(() => { const W = window.WSE; W.S.cash = 3e7; W.S.day += 120; }); await pg.waitForTimeout(700); }
    t.check('aucune erreur (bureau)', !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close(); }
  { const ctx = await (await L.browser()).newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
    const pg = await L.newPage({ ctx, wait: 1200 }); await L.setup(pg, { cash: 3e7 }); await L.inject(pg);
    const m = await pg.evaluate(() => { for (const k of ['mkview', 'caste', 'modesel', 'hint']) { const e = document.getElementById(k); if (e) e.hidden = true; } const W = window.WSE, S = W.S, N = W.N; S.noEv = true; for (let i = 0; i < S.dep.length; i++) { const d = S.dep[i]; if (d && d.k === 'limestone' && !S.grid[i] && W.mq.plan(i % N, Math.floor(i / N), 'qlime')) { W.centerOn && W.centerOn(i % N, Math.floor(i / N)); W.mq.center && W.mq.center(i % N, Math.floor(i / N)); W.setTool('xp'); return { x: i % N, y: Math.floor(i / N), i }; } } });
    await pg.waitForTimeout(900); const c0 = await pg.evaluate(() => window.WSE.S.cash);
    await pg.touchscreen.tap(195, 422); await pg.waitForTimeout(400);
    const q = await pg.evaluate(() => ({ cash: window.WSE.S.cash, tip: document.getElementById('hovtip').hidden ? '' : document.getElementById('hovtip').innerText }));
    t.check('au doigt : toucher un gisement montre le prix sans rien payer', Math.abs(q.cash - c0) < 1 && /Construire · /.test(q.tip), q.tip.replace(/\n/g, ' | ') + ' ' + Math.round(c0 - q.cash)); if (V) await pg.screenshot({ path: V + '/pose_doigt.png' });
    await pg.evaluate(() => { const S = window.WSE.S; let v = S.cash; window.__cmin = v; Object.defineProperty(S, 'cash', { configurable: true, enumerable: true, get: () => v, set: x => { v = x; if (x < window.__cmin) window.__cmin = x; } }); });
    const bt = await pg.$('#hovtip [data-ht="do"]'); if (bt) { await bt.tap(); await pg.waitForTimeout(500); const r = await pg.evaluate(() => window.__cmin), px = +(q.tip.match(/Construire · ([\d\s\u202f\u00a0]+)/) || [0, '0'])[1].replace(/\D/g, ''); t.check('le prix payé est le prix affiché', Math.abs(c0 - r - px) < 2, `${px} affiché, ${Math.round(c0 - r)} payé`); }
    await pg.evaluate(() => { const W = window.WSE; for (let d = 0; d < 3; d++) W.step(); W.setTool('view'); }); await pg.waitForTimeout(500);
    await pg.evaluate(() => { window.__clk = []; document.addEventListener('click', e => window.__clk.push((e.target.closest('[data-act]') || {}).dataset ? e.target.closest('[data-act]').dataset.act : ''), false); });
    const c1 = await pg.evaluate(() => window.WSE.S.cash);
    for (const [x, y] of [[195, 422], [185, 410], [205, 430]]) { await pg.touchscreen.tap(x, y); await pg.waitForTimeout(700); const s = await pg.evaluate(() => ({ o: !document.getElementById('bview').hidden, clk: window.__clk.filter(Boolean), cash: window.WSE.S.cash })); if (s.o) { t.check('au doigt : ouvrir une mine ne presse aucun bouton de sa fiche', !s.clk.length && Math.abs(s.cash - c1) < 1, JSON.stringify(s.clk)); break; } }
    t.check('aucune erreur (téléphone)', !pg.errs.length, pg.errs.slice(0, 2).join(' | ')); await pg.close(); }
  { const pg = await L.newPage({ wait: 600 }); await L.setup(pg, { cash: 5e8 }); await L.inject(pg);
    const r = await pg.evaluate(() => { const W = window.WSE, S = W.S; S.noEv = true; const o = []; const f = window.T.inP('f2'); for (let d = 0; d < 10; d++) W.step(); for (const k of ['bread', 'biscuit', 'biscuits', 'cement']) { const a = W.facReco(f).find(x => x.key === k); if (!a) continue; W.easyLaunch(f, k); let p = 0, n = 0; for (let d = 0; d < 60; d++) { W.step(); if (d >= 30) { const v = W.fac.book(f); p += v && v.cs ? v.cs.cash : f.profit || 0; n++; } } o.push({ k, prom: Math.round(a.day * 30), reel: Math.round(p), q: Math.round(a.q), b2: Math.round(a.b2 || 0) }); } return o; });
    r.forEach(x => t.check(`gain annoncé crédible : ${x.k}`, (x.prom > 0) === (x.reel > 0) || Math.abs(x.prom - x.reel) < 60000, JSON.stringify(x))); await pg.close(); }
};
