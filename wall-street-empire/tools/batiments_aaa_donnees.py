#!/usr/bin/env python3
"""Génère assets/batiments_aaa/donnees.js : les sprites Blender des bâtiments AAA (assets/batiments_aaa/aaa_<type>_<teinte>.png) en URI de données + leurs ancres (emprise opaque, losange de la dalle).
Chargé par le jeu seulement avec l'interrupteur ?batiments=aaa (city.html ne grossit pas). Appelé par build.py ; lançable seul : python3 wall-street-empire/tools/batiments_aaa_donnees.py"""
import base64, json, os
from PIL import Image


def diamant(im):
    """Losange de la parcelle : (xg, xd, ym) = extrémités gauche/droite de la rangée la plus large (sommets de la dalle), ym = hauteur de cette rangée (même calcul que build.py pour les bâtiments de la ville)."""
    a = im.getchannel('A').point(lambda v: 255 if v > 40 else 0); w, h = a.size; px = a.load(); ext = []
    for y in range(h):
        xs = [x for x in range(0, w, 2) if px[x, y]]
        ext.append((min(xs), max(xs)) if xs else None)
    mw = max((e[1] - e[0]) for e in ext if e); ys = [y for y, e in enumerate(ext) if e and (e[1] - e[0]) >= mw - 3]
    return [min(ext[y][0] for y in ys), max(ext[y][1] for y in ys), round(sum(ys) / len(ys), 1)]


def generer(root):
    d = os.path.join(root, 'assets', 'batiments_aaa'); out = {}
    if not os.path.isdir(d): return 0
    for f in sorted(os.listdir(d)):
        if not (f.startswith('aaa_') and f.endswith('.png')): continue
        p = os.path.join(d, f); im = Image.open(p).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
        out[f[:-4]] = {'u': 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode(),
                       'a': {'largeur': im.width, 'hauteur': im.height, 'ancre_x': im.width / 2, 'ancre_y': im.height, 'emprise_px': im.width, 'bb': list(bb), 'dm': diamant(im), 'sy': 1.0}}
    if out:
        open(os.path.join(d, 'donnees.js'), 'w', encoding='utf-8').write('window.BATAAA=' + json.dumps(out, separators=(',', ':')) + ';\n')
        print('batiments AAA :', len(out), 'sprites -> assets/batiments_aaa/donnees.js')
    return len(out)


if __name__ == '__main__':
    generer(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
