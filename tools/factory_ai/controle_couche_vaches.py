#!/usr/bin/env python3
"""Composantes connexes de la couche vaches seule (rendu RGBA, WSE_COUCHE_VACHES=1) : détecte les éléments flottants (lèvre, langue, oreille détachés...).
Usage : controle_couche_vaches.py COUCHE_2x.png SORTIE_DIR [--seuil-px N]   -> rapport texte + crops x3 des petites composantes
Une composante PETITE (< seuil px @2x) à moins de 40 px d'une grande est un morceau détaché / flottant probable ; une petite isolée est une pièce séparée (mouche, brin...)."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]; seuil = int(sys.argv[sys.argv.index('--seuil-px') + 1]) if '--seuil-px' in sys.argv else 400
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGBA'); a = np.asarray(im)[..., 3]
mask = a > 20; lab, n = ndi.label(mask, structure=np.ones((3, 3))); sizes = ndi.sum(mask, lab, range(1, n + 1)); objs = ndi.find_objects(lab)
grandes = [i for i in range(n) if sizes[i] >= seuil]; petites = [i for i in range(n) if sizes[i] < seuil]
print('image %s : %d composantes (alpha > 20), %d grandes (>= %d px), %d petites' % (im.size, n, len(grandes), seuil, len(petites)))
print('taille des grandes (px) : min %d, mediane %d, max %d' % (min(sizes[i] for i in grandes), np.median([sizes[i] for i in grandes]), max(sizes[i] for i in grandes)))
bg = Image.new('RGBA', im.size, (60, 64, 72, 255)); bg.alpha_composite(im); bg = bg.convert('RGB')
big = np.isin(lab, [i + 1 for i in grandes]); dist = ndi.distance_transform_edt(~big)
flott = []
for i in petites:
    sl = objs[i]; m = lab[sl] == i + 1; d = float(dist[sl][m].min())
    flott.append((i, int(sizes[i]), (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop), d))
detaches = [f for f in flott if f[3] <= 40]; isoles = [f for f in flott if f[3] > 40]
print('petites composantes proches d une grande (<= 40 px) : %d ; isolees : %d' % (len(detaches), len(isoles)))
for k, (i, sz, bb, d) in enumerate(sorted(flott, key=lambda f: -f[1])[:40]):
    x0, y0, x1, y1 = bb; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; r = 60
    c = bg.crop((max(cx - r, 0), max(cy - r, 0), cx + r, cy + r)); c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS); c.save('%s/petite_%02d_%dpx_d%d.jpg' % (out, k, sz, int(d)), quality=90)
    print('  #%02d %5d px bbox %s distance a la grande %.0f px' % (k, sz, bb, d))
sys.exit(0)
