#!/usr/bin/env python3
"""Prépare le gabarit d'un job FLUX à partir d'un rendu Blender (PNG/WebP RGBA) :
 - <id>_gab.png        RGB : le rendu composé sur le gris uni 205 (SANS ombre ajoutée), mis à l'échelle (<= cote_max, <= mp_max mégapixels) et complété en multiples de 16 : c'est l'image donnée à FLUX ;
 - <id>_gab_alpha.png  RGBA : la même, avec l'alpha d'origine : sert au contrôle de géométrie (silhouette exacte) et au détourage final ;
 - <id>_gab.json       facteur d'échelle et décalage (pour revenir à la taille d'origine).
    python3 gabarits.py <source.png|webp> <dossier_sortie> <id> [--cote-max 1152] [--mp-max 1.05]"""
import argparse, json, os, sys
import numpy as np
from PIL import Image
GRIS = (205, 205, 205)


def preparer(src, dossier, ident, cote_max=1152, mp_max=1.05, mult=16, s_max=2.0):
    os.makedirs(dossier, exist_ok=True)
    im = Image.open(src).convert('RGBA'); w0, h0 = im.size
    s = min(s_max, cote_max / max(w0, h0), (mp_max * 1e6 / (w0 * h0)) ** 0.5)
    if abs(s - 1) > 1e-3: im = im.resize((max(1, round(w0 * s)), max(1, round(h0 * s))), Image.LANCZOS)
    w, h = im.size; W, H = -(-w // mult) * mult, -(-h // mult) * mult; ox, oy = (W - w) // 2, (H - h) // 2
    ca = Image.new('RGBA', (W, H), GRIS + (0,)); ca.paste(im, (ox, oy))
    plat = Image.new('RGB', (W, H), GRIS); plat.paste(im, (ox, oy), im)
    g, ga = os.path.join(dossier, ident + '_gab.png'), os.path.join(dossier, ident + '_gab_alpha.png')
    for img, p in ((plat, g), (ca, ga)):
        img.save(p + '.tmp.png'); os.replace(p + '.tmp.png', p)
    meta = dict(source=os.path.abspath(src), taille_source=[w0, h0], echelle=round(s, 5), taille=[W, H], decalage=[ox, oy], mpx=round(W * H / 1e6, 3))
    json.dump(meta, open(os.path.join(dossier, ident + '_gab.json'), 'w'), indent=1)
    return g, ga, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dossier'); ap.add_argument('ident'); ap.add_argument('--cote-max', type=int, default=1152); ap.add_argument('--mp-max', type=float, default=1.05); a = ap.parse_args()
    print(json.dumps(preparer(a.src, a.dossier, a.ident, a.cote_max, a.mp_max)[2], indent=1))
