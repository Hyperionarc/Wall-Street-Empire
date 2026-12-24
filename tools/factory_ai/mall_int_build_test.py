#!/usr/bin/env python3
"""Copie de TEST du jeu avec le fond du hall du Mall remplacé par le rendu Blender (mall_int_v2*.png) : NE TOUCHE NI city.html NI game.template.html.

    python3 tools/factory_ai/mall_int_build_test.py <dossier_images> <dossier_sortie> [city.html source]

Produit <dossier_sortie>/city_mall_v2.html (+ copie des images) ; à servir par http (python3 -m http.server) pour que le canevas puisse relire les images.
Ce que fait le correctif (JavaScript, injecté à la place de mhBg / du dessin des visiteurs du panneau) :
  - le fond du hall = mall_int_v2.png (1240 × 800 × rs, même projection que isoP de MH_SC) ;
  - les cellules LIBRES (ou « en travaux ») recopient la vitrine du rendu « fermée » (rideau baissé), découpée sur l'encadrement + l'enseigne ;
  - les enseignes des autres cellules sont teintées (multiplication) à la couleur de la société puis le nom y est écrit (texte du jeu, jamais d'image) ;
  - les visiteurs vectoriels, les accessoires dessinés, l'escalier animé : retirés (tout est dans le rendu) ; les repères du jeu (« + », survol, sélection, cadre doré
    de ta boutique), les info-bulles et le clic restent ceux du jeu, aux mêmes positions (mhQ, MH_ZW).
"""
import os, shutil, sys

PATCH_JS = r"""
/* ===== TEST : fond du hall du Mall rendu avec Blender (tools/factory_ai/blender_mall_int.py) ===== */
const MH_IMG = { a: null, c: null, ok: 0 };
(function () {
  const base = (window.MALL_V2_BASE || '');
  const load = (k, f) => { const im = new Image(); im.onload = () => { MH_IMG[k] = im; MH_IMG.ok = (MH_IMG.a && MH_IMG.c) ? 1 : 0; MH.bg = null; }; im.src = base + f; };
  load('a', 'mall_int_v2.png'); load('c', 'mall_int_v2_fermee.png');
})();
const MH_DN = 0.285 / 1.3;   // l'enseigne rendue est en saillie de 0,285 m sur le mur (1,3 m par case)
function mhWn(s, a, z, dn) { return s.wall === 'R' ? mhP(a, dn, z) : mhP(dn, a, z); }
function mhQn(s, u0, u1, z0, z1, dn) { return [mhWn(s, u0, z1, dn), mhWn(s, u1, z1, dn), mhWn(s, u1, z0, dn), mhWn(s, u0, z0, dn)]; }
function mhPath(g, pts) { g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); }
function mhTextN(g, s, u0, u1, zT, zB, txt, col, dn) {
  const L = (u1 - u0) * MH.tw / 2, H = zT - zB; g.save(); const o = mhWn(s, s.wall === 'R' ? u0 : u1, zT, dn); g.translate(o[0], o[1]); g.transform(1, s.wall === 'R' ? 0.5 : -0.5, 0, 1, 0, 0);
  let fs = Math.min(H * 0.70, 17); g.font = `800 ${fs}px 'Big Shoulders Display','Arial Narrow',sans-serif`; const w = g.measureText(txt).width; if (w > L * 0.9) { fs *= L * 0.9 / w; g.font = `800 ${fs}px 'Big Shoulders Display','Arial Narrow',sans-serif`; }
  g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, L / 2, H / 2 + 1); g.restore();
}
function mhBg(rs) {
  if (!MH_IMG.ok) return mhBg0(rs);
  const cv = document.createElement('canvas'); cv.width = Math.round(MH.W0 * rs); cv.height = Math.round(MH.H0 * rs); const g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.scale(rs, rs);
  const sky = g.createLinearGradient(0, 0, 0, MH_SC.oy); sky.addColorStop(0, '#bcd9f0'); sky.addColorStop(1, '#f1ede4'); g.fillStyle = sky; g.fillRect(0, 0, MH.W0, MH.H0);   // le rendu a un fond transparent : ciel du panneau
  g.drawImage(MH_IMG.a, 0, 0, MH.W0, MH.H0);
  MH.cells.forEach(c => {
    const s = c.s, [z0, z1] = MH_ZW(s.lvl), sg = s.lvl ? [z1 - 28, z1 - 6] : [z1 - 30, z1 - 6], u0 = s.a0, u1 = s.a1, col = c.col || '#5b6678';
    if (c.st === 'free' || c.st === 'none') {   // rideau baissé : on recopie la vitrine « fermée » du rendu, découpée sur l'encadrement et l'enseigne
      g.save(); g.beginPath(); mhPath(g, mhQn(s, u0 - 0.10, u1 + 0.10, z0, z1 + 8, 0)); mhPath(g, mhQn(s, u0 - 0.10, u1 + 0.10, z0, z1 + 8, MH_DN)); mhPath(g, mhQn(s, u0 - 0.10, u1 + 0.10, z0, z1 + 8, MH_DN / 2)); g.clip();
      g.drawImage(MH_IMG.c, 0, 0, MH.W0, MH.H0); g.restore();
      if (c.st === 'none') { g.save(); g.globalAlpha = 0.5; g.fillStyle = '#ffd65a'; g.beginPath(); mhPath(g, mhQn(s, u0, u1, sg[0] + 1, sg[1] - 1, MH_DN)); g.fill(); g.restore(); }
    } else {   // enseigne : plaque neutre allumée du rendu, teintée par multiplication
      const tint = c.st === 'city' ? '#f4ecdc' : col;
      g.save(); g.beginPath(); mhPath(g, mhQn(s, u0 + 0.02, u1 - 0.02, sg[0] + 1, sg[1] - 1, MH_DN)); g.clip(); g.globalCompositeOperation = 'multiply'; g.fillStyle = tint; g.fillRect(0, 0, MH.W0, MH.H0); g.restore();
    }
    if (c.st !== 'none') mhTextN(g, s, u0, u1, sg[1] - 1, sg[0] + 1, c.name, c.st === 'free' ? '#e9edf5' : c.st === 'city' ? '#5a4630' : c.st === 'me' ? '#2a1d05' : (lumOf(col) > 0.62 ? '#14182c' : '#ffffff'), MH_DN + 0.004);
    if (c.st === 'me') { g.lineWidth = 2.4; g.strokeStyle = '#f2b84b'; g.beginPath(); mhPath(g, mhQ(s, u0 - 0.04, u1 + 0.04, z0, z1)); g.stroke(); g.lineWidth = 1; }
  });
  return cv;
}
"""

REPL = [
    ("function mhBg(rs) {", "function mhBg0(rs) {"),
    ("MH.t += dt; mhPop(dt); MH.ppl.forEach(p => mhStep(p, dt));", "MH.t += dt; if (!MH_IMG.ok) { mhPop(dt); MH.ppl.forEach(p => mhStep(p, dt)); }"),
    ("  mhScreen(g);\n  MH.ppl.filter(p => p.m === 'u')", "  if (!MH_IMG.ok) { mhScreen(g);\n  MH.ppl.filter(p => p.m === 'u')"),
    ("  mhFx(g);\n  MH.cells.forEach(c => {   // repères", "  mhFx(g); }\n  MH.cells.forEach(c => {   // repères"),
]


def main(img_dir, out_dir, src=None):
    ici = os.path.dirname(os.path.abspath(__file__)); racine = os.path.normpath(os.path.join(ici, '..', '..'))
    src = src or os.path.join(racine, 'wall-street-empire', 'city.html')
    s = open(src, encoding='utf-8').read()
    for a, b in REPL:
        assert s.count(a) == 1, 'motif introuvable ou multiple : ' + a[:50]
        s = s.replace(a, b)
    i = s.index('function mhBg0(rs) {'); s = s[:i] + PATCH_JS + '\n' + s[i:]
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'city_mall_v2.html'), 'w', encoding='utf-8').write(s)
    for f in ('mall_int_v2.png', 'mall_int_v2_fermee.png'):
        shutil.copy(os.path.join(img_dir, f), os.path.join(out_dir, f))
    print('écrit', os.path.join(out_dir, 'city_mall_v2.html'), len(s) // 1024, 'Ko')


if __name__ == '__main__':
    main(*sys.argv[1:4])
