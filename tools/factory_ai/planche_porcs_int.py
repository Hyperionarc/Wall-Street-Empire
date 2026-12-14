#!/usr/bin/env python3
"""Planche avant/après de l'intérieur cochons : v1 (verrouillée à tort, 6 critiques) | v2 (coquille vide + sprites). -> assets/phase2_hd_cloud/_apercus/cochons_int_v1_v2.png"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'cochons_int_v1_v2.png')
av = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_cochons_int.png'))); ap = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_cochons_int_v2.png')))
W, H = av.size; m = 24; haut = 70; c = Image.new('RGBA', (2 * W + 3 * m, haut + H + m), FOND + (255,)); d = ImageDraw.Draw(c)
d.text((m, 18), 'AVANT (v1) : porcs-jambons, fusions, ouvrier raté, haubans', font=police(30), fill=(255, 140, 120)); d.text((2 * m + W, 18), 'APRÈS (v2) : coquille vide + 24 porcs et 2 ouvriers en sprites', font=police(30), fill=(140, 230, 150))
c.alpha_composite(av, (m, haut)); c.alpha_composite(ap, (2 * m + W, haut)); c.save(OUT); print(OUT, c.size)
