#!/usr/bin/env python3
"""Planche poulets v5 / int v2, fond sombre : extérieur v5 + AVANT (v4 flou) / APRÈS (v5 net) des mangeoires et abreuvoirs, intérieur v2 en grand + 2 zooms à 100 %, avec l'échelle poule / humain.
    /root/imggen/venv/bin/python planche_poulets_ext_int_v5.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_ext_int_v5.png')


def boite(cam, u0, v0, u1, v1, zmax=7.0, marge=10):
    pts = [cam.p(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (0, zmax)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (int(min(xs)) - marge, int(min(ys)) - marge, int(max(xs)) + marge, int(max(ys)) + marge)


def main():
    v4 = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v4.png'))); v5 = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v5.png'))); it = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_int_v2.png')))
    cam = S4.exterieur_poulets4()[0].cam; M = 30; W = 3260; f1 = police(34); f2 = police(22); f3 = police(19)
    # ligne A : extérieur v5 + avant / après
    ek = 2.1; e5 = v5.resize((round(v5.width * ek), round(v5.height * ek)), Image.LANCZOS); hA = e5.height
    bx = boite(cam, 8, 2, 30, 24, 2.6); zw = W - 3 * M - e5.width; kz = zw / (bx[2] - bx[0]); hz = round((bx[3] - bx[1]) * kz)
    zav = v4.crop(bx).resize((zw, hz), Image.LANCZOS); zap = v5.crop(bx).resize((zw, hz), Image.LANCZOS)
    ik = 0.9; i2 = it.resize((round(it.width * ik), round(it.height * ik)), Image.LANCZOS); hB = i2.height
    top = 90; H = top + max(hA, 2 * hz + 80) + 100 + hB + M
    c = Image.new('RGBA', (W, H), FOND + (255,)); d = ImageDraw.Draw(c)
    d.text((M, 20), 'EXTÉRIEUR v5 : mangeoires jaunes, abreuvoirs gris-bleu et auges DESSINÉS (nets, ronds), le reste = v4', font=f1, fill=(235, 235, 240))
    c.alpha_composite(e5, (M, top)); x = 2 * M + e5.width
    d.text((x, top - 4), 'AVANT (v4, peint par FLUX) : flou, pas rond, « fondu »', font=f2, fill=(255, 140, 120)); c.alpha_composite(zav, (x, top + 30))
    d.text((x, top + 40 + hz), 'APRÈS (v5, dessiné) : contour net, rond, ombre précise', font=f2, fill=(140, 235, 150)); c.alpha_composite(zap, (x, top + 74 + hz))
    y = top + max(hA, 2 * hz + 80) + 30
    d.text((M, y), 'INTÉRIEUR v2 : même bâtiment 52 x 14 m, échelle réelle (poule 0,45 m, ouvrier 1,75 m) ; coupe iso, fond transparent', font=f1, fill=(235, 235, 240)); y += 56
    c.alpha_composite(i2, (M, y)); xr = 2 * M + i2.width; wr = W - xr - M
    z1 = it.crop((900, 420, 900 + 900, 420 + 560)); z2 = it.crop((1750, 840, 1750 + 800, 840 + 520))
    for t, z in (('Volières 3 étages : poules, nids, tapis à œufs, augets jaunes', z1), ('Calibreuse, table d\'emballage, palettes : 4 ouvriers', z2)):
        k = wr / z.width; zz = z.resize((wr, round(z.height * k)), Image.LANCZOS); d.text((xr, y - 4), t, font=f3, fill=(220, 220, 225)); c.alpha_composite(zz.convert('RGBA'), (xr, y + 24)); y += zz.height + 70
    L = ['Les œufs partent des nids (étage 2), roulent sur le tapis,', 'rejoignent le tapis transversal puis la calibreuse (6 calibres),', 'sont emballés en alvéoles de 30, mis en cartons sur palettes.', 'Aliment : silo -> vis -> trémie jaune -> auget jaune sur chaque étage.']
    for k, t in enumerate(L): d.text((xr, y + k * 28), t, font=f3, fill=(200, 205, 215))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
