#!/usr/bin/env python3
"""Planche avant/après v3 -> v4 de l'extérieur poulets, fond sombre : v3 | v4 + trois zooms (quai / camion / route ; silo à grains / tracteur ; mangeoires jaunes).
    /root/imggen/venv/bin/python planche_poulets_v3_v4.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_v3_v4.png')


def boite(cam, u0, v0, u1, v1, zmax=7.0, marge=14):
    pts = [cam.p(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (0, zmax)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (int(min(xs)) - marge, int(min(ys)) - marge, int(max(xs)) + marge, int(max(ys)) + marge)


def main():
    av = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v3.png'))); ap = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v4.png')))
    cam = S4.exterieur_poulets4()[0].cam; W, H = av.size; marge = 24; haut = 70
    zooms = [('Route, camion collé au quai, porte de quai', boite(cam, 36, 44, 60, 60, 4.5)), ('Silo à grains relié au bâtiment, tracteur sur l\'herbe', boite(cam, 0, 44, 22, 58, 9.5)), ('Mangeoires et auges JAUNES, abreuvoirs gris-bleu', boite(cam, 8, 2, 40, 26, 2.5))]
    cw = 2 * W + 3 * marge; zw = (cw - 4 * marge) // 3; imgs = []
    for t, bx in zooms:
        c = ap.crop(bx); k = zw / c.width; imgs.append((t, c.resize((zw, round(c.height * k)), Image.LANCZOS)))
    zh = max(i.height for _, i in imgs); ch = haut + H + marge + 44 + zh + marge
    c = Image.new('RGBA', (cw, ch), FOND + (255,)); d = ImageDraw.Draw(c); f1 = police(32); f2 = police(20)
    d.text((marge, 18), 'AVANT (v3) : camion au milieu, tout le reste vide', font=f1, fill=(255, 140, 120)); d.text((2 * marge + W, 18), 'APRÈS (v4) : route, camion à l\'entrée, silo, tracteur', font=f1, fill=(140, 235, 150))
    c.alpha_composite(av, (marge, haut)); c.alpha_composite(ap, (2 * marge + W, haut))
    y = haut + H + marge
    for k, (t, im) in enumerate(imgs):
        x = marge + k * (zw + marge); d.text((x, y), t, font=f2, fill=(220, 220, 225)); c.alpha_composite(im.convert('RGBA'), (x, y + 36))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
