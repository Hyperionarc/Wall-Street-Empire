// Visuels des produits Immobilier (docs/journal/maisons_produits.md). Rémy : « maison ossature bois : fais-la ressembler à quelque chose de vrai » ; « maison en béton banché mais design ».
// Les deux maisons ne sont plus des maquettes sur fond de studio gris : rendus procéduraux 3D (tools/sprites_procedural/maisons.js) d'un vrai chantier à ossature
// apparente sous ciel bleu et d'une villa en béton banché en lumière de fin de journée, branchés partout où le produit s'affiche (carte du Guide, fiche, rayons, halle, révélation).
exports.name = 'Produits Immobilier : maisons photographiques (ossature bois, béton banché) partout';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..', '..');
exports.run = async (t, L) => {
  const KEYS = ['house_wood', 'house_concrete'];
  // sources : rendu procédural versionné, images présentes
  const src = path.join(ROOT, 'wall-street-empire', 'tools', 'sprites_procedural');
  t.check('rendu procédural des maisons présent (maisons.js, render_maisons.js)', fs.existsSync(path.join(src, 'maisons.js')) && fs.existsSync(path.join(src, 'render_maisons.js')));
  const miss = []; KEYS.forEach(k => { [path.join(ROOT, 'assets', 'guide_hd', k + '.jpg'), path.join(ROOT, 'wall-street-empire', 'assets', 'products_hd', k + '.jpg')].forEach(f => { if (!fs.existsSync(f)) miss.push(path.relative(ROOT, f)); }); });
  t.check('carte du Guide et visuel de révélation présents pour les deux maisons', !miss.length, miss.join(', '));
  const pg = await L.newPage({ wait: 2000 }); await L.setup(pg, {});
  const r = await pg.evaluate(async keys => {
    const W = window.WSE, A = W.aud, out = {};
    const load = s => new Promise(res => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = s; });
    for (const k of keys) {
      const o = out[k] = { guide: A.GUIDEHD_KEYS.indexOf(k) >= 0, hero: A.PRODHD_KEYS.indexOf(k) >= 0 };
      const ph = W.imgAudit.photo(k); const im = ph ? await load(ph) : null; if (!im) continue;
      o.w = im.naturalWidth; o.h = im.naturalHeight;
      const c = document.createElement('canvas'); c.width = 96; c.height = 96; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 96, 96); const d = g.getImageData(0, 0, 96, 96).data;
      let sky = 0, studio = 0, warm = 0, grey = 0, green = 0, n = 0, lum = [];
      for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) { const i = (y * 96 + x) * 4, R = d[i], G = d[i + 1], B = d[i + 2], mx = Math.max(R, G, B), mn = Math.min(R, G, B), s = mx ? (mx - mn) / mx : 0; n++; lum.push(0.3 * R + 0.59 * G + 0.11 * B);
        if (y < 30 && B > R + 25 && B > 120) sky++; if (s < 0.06 && mx > 195) studio++; if (R > B + 40 && G > B + 15 && mx > 120) warm++; if (s < 0.12 && mx > 110 && mx < 235 && y > 25 && y < 75 && x > 20 && x < 76) grey++; if (G > R + 8 && G > B + 8) green++; }
      const m = lum.reduce((a, b) => a + b, 0) / n; o.contrast = Math.sqrt(lum.reduce((a, b) => a + (b - m) * (b - m), 0) / n);
      Object.assign(o, { sky: sky / (96 * 30), studio: studio / n, warm: warm / n, grey: grey / (56 * 50), green: green / n });
      o.icon = W.imgAudit.compIcon ? W.imgAudit.compIcon(k) === ph : null;
    }
    // révélation : visuel HD 16:9 utilisé
    W.cine.setTest(true); W.cine.setOpt(true); W.cine.show(keys[1], 'test'); await new Promise(x => setTimeout(x, 600)); out.cine = W.cine.state(); W.cine.close();
    out.heroDims = {}; for (const k of keys) { const e = W.cine.heroOf(k); out.heroDims[k] = e; }
    return out;
  }, KEYS);
  KEYS.forEach(k => { const o = r[k] || {};
    t.check(k + ' : photo du Guide embarquée (GUIDEHD) et visuel de révélation (PRODHD)', o.guide && o.hero, JSON.stringify({ g: o.guide, h: o.hero }));
    t.check(k + ' : carte carrée d\'au moins 256 px', o.w >= 256 && o.w === o.h, o.w + '×' + o.h);
    t.check(k + ' : plus de fond de studio gris uni (maquette) : < 15 % de pixels blanc-gris', o.studio < 0.15, (o.studio * 100).toFixed(1) + ' %');
    t.check(k + ' : icône du bien = la photo (rayons, fournisseurs, halle)', o.icon === true, String(o.icon));
    t.check(k + ' : image contrastée et détaillée (écart-type de luminance > 30)', o.contrast > 30, o.contrast && o.contrast.toFixed(1));
    t.check(k + ' : décor réel (végétation : > 10 % de pixels verts)', o.green > 0.1, (o.green * 100).toFixed(1) + ' %');
  });
  const w = r.house_wood || {}, c = r.house_concrete || {};
  t.check('ossature bois : bois blond dominant (> 8 % de pixels chauds) et ciel bleu en haut de l\'image (> 8 % de la bande haute)', w.warm > 0.08 && w.sky > 0.08, JSON.stringify({ warm: w.warm, sky: w.sky }));
  t.check('béton banché : volume gris clair au centre de l\'image (> 15 % de gris neutre)', c.grey > 0.15, JSON.stringify({ grey: c.grey }));
  t.check('révélation du produit : visuel HD (pas la vignette)', r.cine && r.cine.pk === 'house_concrete' && r.cine.hero === 'hd', JSON.stringify(r.cine));
  t.check('visuels de révélation chargés pour les deux maisons', r.heroDims.house_wood && r.heroDims.house_concrete, JSON.stringify(r.heroDims));
  t.check('aucune erreur de page', pg.errs.length === 0, pg.errs.slice(0, 2).join(' | '));
  await pg.context().close();
};
