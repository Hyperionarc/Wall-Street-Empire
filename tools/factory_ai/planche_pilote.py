#!/usr/bin/env python3
"""Planche « avant | après dans le jeu » : captures Playwright (apercu_jeu.js) + mesures de verifier_regles.py sur les sprites avant (cloud actuels) et après (pilote).
    python3 planche_pilote.py <avant.png> <apres.png> <sortie.png>"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as V
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
C = os.path.join(RACINE, 'assets', 'phase2_hd_cloud'); P = os.path.join(C, 'pilote')


def mesure(chemin):
    _, R = V.regles(chemin); d = {x['code']: x for x in R}
    return d


def ligne(nom, chemin):
    d = mesure(chemin); g = lambda k: d[k]['mesure'] if k in d else '-'
    return f"{nom}: pente {g('R1')} | l/h {g('R3')} | épaisseur sol {str(g('R4')).split(',')[0]}"


def main(av, ap, out):
    A, B = Image.open(av).convert('RGB'), Image.open(ap).convert('RGB')
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    H = 150; W = A.width + B.width + 30
    img = Image.new('RGB', (W, max(A.height, B.height) + H), (24, 26, 32)); d = ImageDraw.Draw(img)
    img.paste(A, (10, 60)); img.paste(B, (A.width + 20, 60))
    d.text((20, 16), 'AVANT : sprites cloud actuels (flanc de terre, pente 0,6 à 0,8)', fill=(255, 190, 150), font=fb)
    d.text((A.width + 30, 16), 'APRÈS : pilote aligné (sol plat, pente 0,500, métrage 10 m par case)', fill=(160, 235, 170), font=fb)
    y = 60 + max(A.height, B.height) + 10
    av_l = [ligne('fpig (grande échelle)', os.path.join(C, 'fpig_grande_echelle.png')), ligne('usine_petite_f1', os.path.join(C, 'usine_petite_f1.png')), ligne('eolienne', os.path.join(C, 'eolienne.png'))]
    ap_l = [ligne('fpig_6x6', os.path.join(P, 'fpig_6x6_sans_porcs.png')), ligne('usine_petite_f1', os.path.join(P, 'usine_petite_f1.png')), ligne('eolienne', os.path.join(P, 'eolienne.png'))]
    for i, t in enumerate(av_l): d.text((20, y + i * 26), t, fill=(240, 200, 180), font=f)
    for i, t in enumerate(ap_l): d.text((A.width + 30, y + i * 26), t, fill=(190, 240, 195), font=f)
    d.text((20, y + 84), 'Jeu : pente 0,5 ± 0,03 ; rapport largeur/hauteur du losange 2 ; épaisseur de sol 0 (sol plat). Mesures : verifier_regles.py (R1, R3, R4).', fill=(200, 200, 210), font=f)
    os.makedirs(os.path.dirname(out), exist_ok=True); img.save(out); print(out, img.size)


if __name__ == '__main__':
    main(*sys.argv[1:4])
