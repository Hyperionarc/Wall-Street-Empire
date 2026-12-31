#!/usr/bin/env python3
"""Range les rendus de blender_aeroport.py pour le jeu : couches rognées et planches d'avions (8 colonnes, un cap par vignette).
  python3 tools/factory_ai/aeroport_assembler.py DOSSIER_PNG wall-street-empire/assets/batiments_aaa
Écrit air_<nom>.webp et air_donnees.json : k = px monde par px image ; dx, dy = coin haut-gauche de l'image par rapport au point d'ancrage, en px monde.
Ancrage : couches et passerelles = coin gauche (u 0, v 4) de l'emprise ; avions = centre au sol."""
import sys, os, json, glob
from PIL import Image
src, dst = sys.argv[1:3]; D = {}; r3 = lambda v: round(v, 5)
for nom in ('sol', 'aerogare', 'avant', 'pont_mis', 'pont_rentre'):
    f = os.path.join(src, 'air_%s.png' % nom); im = Image.open(f).convert('RGBA'); ppc = json.load(open(f[:-4] + '.json'))['ppc']; k = 132 / ppc; W, H = im.size
    b = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox(); ax, ay = 8, H - 8 - 6 * ppc / 4   # coin gauche du losange : v = 4, u = 0 -> 6 cases au-dessus du coin bas (ppc/4 par case)
    im.crop(b).save(os.path.join(dst, 'air_%s.webp' % nom), quality=88, method=6); D[nom] = {'k': r3(k), 'dx': r3((b[0] - ax) * k), 'dy': r3((b[1] - ay) * k)}
for nom in ('avion0', 'avion1'):
    fs = sorted(glob.glob(os.path.join(src, nom + '_*.png'))); ims = [Image.open(f).convert('RGBA') for f in fs]; W, H = ims[0].size; ppc = 396; bb = [i.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox() for i in ims]
    b = (min(x[0] for x in bb) - 1, min(x[1] for x in bb) - 1, max(x[2] for x in bb) + 1, max(x[3] for x in bb) + 1); w, h = b[2] - b[0], b[3] - b[1]; n = len(ims); pl = Image.new('RGBA', (8 * w, (n + 7) // 8 * h))
    for i, im in enumerate(ims): pl.paste(im.crop(b), (i % 8 * w, i // 8 * h))
    pl.save(os.path.join(dst, 'air_%s.webp' % nom), quality=88, method=6); k = 132 / ppc; D[nom] = {'k': r3(k), 'n': n, 'w': w, 'h': h, 'dx': r3((b[0] - W / 2) * k), 'dy': r3((b[1] - (H - 6 - ppc / 4)) * k)}
json.dump(D, open(os.path.join(dst, 'air_donnees.json'), 'w'), separators=(',', ':')); print(D)
