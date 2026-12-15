#!/usr/bin/env python3
"""Intérieur du poulailler de pondeuses v5 = v4 + calibreuse SANS arc-en-ciel (remarque de Rémy : « on dirait une gay pride dans l'usine »).
Une calibreuse réelle (type Sanovo / MOBA) est en inox / gris acier / blanc ; les voies de calibre ne se distinguent que par de petites plaquettes (XL, L, M, S, XS, B) d'un seul bleu acier, celui de la chambre froide.
Changement ciblé : la calibreuse (corps, 6 couvercles, écran) et les 6 goulottes / chants de la tablette de sortie. Mêmes boîtes à œufs (mêmes positions, même graine), mêmes ouvriers, mêmes poules : tout le reste est identique à v4 (diff pixel).
    /root/imggen/venv/bin/python scenes_poulets_int5.py"""
import os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int3 as S3, scenes_poulets_int4 as S4
from scenes_poulets_int3 import P, sh, S, FP
BLEU_FR = S4.BLEU_FR                                                    # bleu acier de la chambre froide : seule couleur de la calibreuse
INOX = (192, 198, 204); INOX_S = (182, 188, 196); BLANC = (232, 234, 236); CORPS = (156, 164, 172)
CALIBRES = ['XL', 'L', 'M', 'S', 'XS', 'B']                             # une plaquette par voie (B = catégorie B / déclassés)
S4.CAL_COLS = [INOX, BLANC, INOX, BLANC, INOX, BLANC]                   # goulottes : inox et plastique blanc / gris clair en alternance (utilisé par sortie_calibreuse de v4)


def calibreuse5(sc):
    def f():
        d = sc.d; BL = CORPS
        sc.box(41.0, 47.5, 10.0, 11.7, 0.0, 1.2, BL, toit=sh(BL, 1.15))
        for uu in np.arange(41.6, 47.4, 0.9): d.line([P(uu, 11.7, 0.1), P(uu, 11.7, 1.1)], fill=sh(BL, 0.7), width=S)
        for k in range(6):                                                                                    # 6 voies : couvercles inox, un cran plus clair / plus sombre pour les distinguer sans couleur
            a = 41.9 + k * 0.95; c = INOX if k % 2 == 0 else INOX_S; sc.box(a, a + 0.8, 10.2, 11.5, 1.2, 1.42, c, toit=sh(c, 1.1))
        sc.box(41.0, 41.9, 10.3, 11.3, 1.2, 1.6, (170, 176, 182))                                            # entrée (trémie) du tapis d'œufs
        sc.fv(11.7, 44.0, 45.4, 0.35, 0.9, (30, 40, 52), (200, 206, 212)); sc.fv(11.7, 44.1, 45.3, 0.45, 0.8, (96, 150, 182))                      # écran : fond sombre, affichage bleu pâle
        sc.fu(47.5, 10.0, 11.7, 0.0, 1.2, sh(BL, 0.6))
        for k in range(6):                                                                                    # plaquette de calibre, discrète, au-dessus de la goulotte de chaque voie
            a = 41.9 + k * 0.95; sc.fv(11.7, a + 0.25, a + 0.55, 0.99, 1.15, BLEU_FR, (230, 236, 242)); sc.texte_fv(CALIBRES[k], a + 0.27, a + 0.53, 1.0, 1.14, 11.7, (246, 248, 250), taille=0.78)
    return f


def construire(graine=21, ignore=None):
    sc = S4.construire(graine, ignore)
    for it in sc.items:
        if it['nom'] == 'calibreuse': it['fn'] = calibreuse5(sc)
        elif it['nom'] == 'sorties de la calibreuse (boîtes à œufs)': it['fn'] = S4.sortie_calibreuse(sc)      # même fonction, couleurs de goulottes neutres (S4.CAL_COLS remplacée)
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items(); return sc


def finaliser(sc, sortie, nom='ferme_poulets_int_v5'):
    return S3.finaliser(sc, sortie, nom)


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int5'); sc = rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = rendre(ignore=cachees); fin, meta = finaliser(sc, out); print('poules retirées :', len(cachees), 'œufs', meta['oeufs'])
