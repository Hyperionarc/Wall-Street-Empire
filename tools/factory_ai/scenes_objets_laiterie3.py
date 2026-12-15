#!/usr/bin/env python3
"""Gabarits de SPRITES de la laiterie v3 (vaches vues de face / de dos, ouvriers en action). Même projection que le jeu (scenes_objets._centre), cap th : 0 = +u (bas-droite), pi/2 = +v (bas-gauche),
pi/4 = vers la caméra (bas de l'écran), 5pi/4 = tourné le dos à la caméra.
Un mannequin articulé (cylindres + ellipsoïdes) donne les proportions ; FLUX n'en fait que la matière (blouse, peau, robe). Rien d'autre dans la fiche, fond gris uni.
    /root/imggen/venv/bin/python scenes_objets_laiterie3.py   (écrit les gabarits dans travail/v4/gab_obj)"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import ombre
from gabarit_objets import Scene3
from scenes_objets import _centre, loc, CLE

PEAU = (226, 180, 150); BOTTE = (236, 236, 232)


def vache(cam, th=0.0, pose='stand'):
    """Vache laitière de 1,45 m au garrot, 2,4 m de long, vue selon le cap th : torse, bassin, épaule, cou, tête, oreilles, 4 pattes, pis rose, queue. Robe noir et blanc (la matière est repeinte)."""
    s = Scene3(cam, fond=CLE); L = lambda f, l, z: loc(0, 0, th, f, l, z); P0 = 0.0
    B, N = (240, 240, 236), (36, 36, 38)
    for (f, l, h) in ((0.62, -0.2, 0.0), (0.62, 0.2, 0.0), (-0.62, -0.22, 0.0), (-0.62, 0.22, 0.0)):
        s.ecyl(L(f, l, 0.9), L(f, l, 0.1), 0.075, ombre(B, 0.85), prof=P0 - 0.3); s.ecyl(L(f, l, 0.12), L(f, l, 0.0), 0.085, (40, 36, 34), prof=P0 - 0.25)
    s.ell(*L(-0.05, 0, 0)[:2], 1.02, 0.95, 0.40, 0.44, th, B, prof=P0)                                   # tronc
    s.ell(*L(-0.65, 0, 0)[:2], 1.05, 0.30, 0.38, 0.40, th, B, prof=P0 + 0.01)                             # bassin
    s.ell(*L(0.55, 0, 0)[:2], 1.12, 0.38, 0.36, 0.40, th, B, prof=P0 + 0.01)                              # épaule
    s.ell(*L(-0.1, 0.1, 0)[:2], 1.22, 0.42, 0.30, 0.25, th, N, prof=P0 + 0.02)                            # tache noire (dos)
    s.ell(*L(-0.7, -0.1, 0)[:2], 1.1, 0.25, 0.28, 0.28, th, N, prof=P0 + 0.02)
    s.ell(*L(-0.45, 0, 0)[:2], 0.55, 0.22, 0.2, 0.17, th, (232, 170, 160), prof=P0 - 0.1)                 # pis
    s.ecyl(L(0.85, 0, 1.2), L(1.22, 0, 1.12), 0.17, B, prof=P0 + 0.02)                                    # cou
    s.ell(*L(1.4, 0, 0)[:2], 1.08, 0.30, 0.15, 0.17, th, N, prof=P0 + 0.04)                               # tête
    s.ell(*L(1.62, 0, 0)[:2], 1.0, 0.1, 0.13, 0.1, th, (226, 190, 180), prof=P0 + 0.05)                   # museau
    for lat in (-0.2, 0.2): s.ell(*L(1.22, lat, 0)[:2], 1.27, 0.1, 0.06, 0.05, th, N, prof=P0 + 0.04)    # oreilles
    s.tube(L(-0.95, 0, 1.25), L(-1.0, 0, 0.45), 4, (200, 200, 196), prof=P0 + 0.03)                      # queue
    return s


def humain(cam, th=0.0, pose='debout', coul=(60, 100, 170), cas=(240, 240, 236)):
    """Ouvrier de 1,75 m articulé. Poses : debout, traire (penché vers l'avant, les deux mains devant et bas : il pose une griffe), tablette (debout, tablette contre la poitrine, tête baissée),
    jauge (un bras levé vers la jauge du tank), marche (en marche, un bras balancé)."""
    s = Scene3(cam, fond=CLE); L = lambda f, l, z: loc(0, 0, th, f, l, z)
    # (inclinaison du buste en radians, bassin avant, creux des genoux, main G (f,l,z), main D, avance des pieds)
    P = {'debout': (0.0, 0.0, 0.0, (0.05, -0.32, 0.8), (0.05, 0.32, 0.8), 0.0),
         'traire': (0.62, 0.15, 0.10, (0.62, -0.16, 0.72), (0.68, 0.14, 0.66), 0.0),
         'tablette': (0.10, 0.0, 0.0, (0.32, -0.12, 1.15), (0.34, 0.12, 1.05), 0.0),
         'jauge': (0.05, 0.0, 0.0, (0.55, -0.22, 1.95), (0.02, 0.32, 0.8), 0.0),
         'marche': (0.06, 0.0, 0.0, (0.35, -0.30, 0.82), (-0.30, 0.30, 0.82), 0.28)}[pose]
    lean, pf, genou, mg, md, pas = P
    bassin = (pf, 0.0, 0.95 - genou)
    ep = (bassin[0] + math.sin(lean) * 0.62, 0.0, bassin[2] + math.cos(lean) * 0.62)                        # milieu des épaules
    for lat, sg in ((-0.1, 1), (0.1, -1)):
        pied = (pas * sg, lat, 0.0); hanche = (bassin[0], lat, bassin[2]); gen = ((pied[0] + hanche[0]) / 2 + genou * 1.2, lat, (pied[2] + hanche[2]) / 2 + 0.02)
        s.ecyl(L(*hanche), L(*gen), 0.09, coul, prof=0.0); s.ecyl(L(*gen), L(pied[0], lat, 0.12), 0.07, coul, prof=0.0)
        s.obox(*loc(0, 0, th, pied[0] + 0.05, lat, 0)[:2], 0.0, 0.32, 0.17, 0.12, th, BOTTE, prof=0.05)       # botte blanche
    s.ecyl(L(*bassin), L(*ep), 0.19, coul, n=20, prof=0.1, capcol=coul)                                      # buste
    for lat, m in ((-0.21, mg), (0.21, md)):
        ep_l = (ep[0], lat, ep[2] - 0.05); co = ((ep_l[0] + m[0]) / 2, lat * 1.35, (ep_l[2] + m[2]) / 2 - 0.05)
        s.ecyl(L(*ep_l), L(*co), 0.055, coul, prof=0.12); s.ecyl(L(*co), L(*m), 0.045, coul, prof=0.12); s.ell(*L(*m)[:2], m[2], 0.06, 0.06, 0.06, th, PEAU, prof=0.14)      # bras + main nue
    tete = (ep[0] + math.sin(lean) * 0.26 + (0.08 if pose == 'tablette' else 0.0), 0.0, ep[2] + math.cos(lean) * 0.26)
    s.ell(*L(*tete)[:2], tete[2], 0.11, 0.1, 0.13, th, PEAU, prof=0.2)
    s.ell(*L(tete[0] + 0.01, 0, tete[2] + 0.1)[:2], tete[2] + 0.1, 0.125, 0.115, 0.075, th, cas, prof=0.25)       # calot / casquette (dôme)
    if pose == 'tablette': s.obox(*loc(0, 0, th, 0.36, 0, 0)[:2], 1.05, 0.03, 0.30, 0.22, th, (40, 44, 52), toit=(60, 64, 72), prof=0.3)   # tablette
    if pose == 'traire': s.ecyl(L(0.66, 0.0, 0.7), L(0.80, 0.0, 0.62), 0.06, (60, 130, 220), prof=0.3, capcol=(60, 130, 220))                         # la griffe de traite (bleue) dans les mains
    return s


# nom -> (fabrique(cam, th), W, H, kx px/m, cap th, (longueur, largeur) m)
OBJ = {
    'vache_face':    (lambda c, th: vache(c, th), 768, 768, 230, math.pi / 4, (2.4, 0.9)),
    'vache_dos':     (lambda c, th: vache(c, th), 768, 768, 230, 5 * math.pi / 4, (2.4, 0.9)),
    'vache_dos34':   (lambda c, th: vache(c, th), 1024, 768, 230, math.pi, (2.4, 0.9)),
    'ouvrier_traire':   (lambda c, th: humain(c, th, 'traire'), 640, 768, 250, math.pi / 2, (0.8, 0.6)),
    'ouvrier_tablette': (lambda c, th: humain(c, th, 'tablette', coul=(240, 240, 236), cas=(240, 240, 236)), 640, 768, 250, math.pi / 4, (0.6, 0.6)),
    'ouvrier_jauge':    (lambda c, th: humain(c, th, 'jauge'), 640, 768, 250, 0.0, (0.6, 0.6)),
    'ouvrier_marche':   (lambda c, th: humain(c, th, 'marche'), 640, 768, 250, math.pi / 2, (0.8, 0.6)),
}
KX_GEN = {k: v[3] for k, v in OBJ.items()}
DIMS = {k: v[5] for k, v in OBJ.items()}


def gabarit_objet(nom):
    f, W, H, kx, th, _ = OBJ[nom]
    return _centre(lambda c: f(c, th), W, H, kx)


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v4', 'gab_obj'); os.makedirs(o, exist_ok=True)
    for n in OBJ: gabarit_objet(n).rendu(avec_sol=False).convert('RGB').save(os.path.join(o, n + '.png'))
    print('ok', list(OBJ))
