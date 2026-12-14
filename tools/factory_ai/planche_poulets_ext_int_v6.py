#!/usr/bin/env python3
"""Planche poulets v6 / int v3, fond sombre : extérieur v6 (2048 px) + AVANT (v5) / APRÈS (v6) du toit et des poules, intérieur v3 en grand + 2 zooms à 100 %.
    /root/imggen/venv/bin/python planche_poulets_ext_int_v6.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_ext_int_v6.png')


def main():
    v5 = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v5.png'))); v6 = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v6.png'))); it = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_int_v3.png')))
    M = 30; W = 3260; f1 = police(34); f2 = police(22); f3 = police(19)
    ek = 1.0; e6 = v6.resize((round(v6.width * ek), round(v6.height * ek)), Image.LANCZOS); hA = e6.height
    zw = W - 3 * M - e6.width
    bxs = {'toit': (700, 560, 1300, 860), 'poules': (1060, 380, 1460, 660)}   # en pixels de v6
    zs = []
    for k, (x0, y0, x1, y1) in bxs.items():
        a = v5.crop((x0 // 2, y0 // 2, x1 // 2, y1 // 2)).resize((zw, round(zw * (y1 - y0) / (x1 - x0))), Image.LANCZOS)
        b = v6.crop((x0, y0, x1, y1)).resize(a.size, Image.LANCZOS); zs.append((k, a, b))
    hz = sum(2 * z[1].height + 110 for z in zs)
    ik = 0.9; i2 = it.resize((round(it.width * ik), round(it.height * ik)), Image.LANCZOS); hB = i2.height
    top = 90; H = top + max(hA, hz) + 100 + hB + M
    c = Image.new('RGBA', (W, H), FOND + (255,)); d = ImageDraw.Draw(c)
    d.text((M, 20), 'EXTÉRIEUR v6 (2048 px) : toit droit et net, poules isolées (≈0,45 m) et plus nombreuses, auges rondes jaunes', font=f1, fill=(235, 235, 240))
    c.alpha_composite(e6, (M, top)); x = 2 * M + e6.width; y = top - 4
    tit = {'toit': 'Toit', 'poules': 'Poules'}
    for k, a, b in zs:
        d.text((x, y), tit[k] + ' AVANT (v5) : ' + ('l\'herbe « mange » la pente, auge rectangulaire' if k == 'toit' else 'poules 3x trop grosses, collées'), font=f2, fill=(255, 140, 120)); c.alpha_composite(a.convert('RGBA'), (x, y + 30)); y += a.height + 40
        d.text((x, y), tit[k] + ' APRÈS (v6) : ' + ('pente droite, bord net' if k == 'toit' else 'poules seules, taille réaliste'), font=f2, fill=(140, 235, 150)); c.alpha_composite(b.convert('RGBA'), (x, y + 30)); y += b.height + 70
    y = top + max(hA, hz) + 30
    d.text((M, y), 'INTÉRIEUR v3 : même bâtiment 52 x 14 m, 3 rangées de volières différentes, poules aux nids, œufs vers la calibreuse, aliment livré ; fond transparent', font=f1, fill=(235, 235, 240)); y += 56
    c.alpha_composite(i2, (M, y)); xr = 2 * M + i2.width; wr = W - xr - M
    z1 = it.crop((700, 380, 1600, 940)); z2 = it.crop((1750, 840, 2550, 1360))
    for t, z in (('Volières : poules dans les nids, œufs sur les tapis, auges jaunes', z1), ('Calibreuse, chambre froide, 3 ouvriers qui portent des cartons', z2)):
        k = wr / z.width; zz = z.resize((wr, round(z.height * k)), Image.LANCZOS); d.text((xr, y - 4), t, font=f3, fill=(220, 220, 225)); c.alpha_composite(zz.convert('RGBA'), (xr, y + 24)); y += zz.height + 70
    L = ['Silo gris à l\'extérieur = silo gris à l\'intérieur (même objet).', 'Sacs d\'aliment jaunes : palette, chariot poussé, ouvrier qui porte.', 'Les tapis des 3 rangées convergent vers la calibreuse.']
    for k, t in enumerate(L): d.text((xr, y + k * 28), t, font=f3, fill=(200, 205, 215))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
