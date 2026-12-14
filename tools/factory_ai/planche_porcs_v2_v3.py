#!/usr/bin/env python3
"""Planche avant/après v2 -> v3 de l'extérieur porcs (fond sombre) : v2 | v3 + 4 zooms (quai + camion ; silos + camion d'aliment ; fosse + tonne ; parking + équarrissage + bureau).
    /root/imggen/venv/bin/python planche_porcs_v2_v3.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_porcs3 as S3
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'cochons_v2_v3.png')


def boite(cam, u0, v0, u1, v1, zmax=7.0, marge=14):
    pts = [cam.p(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (0, zmax)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (int(min(xs)) - marge, int(min(ys)) - marge, int(max(xs)) + marge, int(max(ys)) + marge)


def main():
    av = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_cochons_ext_v2.png'))); ap = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_cochons_ext_v3.png')))
    cam = S3.exterieur_porcs3()[0].cam; W, H = av.size; marge = 24; haut = 70
    zooms = [('Quai surélevé + camion de porcs', boite(cam, 36, 40, 54, 58, 4.5)), ('3 silos identiques + camion d\'aliment', boite(cam, 50, 28, 60, 56, 9.5)),
             ('Fosse à lisier + tracteur et tonne', boite(cam, 18, 44, 38, 58, 3.5)), ('Parking, bureau/sas, équarrissage', boite(cam, 0, 42, 22, 58, 3.5))]
    cw = 2 * W + 3 * marge; zw = (cw - 5 * marge) // 4; imgs = []
    for t, bx in zooms:
        c = ap.crop(bx); k = zw / c.width; imgs.append((t, c.resize((zw, round(c.height * k)), Image.LANCZOS)))
    zh = max(i.height for _, i in imgs); ch = haut + H + marge + 44 + zh + marge
    c = Image.new('RGBA', (cw, ch), FOND + (255,)); d = ImageDraw.Draw(c); f1 = police(32); f2 = police(20)
    d.text((marge, 18), 'AVANT (v2) : 4 silos inégaux, cour vide', font=f1, fill=(255, 140, 120)); d.text((2 * marge + W, 18), 'APRÈS (v3) : site logistique cohérent (recherche)', font=f1, fill=(140, 235, 150))
    c.alpha_composite(av, (marge, haut)); c.alpha_composite(ap, (2 * marge + W, haut))
    y = haut + H + marge
    for k, (t, im) in enumerate(imgs):
        x = marge + k * (zw + marge); d.text((x, y), t, font=f2, fill=(220, 220, 225)); c.alpha_composite(im.convert('RGBA'), (x, y + 36))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
