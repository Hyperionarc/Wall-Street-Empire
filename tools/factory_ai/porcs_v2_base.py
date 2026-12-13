#!/usr/bin/env python3
"""Ferme de cochons v2, ETAPE 1 : image de base SANS cochons (meme rendu FLUX valide que ferme_cochons_ext, graine 92, brut 'vide' deja genere) :
detourage geometrique + calage du sol + acces + porte de quai (memes corrections que ferme_final.py), sans porcs ni camion.
Sortie : travail/v3/cochons_base/ferme_cochons_ext_v2_base.png (+ meta).   /root/imggen/venv/bin/python porcs_v2_base.py [graine]"""
import json, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, pilote_final as PF, scenes_pilote as SP
T = FP.T; T3 = os.path.join(ICI, 'travail', 'v3'); NOM = 'ferme_cochons_ext_v2_base'
SP.SCENES[NOM] = SP.SCENES['ferme_cochons_ext']


def base(graine=92):
    sortie = os.path.join(T3, 'cochons_base'); os.makedirs(sortie, exist_ok=True); mes = {}
    brut = os.path.join(T, 'out', f'cochons_ext_vide_{graine}.png')
    def post(im, sc, meta):
        im = FP.corrige_sol(im, sc, mes)
        if meta.get('acces'): im = FP.forcer_acces(im, sc, meta)
        if meta.get('porte_quai'): im = FP.peindre_porte_quai(im, sc.cam, meta['porte_quai'])
        return im
    fich, m = PF.finalise(NOM, graine, sortie=sortie, brut=brut, post=post, palette=False)
    return fich, m, mes


if __name__ == '__main__':
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 92
    print(base(g)[0])
