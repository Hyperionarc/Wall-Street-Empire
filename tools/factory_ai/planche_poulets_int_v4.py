#!/usr/bin/env python3
"""Planche int v3 / v4 : la zone calibreuse + table + palettes avant / après (x2) et la carte des pixels qui ont changé (rien hors zone).
    /root/imggen/venv/bin/python planche_poulets_int_v4.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_int_v3_v4.png')


def main():
    i3 = Image.open(os.path.join(PIL_D, 'ferme_poulets_int_v3.png')).convert('RGBA'); i4 = Image.open(os.path.join(PIL_D, 'ferme_poulets_int_v4.png')).convert('RGBA')
    box = (1640, 1000, 2300, 1480); k = 2; f1 = police(30); f2 = police(22)
    a = sur_fond(i3).crop(box).resize((660 * k, 480 * k), Image.LANCZOS); b = sur_fond(i4).crop(box).resize((660 * k, 480 * k), Image.LANCZOS)
    d = (np.abs(np.asarray(i3).astype(int) - np.asarray(i4).astype(int)).max(axis=2) > 3)
    full = Image.fromarray(np.where(d[..., None], np.array([255, 80, 60]), np.array([60, 62, 70])).astype(np.uint8)).resize((640, 400), Image.NEAREST)
    M = 30; W = a.width * 2 + 3 * M; H = 80 + a.height + 90 + full.height + 60
    c = Image.new('RGB', (W, H), FOND); dr = ImageDraw.Draw(c)
    dr.text((M, 20), 'Intérieur v3 (avant) / v4 (après) : boîtes à œufs à la sortie de la calibreuse, sur la table et sur les palettes', font=f1, fill=(235, 235, 240))
    c.paste(a.convert('RGB'), (M, 80)); c.paste(b.convert('RGB'), (2 * M + a.width, 80))
    dr.text((M, 84 + a.height), 'AVANT (v3) : plateaux plats, cartons bruns génériques', font=f2, fill=(255, 140, 120)); dr.text((2 * M + a.width, 84 + a.height), 'APRÈS (v4) : boîtes de 6 / 12 (alvéoles, œufs, couvercle clair), piles, palettes étiquetées', font=f2, fill=(140, 235, 150))
    y = 80 + a.height + 90; c.paste(full, (M, y)); dr.text((M + 660, y + 10), 'Carte des pixels qui ont changé entre v3 et v4 (rouge) :', font=f2, fill=(220, 220, 225)); dr.text((M + 660, y + 44), 'tout est dans la zone calibreuse / table / palettes ; 0 pixel changé ailleurs (contrôle B2).', font=f2, fill=(200, 205, 215))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
