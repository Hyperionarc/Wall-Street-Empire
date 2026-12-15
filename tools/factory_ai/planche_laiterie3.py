#!/usr/bin/env python3
"""Planches de la laiterie v3 : _apercus/bovins_v2_v3.png (extérieur v2 | v3) et _apercus/bovins_ext_int_v3.png (extérieur v3 + intérieur v3 coupe, mêmes murs et couleurs).
    /root/imggen/venv/bin/python planche_laiterie3.py [dossier_candidat_ext] [dossier_candidat_int]   (les images livrées sont lues dans pilote/)"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); AP = os.path.join(PIL_D, '_apercus')
FOND = (228, 228, 224)


def police(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def sur_fond(im, fond=FOND):
    b = Image.new('RGBA', im.size, fond + (255,)); b.alpha_composite(im.convert('RGBA')); return b.convert('RGB')


def bilan(d, f='controles.json'):
    p = os.path.join(d, f)
    if not os.path.exists(p): return ''
    J = json.load(open(p)); L = J.get('geom', []) + J.get('contenu', []); ok = sum(1 for x in L if x['ok']); return f'{ok}/{len(L)} contrôles OK'


def planche_v2_v3():
    a = Image.open(os.path.join(PIL_D, 'ferme_bovins_ext_v2.png')); b = Image.open(os.path.join(PIL_D, 'ferme_bovins_ext_v3.png')); f = police(22); f2 = police(15)
    W = a.width + b.width + 60; H = max(a.height, b.height) + 120; c = Image.new('RGB', (W, H), FOND); d = ImageDraw.Draw(c)
    c.paste(sur_fond(a), (20, 70)); c.paste(sur_fond(b), (a.width + 40, 70))
    d.text((20, 20), 'Ferme de bovins : v2 (avant)', fill=(60, 30, 30), font=f); d.text((a.width + 40, 20), 'v3 (après) : vraie laiterie en L, sprites isolés, sans yourte', fill=(20, 70, 30), font=f)
    d.text((20, H - 38), 'v2 : salle de traite ronde à toit conique, citerne au sol, vaches couchées, auges inachevées', fill=(60, 30, 30), font=f2)
    d.text((a.width + 40, H - 38), 'v3 : salle de traite = bâtiment à toit 2 pans, tank dans la laiterie, camion à la prise, 3 silos identiques, vaches debout', fill=(20, 70, 30), font=f2)
    os.makedirs(AP, exist_ok=True); c.save(os.path.join(AP, 'bovins_v2_v3.png')); return c.size


def planche_ext_int():
    e = Image.open(os.path.join(PIL_D, 'ferme_bovins_ext_v3.png')); i = Image.open(os.path.join(PIL_D, 'ferme_bovins_int_v3.png')); f = police(22); f2 = police(15)
    W = max(e.width, i.width) + 40; H = e.height + i.height + 190; c = Image.new('RGB', (W, H), FOND); d = ImageDraw.Draw(c)
    d.text((20, 14), 'Laiterie v3, EXTÉRIEUR', fill=(30, 30, 30), font=f); c.paste(sur_fond(e), ((W - e.width) // 2, 50))
    y = 50 + e.height + 20; d.text((20, y), 'Laiterie v3, INTÉRIEUR (coupe isométrique : toit et murs avant retirés) : mêmes bâtiments, mêmes murs, mêmes couleurs', fill=(30, 30, 30), font=f)
    c.paste(sur_fond(i), ((W - i.width) // 2, y + 36))
    d.text((20, H - 40), 'Intérieur : 2 rangées de vaches face à face (barrières vertes, auges à foin), carrousel de traite (griffes bleues), laiterie avec 2 tanks et jauge, 4 ouvriers. FLUX ne peint que le lieu vide, vaches et ouvriers sont des sprites posés.', fill=(60, 60, 60), font=f2)
    os.makedirs(AP, exist_ok=True); c.save(os.path.join(AP, 'bovins_ext_int_v3.png')); return c.size


if __name__ == '__main__':
    print(planche_v2_v3(), planche_ext_int())
