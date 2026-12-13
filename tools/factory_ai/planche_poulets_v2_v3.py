#!/usr/bin/env python3
"""Planche avant/après v2 -> v3 de l'extérieur poulets, fond sombre : v2 (rampe, palettes, caisses, balles, pas de mangeoires) | v3 (quai, mangeoires et abreuvoirs, rien d'inutile) + deux zooms (quai/camion, parc).
    /root/imggen/venv/bin/python planche_poulets_v2_v3.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
from planche_poulets2 import police, sur_fond, FOND
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_v2_v3.png')


def main():
    av = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v2.png'))); ap = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v3.png')))
    W, H = av.size; marge = 24; haut = 70
    z1 = ap.crop((170, 250, 560, 500)).resize((1170, 750), Image.LANCZOS); z2 = ap.crop((420, 120, 1000, 480)).resize((1160, 720), Image.LANCZOS)
    cw = 2 * W + 3 * marge; ch = haut + H + marge + 50 + 750 + marge
    c = Image.new('RGBA', (cw, ch), FOND + (255,)); d = ImageDraw.Draw(c); f1 = police(32); f2 = police(22)
    d.text((marge, 18), 'AVANT (v2) : rampe, palettes, balles', font=f1, fill=(255, 140, 120)); d.text((2 * marge + W, 18), 'APRÈS (v3) : quai, mangeoires, abreuvoirs', font=f1, fill=(140, 235, 150))
    c.alpha_composite(av, (marge, haut)); c.alpha_composite(ap, (2 * marge + W, haut))
    y = haut + H + marge
    d.text((marge, y), 'Zoom : quai, porte à son niveau, camion contre le quai', font=f2, fill=(220, 220, 225)); d.text((2 * marge + z1.width + 40, y), 'Zoom : mangeoires, abreuvoirs, auges, poules autour', font=f2, fill=(220, 220, 225))
    c.alpha_composite(z1, (marge, y + 40)); z2 = z2.resize((cw - 3 * marge - z1.width, round(z2.height * (cw - 3 * marge - z1.width) / z2.width)), Image.LANCZOS); c.alpha_composite(z2, (2 * marge + z1.width, y + 40))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
