#!/usr/bin/env python3
"""Chaîne INTÉRIEUR v4 = v3 + correctifs ciblés de l'audit indépendant (N1 rangées face à face, N2 vaches espacées, N3 carrousel propre, N4 ouvrier d'allée propre).
Même brut FLUX que la v3 (le décor ne change pas) ; tout le reste est recomposé depuis des sprites isolés.   /root/imggen/venv/bin/python laiterie4_int.py [--brut chemin] seed"""
import os, sys, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie3_int as SI, interieur_compose as IC, laiterie3_int as L3
SI.V4 = True; IC.BROUTE_FOND = False; IC.TH_PROFIL = 0.8; L3.NOM = 'ferme_bovins_int_v4'
if __name__ == '__main__':
    a = sys.argv[1:]; brut = None
    if a and a[0] == '--brut': brut = a[1]; a = a[2:]
    for sd in a:
        sortie = os.path.join(L3.T4, 'cand', f'laiterie_v4_int_{sd}'); f, log = L3.finaliser(int(sd), brut=brut, sortie=sortie, graine=int(os.environ.get('GI', '7'))); print(sd, f, 'éléments', len(log))
