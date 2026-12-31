#!/usr/bin/env python3
"""Prépare les sprites des bâtiments AAA : assets/batiments_aaa/aaa_<id>.png (sortie de Blender, lot local ou rapatrié du Mac) -> aaa_<id>.webp (qualité 92, alpha sans perte) + ancres.
Renvoie le JSON {id: {a: ancres, x: 'webp'}} que build.py injecte dans le jeu (__BATAAA_JSON__ : une dizaine de Ko, images téléchargées seulement avec ?batiments=aaa).
Ancres (comme les autres bâtiments de ville) : bb = emprise opaque (alpha > 40), dm = losange de la dalle (x gauche, x droite, y de la rangée la plus large), sy = 1 ; hc = hauteur du bâtiment en cases (info).
La résolution du sprite est libre (396 px de losange = 1x, 792 = 2x) : le jeu cale le losange sur la case, tout est relu dans l'image.
Lancer seul : python3 wall-street-empire/tools/batiments_aaa_donnees.py"""
import json, os
from PIL import Image


def diamant(im):
    a = im.getchannel('A').point(lambda v: 255 if v > 40 else 0); w, h = a.size; px = a.load(); ext = []
    for y in range(h):
        xs = [x for x in range(0, w, 2) if px[x, y]]
        ext.append((min(xs), max(xs)) if xs else None)
    mw = max((e[1] - e[0]) for e in ext if e); ys = [y for y, e in enumerate(ext) if e and (e[1] - e[0]) >= mw - 3]
    return [min(ext[y][0] for y in ys), max(ext[y][1] for y in ys), round(sum(ys) / len(ys), 1)]


def generer(root, ecrire_webp=True):
    d = os.path.join(root, 'assets', 'batiments_aaa'); out = {}
    if not os.path.isdir(d): return json.dumps(out)
    lf = os.path.join(d, 'u5_losanges.json'); los = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}   # repère exact de la case fourni par le rendu Blender {id: [x gauche, x droite, y du centre]} : la mesure sur l'image se trompe quand le sol n'atteint pas les coins (mines)
    for f in sorted(os.listdir(d)):
        if not (f.startswith('aaa_') and f.endswith('.png')): continue
        pid = f[4:-4]; p = os.path.join(d, f); w = os.path.join(d, 'aaa_%s.webp' % pid)
        im = Image.open(p).convert('RGBA')
        if ecrire_webp and (not os.path.exists(w) or os.path.getmtime(w) < os.path.getmtime(p)): im.save(w, 'WEBP', quality=92, alpha_quality=100, method=6)
        im = Image.open(w).convert('RGBA') if os.path.exists(w) else im
        bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); dm = (los.get(pid[3:]) if pid.startswith('u5_') else None) or diamant(im)
        dw = max(1, dm[1] - dm[0]); hc = round((dm[2] - bb[1]) / (24.25 * dw / 396.0) / 10.0, 2)
        out[pid] = {'a': {'largeur': im.width, 'hauteur': im.height, 'ancre_x': im.width / 2, 'ancre_y': im.height, 'emprise_px': im.width, 'bb': list(bb), 'dm': dm, 'sy': 1.0, 'hc': hc}, 'x': 'webp', 'dim': [im.width, im.height] + list(bb) + dm + [1.0]}   # dim : même format que P2DIM (largeur, hauteur, emprise opaque, losange de la dalle, sy) pour brancher les équipements sur le rendu des sprites HD
    for f in sorted(os.listdir(d)):   # sprites déjà convertis dont le PNG source n'est pas dans le dépôt
        if f.startswith('aaa_') and f.endswith('.webp') and f[4:-5] not in out:
            pid = f[4:-5]; im = Image.open(os.path.join(d, f)).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); dm = (los.get(pid[3:]) if pid.startswith('u5_') else None) or diamant(im); dw = max(1, dm[1] - dm[0])
            out[pid] = {'a': {'largeur': im.width, 'hauteur': im.height, 'ancre_x': im.width / 2, 'ancre_y': im.height, 'emprise_px': im.width, 'bb': list(bb), 'dm': dm, 'sy': 1.0, 'hc': round((dm[2] - bb[1]) / (24.25 * dw / 396.0) / 10.0, 2)}, 'x': 'webp', 'dim': [im.width, im.height] + list(bb) + dm + [1.0]}
    print('batiments AAA :', len(out), 'sprites (webp + ancres injectees dans le jeu)')
    return json.dumps(out, separators=(',', ':'))


if __name__ == '__main__':
    generer(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
