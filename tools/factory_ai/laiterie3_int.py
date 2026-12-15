#!/usr/bin/env python3
"""Chaîne de l'INTÉRIEUR de la laiterie v3 : brut FLUX (lieu VIDE, 2 références : gabarit intérieur + extérieur retenu) -> détourage (fond transparent, sans ombre portée) -> pose des vaches (rangées face à face, carrousel avec
griffes branchées, attente) et des ouvriers (sprites d'action) -> sortie travail/v4/cand/laiterie_v3_int_<seed>/ferme_bovins_int_v3.png (+ _sans_vivants, meta).
    /root/imggen/venv/bin/python laiterie3_int.py [--brut chemin] seed [...]"""
import json, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_laiterie3_int as SI, interieur_compose as IC
T4 = os.path.join(ICI, 'travail', 'v4'); NOM = 'ferme_bovins_int_v3'


class AvecSols:
    """Le gabarit intérieur dessine ses sols avec des plats rectangulaires (non rendus avec avec_sol=False) : pour le détourage, la silhouette doit les contenir."""
    def __init__(self, s): self.s = s; self.fond = s.fond
    def rendu(self, avec_sol=False): return self.s.rendu(avec_sol=True)


def finaliser(sd, brut=None, sortie=None, gen=None, graine=7, choix=None):
    sortie = sortie or os.path.join(T4, 'cand', f'laiterie_v3_int_{sd}'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    brut = brut or os.path.join(T4, 'out', f'laiterie_v3_int_{sd}.png'); s, m = SI.interieur_laiterie3(); cam = s.cam_int
    raw = Image.open(brut).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    vide = FP.detoure_interieur(raw, AvecSols(s)); vide.save(os.path.join(sortie, NOM + '_sans_vivants.png'), compress_level=3)
    from choix_laiterie3 import CHOIX; gen = gen if gen is not None else IC.charge_generes(choix or CHOIX)
    im, log = IC.composer(vide, cam, (m['rangees'], m['carrousel'], m['humains']), gen, carr=SI.CARRE, graine=graine)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=NOM, seed=sd, canvas=[cam.W, cam.H], kx=cam.kx, log=log, carrousel=SI.CARRE, barrieres=SI.BARR_U, tanks=SI.TANKS, plan=dict(rangees=len(m['rangees']), carrousel=len(m['carrousel']), humains=m['humains'])),
              open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, log


if __name__ == '__main__':
    a = sys.argv[1:]; brut = None
    if a and a[0] == '--brut': brut = a[1]; a = a[2:]
    for sd in a:
        f, log = finaliser(int(sd), brut=brut); print(sd, f, 'éléments', len(log))
