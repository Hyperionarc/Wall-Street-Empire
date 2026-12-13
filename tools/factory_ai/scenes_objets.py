#!/usr/bin/env python3
"""Gabarits des OBJETS isolés (camions, tracteur, remorque, porcs) à la projection du jeu, à haute résolution (réduits ensuite à l'échelle métrique du jeu).
Cap th : 0 = +u (bas-droite de l'écran), pi/2 = +v (bas-gauche). Un seul poste de conduite par véhicule (la cabine est UNE boîte avec UN pare-brise dessiné)."""
import math
import numpy as np
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3, VUE
import contrat as K
CLE = (205, 205, 205)


def cam_objet(kx, W, H):
    wc = 2 * K.CASE_M * kx
    c = Cam(1, 1, wc, W, H); c.ox, c.oy = W / 2, H * 0.62
    return c


def loc(uc, vc, th, f, l, z):
    c, s = math.cos(th), math.sin(th)
    return (uc + f * c - l * s, vc + f * s + l * c, z)


def _centre(fabrique, W, H, kx):
    s = fabrique(cam_objet(kx, W, H)); m = np.asarray(s.masque_volumes()) > 40
    ys, xs = np.nonzero(m); dx = W / 2 - (xs.min() + xs.max()) / 2; dy = H / 2 - (ys.min() + ys.max()) / 2 + 20
    c = cam_objet(kx, W, H); c.ox += dx; c.oy += dy
    return fabrique(c)


def vitre(s, uc, vc, th, f0, f1, l0, l1, z0, z1, prof, col=(30, 44, 56)):
    s.quad([loc(uc, vc, th, f0, l0, z0), loc(uc, vc, th, f0, l1, z0), loc(uc, vc, th, f0, l1, z1), loc(uc, vc, th, f0, l0, z1)], col, prof)


def camion_betail(cam, th=math.pi / 2, uc=0, vc=0):
    s = Scene3(cam, fond=CLE)
    P0 = uc + vc
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.7, 8.8, 1.9, 0.35, th, (50, 52, 56), prof=-3)                                       # châssis
    s.obox(*loc(uc, vc, th, -1.3, 0, 0)[:2], 1.0, 6.4, 2.55, 2.9, th, (216, 218, 214), toit=(228, 230, 226), prof=0.01)    # caisse à bétail ventilée
    # lamelles de ventilation sur les deux grandes faces de la caisse (3 rangées sombres)
    for lat in (-1.28, 1.28):
        if float(np.dot(np.array(loc(0, 0, th, 0, lat, 0)[:2] + (0,)), VUE)) <= 0: continue          # seule la face visible porte les lamelles
        for z in (1.9, 2.5, 3.1):
            s.quad([loc(uc, vc, th, -4.3, lat, z), loc(uc, vc, th, 1.7, lat, z), loc(uc, vc, th, 1.7, lat, z + 0.12), loc(uc, vc, th, -4.3, lat, z + 0.12)], (92, 96, 100), P0 + 0.5 + 0.001 * z)
    s.obox(*loc(uc, vc, th, 3.45, 0, 0)[:2], 0.9, 2.2, 2.45, 2.4, th, (236, 236, 232), toit=(244, 244, 240), prof=0.02)     # UNE cabine
    vitre(s, uc, vc, th, 4.56, 4.56, -0.95, 0.95, 1.9, 3.0, P0 + 4.2)                                                   # UN pare-brise
    for lat in (-1.23, 1.23):
        if float(np.dot(np.array(loc(0, 0, th, 0, lat, 0)[:2] + (0,)), VUE)) <= 0: continue
        s.quad([loc(uc, vc, th, 2.6, lat, 2.0), loc(uc, vc, th, 4.1, lat, 2.0), loc(uc, vc, th, 4.1, lat, 2.95), loc(uc, vc, th, 2.6, lat, 2.95)], (30, 44, 56), P0 + 4.2)
    for f in (3.4, -2.2, -3.6):
        for lat in (-0.95, 0.95):
            a = loc(uc, vc, th, f, lat - 0.15, 0.5); b = loc(uc, vc, th, f, lat + 0.15, 0.5); s.ecyl(a, b, 0.52, (26, 26, 28), prof=P0 + 0.2)
    return s


def camion_citerne(cam, th=math.pi / 2, uc=0, vc=0):
    s = Scene3(cam, fond=CLE)
    P0 = uc + vc
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.7, 8.6, 1.9, 0.35, th, (50, 52, 56), prof=-3)
    a = loc(uc, vc, th, -4.2, 0, 1.95); b = loc(uc, vc, th, 1.6, 0, 1.95)
    s.ecyl(a, b, 1.15, (206, 208, 212), n=26, prof=P0 + 0.3)                                                            # citerne cylindrique d'aliment
    s.obox(*loc(uc, vc, th, 3.45, 0, 0)[:2], 0.9, 2.2, 2.45, 2.4, th, (236, 236, 232), toit=(244, 244, 240), prof=P0 + 0.5)
    vitre(s, uc, vc, th, 4.56, 4.56, -0.95, 0.95, 1.9, 3.0, P0 + 4.2)
    for lat in (-1.23, 1.23):
        if float(np.dot(np.array(loc(0, 0, th, 0, lat, 0)[:2] + (0,)), VUE)) <= 0: continue
        s.quad([loc(uc, vc, th, 2.6, lat, 2.0), loc(uc, vc, th, 4.1, lat, 2.0), loc(uc, vc, th, 4.1, lat, 2.95), loc(uc, vc, th, 2.6, lat, 2.95)], (30, 44, 56), P0 + 4.2)
    for f in (3.4, -2.2, -3.6):
        for lat in (-0.95, 0.95):
            s.ecyl(loc(uc, vc, th, f, lat - 0.15, 0.5), loc(uc, vc, th, f, lat + 0.15, 0.5), 0.52, (26, 26, 28), prof=P0 + 0.2)
    return s


def tracteur(cam, th=math.pi / 2, uc=0, vc=0):
    s = Scene3(cam, fond=CLE); P0 = uc + vc; VERT = (72, 120, 62)
    s.obox(*loc(uc, vc, th, 1.15, 0, 0)[:2], 0.55, 1.9, 1.1, 1.0, th, VERT, prof=0.01)                                   # capot
    s.obox(*loc(uc, vc, th, -0.65, 0, 0)[:2], 0.9, 1.7, 1.55, 1.75, th, (88, 136, 76), toit=(110, 150, 98), prof=0.02)  # UNE cabine
    vitre(s, uc, vc, th, 0.2, 0.2, -0.65, 0.65, 1.5, 2.45, P0 + 3.0)
    for lat in (-0.8, 0.8):
        if float(np.dot(np.array(loc(0, 0, th, 0, lat, 0)[:2] + (0,)), VUE)) <= 0: continue
        s.quad([loc(uc, vc, th, -1.4, lat, 1.5), loc(uc, vc, th, 0.1, lat, 1.5), loc(uc, vc, th, 0.1, lat, 2.45), loc(uc, vc, th, -1.4, lat, 2.45)], (30, 44, 56), P0 + 3.0)
    s.ecyl(loc(uc, vc, th, 1.7, 0.3, 1.5), loc(uc, vc, th, 1.7, 0.3, 2.3), 0.06, (50, 50, 50), prof=P0 + 1)             # échappement
    for lat in (-1.0, 1.0):
        s.ecyl(loc(uc, vc, th, -1.0, lat - 0.25, 0.85), loc(uc, vc, th, -1.0, lat + 0.25, 0.85), 0.85, (30, 30, 32), prof=P0 + 0.2)
        s.ecyl(loc(uc, vc, th, 1.5, lat - 0.15, 0.55), loc(uc, vc, th, 1.5, lat + 0.15, 0.55), 0.55, (30, 30, 32), prof=P0 + 0.2)
    return s


def remorque_balles(cam, th=math.pi / 2, uc=0, vc=0):
    s = Scene3(cam, fond=CLE); P0 = uc + vc
    s.obox(*loc(uc, vc, th, 0, 0, 0)[:2], 0.85, 6.0, 2.4, 0.18, th, (120, 92, 56), prof=-3)                              # plateau
    for lat in (-1.15, 1.15):
        s.ecyl(loc(uc, vc, th, -1.0, lat - 0.15, 0.55), loc(uc, vc, th, -1.0, lat + 0.15, 0.55), 0.55, (30, 30, 32), prof=P0 + 0.2)
    BAL = (200, 170, 92)
    for f in (-2.0, 0.0, 2.0):
        for lat in (-0.65, 0.65):
            s.ecyl(loc(uc, vc, th, f, lat - 0.6, 1.8), loc(uc, vc, th, f, lat + 0.6, 1.8), 0.75, BAL, prof=P0 + 0.3 + f * 0.01, capcol=(214, 184, 106)) if False else \
            s.ecyl(loc(uc, vc, th, f, lat - 0.6, 1.78), loc(uc, vc, th, f, lat + 0.6, 1.78), 0.75, BAL, prof=P0 + 0.3 + f * 0.01, capcol=(214, 184, 106))
    for f in (-1.0, 1.0):
        s.ecyl(loc(uc, vc, th, f, -0.6, 2.9), loc(uc, vc, th, f, 0.6, 2.9), 0.75, BAL, prof=P0 + 0.6 + f * 0.01, capcol=(214, 184, 106))
    return s


def pig(s, uc, vc, th, phase=0.0, pose='stand', col=(226, 156, 150), prof=0.0, E=1.0, taches=False):
    """Porc (adulte E=1 : ~1,6 m, 1 m au garrot ; E=0,45 porcelet ; E=1,15 truie). phase 0..1 : cycle de marche (trot : pattes diagonales en opposition)."""
    P0 = uc + vc + prof
    z = {'stand': 0.0, 'eat': 0.0, 'lie': -0.28, 'sleep': -0.30, 'walk': 0.0}[pose] * E
    L = lambda f, l, zz: loc(uc, vc, th, f * E, l * E, zz * E)
    corps = ombre(col, 1.0)
    sw = lambda ph: math.sin(2 * math.pi * ph) * 0.35 if pose == 'walk' else 0.0
    for (f, lat, ph) in ((0.36, -0.2, 0.0), (0.36, 0.2, 0.5), (-0.36, -0.2, 0.5), (-0.36, 0.2, 0.0)):
        ang = sw(phase + ph); hip = L(f, lat, 0.45 + z / E)
        foot = L(f + 0.45 * math.sin(ang), lat, 0.0 if pose in ('stand', 'eat', 'walk') else 0.1)
        if pose in ('lie', 'sleep'): foot = L(f + 0.25, lat * 1.3, 0.1)
        s.ecyl(hip, foot, 0.065 * E, ombre(col, 0.85), prof=P0 - 0.2)
    s.ell(*L(0, 0, 0)[:2], (0.62 + z / E) * E, 0.64 * E, 0.33 * E, 0.37 * E, th, corps, prof=P0)
    if taches:
        s.ell(*L(-0.1, 0.1, 0)[:2], (0.78 + z / E) * E, 0.34 * E, 0.2 * E, 0.2 * E, th, (40, 38, 40), prof=P0 + 0.02)
    hz = {'stand': 0.55, 'walk': 0.55, 'eat': 0.18, 'lie': 0.36, 'sleep': 0.2}[pose]
    s.ell(*L(0.86, 0, 0)[:2], (hz + (z / E) * (0 if pose == 'eat' else 1)) * E, 0.3 * E, 0.2 * E, 0.21 * E, th, ombre(col, 1.04), prof=P0 + 0.05)
    s.ecyl(L(1.1, 0, hz + z / E - 0.02), L(1.28, 0, hz + z / E - 0.04), 0.09 * E, ombre(col, 1.1), prof=P0 + 0.06)
    for lat in (-0.14, 0.14):
        s.ell(*L(0.78, lat * 1.6, 0)[:2], (hz + z / E + 0.22) * E, 0.12 * E, 0.08 * E, 0.14 * E, th, ombre(col, 0.9), prof=P0 + 0.06)
    return s


def porc_cellule(cam, uc, vc, th, phase, pose, col=(226, 156, 150), E=1.0, taches=False):
    s = Scene3(cam, fond=CLE); pig(s, uc, vc, th, phase, pose, col, E=E, taches=taches); return s


def planche_porcs(cellules, kx=190, cell=512, cols=3, th=0.0, col=(226, 156, 150)):
    """Planche de gabarits (une image, plusieurs cellules) : cellules = [(pose, phase, cap)]. Une seule image FLUX garantit la cohérence du même animal."""
    from PIL import Image
    rows = (len(cellules) + cols - 1) // cols
    im = Image.new('RGB', (cols * cell, rows * cell), CLE)
    for i, (pose, phase, cap) in enumerate(cellules):
        c = cam_objet(kx, cell, cell); c.oy = cell * 0.66
        t = porc_cellule(c, 0, 0, cap, phase, pose, col).rendu(avec_sol=False).convert('RGB')
        im.paste(t, ((i % cols) * cell, (i // cols) * cell))
    return im


OBJETS = {'camion_betail': (camion_betail, 1024, 768, 80), 'camion_citerne': (camion_citerne, 1024, 768, 80), 'tracteur': (tracteur, 896, 768, 120), 'remorque_balles': (remorque_balles, 1024, 768, 95)}


def gabarit_objet(nom, th=math.pi / 2):
    f, W, H, kx = OBJETS[nom]
    return _centre(lambda c: f(c, th=th), W, H, kx)


if __name__ == '__main__':
    import sys
    D = '/tmp/claude-0/s/008671911035/scratchpad'
    for n in OBJETS:
        gabarit_objet(n).rendu(avec_sol=False).convert('RGB').save(f'{D}/gab_{n}.png')
    planche_porcs([('stand', 0, 0), ('walk', 0.0, 0), ('walk', 0.33, 0), ('eat', 0, 0), ('lie', 0, 0), ('sleep', 0, 0)]).save(f'{D}/gab_porcs.png')
    print('ok')


def porc_hero(variante='adulte', W=1024, H=768):
    """Porc « héros » : un animal debout, cap +u, plein cadre."""
    E, col, tach = {'adulte': (1.0, (226, 156, 150), False), 'truie': (1.18, (230, 168, 160), False), 'porcelet': (0.45, (238, 180, 172), False),
                    'duroc': (1.0, (170, 96, 62), False), 'pietrain': (1.0, (232, 214, 204), True)}[variante]
    kx = 330 / E if variante != 'porcelet' else 330 / 0.45 * 0.6
    c = cam_objet(kx * (1 if variante != 'truie' else 0.95), W, H); c.oy = H * 0.66
    return porc_cellule(c, 0, 0, 0.0, 0, 'stand', col, E=E, taches=tach)
