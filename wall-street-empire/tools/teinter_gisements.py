#!/usr/bin/env python3
"""Sols de gisement par minerai : les buttes 3D de assets/terrain_aaa (roche, rouille) sont re-teintées, une couleur minérale réaliste par minerai, sur un sol de terre commun.
Sortie : assets/terrain_aaa_v2/ta_gm_<minerai>_<v>.webp (v 0 à 2 : buttes ; 3 : sol seul, pour casser la répétition). Déterministe. Usage : python3 tools/teinter_gisements.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); SRC = os.path.join(R, 'assets', 'terrain_aaa'); OUT = os.path.join(R, 'assets', 'terrain_aaa_v2')
TERRE = np.array([128, 106, 80.]); W, H = 528, 264
# minerai : couleur de la roche, part de cette couleur dans le sol, contraste, base de formes
M = dict(iron=((122, 70, 54), .58, 1.05), coal=((44, 44, 48), .75, 1.0), copper=((82, 132, 114), .30, 1.05), gold=((186, 154, 82), .28, 1.1), bauxite=((172, 102, 66), .58, .95), clay=((188, 152, 120), .82, .6),
         nickel=((112, 128, 104), .35, 1.0), chrome=((92, 96, 112), .4, 1.1), lithium=((206, 196, 214), .4, .8), zinc=((84, 104, 140), .5, 1.1), graphite=((70, 72, 80), .6, 1.15), phosphate=((158, 152, 98), .62, .85),
         potash=((196, 142, 124), .42, .8), salt=((232, 230, 224), .82, .55), silica=((236, 222, 184), .9, .5), sulfur=((198, 184, 92), .4, .9), rare=((132, 112, 142), .35, 1.0), gravel=((152, 150, 144), .85, 1.0), limestone=((200, 198, 190), .75, .9), gas=((120, 128, 122), .5, .9), oil=((52, 48, 46), .72, .9))
def charge(n):
    a = np.asarray(Image.open(os.path.join(SRC, n + '.webp')).convert('RGBA')).astype(float); rgb, al = a[..., :3], a[..., 3]
    L = rgb @ [.299, .587, .114]; m = al > 200; mu = ndi.uniform_filter(L, 5); sd = np.sqrt(np.maximum(ndi.uniform_filter(L * L, 5) - mu * mu, 0)); base = np.median(L[m])
    flou = ndi.gaussian_filter(sd, 2.2); roc = (flou < np.percentile(flou[m], 50) * .72) & ndi.binary_erosion(m, iterations=14)
    roc = ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_opening(roc, iterations=2), iterations=5)); roc = ndi.gaussian_filter(roc.astype(float), 1.6)
    return L / base, al, roc
B = [charge(n) for n in ('ta_gis_roche_0', 'ta_gis_rouille_1', 'ta_gis_roche_1')]
def plein(b):                       # sol seul : les pixels de rocher et d'ombre sont pris ailleurs dans la même tuile
    L, al, roc = b; bas = ndi.gaussian_filter(L, 6); rng = np.random.RandomState(3); g = L / np.maximum(bas, .2); m = (roc < .05) & (al > 200); ys, xs = np.nonzero(m); k = rng.randint(0, len(ys), L.shape); gg = np.where(m & (np.abs(bas - 1) < .18), g, g[ys[k], xs[k]])
    n = ndi.gaussian_filter(rng.randn(*L.shape), 40); n /= np.abs(n).max(); return gg * (1 + .10 * n), al, roc * 0
P = [charge(n) for n in ('ta_gis_petrole_0', 'ta_gis_petrole_1')]          # pétrole et gaz : flaque et quelques blocs
if __name__ == '__main__':
    P0 = plein(B[0])
    os.makedirs(OUT, exist_ok=True); tot = 0
    for k, (c, part, ct) in M.items():
        c = np.array(c, float); sol = TERRE * (1 - part) + c * part
        for v, (L, al, roc) in enumerate((P + [P[0], P0] if k in ('oil', 'gas') else B + [P0])):
            L = np.clip(L, .25, 1.75); Ls = 1 + (L - 1) * .85; Lr = 1 + (L - 1) * ct * 1.15
            im = sol * Ls[..., None] * (1 - roc[..., None]) + c * Lr[..., None] * roc[..., None]
            im = Image.fromarray(np.uint8(np.clip(np.dstack([im, al]), 0, 255)), 'RGBA').resize((W, H), Image.LANCZOS); f = os.path.join(OUT, f'ta_gm_{k}_{v}.webp'); im.save(f, quality=84, method=5); tot += os.path.getsize(f)
    print(len(M) * 4, 'tuiles', tot // 1024, 'Ko')
