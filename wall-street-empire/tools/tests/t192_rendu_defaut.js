// Rendu par défaut « amélioré » (?rendu=aaa implicite) et retour à l'ancien rendu (?rendu=ancien) :
//  1. parapluie : table des défauts, priorité des interrupteurs individuels, ?rendu=ancien éteint tout, sprites refusés par Rémy jamais utilisés ;
//  2. ?rendu=ancien = IDENTIQUE pixel pour pixel à l'ancien build (WSE_REF, défaut /dev/shm/rendu/city_ref.html : build de la template du commit 22ae0d8, avant le parapluie) sur une horloge figée ;
//  3. poids de city.html (comparé à l'ancien build) ; sprites FLUX : fichiers présents, index embarqué, aucun sprite non audité actif par défaut ;
//  4. chargement des assets par défaut : aucune requête échouée sous assets/, tuiles de terrain, bâtiments Blender et FLUX réellement demandés ;
//  5. aucune erreur de page par défaut (ville, démarrage d'une partie, 40 jours simulés).
// La mesure d'images par seconde est à part (tools/mesure_rendu_fps.js : alternance dans la même page, médianes) : trop dépendante de la charge de la machine pour être un test binaire.
const fs = require('fs'), path = require('path');
exports.name = 'Rendu par défaut ?rendu=aaa : parapluie, ancien rendu identique au pixel, poids, assets, erreurs';
const RACINE = path.resolve(__dirname, '..', '..'), REF = process.env.WSE_REF || '/dev/shm/rendu/city_ref.html';
// Horloge et hasard figés : requestAnimationFrame mis en file, avancé à la main (__adv), performance.now / Date.now déterministes
const FAKE = `(() => { let T = 1e6; const q = []; performance.now = () => T; const D = Date; Date.now = () => 1.7e12 + T;
  window.requestAnimationFrame = f => (q.push(f), q.length); window.cancelAnimationFrame = () => {}; window.__adv = n => { for (let i = 0; i < n; i++) { T += 16.7; q.splice(0).forEach(f => { try { f(T); } catch (e) {} }); } };
  let s = 12345; Math.random = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; })();`;
async function snap(L, url, vues) {
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }); await ctx.addInitScript(FAKE);
  const pg = await ctx.newPage(); pg.errs = []; pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('dialog', d => d.dismiss()); await pg.goto(url); await pg.waitForTimeout(2500);
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  const out = [];
  for (const v of vues) {
    await pg.evaluate(({ z, x, y }) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, v); await pg.waitForTimeout(2500); await pg.evaluate(() => window.__adv(40)); await pg.waitForTimeout(500); await pg.evaluate(() => window.__adv(10));
    out.push(Buffer.from(await pg.evaluate(() => { const c = document.querySelector('canvas'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data; let s = ''; const ch = 1 << 15; for (let i = 0; i < d.length; i += ch) s += String.fromCharCode.apply(null, d.subarray(i, i + ch)); return btoa(s); }), 'base64'));
  }
  await ctx.close(); return { px: out, errs: pg.errs };
}
const diff = (a, b) => { if (a.length !== b.length) return { n: -1 }; let n = 0, mx = 0; for (let i = 0; i < a.length; i += 4) { const d = Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) + Math.abs(a[i + 3] - b[i + 3]); if (d) { n++; if (d > mx) mx = d; } } return { n, mx, total: a.length / 4 }; };

exports.run = async (t, L) => {
  const html = fs.readFileSync(path.join(RACINE, 'city.html'), 'utf8'), tpl = fs.readFileSync(path.join(RACINE, 'game.template.html'), 'utf8');
  // ---------- 1. parapluie, par la page
  const R = async q => { const pg = await L.newPage({ wait: 1500, query: q }); const r = await pg.evaluate(() => JSON.parse(JSON.stringify(window.WSE.rendu))); const errs = pg.errs.slice(); await pg.context().close(); return { r, errs }; };
  const d = await R(''), an = await R('rendu=ancien'), ex = await R('rendu=aaa'), ind = await R('rendu=ancien&terrain=aaa&vie=1'), off = await R('vie=0&terrain=ancien&cn=ancien&batiments=ancien&flux=0'), vie1 = await R('vie=1'), full = await R('batiments=aaa'), ft = await R('flux=tout');
  t.check('défaut (sans paramètre) : mode aaa, terrain + bâtiments + chantier naval v2 + FLUX allumés ; vie (coût FPS > 15 %) et iso v2 (jamais audité) éteints', d.r.mode === 'aaa' && d.r.terrain && d.r.batiments && d.r.cn && d.r.flux && !d.r.vie && !d.r.iso, JSON.stringify(d.r));
  t.check('?rendu=aaa explicite = défaut', JSON.stringify(ex.r) === JSON.stringify(d.r), '');
  t.check('?rendu=ancien : tout éteint (terrain, bâtiments, vie, chantier naval, iso, FLUX)', an.r.mode === 'ancien' && !an.r.terrain && !an.r.batiments && !an.r.vie && !an.r.cn && !an.r.iso && !an.r.flux, JSON.stringify(an.r));
  t.check('?rendu=ancien&terrain=aaa&vie=1 : les anciens interrupteurs individuels restent prioritaires (terrain et vie rallumés seuls)', ind.r.mode === 'ancien' && ind.r.terrain && ind.r.vie && !ind.r.batiments && !ind.r.cn, JSON.stringify(ind.r));
  t.check('chaque interrupteur individuel éteint seul (vie=0, terrain=ancien, cn=ancien, batiments=ancien, flux=0) sur le rendu aaa', !off.r.vie && !off.r.terrain && !off.r.cn && !off.r.batiments && !off.r.flux, JSON.stringify(off.r));
  t.check('?vie=1 : allume la ville vivante seule, le reste du rendu par défaut est conservé', vie1.r.vie && vie1.r.terrain && vie1.r.batiments, '');
  t.check('défaut : familles auditées seulement (batSpe faux) ; ?batiments=aaa explicite : jeu complet (batSpe vrai)', d.r.batSpe === false && full.r.batSpe === true && full.r.batiments, '');
  t.check('?flux=tout : sprites FLUX candidats activés', ft.r.fluxTout === true && ft.r.flux, '');
  const refus = await (async () => { const pg = await L.newPage({ wait: 1500, query: 'batiments=aaa' }); const r = await pg.evaluate(() => { const W = window.WSE; return W.batAAA && typeof W.batAAA.cible === 'function'; }); await pg.context().close(); return r; })();
  t.check('sprites refusés par Rémy (eq_banque_a, eq_rd_a) : retirés des tables du jeu, même avec ?batiments=aaa', /BAT_AAA_REFUSE = \['eq_banque_a', 'eq_rd_a'\]/.test(tpl) && /BAT_AAA_P2\[k\]\.filter\(id => BAT_AAA_REFUSE\.indexOf\(id\) < 0\)/.test(tpl) && refus === true, '');
  t.check('aucune erreur de page sur les 8 variantes d\'URL', [d, an, ex, ind, off, full, ft, vie1].every(x => x.errs.filter(e => !/ERR_FILE_NOT_FOUND/.test(e)).length === 0), [d, an, ind, full].map(x => x.errs.length).join('/'));

  // ---------- 2. ancien rendu identique au pixel
  if (!fs.existsSync(REF)) t.info('NON VÉRIFIÉ : build de référence absent (' + REF + ') ; le construire avec : git show 22ae0d8:wall-street-empire/game.template.html > /tmp/ref.tpl puis build.py avec la template d\'origine, WSE_OUT=' + REF);
  else {
    const vues = [{ z: 0.42, x: 30, y: 30 }, { z: 1.2, x: 31, y: 24 }, { z: 1.0, x: 70, y: 60 }];
    const refUrl = 'file://' + REF, newUrl = 'file://' + path.join(RACINE, 'city.html') + '?rendu=ancien';
    let a, a2, b; for (let essai = 0; essai < 3; essai++) { a = await snap(L, refUrl, vues); a2 = await snap(L, refUrl, vues); b = await snap(L, newUrl, vues); if (vues.every((v, i) => diff(a.px[i], a2.px[i]).n === 0)) break; t.info('banc non déterministe à l\'essai ' + (essai + 1) + ' (machine chargée : chargement asynchrone des images) : nouvel essai'); }
    vues.forEach((v, i) => { const s = diff(a.px[i], a2.px[i]), c = diff(a.px[i], b.px[i]); t.info(`vue ${JSON.stringify(v)} : ancien vs ancien (déterminisme du banc) ${s.n} px ; ancien vs ?rendu=ancien ${c.n} px sur ${c.total}`); });
    const deterministe = vues.every((v, i) => diff(a.px[i], a2.px[i]).n === 0);
    t.check('banc déterministe : deux chargements de l\'ancien build donnent les mêmes pixels (horloge et hasard figés, 3 vues)', deterministe, vues.map((v, i) => diff(a.px[i], a2.px[i]).n).join('/') + ' px différents');
    t.check('?rendu=ancien : IDENTIQUE pixel pour pixel à l\'ancien build sur 3 vues (ville large, centre, zone du port), 0 pixel différent', vues.every((v, i) => diff(a.px[i], b.px[i]).n === 0), vues.map((v, i) => diff(a.px[i], b.px[i]).n).join('/') + ' px différents');
    t.check('?rendu=ancien : aucune erreur de page', b.errs.length === 0, b.errs.slice(0, 2).join(' | '));
    const nb = (() => { const set = new Set(); const p = a.px[0]; for (let i = 0; i < p.length; i += 4 * 97) set.add(p[i] << 16 | p[i + 1] << 8 | p[i + 2]); return set.size; })();
    t.check('contrôle du banc : l\'image comparée n\'est pas vide (> 500 couleurs distinctes sur la vue large)', nb > 500, nb + ' couleurs');
    // contrôle : le rendu par défaut (aaa) DIFFÈRE de l'ancien (sinon l'égalité ci-dessus ne prouverait rien). Canvas « taché » par les images chargées en file:// : captures d'écran PNG comparées par PIL.
    const cp = require('child_process'), tmp = fs.mkdtempSync('/dev/shm/t192_'), shot = async (url, f) => { const bb = await L.browser(), cx = await bb.newContext({ viewport: { width: 1280, height: 800 } }); await cx.addInitScript(FAKE); const p = await cx.newPage(); await p.goto(url); await p.waitForTimeout(2500);
      await p.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(0); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); W.zoomTo(0.42, innerWidth / 2, innerHeight / 2, { x: 30, y: 30 }); W.centerOn(30, 30); });
      await p.waitForTimeout(4000); await p.evaluate(() => window.__adv(40)); await p.screenshot({ path: f }); await cx.close(); };
    await shot('file://' + REF, tmp + '/a.png'); await shot('file://' + path.join(RACINE, 'city.html'), tmp + '/b.png');
    const pc = parseFloat(cp.execFileSync('python3', ['-I', '-c', 'import sys;from PIL import Image,ImageChops;a=Image.open(sys.argv[1]).convert("RGB");b=Image.open(sys.argv[2]).convert("RGB");d=ImageChops.difference(a,b).convert("L").point(lambda v:255 if v>12 else 0);print(100.0*sum(1 for v in d.getdata() if v)/(a.width*a.height))', tmp + '/a.png', tmp + '/b.png']).toString());
    t.check('contrôle du banc : le rendu par défaut (aaa) DIFFÈRE de l\'ancien (> 20 % des pixels)', pc > 20, pc.toFixed(1) + ' % des pixels'); fs.rmSync(tmp, { recursive: true, force: true });
  }

  // ---------- 3. poids
  const Ko = n => Math.round(n / 1024), sz = fs.statSync(path.join(RACINE, 'city.html')).size;
  if (fs.existsSync(REF)) { const r0 = fs.statSync(REF).size; t.check('poids de city.html : au plus +2 % par rapport à l\'ancien build', sz <= r0 * 1.02, `${Ko(sz)} Ko contre ${Ko(r0)} Ko (${((sz / r0 - 1) * 100).toFixed(2)} %)`); }
  t.range('poids de city.html : reste raisonnable (< 30 Mo, plafond du dépôt actuel 25,5 Mo)', sz / 1048576, 1, 30, ' Mo', 2);
  const dir = path.join(RACINE, 'assets', 'batiments_flux'), idx = JSON.parse(fs.readFileSync(path.join(dir, 'index.json'), 'utf8')), map = JSON.parse(fs.readFileSync(path.join(dir, 'mapping.json'), 'utf8')), audits = JSON.parse(fs.readFileSync(path.join(RACINE, 'tools', 'flux_audits.json'), 'utf8'));
  const tot = fs.readdirSync(dir).filter(f => f.endsWith('.webp')).reduce((s, f) => s + fs.statSync(path.join(dir, f)).size, 0);
  t.info(`assets/batiments_flux : ${Object.keys(idx).length} sprites, ${Ko(tot)} Ko (chargés à la demande, hors city.html)`);
  t.check('FLUX : chaque entrée de l\'index a son image .webp ; index embarqué dans city.html', Object.keys(idx).every(k => fs.existsSync(path.join(dir, 'aaa_' + k + '.webp'))) && html.includes('"defaut":true'), '');
  const act = Object.keys(idx).filter(k => idx[k].defaut);
  t.check('FLUX actif par défaut = audité >= seuil, verdict GARDER, état ok, cohérent et non refusé (aucun candidat non audité actif)', act.every(k => { const a = audits.audits['aaa_' + k]; return a && a.note >= audits.seuil_defaut && a.verdict === 'GARDER' && !audits.refuses_par_remy[k] && map.sprites_flux['aaa_' + k].coherence; }), act.join(','));
  t.check('FLUX : les ids refusés par Rémy ne sont jamais dans l\'index', Object.keys(audits.refuses_par_remy).every(k => !idx[k]), '');
  t.check('les sprites FLUX vivent dans leur propre dossier (assets/batiments_flux), jamais dans assets/batiments_aaa ni dans un dossier d\'asset verrouillé', fs.readdirSync(dir).every(f => /^(aaa_.*\.webp|index\.json|mapping\.json|sources\.json|harmonisation\.json)$/.test(f)), '');

  // ---------- 4. chargement des assets par défaut + 5. erreurs
  const b = await L.browser(), ctx = await b.newContext({ viewport: { width: 1280, height: 800 } }), bad = [], ok = [], pg = await ctx.newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') pg.errs.push(m.text()); }); pg.on('dialog', x => x.dismiss());
  ctx.on('requestfailed', r => bad.push(r.url())); ctx.on('requestfinished', r => ok.push(r.url()));
  await pg.goto('file://' + path.join(RACINE, 'city.html')); await pg.waitForTimeout(2000);
  await pg.evaluate(() => { const W = window.WSE; W.showModes(); W.startMode('round', { start: 'moyenne' }); W.S.noEv = true; W.setCaste('industriel'); W.setSpeed(1); ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  for (const v of [[0.42, 30, 30], [1.2, 30, 22], [1.2, 38, 30], [1.2, 30, 40], [1.2, 21, 32], [1.4, 45, 0], [1.4, 7, 21]]) { await pg.evaluate(([z, x, y]) => { const W = window.WSE; W.zoomTo(z, innerWidth / 2, innerHeight / 2, { x, y }); W.centerOn(x, y); }, v); await pg.waitForTimeout(2200); }
  await pg.evaluate(() => { const W = window.WSE; for (let i = 0; i < 40; i++) W.step(); }); await pg.waitForTimeout(1500);
  const n = re => ok.filter(u => re.test(u)).length, assetsKo = bad.filter(u => /\/assets\//.test(u));
  t.check('défaut : aucune requête échouée sous assets/ (terrain, bâtiments, FLUX, humains)', assetsKo.length === 0, assetsKo.slice(0, 3).join(' | '));
  t.check('défaut : tuiles de terrain AAA chargées (>= 20)', n(/terrain_aaa(_v2)?\/ta_/) >= 20, n(/terrain_aaa(_v2)?\/ta_/) + ' tuiles');
  t.check('défaut : sprites de bâtiments Blender chargés (>= 20)', n(/batiments_aaa\/aaa_/) >= 20, n(/batiments_aaa\/aaa_/) + ' sprites');
  t.check('défaut : la ville vivante est éteinte (aucune image de humains_v2 demandée) ; elle s\'allume avec ?vie=1 (couvert par t191)', n(/humains_v2\//) === 0, n(/humains_v2\//) + ' images');
  const fluxDemandes = ok.filter(u => /batiments_flux\/aaa_/.test(u)).map(u => u.split('/').pop());
  t.info(`FLUX demandés à l'écran sur ces 7 vues : ${fluxDemandes.join(', ') || 'aucun'} (actifs par défaut : ${act.map(k => 'aaa_' + k + '.webp').join(', ') || 'aucun'})`);
  t.check('défaut : au moins un sprite FLUX actif est réellement demandé par le jeu (le branchement FLUX fonctionne de bout en bout)', act.length === 0 || fluxDemandes.length >= 1, fluxDemandes.length + ' demandés');
  t.check('défaut : aucun sprite FLUX candidat (non actif) demandé sans ?flux=tout', fluxDemandes.every(f => idx[f.replace(/^aaa_|\.webp$/g, '')] && idx[f.replace(/^aaa_|\.webp$/g, '')].defaut), fluxDemandes.join(','));
  t.check('défaut : aucune erreur de page ni de console (ville, 7 vues, 40 jours)', pg.errs.length === 0, pg.errs.slice(0, 3).join(' | '));
  await ctx.close();
};
