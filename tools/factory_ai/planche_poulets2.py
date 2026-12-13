#!/usr/bin/env python3
"""Planche avant/après de l'extérieur poulets sur fond sombre : AVANT (version actuelle) | APRÈS (v2), puis zoom x2 sur le parc (après). Texte en français simple.
    /root/imggen/venv/bin/python planche_poulets2.py"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
PIL_D = FP.PIL_D; OUT = os.path.join(os.path.dirname(PIL_D), '_apercus', 'poulets_avant_apres.png')
FOND = (28, 30, 36)


def police(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()


def sur_fond(im, fond=FOND):
    c = Image.new('RGBA', im.size, fond + (255,)); c.alpha_composite(im.convert('RGBA')); return c


def main():
    av = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext.png'))); ap = sur_fond(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v2.png')))
    W, H = av.size; marge = 24; haut = 70
    zoom = ap.crop((300, 110, 1000, 520)).resize((1400, 820), Image.LANCZOS)          # parc, poules à x2
    cw = 2 * W + 3 * marge; ch = haut + H + marge + 50 + zoom.height + marge
    c = Image.new('RGBA', (cw, ch), FOND + (255,)); d = ImageDraw.Draw(c); f1 = police(34); f2 = police(22)
    d.text((marge, 18), 'AVANT : 2 bâtiments, cour de gravier vide', font=f1, fill=(255, 140, 120)); d.text((2 * marge + W, 18), 'APRÈS : 1 bâtiment, grand parc d\'herbe, 125 poules', font=f1, fill=(140, 235, 150))
    c.alpha_composite(av, (marge, haut)); c.alpha_composite(ap, (2 * marge + W, haut))
    y = haut + H + marge
    d.text((marge, y), 'Zoom sur le parc (après) : poules blanches et brunes, derrière le bâtiment, jamais dessus', font=f2, fill=(220, 220, 225))
    c.alpha_composite(zoom, ((cw - zoom.width) // 2, y + 40))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); c.convert('RGB').save(OUT); print(OUT, c.size)


if __name__ == '__main__':
    main()
