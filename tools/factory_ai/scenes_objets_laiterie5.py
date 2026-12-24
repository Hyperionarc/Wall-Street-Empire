#!/usr/bin/env python3
"""Gabarits de SPRITES v5/v6 : ouvriers EN ACTION avec leur outil (brouette de foin, racloir à lisier, bâton de berger, flexible de la citerne, flacon de trempage).
Même mannequin et même projection que scenes_objets_laiterie3 ; seuls les poses et les accessoires changent. cap th : 0 = +u (bas-droite), pi/2 = +v (bas-gauche), pi/4 = vers la caméra."""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import ombre
from scenes_objets import _centre, loc, CLE
import scenes_objets_laiterie3 as O3
from scenes_objets_laiterie3 import PEAU, BOTTE
from gabarit_objets import Scene3


def ouvrier(cam, th, pose):
    s = Scene3(cam, fond=CLE); coul = (60, 100, 170); cas = (240, 240, 236); L = lambda f, l, z: loc(0, 0, th, f, l, z)
    P = {'brouette': (0.32, 0.10, 0.06, (0.70, -0.24, 0.86), (0.70, 0.24, 0.86), 0.20),
         'racloir':  (0.22, 0.06, 0.05, (0.52, -0.20, 1.12), (0.40, 0.22, 0.80), 0.22),
         'berger':   (0.06, 0.0, 0.0, (0.35, -0.30, 0.82), (0.55, 0.30, 0.95), 0.28),
         'tuyau':    (0.55, 0.14, 0.10, (0.60, -0.15, 0.68), (0.66, 0.15, 0.64), 0.0),
         'spray':    (0.50, 0.12, 0.08, (0.40, -0.22, 0.86), (0.78, 0.14, 0.70), 0.0)}[pose]
    lean, pf, genou, mg, md, pas = P
    bassin = (pf, 0.0, 0.95 - genou); ep = (bassin[0] + math.sin(lean) * 0.62, 0.0, bassin[2] + math.cos(lean) * 0.62)
    for lat, sg in ((-0.1, 1), (0.1, -1)):
        pied = (pas * sg, lat, 0.0); hanche = (bassin[0], lat, bassin[2]); gen = ((pied[0] + hanche[0]) / 2 + genou * 1.2, lat, (pied[2] + hanche[2]) / 2 + 0.02)
        s.ecyl(L(*hanche), L(*gen), 0.09, coul, prof=0.0); s.ecyl(L(*gen), L(pied[0], lat, 0.12), 0.07, coul, prof=0.0)
        s.obox(*loc(0, 0, th, pied[0] + 0.05, lat, 0)[:2], 0.0, 0.32, 0.17, 0.12, th, BOTTE, prof=0.05)
    s.ecyl(L(*bassin), L(*ep), 0.19, coul, n=20, prof=0.1, capcol=coul)
    for lat, m in ((-0.21, mg), (0.21, md)):
        ep_l = (ep[0], lat, ep[2] - 0.05); co = ((ep_l[0] + m[0]) / 2, lat * 1.35, (ep_l[2] + m[2]) / 2 - 0.05)
        s.ecyl(L(*ep_l), L(*co), 0.055, coul, prof=0.12); s.ecyl(L(*co), L(*m), 0.045, coul, prof=0.12); s.ell(*L(*m)[:2], m[2], 0.06, 0.06, 0.06, th, PEAU, prof=0.14)
    tete = (ep[0] + math.sin(lean) * 0.26, 0.0, ep[2] + math.cos(lean) * 0.26)
    s.ell(*L(*tete)[:2], tete[2], 0.11, 0.1, 0.13, th, PEAU, prof=0.2)
    s.ell(*L(tete[0] + 0.01, 0, tete[2] + 0.1)[:2], tete[2] + 0.1, 0.125, 0.115, 0.075, th, cas, prof=0.25)
    ACIER = (170, 174, 178); NOIR = (30, 30, 32)
    if pose == 'brouette':                                    # brouette de foin : bras, caisse en tôle galvanisée pleine de foin, roue
        s.tube(L(0.70, -0.24, 0.86), L(1.55, -0.26, 0.55), 5, ACIER, prof=0.3); s.tube(L(0.70, 0.24, 0.86), L(1.55, 0.26, 0.55), 5, ACIER, prof=0.3)
        s.obox(*loc(0, 0, th, 1.30, 0, 0)[:2], 0.48, 0.80, 0.62, 0.30, th, ACIER, prof=0.3)
        s.ell(*L(1.30, 0, 0)[:2], 0.84, 0.46, 0.28, 0.16, th, (214, 186, 90), prof=0.35)
        s.ecyl(L(1.82, -0.07, 0.20), L(1.82, 0.07, 0.20), 0.20, NOIR, prof=0.3, capcol=(70, 70, 74))
    elif pose == 'racloir':                                   # racloir à lisier : manche long, lame caoutchouc large, posée au sol
        s.tube(L(0.40, 0.22, 0.80), L(1.60, 0.0, 0.06), 7, (150, 120, 70), prof=0.3)
        s.obox(*loc(0, 0, th, 1.62, 0, 0)[:2], 0.0, 0.08, 1.10, 0.20, th, (60, 64, 60), prof=0.35)
    elif pose == 'berger':                                    # bâton de berger / badine
        s.tube(L(0.55, 0.30, 0.95), L(1.35, 0.55, 0.02), 6, (150, 120, 70), prof=0.3)
    elif pose == 'tuyau':                                     # flexible noir de la citerne tenu à deux mains, qui retombe au sol
        s.tube(L(0.63, 0.0, 0.66), L(0.90, 0.2, 0.55), 6, NOIR, prof=0.3); s.tube(L(0.90, 0.2, 0.55), L(1.45, 0.45, 0.04), 6, NOIR, prof=0.3)
        s.ecyl(L(0.58, 0.0, 0.68), L(0.72, 0.0, 0.66), 0.045, ACIER, prof=0.31, capcol=ACIER)
    elif pose == 'spray':                                     # flacon de trempage des trayons
        s.ecyl(L(0.78, 0.14, 0.70), L(0.88, 0.14, 0.60), 0.045, (236, 236, 240), prof=0.3, capcol=(236, 236, 240))
    return s


OBJ = {
    'ouvrier_brouette': (lambda c, th: ouvrier(c, th, 'brouette'), 1024, 768, 250, math.pi / 2, (2.0, 0.8)),
    'ouvrier_racloir':  (lambda c, th: ouvrier(c, th, 'racloir'), 1024, 768, 250, math.pi / 2, (1.8, 1.1)),
    'ouvrier_berger':   (lambda c, th: ouvrier(c, th, 'berger'), 1024, 768, 250, math.pi / 2, (1.2, 0.8)),
    'ouvrier_tuyau':    (lambda c, th: ouvrier(c, th, 'tuyau'), 1024, 768, 250, math.pi / 4, (1.0, 0.8)),
    'ouvrier_spray':    (lambda c, th: ouvrier(c, th, 'spray'), 1024, 768, 250, 5 * math.pi / 4, (1.0, 0.6)),
}
O3.OBJ.update(OBJ); O3.KX_GEN.update({k: v[3] for k, v in OBJ.items()}); O3.DIMS.update({k: v[5] for k, v in OBJ.items()})


def gabarit_objet(nom):
    f, W, H, kx, th, _ = OBJ[nom]
    return _centre(lambda c: f(c, th), W, H, kx)


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v5', 'gab_obj'); os.makedirs(o, exist_ok=True)
    for n in OBJ: gabarit_objet(n).rendu(avec_sol=False).convert('RGB').save(os.path.join(o, n + '.png'))
    print('ok', list(OBJ))
