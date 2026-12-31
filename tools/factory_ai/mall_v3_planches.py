#!/usr/bin/env python3
"""Mall v3 : images du jeu à partir des rendus de blender_mall_v3.py.   python3 mall_v3_planches.py <rendus> <wall-street-empire/assets/mall_v3>
Écrit mall_decor.webp, mall_ferme.webp, mall_plans.webp (objets détourés à redessiner devant les visiteurs), mall_gens.webp et mall_v3.json (positions, à recopier dans MH3)."""
import json, os, sys
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); P = json.load(open(src + '/plans.json')); noms, ds = P['noms'], P['d']
D = Image.open(src + '/decor.png').convert('RGBA'); F = Image.open(src + '/ferme.png').convert('RGBA'); G = Image.open(src + '/marcheurs.png').convert('RGBA'); a = np.array(D)
ids = np.array(Image.open(src + '/plans.png').convert('RGB'))[..., 0].astype(int); ids = np.where(ids >= 2, np.round((ids - 2) / 4).astype(int), 0)
groupes = {}   # objets d'un même ensemble (table + chaises + parasol + clients) : une seule pièce, à la profondeur du plus proche
for i, n in enumerate(noms):
    if n in ('fond', 'gens') or 3 <= i <= 14: continue   # 3..14 : mobilier des boutiques, derrière les vitrines
    if n in ('table', 'chaise', 'parasol'): k = 'terrasse%d' % ((i - 26) // 4)
    elif n == 'esc': k = 'esc2'
    else: k = n + str(i)
    g = groupes.setdefault(k, {'ids': [], 'd': 0, 'n': n if n not in ('table', 'chaise', 'parasol') else 'terrasse'}); g['ids'].append(i); g['d'] = max(g['d'], ds[i])
for i, n in enumerate(noms):   # chaque client assis suit sa table ou son banc ; les groupes debout sont des pièces à part
    if n == 'gens': groupes['gens%d' % i] = {'ids': [i], 'd': ds[i], 'n': 'gens'}
pcs = []
for k, g in groupes.items():
    m = np.isin(ids, g['ids']); 
    if m.sum() < 40: continue
    ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    im = a[y0:y1, x0:x1].copy(); im[..., 3] = np.where(m[y0:y1, x0:x1], im[..., 3], 0); pcs.append((k, g, x0, y0, Image.fromarray(im)))
W = 2048; x = y = h = 0; pos = []; ordre = sorted(range(len(pcs)), key=lambda i: -pcs[i][4].height)
for i in ordre:
    im = pcs[i][4]
    if x + im.width > W: x, y, h = 0, y + h + 2, 0
    pos.append((i, x, y)); x += im.width + 2; h = max(h, im.height)
A = Image.new('RGBA', (max(W, max(p[4].width for p in pcs)), y + h)); L = []
for i, px, py in pos:
    k, g, x0, y0, im = pcs[i]; A.paste(im, (px, py)); L.append([g['n'], g['d'], px, py, im.width, im.height, int(x0), int(y0)])
L.sort(key=lambda p: p[1])
o = dict(quality=90, method=6, exact=False)
D.save(out + '/mall_decor.webp', **o); F.save(out + '/mall_ferme.webp', **dict(o, quality=86)); A.save(out + '/mall_plans.webp', **dict(o, quality=88)); G.save(out + '/mall_gens.webp', **dict(o, quality=90))
json.dump(L, open(out + '/mall_v3.json', 'w'), separators=(',', ':')); print(len(L), 'pièces', A.size, {f: os.path.getsize(out + '/' + f) // 1024 for f in os.listdir(out)})
