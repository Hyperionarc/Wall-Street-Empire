#!/usr/bin/env python3
"""Gabarits d'objets pour le site porcin v3 (copie de la méthode de scenes_objets.py, qui reste inchangé) :
voiture du personnel, tonne à lisier (remorque-citerne), ouvrier (debout / en marche), bac d'équarrissage.
Même projection que le jeu, cap th : pi/2 = +v (par défaut). Une seule cabine par véhicule.
    /root/imggen/venv/bin/python scenes_objets_v3.py   (écrit les gabarits dans travail/v3/gab)"""
import math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_objets import Scene3, VUE
from scenes_objets import _centre, loc, vitre, CLE


def voiture(cam, th=math.pi / 2, uc=0, vc=0):
    s = Scene3(cam, fond=CLE); P0 = uc + vc
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.25, 4.3, 1.78, 0.62, th, (70, 110, 170), toit=(86, 126, 186), prof=0.0)                 # caisse basse
    s.obox(*loc(uc, vc, th, -0.2, 0, 0)[:2], 0.85, 2.5, 1.6, 0.55, th, (80, 120, 180), toit=(96, 136, 196), prof=0.02)                # habitacle
    vitre(s, uc, vc, th, 1.02, 1.02, -0.7, 0.7, 0.88, 1.35, P0 + 3.0)                                                              # pare-brise
    for lat in (-0.81, 0.81):
        if float(np.dot(np.array(loc(0, 0, th, 0, lat, 0)[:2] + (0,)), VUE)) <= 0: continue
        s.quad([loc(uc, vc, th, -0.9, lat, 0.9), loc(uc, vc, th, 0.95, lat, 0.9), loc(uc, vc, th, 0.95, lat, 1.35), loc(uc, vc, th, -0.9, lat, 1.35)], (26, 38, 50), P0 + 3.0)
    for f in (1.35, -1.35):
        for lat in (-0.78, 0.78):
            s.ecyl(loc(uc, vc, th, f, lat - 0.11, 0.33), loc(uc, vc, th, f, lat + 0.11, 0.33), 0.33, (26, 26, 28), prof=P0 + 0.2)
    return s


def tonne_lisier(cam, th=math.pi / 2, uc=0, vc=0):
    """Remorque-citerne à lisier : cuve cylindrique couchée sur UN essieu à grosses roues, timon vers l'avant (+cap), trappe sur le dessus, buse arrière."""
    s = Scene3(cam, fond=CLE); P0 = uc + vc
    s.obox(*loc(uc, vc, th, 0.2, 0, 0)[:2], 0.5, 6.0, 0.3, 0.2, th, (60, 62, 66), prof=-3)                                         # châssis
    s.ecyl(loc(uc, vc, th, -2.0, 0, 1.5), loc(uc, vc, th, 2.2, 0, 1.5), 1.1, (96, 126, 70), n=26, prof=P0 + 0.3, capcol=(110, 140, 84))   # cuve verte
    s.ecyl(loc(uc, vc, th, 0.0, 0, 2.5), loc(uc, vc, th, 0.0, 0, 2.7), 0.35, (150, 154, 158), prof=P0 + 0.9)                          # trappe
    s.obox(*loc(uc, vc, th, 3.45, 0, 0)[:2], 0.12, 2.3, 0.12, 0.1, th, (50, 50, 52), prof=-2)                                         # timon (avant)
    for lat in (-1.05, 1.05):
        s.ecyl(loc(uc, vc, th, -0.2, lat - 0.2, 0.75), loc(uc, vc, th, -0.2, lat + 0.2, 0.75), 0.75, (28, 28, 30), prof=P0 + 0.2)   # grosses roues
    s.ecyl(loc(uc, vc, th, -3.0, 0, 0.9), loc(uc, vc, th, -2.3, 0, 0.9), 0.14, (80, 84, 88), prof=P0 - 0.2)                          # buse arrière
    return s


def ouvrier(cam, th=math.pi / 2, uc=0, vc=0, phase=0.0, couleur=(70, 100, 160)):
    """Ouvrier de 1,75 m. phase 0 = debout, 1 = en marche (jambes et bras opposés)."""
    s = Scene3(cam, fond=CLE); P0 = uc + vc; pas = 0.28 * phase
    for lat, sg in ((-0.11, 1), (0.11, -1)):
        s.obox(*loc(uc, vc, th, pas * sg, lat, 0)[:2], 0.0, 0.2, 0.18, 0.88, th, couleur, prof=0.0)                                  # jambes
        s.obox(*loc(uc, vc, th, pas * sg + 0.05, lat, 0)[:2], 0.0, 0.34, 0.2, 0.12, th, (236, 236, 232), prof=0.05)                  # bottes blanches
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.86, 0.26, 0.5, 0.66, th, couleur, toit=couleur, prof=0.1)                                # torse
    for lat, sg in ((-0.31, -1), (0.31, 1)):
        s.obox(*loc(uc, vc, th, pas * sg * 0.8, lat, 0)[:2], 0.84, 0.13, 0.12, 0.62, th, couleur, prof=0.12)                         # bras
    s.ell(*loc(uc, vc, th, 0.0, 0, 1.62), 0.12, 0.11, 0.13, th, (226, 180, 150), prof=0.2)                                           # tête
    s.obox(*loc(uc, vc, th, 0.0, 0, 1.72)[:2], 1.72, 0.3, 0.27, 0.08, th, (240, 240, 236), prof=0.25)                                # casquette
    return s


def bac_equarrissage(cam, th=math.pi / 2, uc=0, vc=0):
    """Bac d'équarrissage : bac plastique à roulettes avec couvercle bombé et palonnier (anneau de levage) en haut."""
    s = Scene3(cam, fond=CLE)
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.1, 1.1, 0.9, 0.95, th, (70, 78, 74), toit=(84, 92, 88), prof=0.0)                         # cuve
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 1.05, 1.16, 0.96, 0.14, th, (88, 96, 92), toit=(100, 108, 104), prof=0.05)                  # couvercle
    s.ecyl(loc(uc, vc, th, 0.0, -0.25, 1.22), loc(uc, vc, th, 0.0, 0.25, 1.22), 0.1, (150, 154, 158), prof=0.2)                       # palonnier
    for lat in (-0.38, 0.38): s.ecyl(loc(uc, vc, th, -0.5, lat - 0.04, 0.1), loc(uc, vc, th, -0.5, lat + 0.04, 0.1), 0.1, (30, 30, 32), prof=0.1)
    return s


# nom -> (fabrique, W, H, kx px/m, dims m (longueur, largeur))
OBJETS3 = {'voiture': (voiture, 768, 640, 110), 'tonne_lisier': (tonne_lisier, 1024, 768, 105),
           'ouvrier': (ouvrier, 640, 768, 250), 'ouvrier_marche': (lambda c, th=math.pi / 2: ouvrier(c, th, phase=1.0), 640, 768, 250),
           'bac_equarrissage': (bac_equarrissage, 640, 640, 260)}
DIMS3 = {'voiture': (4.3, 1.8), 'tonne_lisier': (6.4, 2.6), 'ouvrier': (0.6, 0.6), 'ouvrier_marche': (0.6, 0.6), 'bac_equarrissage': (1.2, 1.0)}
KX_GEN3 = {k: v[3] for k, v in OBJETS3.items()}


def gabarit_objet3(nom, th=math.pi / 2):
    f, W, H, kx = OBJETS3[nom]
    return _centre(lambda c: f(c, th=th), W, H, kx)


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v3', 'gab'); os.makedirs(o, exist_ok=True)
    for n in OBJETS3: gabarit_objet3(n).rendu(avec_sol=False).convert('RGB').save(os.path.join(o, n + '.png'))
    print('ok', list(OBJETS3))
