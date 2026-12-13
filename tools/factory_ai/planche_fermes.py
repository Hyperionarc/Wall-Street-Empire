#!/usr/bin/env python3
"""Planches : (1) 3 lignes x 2 colonnes (extérieur | intérieur) des trois fermes ; (2) planche de candidats. Usage : planche_fermes.py [trois|candidats <cle>]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); APER = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', '_apercus')
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
BG = (24, 27, 34)


def ext_sur_fond(f, W):
    im = Image.open(f).convert('RGBA'); ph = Image.new('RGBA', im.size, BG + (255,)); ph.alpha_composite(im)
    return ph.convert('RGB').resize((W, round(W * im.height / im.width)), Image.LANCZOS)


def trois(sortie=None):
    W = 820; titres = {'cochons': 'COCHONS', 'poulets': 'POULETS', 'bovins': 'BOVINS'}; lignes = []
    for cle in ('cochons', 'poulets', 'bovins'):
        fe = os.path.join(PIL_D, f'ferme_{cle}_ext.png'); fi = os.path.join(PIL_D, f'ferme_{cle}_int.png')
        if not os.path.exists(fe) and not os.path.exists(fi): continue
        a = ext_sur_fond(fe, W) if os.path.exists(fe) else Image.new('RGB', (W, 512), BG)
        b = Image.open(fi).convert('RGB').resize((W, round(W * 0.625)), Image.LANCZOS) if os.path.exists(fi) else Image.new('RGB', (W, 512), BG)
        lignes.append((titres[cle], a, b))
    h = 40 + sum(max(a.height, b.height) + 44 for _, a, b in lignes)
    im = Image.new('RGB', (2 * W + 30, h), BG); d = ImageDraw.Draw(im)
    d.text((10, 8), 'Trois fermes d\'élevage : extérieur (méthode alignée, sol plat 6x6) | intérieur (coupe iso, même dossier de conception)', font=FT, fill=(230, 230, 230))
    y = 40
    for t, a, b in lignes:
        d.text((10, y + 4), t, font=FB, fill=(150, 220, 160)); d.text((W + 20, y + 8), 'intérieur', font=FT, fill=(200, 200, 200)); d.text((200, y + 8), 'extérieur', font=FT, fill=(200, 200, 200))
        im.paste(a, (5, y + 40)); im.paste(b, (W + 25, y + 40)); y += max(a.height, b.height) + 44
    os.makedirs(APER, exist_ok=True); sortie = sortie or os.path.join(APER, 'trois_fermes_ext_int.png'); im.save(sortie); return sortie


def vignettes(fichiers, W, titre, cols, sortie, etiquettes=None):
    ims = []
    for i, f in enumerate(fichiers):
        im = Image.open(f).convert('RGBA'); ph = Image.new('RGBA', im.size, (205, 205, 205, 255)); ph.alpha_composite(im); im = ph.convert('RGB')
        ims.append(im.resize((W, round(W * im.height / im.width)), Image.LANCZOS))
    rows = (len(ims) + cols - 1) // cols; hl = max(i.height for i in ims) + 34
    out = Image.new('RGB', (cols * (W + 10) + 10, 44 + rows * hl), BG); d = ImageDraw.Draw(out); d.text((10, 8), titre, font=FT, fill=(230, 230, 230))
    for i, im in enumerate(ims):
        x = 10 + (i % cols) * (W + 10); y = 44 + (i // cols) * hl
        out.paste(im, (x, y + 28)); d.text((x, y + 4), (etiquettes[i] if etiquettes else os.path.basename(fichiers[i])), font=FT, fill=(200, 220, 255))
    os.makedirs(os.path.dirname(sortie), exist_ok=True); out.save(sortie); return sortie


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] == 'trois': print(trois())
