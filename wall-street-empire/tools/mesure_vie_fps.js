#!/usr/bin/env node
// Mesure du coût de la ville vivante (?vie=1). Méthode : UNE page chargée avec ?vie=1, où l'on bascule l'interrupteur de mise en sourdine (WSE.vie.S.mute : plus de piétons, de voitures garées,
// de mobilier, ni d'arrêt aux feux) toutes les 2,5 s, en alternance, sur 12 tranches ; la machine est partagée (autres calculs en cours) : l'alternance dans la même page annule la dérive de charge,
// et on rapporte les MÉDIANES par tranche : images par seconde et durée active du rappel d'image (temps passé dans frame(), qui exclut l'attente du navigateur), avec et sans.
// À part : temps passé dans le code de la ville vivante (mise à jour, dessin des piétons, dessin des voitures garées) mesuré dans la page.
// Usage : WSE_URL='file:///.../city.html?terrain=aaa' NODE_PATH=$(npm root -g) node wall-street-empire/tools/mesure_vie_fps.js [tranches=12] [secondes_par_tranche=2.5]
const L = require('./tests/lib.js');
const TR = +process.argv[2] || 12, SEC = +process.argv[3] || 2.5;
const med = a => { const b = a.slice().sort((x, y) => x - y); return b.length ? b[Math.floor(b.length / 2)] : NaN; };
async function view(nom, z, cx, cy) {
  const b = await L.browser(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(() => { window.__f = 0; window.__busy = 0; const r = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = cb => r(t => { const t0 = performance.now(); cb(t); window.__busy += performance.now() - t0; window.__f++; }); });
  const pg = await L.newPage({ ctx, wait: 2500, query: 'vie=1' });
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(1); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.waitForTimeout(3000);
  await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, { z, x: cx, y: cy }); await pg.waitForTimeout(3000);
  const R = { on: { fps: [], busy: [] }, off: { fps: [], busy: [] } };
  await pg.evaluate(() => { const V = window.WSE.vie.S; V.ms.up = V.ms.dr = V.ms.pk = V.ms.n = 0; });
  for (let i = 0; i < TR; i++) {
    const mode = i % 2 ? 'off' : 'on'; await pg.evaluate(m => { window.WSE.vie.S.mute = m === 'off'; }, mode); await pg.waitForTimeout(400);
    const a = await pg.evaluate(() => [window.__f, window.__busy]), t0 = Date.now(); await pg.waitForTimeout(SEC * 1000); const c = await pg.evaluate(() => [window.__f, window.__busy]), dt = (Date.now() - t0) / 1000;
    R[mode].fps.push((c[0] - a[0]) / dt); R[mode].busy.push((c[1] - a[1]) / Math.max(1, c[0] - a[0]));
  }
  const st = await pg.evaluate(() => { const V = window.WSE.vie.S; return { peds: V.peds.length, drawn: V.drawn, parked: V.parked, n: V.ms.n, up: V.ms.up, dr: V.ms.dr, pk: V.ms.pk }; });
  await ctx.close();
  const fo = med(R.off.fps), fn = med(R.on.fps), bo = med(R.off.busy), bn = med(R.on.busy);
  console.log(`${nom} : sans ${fo.toFixed(1)} i/s (${bo.toFixed(1)} ms actives/image), avec ${fn.toFixed(1)} i/s (${bn.toFixed(1)} ms) ; écart ${((fn / fo - 1) * 100).toFixed(1)} % d'images/s, ${(bn - bo >= 0 ? '+' : '') + (bn - bo).toFixed(1)} ms/image ; dans la page : piétons ${st.peds} (dessinés ${st.drawn}), voitures garées dessinées ${st.parked} ; mise à jour ${(st.up / Math.max(1, st.n)).toFixed(2)} ms, dessin des piétons ${(st.dr / Math.max(1, st.n)).toFixed(2)} ms, voitures garées ${(st.pk / Math.max(1, st.n)).toFixed(2)} ms par image (tranches 'avec' seules : ${TR / 2} sur ${TR})`);
}
(async () => {
  for (const v of [['z = 1,3 près du Mall', 1.3, 30, 18], ['z = 0,7 (ville entière à demi)', 0.7, 30, 30], ['z = 0,4 (vue large)', 0.4, 30, 30]]) await view(...v);
  await L.closeBrowser();
})();
