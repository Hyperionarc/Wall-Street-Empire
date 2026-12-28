#!/usr/bin/env python3
"""Bâtiments AAA du jeu (interrupteur ?batiments=aaa) : six types rendus en 3D réelle (Blender Cycles + OpenImageDenoise), projection EXACTE du jeu (gabarit blender_iso_gabarit.py :
ortho 60° / 0° / 45°, pente de dalle 0,500, case de 10 m, 28 px/m au sol à ppc 396), même emprise (1 case) et même ancrage (dalle = losange de la case) que les sprites remplacés.

  maison        maison individuelle de lotissement : enduit, toit à croupes en tuiles, lucarne, deux cheminées, volets, auvent, jardin
  rapport       petit immeuble de rapport en brique (4 étages) : encadrements de pierre, balconnets de fer, corniche, toit d'ardoise, cheminées
  haussmann     immeuble haussmannien en pierre de taille (R+5 + comble mansardé en zinc) : balcons filants, rez-de-chaussée à bossages, lucarnes, souches de cheminées
  boutique      boutique de quartier à vitrine, store banne rayé, enseigne drapeau sans texte, étal de fruits, logement à l'étage
  tour          tour de bureaux vitrée (mur-rideau, 12 niveaux), hall d'entrée avec marquise, couronnement technique et mât
  residence     résidence moderne (5 étages) : enduit blanc, dalles saillantes, loggias, garde-corps de verre, bardage bois, toiture-terrasse végétalisée avec panneaux solaires

Usage : python3 tools/factory_ai/blender_batiments_aaa.py --type maison --var a --ppc 396 --samples 96 --out /tmp/maison_a.png [--zone x0,y0,x1,y1] [--essai]
Aucune marque, aucun texte lisible. Tout est procédural (aucune texture image : aucune licence tierce).
"""
import math, os, sys, argparse, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import Bt, face_moins_y, face_plus_x, mur, boite_f, appui, encadrement, fenetre, fenetre_moderne, volets, garde_corps_fer, balcon_dalle, gouttiere, descente, cheminee, clim, parabole, \
    antenne_tv, lucarne, lucarne_f, arbre, buisson, sol_plat, parcelle, haie

CASE_M = 10.0


# ================================================================================================================================================================
# 1. MAISON INDIVIDUELLE
# ================================================================================================================================================================
def toit_croupe(B, M, mat_fy, mat_fx, xe0, xe1, ye0, ye1, ze, zr, rx0, rx1, ep=0.13):
    ym = (ye0 + ye1) / 2
    B.plaque_haut(mat_fy, M.bord_toit, [(xe0, ye0, ze), (xe1, ye0, ze), (rx1, ym, zr), (rx0, ym, zr)], ep)
    B.plaque_haut(mat_fy, M.bord_toit, [(xe0, ye1, ze), (xe1, ye1, ze), (rx1, ym, zr), (rx0, ym, zr)], ep)
    B.plaque_haut(mat_fx, M.bord_toit, [(xe0, ye0, ze), (xe0, ye1, ze), (rx0, ym, zr)], ep)
    B.plaque_haut(mat_fx, M.bord_toit, [(xe1, ye0, ze), (xe1, ye1, ze), (rx1, ym, zr)], ep)
    B.barre(M.faitage, (rx0, ym, zr + 0.06), (rx1, ym, zr + 0.06), 0.16)
    for (xa, ya, xb, yb) in ((xe0, ye0, rx0, ym), (xe1, ye0, rx1, ym), (xe0, ye1, rx0, ym), (xe1, ye1, rx1, ym)):   # arêtiers
        B.barre(M.faitage, (xa, ya, ze + 0.05), (xb, yb, zr + 0.05), 0.12)


def maison(B, M, rng, var='a'):
    P = {'a': dict(mur=((0.90, 0.82, 0.66), (0.86, 0.78, 0.62)), toit=((0.66, 0.27, 0.15), (0.55, 0.21, 0.12)), volet=(0.22, 0.35, 0.30)),
         'b': dict(mur=((0.80, 0.80, 0.76), (0.75, 0.75, 0.71)), toit=((0.17, 0.19, 0.23), (0.12, 0.14, 0.18)), volet=(0.48, 0.20, 0.17)),
         'c': dict(mur=((0.74, 0.60, 0.46), (0.70, 0.56, 0.43)), toit=((0.52, 0.22, 0.13), (0.45, 0.18, 0.10)), volet=(0.88, 0.86, 0.80))}[var]
    M.enduit = L.mat_enduit('enduit_maison', *P['mur'], salete=0.5)
    M.tuile_y = L.mat_tuiles('tuile_y', P['toit'][0], P['toit'][1], (0.12, 0.05, 0.03), 0.20, 0.17) if var != 'b' else L.mat_tuiles('ardoise_y', P['toit'][0], P['toit'][1], (0.04, 0.045, 0.06), 0.30, 0.22, jt=0.018, rug=0.5)
    M.tuile_x = L.mat_tuiles('tuile_x', P['toit'][0], P['toit'][1], (0.12, 0.05, 0.03), 0.20, 0.17, axe_x=True) if var != 'b' else L.mat_tuiles('ardoise_x', P['toit'][0], P['toit'][1], (0.04, 0.045, 0.06), 0.30, 0.22, True, 0.018, 0.5)
    M.bord_toit = L.mat_bois('rive', (0.20, 0.15, 0.11), (0.17, 0.12, 0.09), 0.6, 0.4, 0.01)
    M.faitage = C.mat_simple('faitage', tuple(x * 0.9 for x in P['toit'][0]), 0.6, bevel=0.012)
    M.volet = L.mat_bois('volet_m', P['volet'], tuple(x * 0.9 for x in P['volet']), 0.55, 0.6, 0.006); M.volet_c = L.mat_bois('volet_lames_m', tuple(x * 0.85 for x in P['volet']), tuple(x * 0.8 for x in P['volet']), 0.55, 0.6, 0.004)
    M.brique = L.mat_brique('brique_chem', ((0.52, 0.24, 0.16), (0.44, 0.19, 0.13)), (0.60, 0.57, 0.52))
    M.porte = L.mat_bois('porte', (0.16, 0.27, 0.40), (0.13, 0.23, 0.35), 0.45, 0.4, 0.008)
    M.enduit_c = M.enduit
    parcelle(B, M)
    x0, x1, y0, y1 = -3.7, 2.9, -2.0, 3.4; ze = 5.25; W = x1 - x0; D = y1 - y0
    # sol : pelouse devant et à droite, allée dallée, terrasse
    sol_plat(B, M.gazon, -4.05, 4.05, -4.05, y0 - 0.02, 0.01); sol_plat(B, M.gazon, x1, 4.05, y0 - 0.02, 4.05, 0.01)
    # corps : noyau en retrait de 0,34 m sur les faces visibles
    pr = 0.34
    B.cub(M.enduit, x0, x1 - pr, y0 + pr, y1, 0.0, ze)
    B.cub(M.enduit, x0, x1, y0 + pr * 0.5, y1, 0.0, 0.01, sans='z')
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    # ouvertures
    ouv_y = [(0.50, 1.55, 0.0, 2.15)] + [(2.35, 3.60, 0.90, 2.15), (4.50, 5.85, 0.90, 2.15)] + [(0.55, 1.65, 3.20, 4.55), (2.40, 3.60, 3.20, 4.55), (4.60, 5.85, 3.20, 4.55)]
    mur(B, Fy, M.enduit, M.enduit, 0, W, 0, ze, ouv_y, 0.30)
    ouv_x = [(0.9, 2.15, 0.90, 2.15), (3.15, 4.4, 0.90, 2.15), (1.2, 2.3, 3.20, 4.55), (3.3, 4.2, 3.35, 4.40)]
    mur(B, Fx, M.enduit, M.enduit, 0, D, 0, ze, ouv_x, 0.30)
    # soubassement en pierre
    for (a, b) in ((0, 0.50), (1.55, W)): boite_f(B, M.pierre, Fy, a, b, 0.0, 0.52, -0.035, 0.0)
    boite_f(B, M.pierre, Fx, 0, D, 0.0, 0.52, -0.035, 0.0)
    boite_f(B, M.pierre_l, Fy, 0, W, 0.52, 0.58, -0.05, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, 0.52, 0.58, -0.05, 0.0)
    # bandeau d'étage + chaînage d'angle
    boite_f(B, M.pierre_l, Fy, 0, W, 2.78, 2.9, -0.05, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, 2.78, 2.9, -0.05, 0.0)
    z = 0.58; k = 0
    while z < ze - 0.1:
        h = 0.42 if k % 2 == 0 else 0.30; lg = 0.55 if k % 2 == 0 else 0.35
        boite_f(B, M.pierre_l, Fy, W - lg, W, z, min(z + h, ze), -0.045, 0.0); boite_f(B, M.pierre_l, Fx, 0, 0.0 + (0.35 if k % 2 == 0 else 0.55), z, min(z + h, ze), -0.045, 0.0)
        z += h + 0.012; k += 1
    # fenêtres
    cadres = [M.cadre_b] * 6
    for i, (a, b, c, d) in enumerate(ouv_y):
        if i == 0: continue
        fenetre(B, M, Fy, a, b, c, d, 0.30, rng); appui(B, M, Fy, a, b, c)
        if var != 'b' or True: volets(B, M, Fy, a, b, c, d, rng, ouverts=True, lames=7, ferme=(rng.random() < 0.15))
    for i, (a, b, c, d) in enumerate(ouv_x):
        fenetre(B, M, Fx, a, b, c, d, 0.30, rng); appui(B, M, Fx, a, b, c)
        if i < 3: volets(B, M, Fx, a, b, c, d, rng, ouverts=True, lames=7)
    # porte d'entrée : vantail plein à panneaux + imposte vitrée, marches, auvent
    a, b, c, d = ouv_y[0]
    boite_f(B, M.porte, Fy, a + 0.02, b - 0.02, c, d - 0.42, 0.20, 0.27)
    for (ua, ub, za, zb) in ((a + 0.16, (a + b) / 2 - 0.05, 0.22, 0.95), ((a + b) / 2 + 0.05, b - 0.16, 0.22, 0.95), (a + 0.16, (a + b) / 2 - 0.05, 1.05, 1.62), ((a + b) / 2 + 0.05, b - 0.16, 1.05, 1.62)):
        boite_f(B, M.porte, Fy, ua, ub, za, zb, 0.16, 0.20)
    L.vitre(B, M, Fy, a + 0.04, b - 0.04, d - 0.40, d, 0.26, 'allumee' if var == 'a' else 'rideau', rng); boite_f(B, M.cadre_b, Fy, a, b, d - 0.43, d - 0.38, 0.14, 0.27)
    B.cyl(M.alu_c, *(Fy.p(b - 0.16, 1.05, -0.03)[0], Fy.p(0, 0, 0)[1] - 0.0), 1.0, 1.02, 0.02, 6, caps=True) if False else None
    for k in range(3):   # marches
        boite_f(B, M.pierre_l, Fy, a - 0.2 + 0.0 * k, b + 0.2, 0.0, 0.17 * (3 - k), -0.16 * (k + 1) - 0.05, 0.0)
    B.plaque_haut(M.zinc, M.bord_toit, [Fy.p(a - 0.28, d + 0.38, -0.78), Fy.p(b + 0.28, d + 0.38, -0.78), Fy.p(b + 0.28, d + 0.66, 0.0), Fy.p(a - 0.28, d + 0.66, 0.0)], 0.07)
    for u in (a - 0.2, b + 0.2): B.barre(M.fer, Fy.p(u, d + 0.4, -0.72), Fy.p(u, d + 0.05, 0.0), 0.04)
    B.sphere(M.alu_c, *Fy.p((a + b) / 2, d + 0.12, -0.15)[:2], d + 0.16, 0.07, 8)   # lanterne
    boite_f(B, M.fer, Fy, b + 0.25, b + 0.42, 1.0, 1.38, -0.14, 0.0)   # boîte aux lettres
    # toit
    xe0, xe1, ye0, ye1 = x0 - 0.55, x1 + 0.55, y0 - 0.55, y1 + 0.55
    zr = ze + (min(xe1 - xe0, ye1 - ye0) / 2) * 0.70; rcx = (xe0 + xe1) / 2; half = (xe1 - xe0) / 2 - (ye1 - ye0) / 2
    toit_croupe(B, M, M.tuile_y, M.tuile_x, xe0, xe1, ye0, ye1, ze, zr, rcx - half, rcx + half)
    # lucarne sur le versant avant (z de départ = z du versant au plan de la façade de lucarne)
    ym = (ye0 + ye1) / 2; pente = (zr - ze) / (ym - ye0); ylu = ye0 + 0.95
    lucarne(B, M, x0 + 1.55, ylu, ze + (ylu - ye0) * pente - 0.08, 1.35, 1.40, 1.6, toit=M.tuile_y if False else M.zinc, mur_mat=M.enduit, rng=rng, pente=0.62)
    # cheminées (souches de brique)
    zc = lambda y: ze + (y - ye0) * pente
    cheminee(B, M, rcx + half - 0.2, ym + 0.5, zr - 0.35, 1.95, 0.80, 0.55, 2)
    cheminee(B, M, x0 + 0.9, ym - 0.2 + 0.0, zc(ym - 0.2) - 0.25, 2.25, 0.62, 0.50, 1)
    # gouttières et descentes
    gouttiere(B, M, V((xe0 + 0.05, ye0 - 0.04, ze - 0.12)), V((xe1 - 0.05, ye0 - 0.04, ze - 0.12)), V((0, -1, 0)))
    gouttiere(B, M, V((xe1 + 0.04, ye0 + 0.05, ze - 0.12)), V((xe1 + 0.04, ye1 - 0.05, ze - 0.12)), V((1, 0, 0)))
    descente(B, M, x1 + 0.06, y0 - 0.03 + 0.0, 0.05, ze - 0.1); descente(B, M, x0 + 0.1, y0 - 0.09, 0.05, ze - 0.1)
    # équipements
    clim(B, M, x1 + 0.0, y0 + 4.0, 0.35 if False else 1.05, 'X'); parabole(B, M, x1 - 0.06, y0 + 4.9, 3.5)
    antenne_tv(B, M, rcx - half - 0.4, ym + 0.2, zr - 0.15, 1.5)
    # jardin : allée de dalles, haie, massifs, arbre, poubelles
    for k in range(6):
        yy = y0 - 0.25 - k * 0.30; B.cub(M.pierre_l, 0.55 + x0 - 0.12 + rng.uniform(-0.04, 0.04), 1.55 + x0 + 0.12, yy - 0.12, yy + 0.12, 0.0, 0.035)
    haie(B, M, x0, x0 + 0.45, -3.9, -3.55, 0.75); haie(B, M, x0 + 1.65, x1, -3.9, -3.55, 0.75)
    for (x, y, r, fl) in ((x0 + 2.6, y0 - 0.55, 0.42, [M.fleur_r, M.fleur_j]), (x0 + 4.85, y0 - 0.5, 0.45, [M.fleur_r, M.fleur_b]), (x0 + 0.1, y0 - 0.55, 0.5, [M.fleur_b, M.fleur_j]), (x1 + 0.5, y0 + 1.0, 0.42, [M.fleur_r])):
        buisson(B, M, x, y, r, rng, fl)
    arbre(B, M, -2.75, -3.45, 4.1, 1.35, rng); arbre(B, M, 3.55, 3.2, 3.2, 1.0, rng, 'conifere')
    B.cub(M.bac, x1 + 0.35, x1 + 0.78, y0 + 1.35, y0 + 1.80, 0.0, 0.95); B.cub(M.bac_c, x1 + 0.33, x1 + 0.80, y0 + 1.33, y0 + 1.82, 0.95, 1.03)
    return dict(h=10.0, tpl=None)


# ================================================================================================================================================================
# Utilitaires de toits à pans multiples
# ================================================================================================================================================================
def pans_rect(B, mat_y, mat_x, r0, r1, z0, z1, ep=0.1):
    """Quatre trapèzes entre deux rectangles (x0, x1, y0, y1) aux niveaux z0 (bas) et z1 (haut) : versants ±Y avec mat_y, versants ±X avec mat_x."""
    (xa, xb, ya, yb), (xc, xd, yc, yd) = r0, r1
    B.plaque_haut(mat_y, B_BORD[0], [(xa, ya, z0), (xb, ya, z0), (xd, yc, z1), (xc, yc, z1)], ep); B.plaque_haut(mat_y, B_BORD[0], [(xa, yb, z0), (xb, yb, z0), (xd, yd, z1), (xc, yd, z1)], ep)
    B.plaque_haut(mat_x, B_BORD[0], [(xa, ya, z0), (xa, yb, z0), (xc, yd, z1), (xc, yc, z1)], ep); B.plaque_haut(mat_x, B_BORD[0], [(xb, ya, z0), (xb, yb, z0), (xd, yd, z1), (xd, yc, z1)], ep)


B_BORD = [None]


def corniche(B, M, F, u0, u1, z, mat=None, dentils=True):
    """Corniche d'entablement à denticules sur une façade : bandeau, frise à denticules, doucine saillante, larmier."""
    mat = mat or M.pierre_l
    boite_f(B, mat, F, u0, u1, z, z + 0.16, -0.10, 0.0); boite_f(B, mat, F, u0, u1, z + 0.16, z + 0.50, -0.06, 0.0)
    if dentils:
        u = u0 + 0.1
        while u < u1 - 0.2:
            boite_f(B, mat, F, u, u + 0.13, z + 0.40, z + 0.55, -0.16, -0.05); u += 0.26
    boite_f(B, mat, F, u0, u1, z + 0.55, z + 0.70, -0.30, 0.0); boite_f(B, mat, F, u0, u1, z + 0.70, z + 0.86, -0.52, -0.10); boite_f(B, mat, F, u0, u1, z + 0.86, z + 0.98, -0.60, -0.2)


def chainage(B, M, F, u, z0, z1, mat, cote=1, h=0.45, lg=0.55, sail=0.04):
    k = 0; z = z0
    boite_f(B, mat, F, (u - lg if cote > 0 else u), (u if cote > 0 else u + lg), z0, z1, -sail * 0.4, 0.0)   # fût continu derrière les harpes : les joints entre pierres montrent de la pierre, jamais le vide (joints noirs)
    while z < z1 - 0.05:
        hh = h if k % 2 == 0 else h * 0.7; l_ = lg if k % 2 == 0 else lg * 0.6
        boite_f(B, mat, F, (u - l_ if cote > 0 else u), (u if cote > 0 else u + l_), z, min(z + hh, z1), -sail, 0.0); z += hh + 0.012; k += 1


# ================================================================================================================================================================
# 2. IMMEUBLE DE RAPPORT EN BRIQUE
# ================================================================================================================================================================
def rapport(B, M, rng, var='a'):
    P = {'a': dict(br=((0.40, 0.13, 0.08), (0.33, 0.10, 0.06)), jo=(0.62, 0.58, 0.50), ver=(0.10, 0.24, 0.17), ard=((0.12, 0.13, 0.17), (0.18, 0.19, 0.23))),
         'b': dict(br=((0.66, 0.54, 0.34), (0.58, 0.47, 0.29)), jo=(0.62, 0.58, 0.50), ver=(0.25, 0.09, 0.07), ard=((0.30, 0.20, 0.16), (0.37, 0.25, 0.19)))}[var]
    M.brique = L.mat_brique('brique_rapport', P['br'], P['jo'], salete=0.20)
    M.cadre_b = L.mat_bois('cadre_rapport', P['ver'] if var == 'a' else (0.88, 0.87, 0.82), tuple(x * 0.9 for x in (P['ver'] if var == 'a' else (0.88, 0.87, 0.82))), 0.45, 0.3, 0.008)
    M.ard_y = L.mat_tuiles('ardoise_r_y', P['ard'][0], P['ard'][1], (0.03, 0.035, 0.05), 0.30, 0.21, jt=0.016, rug=0.45)
    M.ard_x = L.mat_tuiles('ardoise_r_x', P['ard'][0], P['ard'][1], (0.03, 0.035, 0.05), 0.30, 0.21, True, 0.016, 0.45)
    M.bord_toit = M.zinc_m; B_BORD[0] = M.zinc_m
    M.porte = L.mat_bois('porte_r', P['ver'], tuple(x * 0.85 for x in P['ver']), 0.4, 0.5, 0.008)
    M.enduit_c = M.brique
    parcelle(B, M)
    x0, x1, y0, y1 = -3.9, 3.6, -3.45, 3.6; W = x1 - x0; D = y1 - y0; pr = 0.4
    fz = [1.30, 4.60, 7.70, 10.80]; zt = 14.0
    B.cub(M.brique, x0, x1 - pr, y0 + pr, y1, 0.0, zt)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    cu = [1.30, 3.75, 6.20]; wy = lambda c: (c - 0.62, c + 0.62)
    ouv = []; fen = []
    for li, z in enumerate(fz):
        for ci, c in enumerate(cu):
            if li == 0 and ci == 1: ouv.append((c - 0.58, c + 0.58, z, z + 2.45)); continue
            a, b = wy(c); sill = z + (0.95 if li == 0 else 0.85); top = z + (3.05 if li == 0 else 2.75); ouv.append((a, b, sill, top)); fen.append((a, b, sill, top, li, ci))
    sock = [(c - 0.5, c + 0.5, 0.25, 0.95) for c in (cu[0], cu[2])]   # soupiraux grillagés
    mur(B, Fy, M.brique, M.brique, 0, W, 1.15, zt, ouv, 0.34)
    mur(B, Fy, M.pierre, M.pierre, 0, W, 0.0, 1.15, sock, 0.2)
    for (a, b, c, d) in sock:
        L.vitre(B, M, Fy, a, b, c, d, 0.14, 'sombre', rng)
        for k in range(7): B.barre(M.fer, Fy.p(a + (b - a) * (k + 0.5) / 7, c, -0.05), Fy.p(a + (b - a) * (k + 0.5) / 7, d, -0.05), 0.025)
    cs = [(0.8, 2.0, True), (2.9, 4.0, True), (4.9, 6.0, True)]
    oux = []
    for li, z in enumerate(fz):
        for c in (1.2, 3.55, 5.9):
            oux.append((c - 0.6, c + 0.6, z + (0.95 if li == 0 else 0.85), z + (3.05 if li == 0 else 2.75)))
    mur(B, Fx, M.brique, M.brique, 0, D, 1.15, zt, oux, 0.34); mur(B, Fx, M.pierre, M.pierre, 0, D, 0.0, 1.15, [], 0.2)
    # bandeaux de pierre, chaînage, appuis, linteaux
    for z in (1.15,):
        boite_f(B, M.pierre_l, Fy, 0, W + 0.08, z - 0.10, z + 0.12, -0.08, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, z - 0.10, z + 0.12, -0.08, 0.0)
    for z in fz[1:]:
        boite_f(B, M.pierre_l, Fy, 0, W + 0.045, z - 0.25, z - 0.12, -0.04, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, z - 0.25, z - 0.12, -0.04, 0.0)
    chainage(B, M, Fy, W, 1.27, zt, M.pierre_l, 1); chainage(B, M, Fx, 0.0, 1.27, zt, M.pierre_l, -1)
    for (a, b, c, d, li, ci) in fen:
        fenetre(B, M, Fy, a, b, c, d, 0.36, rng, traverse=0.70); appui(B, M, Fy, a, b, c, 0.12, 0.08, 0.14)
        encadrement(B, M, Fy, a, b, c, d, 0.0 + 0.0, 0.0, M.pierre_l) if False else None
        boite_f(B, M.pierre_l, Fy, a - 0.12, b + 0.12, d, d + 0.22, -0.07, 0.0); boite_f(B, M.pierre_l, Fy, (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, d - 0.04, d + 0.30, -0.10, 0.0)
    for k, (c, z) in enumerate([(c, z) for z in fz for c in (1.2, 3.55, 5.9)]):
        a, b = c - 0.6, c + 0.6; sill = z + (0.95 if z == fz[0] else 0.85); top = z + (3.05 if z == fz[0] else 2.75)
        fenetre(B, M, Fx, a, b, sill, top, 0.36, rng, traverse=0.70); appui(B, M, Fx, a, b, sill, 0.12, 0.08, 0.14)
        boite_f(B, M.pierre_l, Fx, a - 0.12, b + 0.12, top, top + 0.22, -0.07, 0.0)
    # perron, porte, portique
    a, b, c, d = ouv[1]
    boite_f(B, M.porte, Fy, a, b, c, d - 0.5, 0.26, 0.33)
    for (ua, ub, za, zb) in ((a + 0.1, (a + b) / 2 - 0.04, c + 0.12, c + 0.9), ((a + b) / 2 + 0.04, b - 0.1, c + 0.12, c + 0.9), (a + 0.1, (a + b) / 2 - 0.04, c + 1.0, d - 0.65), ((a + b) / 2 + 0.04, b - 0.1, c + 1.0, d - 0.65)):
        boite_f(B, M.porte, Fy, ua, ub, za, zb, 0.2, 0.26)
    L.vitre(B, M, Fy, a + 0.05, b - 0.05, d - 0.48, d, 0.30, 'allumee', rng); boite_f(B, M.cadre_b, Fy, a, b, d - 0.5, d - 0.45, 0.2, 0.32)
    encadrement(B, M, Fy, a, b, c, d, 0.22, 0.14, M.pierre_l, 0.22, True)
    for k in range(4): boite_f(B, M.pierre_l, Fy, a - 0.35 - 0.0, b + 0.35, 0.0, 1.30 - 0.325 * k, -0.30 * (k + 1) - 0.05 + 0.0 * k, 0.0)
    for u in (a - 0.3, b + 0.3):
        B.barre(M.fer, Fy.p(u, 1.35, -0.28), Fy.p(u, 2.2, -0.28), 0.04); B.barre(M.fer, Fy.p(u, 2.2, -0.28), Fy.p(u, 1.0, -1.45), 0.04)
    B.barre(M.fer, Fy.p(a - 0.3, 2.2, -0.28), Fy.p(a - 0.3, 2.2, -1.2), 0.0001) if False else None
    boite_f(B, M.fer, Fy, b + 0.4, b + 0.52, 1.8, 2.2, -0.04, 0.0)
    # balcons : filant au 2e niveau devant les trois fenêtres du centre ; balconnets de fer aux autres étages
    z = fz[1]
    balcon_dalle(B, M, Fy, cu[1] - 1.1, cu[1] + 1.1, z + 0.1, 0.55, 0.14); garde_corps_fer(B, M, Fy, cu[1] - 1.1, cu[1] + 1.1, z + 0.1, 0.98, 0.5)
    for c in (cu[0], cu[2]): garde_corps_fer(B, M, Fy, c - 0.62, c + 0.62, fz[1] + 0.62, 0.9, 0.12, 0.13)
    for li in (2, 3):
        for c in cu: garde_corps_fer(B, M, Fy, c - 0.66, c + 0.66, fz[li] + 0.62, 0.8, 0.10, 0.14) if li == 2 else None
    # corniche, parapet, toit
    corniche(B, M, Fy, -0.3, W + 0.0, zt, None); corniche(B, M, Fx, 0, D + 0.3, zt, None)
    zp = zt + 0.98
    B.cub(M.brique, x0 - 0.02, x1 - pr - 0.0, y0 + pr - 0.0, y1, zt + 0.5, zp + 0.55, sans='zZ')
    for (xa, xb, ya, yb) in ((x0 - 0.5, x1 + 0.5, y0 - 0.5, y0 - 0.3), (x1 + 0.3, x1 + 0.5, y0 - 0.5, y1), (x0 - 0.5, x0 - 0.3, y0 - 0.5, y1), (x0 - 0.5, x1 + 0.5, y1 - 0.1, y1 + 0.1)):
        pass
    B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, y0 - 0.1, y1 + 0.1, zp + 0.55, zp + 0.7, sans='z')
    xe0, xe1, ye0, ye1 = x0 + 0.3, x1 - 0.6, y0 + 0.8, y1 - 0.3; ze = zp + 0.55; zr = ze + 2.3; ym = (ye0 + ye1) / 2; half = (xe1 - xe0) / 2 - (ye1 - ye0) / 2
    pans_rect(B, M.ard_y, M.ard_x, (xe0, xe1, ye0, ye1), (xe0 + 1.5, xe1 - 1.5, ym - 0.2, ym + 0.2), ze, zr)
    B.cub(M.zinc_m, xe0 + 1.5, xe1 - 1.5, ym - 0.2, ym + 0.2, zr, zr + 0.06)
    cheminee(B, M, x0 + 1.5, ym + 0.4, zr - 0.6, 2.2, 1.2, 0.6, 3); cheminee(B, M, x1 - 2.4, ym - 0.3, zr - 0.6, 2.0, 1.0, 0.6, 2); cheminee(B, M, 0.2, ye1 - 0.9, ze - 0.4, 2.0, 0.9, 0.55, 2)
    B.cub(M.alu_c, 0.4, 1.4, ym - 0.4, ym + 0.4, zr - 0.2, zr + 0.05)   # châssis de toit
    antenne_tv(B, M, 0.2, 0.2, zr, 1.6); parabole(B, M, xe1 - 0.4, y0 + 1.0, zp + 0.7 + 0.1)
    # descentes de fonte et équipements en façade
    descente(B, M, x0 + 0.14, y0 - 0.06, 0.05, zt - 0.2, 0.055); descente(B, M, x1 - pr + 0.16 + 0.34, y0 + pr * 0 - 0.06 + 0.0, 0.05, zt - 0.2, 0.055) if False else None
    descente(B, M, x1 + 0.07, y1 - 0.5, 0.05, zt - 0.2, 0.055)
    for (c, li) in ((cu[0], 3), (cu[2], 2)): clim(B, M, Fy.p(c + 0.95, fz[li] + 1.1, 0)[0], y0 - 0.02, fz[li] + 1.0, 'Y', 0.7, 0.5, 0.28)
    clim(B, M, x1, y0 + 4.5, fz[3] + 0.6, 'X', 0.8, 0.5, 0.28)
    parabole(B, M, x1 - 0.1, y0 + 2.4, fz[2] + 2.0); parabole(B, M, x0 + 3.95, y0 - 0.45, fz[1] + 0.9)
    # pied : grille de la cour, pots, jardinière, arbre d'alignement
    for k in range(22): B.barre(M.fer, (x0 + 0.1 + k * (W - 0.4) / 21, -3.88, 0.12), (x0 + 0.1 + k * (W - 0.4) / 21, -3.88, 1.05), 0.03)
    B.barre(M.fer, (x0 + 0.1, -3.88, 1.05), (x1 - 0.3, -3.88, 1.05), 0.05); B.barre(M.fer, (x0 + 0.1, -3.88, 0.2), (x1 - 0.3, -3.88, 0.2), 0.04)
    buisson(B, M, x0 + 0.6, y0 - 0.2, 0.42, rng, [M.fleur_r, M.fleur_j]); buisson(B, M, x1 - 0.9, y0 - 0.3, 0.38, rng, [M.fleur_b])
    arbre(B, M, 3.85, -2.2, 4.3, 0.55, rng, 'conifere') if False else None
    sol_plat(B, M.gazon, x1 + 0.05, 4.05, y0 + 1.0, 4.05, 0.01); buisson(B, M, 3.85, 2.5, 0.38, rng, [M.fleur_r]); arbre(B, M, 3.85, -1.0, 3.0, 0.6, rng, 'conifere')
    B.cub(M.bac, 3.7, 4.0, 1.2, 1.6, 0.0, 0.9)
    return dict()


# ================================================================================================================================================================
# 3. IMMEUBLE HAUSSMANNIEN
# ================================================================================================================================================================
def haussmann(B, M, rng, var='a'):
    P = {'a': dict(p1=(0.84, 0.78, 0.65), p2=(0.79, 0.73, 0.60)), 'b': dict(p1=(0.80, 0.68, 0.50), p2=(0.74, 0.62, 0.45))}[var]
    M.pierre = L.mat_pierre2('pierre_hauss', P['p1'], P['p2'], tuple(x * 0.62 for x in P['p1']), 0.56, 1.15, 0.018, 0.78, 0.8, False, 0.22, 0.014, 0.7, 0.07)
    M.bossage = L.mat_pierre2('bossage_hauss', tuple(x * 0.97 for x in P['p1']), tuple(x * 0.92 for x in P['p2']), tuple(x * 0.35 for x in P['p1']), 0.62, 1.5, 0.075, 0.8, 1.0, True, 0.3, 0.02, 0.8, 0.08, plinthe=0.6)
    M.pierre_l = L.mat_pierre2('pierre_lisse_h', tuple(x * 1.03 for x in P['p1']), tuple(x * 1.0 for x in P['p2']), tuple(x * 0.7 for x in P['p1']), 1.8, 3.0, 0.012, 0.7, 0.3, False, 0.12, 0.02, 0.5, 0.05)
    M.zinc = L.mat_zinc_joint('zinc_h', (0.20, 0.23, 0.27), 0.62); M.zinc_x = L.mat_zinc_joint('zinc_hx', (0.20, 0.23, 0.27), 0.62, True)
    M.bord_toit = M.zinc_m; B_BORD[0] = M.zinc_m
    M.cadre_b = L.mat_bois('cadre_hauss', (0.12, 0.17, 0.14), (0.10, 0.15, 0.12), 0.4, 0.3, 0.008) if var == 'a' else L.mat_bois('cadre_hauss_b', (0.86, 0.85, 0.80), (0.80, 0.79, 0.74), 0.45, 0.3, 0.008)
    M.porte = L.mat_bois('porte_cochere', (0.10, 0.15, 0.13), (0.08, 0.12, 0.10), 0.4, 0.5, 0.01); M.brique = L.mat_brique('brique_souche', ((0.48, 0.20, 0.13), (0.40, 0.16, 0.10)), (0.62, 0.58, 0.5))
    M.enduit_c = M.pierre
    parcelle(B, M)
    x0, x1, y0, y1 = -4.4, 4.2, -3.9, 3.1; W = x1 - x0; D = y1 - y0; pr = 0.4
    fz = [4.45, 7.90, 11.05]; zt = 14.2
    B.cub(M.pierre, x0, x1 - pr, y0 + pr, y1, 0.0, zt)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    cy_ = [0.86 + 1.72 * i for i in range(5)]; cx_ = [0.875 + 1.75 * i for i in range(4)]
    def ouvertures(F, cs, rdc_porte=None):
        o = []
        for li, z in enumerate(fz):
            for c in cs: o.append((c - 0.58, c + 0.58, z + 0.10, z + 2.85 - (0.15 if li >= 2 else 0.0)))
        return o
    ouv_y = ouvertures(Fy, cy_); ouv_x = ouvertures(Fx, cx_)
    rdc_y = [(c - 0.55, c + 0.55, 0.85, 3.35) for c in (cy_[0], cy_[1], cy_[3], cy_[4])] + [(cy_[2] - 0.85, cy_[2] + 0.85, 0.0, 3.55)]
    rdc_x = [(c - 0.55, c + 0.55, 0.85, 3.35) for c in cx_]
    mur(B, Fy, M.pierre, M.pierre, 0, W, fz[0] - 0.25, zt, ouv_y, 0.40); mur(B, Fy, M.bossage, M.bossage, 0, W, 0.0, fz[0] - 0.25, rdc_y, 0.4)
    mur(B, Fx, M.pierre, M.pierre, 0, D, fz[0] - 0.25, zt, ouv_x, 0.40); mur(B, Fx, M.bossage, M.bossage, 0, D, 0.0, fz[0] - 0.25, rdc_x, 0.4)
    # bandeaux, chaînes d'angle, encadrements
    for z, e in ((fz[0] - 0.25, 0.3), (fz[1] - 0.22, 0.12), (fz[2] - 0.22, 0.12), (fz[2] - 0.22, 0.3)):
        boite_f(B, M.pierre_l, Fy, -0.05, W + 0.05, z, z + e, -0.10, 0.0); boite_f(B, M.pierre_l, Fx, -0.05, D, z, z + e, -0.10, 0.0)
    for (F, ou, lis) in ((Fy, ouv_y, 0), (Fx, ouv_x, 1)):
        for k, (a, b, c, d) in enumerate(ou):
            li = k // (5 if lis == 0 else 4)
            fenetre(B, M, F, a, b, c, d, 0.40, rng, traverse=0.8, croisillons=1); 
            boite_f(B, M.pierre_l, F, a - 0.18, a, c - 0.05, d + 0.20, -0.07, 0.0); boite_f(B, M.pierre_l, F, b, b + 0.18, c - 0.05, d + 0.20, -0.07, 0.0)
            boite_f(B, M.pierre_l, F, a - 0.18, b + 0.18, d, d + 0.22 + (0.1 if li == 0 else 0.0), -0.09, 0.0)
            boite_f(B, M.pierre_l, F, (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, d - 0.06, d + 0.32 + (0.1 if li == 0 else 0.0), -0.12, 0.0)
            if li in (0, 2): boite_f(B, M.pierre_l, F, (a + b) / 2 - 0.2, (a + b) / 2 + 0.2, d + 0.22, d + 0.50, -0.07, -0.0)
            if li == 1: boite_f(B, M.pierre_l, F, a - 0.2, b + 0.2, d + 0.22, d + 0.32, -0.12, 0.0)
    for (F, ou) in ((Fy, rdc_y), (Fx, rdc_x)):
        for k, (a, b, c, d) in enumerate(ou):
            if c < 0.5:   # porte cochère
                boite_f(B, M.porte, F, a, b, c, d - 0.7, 0.30, 0.37)
                for (ua, ub, za, zb) in ((a + 0.12, (a + b) / 2 - 0.05, 0.25, 1.55), ((a + b) / 2 + 0.05, b - 0.12, 0.25, 1.55), (a + 0.12, (a + b) / 2 - 0.05, 1.65, d - 0.9), ((a + b) / 2 + 0.05, b - 0.12, 1.65, d - 0.9)):
                    boite_f(B, M.porte, F, ua, ub, za, zb, 0.26, 0.30)
                for k2 in range(7): B.barre(M.fer, F.p(a + 0.1 + k2 * (b - a - 0.2) / 6, d - 0.66, 0.2), F.p(a + 0.1 + k2 * (b - a - 0.2) / 6, d - 0.05, 0.2), 0.03)
                L.vitre(B, M, F, a + 0.05, b - 0.05, d - 0.7, d - 0.04, 0.34, 'sombre', rng)
            else:
                fenetre(B, M, F, a, b, c, d, 0.42, rng, traverse=0.0, croisillons=1); 
                for k2 in range(6): B.barre(M.fer, F.p(a + 0.07 + k2 * (b - a - 0.14) / 5, c, -0.06), F.p(a + 0.07 + k2 * (b - a - 0.14) / 5, d - 0.3, -0.06), 0.028)
                B.barre(M.fer, F.p(a, d - 0.3, -0.06), F.p(b, d - 0.3, -0.06), 0.04); appui(B, M, F, a, b, c, 0.12, 0.09, 0.12)
            boite_f(B, M.pierre_l, F, a - 0.14, b + 0.14, d, d + 0.3, -0.07, 0.0); boite_f(B, M.pierre_l, F, (a + b) / 2 - 0.12, (a + b) / 2 + 0.12, d - 0.08, d + 0.30, -0.12, 0.0)
    boite_f(B, M.pierre_l, Fy, cy_[2] - 1.15, cy_[2] - 0.85, 0.0, 3.75, -0.14, 0.0); boite_f(B, M.pierre_l, Fy, cy_[2] + 0.85, cy_[2] + 1.15, 0.0, 3.75, -0.14, 0.0)
    # chaînes d'angle
    chainage(B, M, Fy, W, 0.0, fz[0] - 0.25, M.pierre_l, 1, 0.62, 0.8, 0.05); chainage(B, M, Fy, W, fz[0] + 0.05, zt, M.pierre_l, 1, 0.55, 0.75)
    # balcons filants (niveaux 1 et 4) sur les deux façades, retour d'angle ; balconnets aux niveaux 2 et 3
    for zi in (0, 2):
        z = fz[zi]
        balcon_dalle(B, M, Fy, -0.0, W, z + 0.05, 0.85, 0.15); garde_corps_fer(B, M, Fy, -0.0, W, z + 0.05, 1.0, 0.82, 0.17)
        balcon_dalle(B, M, Fx, -0.85, D, z + 0.05, 0.85, 0.15, consoles=False); garde_corps_fer(B, M, Fx, -0.85, D, z + 0.05, 1.0, 0.82, 0.17)
    for zi in (1,):
        for c in cy_: garde_corps_fer(B, M, Fy, c - 0.66, c + 0.66, fz[zi] + 0.10, 0.95, 0.16, 0.14); boite_f(B, M.pierre_l, Fy, c - 0.7, c + 0.7, fz[zi] + 0.02, fz[zi] + 0.10, -0.2, 0.0)
        for c in cx_: garde_corps_fer(B, M, Fx, c - 0.66, c + 0.66, fz[zi] + 0.10, 0.95, 0.16, 0.14); boite_f(B, M.pierre_l, Fx, c - 0.7, c + 0.7, fz[zi] + 0.02, fz[zi] + 0.10, -0.2, 0.0)
    # pots fleuris au premier balcon
    for k in range(4):
        px = x0 + 1.2 + k * 2.1; B.frustum(M.poterie, px, y0 - 0.75, fz[0] + 0.20, fz[0] + 0.55, 0.15, 0.2, 9); buisson(B, M, px, y0 - 0.75, 0.22, rng, [M.fleur_r, M.fleur_j], h=0.55) if False else B.sphere(M.feuille, px, y0 - 0.75, fz[0] + 0.62, 0.22, 7, 1, 1, 0.8)
    # corniche
    corniche(B, M, Fy, -0.4, W + 0.9, zt, None); corniche(B, M, Fx, -0.9, D + 0.4, zt, None)
    # mansarde : brisis (pente forte) puis terrasson
    ze = zt + 1.0; xe0, xe1, ye0, ye1 = x0 + 0.0, x1 - 0.0, y0 + 0.0, y1 + 0.0
    r0 = (xe0, xe1, ye0, ye1); r1 = (xe0 + 1.35, xe1 - 1.35, ye0 + 1.45, ye1 - 1.45); r2 = (xe0 + 3.0, xe1 - 3.0, ye0 + 2.7, ye1 - 2.7)
    z1 = ze + 3.6; z2 = z1 + 0.85
    pans_rect(B, M.zinc, M.zinc_x, r0, r1, ze, z1, 0.1); pans_rect(B, M.zinc, M.zinc_x, r1, r2, z1, z2, 0.1)
    sol_plat(B, M.zinc, r2[0], r2[1], r2[2], r2[3], z2 + 0.0)
    for (u0_, u1_, F_) in ((r0[0], r0[1], 'y'), ):
        pass
    # lucarnes : face avant (3) et face droite (2)
    kf = (z1 - ze) / 1.45
    for c in (cy_[1], cy_[2], cy_[3]):
        yb = ye0 + 0.55; zb = ze + (yb - ye0) * kf + 0.05
        Fl = face_moins_y(yb, x0); lucarne_f(B, M, Fl, c, 1.25, zb, 1.55, 1.15, M.zinc, M.pierre, rng, 0.62, M.pierre)
    kx = (z1 - ze) / 1.35
    for c in (cx_[1], cx_[2]):
        xb = xe1 - 0.55; zb = ze + 0.55 * kx + 0.05
        Fl = face_plus_x(xb, y0); lucarne_f(B, M, Fl, c, 1.25, zb, 1.55, 1.1, M.zinc, M.pierre, rng, 0.62, M.pierre)
    # souches de cheminée
    for (cx, cy, w, d_, p) in ((-2.4, 0.6, 1.5, 0.6, 5), (0.2, 0.9, 1.5, 0.6, 5), (2.4, 0.3, 1.3, 0.6, 4)):
        cheminee(B, M, cx, cy, z2 - 0.3, 2.6, w, d_, p, M.brique)
    antenne_tv(B, M, -0.6, -0.2, z2, 2.0); parabole(B, M, x1 - 0.5, y0 + 1.5, fz[2] + 0.95)
    for (cc, zz) in ((x0 + 0.12, 0.0),): descente(B, M, x0 + 0.1, y0 - 0.09, 0.05, ze - 1.0, 0.06) if False else None
    # trottoir / pied : lampadaire de fonte, arbre
    B.cyl(M.fer, x0 + 0.6, -4.5, 0.12, 3.2, 0.05, 8); B.sphere(M.alu_c, x0 + 0.6, -4.5, 3.45, 0.22, 8, 1, 1, 1.2); B.cyl(M.fer, x0 + 0.6, -4.5, 0.12, 0.8, 0.11, 8)
    buisson(B, M, x1 + 0.6, y0 + 0.5, 0.35, rng, [M.fleur_r]); arbre(B, M, 4.6, -4.5, 4.8, 1.2, rng) if False else None
    B.cub(M.bac, 4.0 - 0.1, 4.3 - 0.1 + 0.0, -3.9, -3.55, 0.12, 1.0) if False else None
    return dict()


# ================================================================================================================================================================
# 4. BOUTIQUE DE QUARTIER
# ================================================================================================================================================================
def boutique(B, M, rng, var='a'):
    P = {'a': dict(mur=((0.90, 0.76, 0.52), (0.86, 0.72, 0.49)), dev=(0.09, 0.27, 0.19), toile=((0.78, 0.12, 0.10), (0.93, 0.89, 0.80)), toit=((0.60, 0.25, 0.14), (0.52, 0.20, 0.11))),
         'b': dict(mur=((0.88, 0.86, 0.80), (0.84, 0.82, 0.76)), dev=(0.08, 0.16, 0.32), toile=((0.12, 0.28, 0.58), (0.93, 0.89, 0.80)), toit=((0.17, 0.19, 0.23), (0.12, 0.14, 0.18)))}[var]
    M.enduit = L.mat_enduit('enduit_boutique', *P['mur'], salete=0.5); M.enduit_c = M.enduit
    M.devanture = L.mat_bois('devanture', P['dev'], tuple(x * 0.85 for x in P['dev']), 0.35, 0.5, 0.01)
    M.devanture_c = L.mat_bois('devanture_cl', tuple(min(1, x * 1.9) for x in P['dev']), tuple(min(1, x * 1.7) for x in P['dev']), 0.4, 0.5, 0.01)
    M.dore = C.mat_metal('dore', (0.85, 0.62, 0.20), 0.3, bruit=0.1, bevel=0.004)
    M.toile = L.mat_toile('toile_store', P['toile'][0], P['toile'][1], 0.42)
    M.tuile_y = L.mat_tuiles('tuile_b_y', P['toit'][0], P['toit'][1], (0.12, 0.05, 0.03), 0.20, 0.17) if var == 'a' else L.mat_tuiles('ardoise_b_y', P['toit'][0], P['toit'][1], (0.04, 0.045, 0.06), 0.30, 0.22, jt=0.018, rug=0.5)
    M.bord_toit = L.mat_bois('rive_b', (0.20, 0.15, 0.11), (0.17, 0.12, 0.09), 0.6, 0.4, 0.01); B_BORD[0] = M.bord_toit
    M.faitage = C.mat_simple('faitage_b', tuple(x * 0.9 for x in P['toit'][0]), 0.6, bevel=0.012)
    M.volet = L.mat_bois('volet_b', P['dev'], tuple(x * 0.9 for x in P['dev']), 0.5, 0.6, 0.006); M.volet_c = L.mat_bois('volet_bl', tuple(x * 0.8 for x in P['dev']), tuple(x * 0.75 for x in P['dev']), 0.5, 0.6, 0.004)
    M.brique = L.mat_brique('brique_chem_b', ((0.50, 0.23, 0.15), (0.42, 0.19, 0.12)), (0.60, 0.57, 0.52))
    M.caisse = L.mat_bois('caisse', (0.62, 0.45, 0.27), (0.55, 0.39, 0.22), 0.7, 1.2, 0.01)
    M.pomme = C.mat_simple('pomme', (0.62, 0.06, 0.05), 0.35, bevel=0); M.orange = C.mat_simple('orange', (0.9, 0.42, 0.04), 0.4, bevel=0); M.salade = C.mat_simple('salade', (0.25, 0.5, 0.1), 0.6, bevel=0); M.citron = C.mat_simple('citron', (0.9, 0.78, 0.1), 0.4, bevel=0)
    M.ardoise_c = C.mat_simple('craie_vert', (0.10, 0.15, 0.12), 0.9, bevel=0)
    M.plaque = C.mat_simple('plaque_enseigne', tuple(min(1, x * 1.4) for x in P['dev']), 0.4, 0.0, bevel=0.004); M.plaque_c = C.mat_simple('plaque_creme', (0.93, 0.88, 0.74), 0.5, bevel=0.004)
    parcelle(B, M)
    x0, x1, y0, y1 = -3.7, 3.5, -3.5, 3.0; W = x1 - x0; D = y1 - y0; ze = 6.85; pr = 0.36
    B.cub(M.enduit, x0, x1 - pr, y0 + pr, y1, 0.0, ze)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    # étage : trois fenêtres avec volets et jardinières
    oy = [(c - 0.55, c + 0.55, 4.45, 6.10) for c in (1.2, 3.6, 6.0)]
    mur(B, Fy, M.enduit, M.enduit, 0, W, 3.75, ze, oy, 0.30)
    for (a, b, c, d) in oy:
        fenetre(B, M, Fy, a, b, c, d, 0.30, rng); appui(B, M, Fy, a, b, c); volets(B, M, Fy, a, b, c, d, rng, lames=7)
        boite_f(B, M.caisse, Fy, a - 0.05, b + 0.05, c - 0.32, c - 0.07, -0.24, -0.02)
        for k in range(9): B.sphere(M.feuille if k % 2 else M.feuille_c, *Fy.p(a + 0.1 + k * (b - a - 0.2) / 8, c - 0.0, -0.13)[:2], c - 0.02 + rng.uniform(0, 0.08), 0.1, 6)
        for k in range(7): B.sphere([M.fleur_r, M.fleur_j, M.fleur_b][k % 3], *Fy.p(a + 0.1 + k * (b - a - 0.2) / 6 + 0.04, c, -0.14)[:2], c + 0.09 + rng.uniform(0, 0.07), 0.055, 5)
    ox = [(1.0, 2.5, 0.85, 2.5), (3.9, 5.0, 0.85, 2.5), (1.0, 2.1, 4.45, 6.10), (3.9, 5.0, 4.45, 6.10)]
    mur(B, Fx, M.enduit, M.enduit, 0, D, 0.0, ze, ox, 0.30)
    for i, (a, b, c, d) in enumerate(ox):
        fenetre(B, M, Fx, a, b, c, d, 0.30, rng, variante='allumee' if i == 0 else None); appui(B, M, Fx, a, b, c)
        if i >= 1: volets(B, M, Fx, a, b, c, d, rng, lames=7)
    # pignon latéral (+X) : triangle sous le toit avec œil-de-bœuf
    ym = (y0 + y1) / 2; zr = ze + (D / 2 + 0.5) * 0.62
    B.qo(M.enduit, [Fx.p(0, ze), Fx.p(D, ze), Fx.p(D / 2, zr - 0.1)], Fx.n)
    boite_f(B, M.pierre_l, Fx, 0, D, 3.75, 3.9, -0.07, 0.0); boite_f(B, M.pierre_l, Fy, 0, W, 3.6, 3.78, -0.08, 0.0)
    # devanture : plan de fond en retrait, soubassement à panneaux, pilastres, vitrine à meneaux, porte vitrée, bandeau d'enseigne
    G = 0.40
    B.qo(M.v_sombre, [Fy.p(0, 0, G), Fy.p(W, 0, G), Fy.p(W, 3.7, G), Fy.p(0, 3.7, G)], Fy.n)
    boite_f(B, M.devanture, Fy, 0.0, W, 0.0, 0.82, -0.06, 0.0)
    for k, (a, b) in enumerate(((0.45, 1.25), (1.35, 2.15), (2.25, 3.05), (3.15, 3.95), (4.0, 4.45), (5.0, 5.9), (6.4, 6.85))):
        boite_f(B, M.devanture_c, Fy, a + 0.0, b, 0.14, 0.68, -0.085, -0.06)
    for (a, b) in ((0.0, 0.42), (4.5, 4.85), (5.95, 6.35), (6.85, W)):
        boite_f(B, M.devanture, Fy, a, b, 0.0, 3.0, -0.15, 0.10); boite_f(B, M.devanture_c, Fy, a - 0.04, b + 0.04, 2.85, 3.0, -0.18, 0.1); boite_f(B, M.devanture_c, Fy, a - 0.04, b + 0.04, 0.0, 0.14, -0.17, 0.1)
    vit = [(0.42, 4.5, 0.82, 2.85), (6.35, 6.85, 0.82, 2.85)]
    for (a, b, c, d) in vit:
        L.vitre(B, M, Fy, a, b, c, d, 0.30, 'allumee', rng)
        boite_f(B, M.devanture, Fy, a, b, c - 0.03, c + 0.06, -0.10, 0.28); boite_f(B, M.devanture, Fy, a, b, d - 0.06, d, -0.10, 0.28)
        n = max(1, int((b - a) / 1.0))
        for k in range(1, n + 1): u = a + (b - a) * k / (n + 1) if k < n + 1 else b; boite_f(B, M.devanture, Fy, u - 0.04, u + 0.04, c, d, -0.09, 0.28)
        boite_f(B, M.devanture, Fy, a, b, 2.35, 2.43, -0.09, 0.28)
    # étagères visibles derrière la vitrine : rayonnages avec bocaux colorés
    for k in range(4):
        zz = 1.05 + k * 0.42
        B.cub(M.caisse, *(Fy.p(0.5, 0, 0.55)[0], Fy.p(4.4, 0, 0.55)[0]), y0 + 0.55, y0 + 0.75, zz, zz + 0.03) if False else None
    # porte vitrée
    a, b = 5.0, 5.9
    boite_f(B, M.devanture, Fy, a, b, 0.0, 2.85, 0.10, 0.18); L.vitre(B, M, Fy, a + 0.12, b - 0.12, 0.85, 2.65, 0.08, 'allumee', rng)
    for (ua, ub, za, zb) in ((a + 0.12, b - 0.12, 0.0, 0.85),): boite_f(B, M.devanture_c, Fy, ua, ub, 0.1, 0.78, 0.03, 0.10)
    boite_f(B, M.devanture, Fy, a + 0.12, b - 0.12, 2.6, 2.7, 0.05, 0.12); B.barre(M.dore, Fy.p(b - 0.2, 1.0, 0.0), Fy.p(b - 0.2, 1.5, 0.0), 0.03)
    for k in range(2): boite_f(B, M.pierre_l, Fy, a - 0.3, b + 0.3, 0.0, 0.15 * (2 - k), -0.2 * (k + 1) - 0.1, 0.0)
    # bandeau d'enseigne : caisson vert, cadre doré, médaillon (aucun texte)
    boite_f(B, M.devanture, Fy, -0.1, W + 0.1, 3.02, 3.62, -0.22, 0.10)
    boite_f(B, M.dore, Fy, 0.1, W - 0.1, 3.08, 3.12, -0.235, -0.215); boite_f(B, M.dore, Fy, 0.1, W - 0.1, 3.52, 3.56, -0.235, -0.215)
    boite_f(B, M.dore, Fy, 0.1, 0.14, 3.08, 3.56, -0.235, -0.215); boite_f(B, M.dore, Fy, W - 0.14, W - 0.1, 3.08, 3.56, -0.235, -0.215)
    boite_f(B, M.plaque_c, Fy, W / 2 - 1.2, W / 2 + 1.2, 3.17, 3.47, -0.245, -0.22)
    for k in range(5): B.sphere(M.dore, *Fy.p(W / 2 - 0.8 + k * 0.4, 3.32, -0.27)[:2], 3.32, 0.06, 6)
    boite_f(B, M.devanture_c, Fy, -0.14, W + 0.14, 3.62, 3.74, -0.3, 0.0)
    # store banne : toile rayée, volant, bras ; semi-déployé au-dessus de la vitrine
    uA, uB = 0.2, 4.75; zA, zB, sa = 2.98, 2.30, 1.35
    B.plaque_haut(M.toile, M.toile, [Fy.p(uA, zA, -0.22), Fy.p(uB, zA, -0.22), Fy.p(uB, zB, -sa), Fy.p(uA, zB, -sa)], 0.012)
    B.qo(M.toile, [Fy.p(uA, zB, -sa), Fy.p(uB, zB, -sa), Fy.p(uB, zB - 0.30, -sa), Fy.p(uA, zB - 0.30, -sa)], Fy.n)
    for (u0, u1) in ((uA, uA), (uB, uB)): B.barre(M.fer, Fy.p(u0, zA - 0.03, -0.2), Fy.p(u0, zB - 0.0, -sa + 0.02), 0.025)
    B.barre(M.fer, Fy.p(uA, zB + 0.0, -sa), Fy.p(uB, zB + 0.0, -sa), 0.03)
    # enseigne drapeau : potence en fer forgé + disque peint (aucune lettre)
    ux = W - 0.12; zs = 3.95; sx = Fx.p(0, 0, 0)[0]
    B.barre(M.fer, (x1 - 0.0 + 0.0 - W + W - 0.0, y0 - 0.2, zs), (x1 - 0.0, y0 - 0.2, zs), 0.0001) if False else None
    px, py = x1 - 0.14, y0 - 0.35; B.barre(M.fer, (px, y0 - 0.0, zs), (px, y0 - 1.05, zs), 0.045); B.barre(M.fer, (px, y0 - 0.9, zs), (px, y0 - 0.9, zs + 0.45), 0.03)
    disc = [(0.42 * math.cos(2 * math.pi * i / 28), 0.42 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    B.extrude(M.dore, disc, (px - 0.035, y0 - 0.9, zs - 0.12), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, 0.07); disc2 = [(0.36 * math.cos(2 * math.pi * i / 28), 0.36 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    B.extrude(M.plaque, disc2, (px - 0.04, y0 - 0.9, zs - 0.12), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, 0.08); B.extrude(M.plaque_c, [(0.2 * math.cos(2 * math.pi * i / 20), 0.2 * math.sin(2 * math.pi * i / 20)) for i in range(20)], (px - 0.045, y0 - 0.9, zs - 0.12), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, 0.09)
    # toit à deux pans, faîtage selon X
    xe0, xe1, ye0, ye1 = x0 - 0.45, x1 + 0.45, y0 - 0.55, y1 + 0.5
    B.plaque_haut(M.tuile_y, M.bord_toit, [(xe0, ye0, ze), (xe1, ye0, ze), (xe1, ym, zr), (xe0, ym, zr)], 0.13); B.plaque_haut(M.tuile_y, M.bord_toit, [(xe0, ye1, ze), (xe1, ye1, ze), (xe1, ym, zr), (xe0, ym, zr)], 0.13)
    B.barre(M.faitage, (xe0, ym, zr + 0.06), (xe1, ym, zr + 0.06), 0.18)
    cheminee(B, M, x0 + 1.4, ym + 0.6, zr - 0.9, 1.9, 0.7, 0.55, 2); cheminee(B, M, x1 - 1.0, ym - 0.5, zr - 0.8, 1.7, 0.6, 0.5, 1)
    gouttiere(B, M, V((xe0 + 0.05, ye0 - 0.04, ze - 0.14)), V((xe1 - 0.05, ye0 - 0.04, ze - 0.14)), V((0, -1, 0))); descente(B, M, x0 + 0.1, y0 - 0.12, 0.05, ze - 0.12)
    descente(B, M, x1 + 0.08, y1 - 0.4, 0.05, ze - 0.12)
    gouttiere(B, M, V((xe1 + 0.04, ye0 + 0.05, ze - 0.14)), V((xe1 + 0.04, ye1 - 0.05, ze - 0.14)), V((1, 0, 0))) if False else None
    antenne_tv(B, M, x1 - 2.2, ym + 0.1, zr + 0.05, 1.3); clim(B, M, x1, y0 + 3.4, 1.1, 'X', 0.8, 0.5, 0.3)
    # étal de fruits et légumes sur le trottoir ; tableau noir ; bacs fleuris
    for (sx0, mats) in ((x0 + 0.1, [M.pomme, M.orange]), (x0 + 1.55, [M.salade, M.citron])):
        B.cub(M.caisse, sx0, sx0 + 1.3, -4.5, -3.8, 0.65, 0.70, sans='z')
        for k in (0.05, 1.18): B.cub(M.caisse, sx0 + k, sx0 + k + 0.07, -4.48, -3.82, 0.0, 0.65)
        for r in range(3):
            xx = sx0 + 0.18 + r * 0.45; B.cub(M.caisse, xx - 0.19, xx + 0.19, -4.42, -3.88, 0.70, 0.88, sans='Z')
            for q in range(7): B.sphere(mats[(r + q) % 2], xx - 0.12 + (q % 3) * 0.12, -4.3 + (q // 3) * 0.15, 0.90 + rng.uniform(0, 0.04), 0.075, 6)
    B.plaque_haut(M.ardoise_c, M.caisse, [(3.2, -4.45, 0.95), (3.85, -4.45, 0.95), (3.85, -4.3, 0.0), (3.2, -4.3, 0.0)], 0.03) if False else None
    for k in range(2): B.cub(M.caisse, 3.15 + k * 0.6, 3.2 + k * 0.6 + 0.02, -4.35, -4.2, 0.0, 0.9)
    B.cub(M.ardoise_c, 3.2, 3.8, -4.34, -4.3, 0.18, 0.84, sans='')
    for (px_, c_) in ((x1 - 0.1, [M.fleur_r, M.fleur_j]), (x0 + 3.55, [M.fleur_b, M.fleur_r])):
        B.frustum(M.poterie, px_ - 0.0, -3.85, 0.0, 0.45, 0.24, 0.30, 10); buisson(B, M, px_, -3.85, 0.35, rng, c_, h=0.8)
    arbre(B, M, 3.8, 2.3, 3.6, 1.0, rng)
    return dict()


# ================================================================================================================================================================
# 5. TOUR DE BUREAUX VITRÉE
# ================================================================================================================================================================
def tour(B, M, rng, var='a'):
    P = {'a': dict(verre=(0.030, 0.075, 0.105), pierre=(0.30, 0.29, 0.28), accent=(0.78, 0.80, 0.82)), 'b': dict(verre=(0.045, 0.075, 0.060), pierre=(0.42, 0.34, 0.27), accent=(0.55, 0.45, 0.32))}[var]
    M.vf = L.mat_verre_facade('verre_facade', P['verre']); M.vf2 = L.mat_verre_facade('verre_facade2', tuple(x * 1.35 for x in P['verre']))
    M.alu_t = C.mat_metal('alu_meneau', P['accent'], 0.34, bruit=0.1, bevel=0.006)
    M.alle = L.mat_pierre2('allege', (0.14, 0.15, 0.16), (0.12, 0.13, 0.14), (0.07, 0.07, 0.08), 1.5, 0.75, 0.012, 0.45, 0.3, False, 0.08, 0.006, 0.4, 0.04, metal=0.2)
    M.pierre_s = L.mat_pierre2('pierre_socle', P['pierre'], tuple(x * 0.92 for x in P['pierre']), tuple(x * 0.5 for x in P['pierre']), 0.8, 1.6, 0.02, 0.6, 0.6, False, 0.3, 0.012, 0.8, 0.06)
    M.beton = L.mat_pierre2('beton_marquise', (0.62, 0.61, 0.59), (0.58, 0.57, 0.55), (0.40, 0.40, 0.39), 1.3, 2.6, 0.012, 0.85, 0.35, False, 0.2, 0.01, 0.5, 0.05)
    M.lames_t = L.mat_lames('lames_technique', P['accent'], tuple(x * 0.9 for x in P['accent']), 0.12, 0.45)
    M.sol_cour = C.mat_pavage('parvis', (0.58, 0.56, 0.52), (0.52, 0.50, 0.46), (0.36, 0.35, 0.33), dalle=(1.2, 0.8), joint_taille=0.02)
    M.rouge = C.mat_simple('feu_rouge', (1, 0.05, 0.03), 0.5, 0.0, emission=((1.0, 0.08, 0.05), 25.0), bevel=0)
    M.banc = L.mat_bois('banc', (0.55, 0.38, 0.22), (0.48, 0.33, 0.19), 0.6, 1.0, 0.01); M.ventil = C.mat_simple('ventil', (0.12, 0.12, 0.13), 0.6, 0.6, bevel=0.004)
    M.bord_toit = M.zinc_m; B_BORD[0] = M.zinc_m
    parcelle(B, M)
    x0, x1, y0, y1 = -3.7, 3.5, -3.4, 3.8; W = x1 - x0; D = y1 - y0; nb = 4; pas = W / nb
    zrdc = 5.6; hf = 3.7; nf = 9; zt = zrdc + hf * (nf - 1); pr = 0.30
    B.cub(M.alle, x0 + 0.05, x1 - pr, y0 + pr, y1, 0.0, zt + 0.1)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    for (F, L_, n) in ((Fy, W, nb), (Fx, D, int(round(D / pas)))):
        pl = L_ / n
        # rez-de-chaussée : piliers de pierre, vitrage double hauteur, soubassement
        B.qo(M.v_allumee if False else M.vf2, [F.p(0, 0.5, 0.28), F.p(L_, 0.5, 0.28), F.p(L_, zrdc - 0.35, 0.28), F.p(0, zrdc - 0.35, 0.28)], F.n)
        B.qo(M.vf2, [F.p(0, 0.5, 0.28), F.p(L_, 0.5, 0.28), F.p(L_, zrdc - 0.35, 0.28), F.p(0, zrdc - 0.35, 0.28)], F.n)
        boite_f(B, M.pierre_s, F, -0.05, L_ + 0.05, 0.0, 0.5, -0.12, 0.0)
        for k in range(n + 1):
            u = pl * k; boite_f(B, M.pierre_s, F, max(-0.05, u - 0.22), min(L_ + 0.05, u + 0.22), 0.0, zrdc - 0.05, -0.20, 0.0)
        boite_f(B, M.alu_t, F, 0, L_, zrdc - 0.45, zrdc - 0.35, -0.16, 0.25)
        for k in range(n):   # meneaux intermédiaires du hall
            for q in (1, 2): u = pl * k + pl * q / 3; boite_f(B, M.alu_t, F, u - 0.03, u + 0.03, 0.5, zrdc - 0.35, -0.06, 0.28)
        boite_f(B, M.alu_t, F, 0, L_, 2.6, 2.68, -0.07, 0.28)
        boite_f(B, M.pierre_s, F, -0.05, L_ + 0.05, zrdc - 0.45, zrdc + 0.7, -0.26, 0.0)
        # étages : allèges opaques, vitrage à reflets, meneaux et traverses
        for fi in range(nf - 1):
            z0 = zrdc + 0.7 + fi * hf; z1 = z0 + hf
            boite_f(B, M.alle, F, 0, L_, z0, z0 + 0.95, -0.10, 0.0)
            for k in range(n):
                a = pl * k + 0.06; b = pl * (k + 1) - 0.06
                v = rng.random(); mt = M.vf if v > 0.28 else M.vf2
                if v < 0.08: L.vitre(B, M, F, a, b, z0 + 0.95, z1 - 0.18, 0.18, 'store_mi', rng)
                elif v < 0.12: L.vitre(B, M, F, a, b, z0 + 0.95, z1 - 0.18, 0.18, 'allumee', rng)
                else: B.qo(mt, [F.p(a, z0 + 0.95, 0.16), F.p(b, z0 + 0.95, 0.16), F.p(b, z1 - 0.18, 0.16), F.p(a, z1 - 0.18, 0.16)], F.n)
            boite_f(B, M.alu_t, F, 0, L_, z1 - 0.18, z1 + 0.0, -0.12, 0.2)
            boite_f(B, M.alu_t, F, 0, L_, z0 + 0.95, z0 + 1.02, -0.07, 0.2)
            if F is Fx and fi % 1 == 0: boite_f(B, M.alu_c, F, 0, L_, z0 + 0.93, z0 + 0.98, -0.62, -0.1)   # brise-soleil (lame) sur la façade exposée
        for k in range(n + 1):
            u = pl * k; boite_f(B, M.alu_t, F, max(0, u - 0.05), min(L_, u + 0.05), zrdc + 0.65, zt + 0.2, -0.14, 0.15)
    # marquise d'entrée (béton, tirants), porte tambour
    uc = Fy.p(0, 0, 0)
    boite_f(B, M.beton, Fy, W / 2 - 2.0, W / 2 + 2.0, 3.55, 3.85, -2.4, 0.0); boite_f(B, M.alu_t, Fy, W / 2 - 2.0, W / 2 + 2.0, 3.85, 3.93, -2.4, -2.3)
    for u in (W / 2 - 1.8, W / 2 + 1.8): B.barre(M.alu_t, Fy.p(u, 3.55, -2.2), Fy.p(u, 5.2, 0.0), 0.04)
    B.cyl(M.alu_t, *Fy.p(W / 2, 0, -1.0)[:2], 0.12, 2.4, 0.9, 16, caps=True); B.cyl(M.vf2, *Fy.p(W / 2, 0, -1.0)[:2], 0.15, 2.3, 0.8, 16, caps=False)
    for q in range(3):
        a_ = q * 2.0944 + 0.5; B.barre(M.alu_t, (Fy.p(W / 2, 0, -1.0)[0], Fy.p(W / 2, 0, -1.0)[1], 1.3), (Fy.p(W / 2, 0, -1.0)[0] + 0.78 * math.cos(a_), Fy.p(W / 2, 0, -1.0)[1] + 0.78 * math.sin(a_), 1.3), 0.0001) if False else None
    for k in range(2): boite_f(B, M.pierre_s, Fy, W / 2 - 1.3 - 0.2 * k, W / 2 + 1.3 + 0.2 * k, 0.0, 0.12 - 0.06 * k, -0.45 - 0.45 * k, 0.0) if False else None
    # couronnement technique : volume en retrait à lames, machinerie, mât, nacelle de nettoyage
    zc = zt + 0.35; ins = 0.55
    B.cub(M.alle, x0 + ins, x1 - pr - ins, y0 + pr + ins, y1 - ins, zt, zc + 0.1)
    B.cub(M.pierre_s, x0 + 0.0, x1 - pr, y0 + pr * 0.0 + 0.0, y1, zt + 0.1, zt + 0.5, sans='z') if False else None
    Fc = face_moins_y(y0 + ins - 0.12 + 0.0, x0 + ins); Fcx = face_plus_x(x1 - ins - 0.0, y0 + ins)
    Lw, Ld = (x1 - x0) - 2 * ins - pr, D - 2 * ins - pr
    for (F, L_) in ((face_moins_y(y0 + pr + ins - 0.05, x0 + ins), Lw), (face_plus_x(x1 - pr - ins + 0.0, y0 + pr + ins), D - 2 * ins - pr)):
        boite_f(B, M.lames_t, F, 0, L_, zt, zt + 3.4, -0.05, 0.0)
        for k in range(1, 5): u = L_ * k / 5; boite_f(B, M.alu_t, F, u - 0.04, u + 0.04, zt, zt + 3.45, -0.08, 0.0)
        boite_f(B, M.alu_t, F, -0.02, L_ + 0.02, zt + 3.4, zt + 3.55, -0.14, 0.0)
    zr = zt + 3.55
    B.cub(M.alle, x0 + ins, x1 - pr - ins, y0 + pr + ins, y1 - ins, zr - 0.01, zr + 0.05, sans='z')
    for (cx, cy) in ((-1.4, 0.2), (0.8, 1.6)): B.cub(M.alu_c, cx - 0.9, cx + 0.9, cy - 0.7, cy + 0.7, zr, zr + 1.1); B.cyl(M.ventil, cx, cy, zr + 1.1, zr + 1.16, 0.55, 18); B.cyl(M.alu_c, cx, cy, zr + 1.16, zr + 1.2, 0.12, 8)
    B.cub(M.alu_c, 1.0, 2.2, -1.0, 0.0, zr, zr + 0.9); B.cyl(M.alu_c, -2.0, 2.4, zr, zr + 1.6, 0.25, 10)
    B.barre(M.alu_t, (0.4, -0.4, zr), (0.4, -0.4, zr + 8.5), 0.09); B.barre(M.alu_t, (0.4, -0.4, zr + 6.0), (-0.4, -0.4, zr + 6.0), 0.05); B.sphere(M.rouge, 0.4, -0.4, zr + 8.65, 0.14, 8)
    B.cub(M.alu_c, -3.0, -1.6, y0 + 0.9, y0 + 1.1, zr, zr + 0.06); B.cub(M.alu_t, -3.0, -2.9, y0 + 0.9, y0 + 3.5, zr, zr + 0.9)
    # parvis : bancs, arbres en bacs, bornes, vélos
    for (bx, by) in ((-2.6, -4.35), (1.6, -4.35)): B.cub(M.banc, bx, bx + 1.2, by - 0.18, by + 0.18, 0.42, 0.47); B.cub(M.fer, bx + 0.1, bx + 0.16, by - 0.15, by + 0.15, 0.0, 0.42); B.cub(M.fer, bx + 1.04, bx + 1.1, by - 0.15, by + 0.15, 0.0, 0.42)
    for (bx, by) in ((-3.9, -4.45), (3.3, -4.45)):
        B.cub(M.pierre_s, bx - 0.4, bx + 0.4, by - 0.4, by + 0.4, 0.0, 0.5); B.cub(M.terre, bx - 0.36, bx + 0.36, by - 0.36, by + 0.36, 0.5, 0.52, sans='z'); arbre(B, M, bx, by, 4.3, 0.95, rng) if False else buisson(B, M, bx, by, 0.55, rng, [M.fleur_b, M.fleur_j], h=0.9)
    for k in range(4): B.cyl(M.alu_c, -0.9 + k * 0.6, -4.5, 0.0, 0.85, 0.07, 8)
    sol_plat(B, M.gazon, x1 + 0.0, 4.05, -3.5, 4.05, 0.01) if False else None
    arbre(B, M, 3.85, 3.6, 4.0, 0.7, rng) if False else None
    return dict()


# ================================================================================================================================================================
# 6. RÉSIDENCE MODERNE
# ================================================================================================================================================================
def residence(B, M, rng, var='a'):
    P = {'a': dict(mur=((0.90, 0.89, 0.86), (0.87, 0.86, 0.83)), bois=((0.52, 0.34, 0.19), (0.44, 0.28, 0.15)), acc=(0.12, 0.42, 0.40)),
         'b': dict(mur=((0.72, 0.70, 0.66), (0.68, 0.66, 0.62)), bois=((0.58, 0.28, 0.16), (0.50, 0.23, 0.12)), acc=(0.70, 0.52, 0.22))}[var]
    M.enduit = L.mat_enduit('enduit_residence', *P['mur'], rug=0.8, salete=0.30, grain=0.25, plinthe=0.6); M.enduit_c = M.enduit
    M.bardage = L.mat_lames('bardage_bois', P['bois'][0], P['bois'][1], 0.11, 0.55)
    M.beton = L.mat_pierre2('beton_dalle', (0.80, 0.79, 0.76), (0.76, 0.75, 0.72), (0.58, 0.57, 0.55), 1.3, 2.6, 0.01, 0.85, 0.3, False, 0.18, 0.012, 0.5, 0.04)
    M.pierre_s = L.mat_pierre2('soubassement_r', (0.34, 0.33, 0.32), (0.29, 0.29, 0.28), (0.18, 0.18, 0.18), 0.45, 1.2, 0.02, 0.7, 0.8, False, 0.3, 0.01, 0.8, 0.08)
    M.verre_gc = C.mat_simple('garde_corps_verre', (0.55, 0.72, 0.70), 0.03, 0.0, alpha=0.16, bevel=0.003, extra={'Specular IOR Level': 1.0})
    M.accent = C.mat_simple('accent_r', P['acc'], 0.55, bevel=0.006); M.vf2 = L.mat_verre_facade('verre_hall', (0.05, 0.10, 0.12))
    M.panneau = L.mat_pierre2('panneau_solaire', (0.04, 0.07, 0.15), (0.03, 0.05, 0.12), (0.55, 0.57, 0.6), 0.5, 0.5, 0.014, 0.18, 0.15, False, 0.03, 0.004, 0.2, 0.03, metal=0.5, plinthe=0.0)
    M.sedum = L.mat_feuilles('sedum', (0.18, 0.30, 0.09), (0.30, 0.38, 0.16), None, 0.8)
    M.bord_toit = M.beton; B_BORD[0] = M.beton
    M.pergola = L.mat_bois('pergola', P['bois'][0], P['bois'][1], 0.6, 0.8, 0.01)
    parcelle(B, M)
    x0, x1, y0, y1 = -3.8, 3.4, -3.3, 3.6; W = x1 - x0; D = y1 - y0; pr = 0.40
    zf = [3.6, 6.6, 9.6, 12.6]; zt = 15.6; sail = 1.10
    B.cub(M.enduit, x0, x1 - pr, y0 + pr + 0.9, y1, 0.0, zt)
    B.cub(M.enduit, x0, x1 - 0.0, y0 + 0.9 - 0.0, y1, 0.0, 0.01, sans='z')
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    # plan de façade avant : trois travées de 2,4 m (u = 0..2,4 | 2,4..4,8 | 4,8..7,2) ; loggia à droite (retrait de 1,5 m), bardage au centre, balcon à gauche
    ouvY = []; lg = (4.95, 7.0)
    for z in zf: ouvY += [(lg[0], lg[1], z, z + 2.65, 1.5), (0.40, 2.0, z + 0.05, z + 2.62, 0.22), (3.25, 3.95, z + 0.55, z + 2.1, 0.22)]
    mur(B, Fy, M.enduit, M.enduit, 0, W, 3.6 - 0.0, zt, ouvY, 1.5)
    # rez-de-chaussée : soubassement de pierre sombre, hall vitré, local vélos à lames
    mur(B, Fy, M.pierre_s, M.pierre_s, 0, W, 0.0, 3.6, [(2.5, 5.0, 0.0, 3.0), (0.5, 1.9, 0.5, 2.9)], 0.35)
    L.vitre(B, M, Fy, 0.5, 1.9, 0.5, 2.9, 0.3, 'sombre', rng); boite_f(B, M.alu, Fy, 0.5, 1.9, 0.5, 0.56, 0.0, 0.32); boite_f(B, M.alu, Fy, 0.5, 1.9, 2.84, 2.9, 0.0, 0.32)
    for k in range(1, 4): u = 0.5 + 1.4 * k / 4; boite_f(B, M.alu, Fy, u - 0.025, u + 0.025, 0.5, 2.9, 0.0, 0.32)
    B.qo(M.vf2, [Fy.p(2.5, 0.0, 0.3), Fy.p(5.0, 0.0, 0.3), Fy.p(5.0, 3.0, 0.3), Fy.p(2.5, 3.0, 0.3)], Fy.n)
    for u in (2.5, 3.33, 4.17, 5.0): boite_f(B, M.alu, Fy, u - 0.04 if u > 2.5 else u, u + 0.04 if u < 5.0 else u, 0.0, 3.0, -0.05, 0.3)
    boite_f(B, M.alu, Fy, 2.5, 5.0, 2.95, 3.02, -0.05, 0.3); boite_f(B, M.alu, Fy, 3.7, 3.76, 0.0, 2.95, 0.02, 0.3)
    B.cub(M.beton, *(x0 + 2.5 - 0.1, x0 + 5.0 + 0.1), y0 - 1.5, y0 + 0.0, 3.15, 3.4) if False else boite_f(B, M.beton, Fy, 2.3, 5.2, 3.1, 3.45, -1.6, 0.0)
    for k in range(5): boite_f(B, M.pierre_s, Fy, 2.5 + k * 0.5, 2.5 + k * 0.5 + 0.0, 0.0, 0.0, 0, 0) if False else None
    for u in (2.45, 5.05): B.barre(M.alu, Fy.p(u, 0.0, -1.5), Fy.p(u, 3.1, -1.5), 0.08)
    boite_f(B, M.pierre_s, Fy, 2.3, 5.2, 0.0, 0.14, -1.5, 0.0); boite_f(B, M.pierre_s, Fy, 2.3, 5.2, 0.0, 0.07, -2.4, -1.5)
    # étages
    for fi, z in enumerate(zf):
        boite_f(B, M.beton, Fy, -0.15, W + 0.15, z - 0.38, z - 0.02, -0.18, 0.0)
        boite_f(B, M.beton, Fx, -0.15, D + 0.0, z - 0.38, z - 0.02, -0.18, 0.0)
        # travée gauche : porte-fenêtre coulissante + balcon à garde-corps de verre
        fenetre_moderne(B, M, Fy, 0.40, 2.0, z + 0.05, z + 2.62, 0.20, rng, nvant=2)
        balcon_dalle(B, M, Fy, 0.0, 2.4, z - 0.0, sail, 0.18, M.beton, consoles=False)
        B.qo(M.verre_gc, [Fy.p(0.04, z, sail - 0.05), Fy.p(2.36, z, sail - 0.05), Fy.p(2.36, z + 1.05, sail - 0.05), Fy.p(0.04, z + 1.05, sail - 0.05)], Fy.n)
        B.qo(M.verre_gc, [Fy.p(0.04, z, sail - 0.05), Fy.p(0.04, z, 0.0), Fy.p(0.04, z + 1.05, 0.0), Fy.p(0.04, z + 1.05, sail - 0.05)], -Fy.U)
        B.barre(M.alu_c, Fy.p(0.0, z + 1.07, sail - 0.05), Fy.p(2.4, z + 1.07, sail - 0.05), 0.05); B.barre(M.alu_c, Fy.p(0.0, z + 1.07, sail - 0.05), Fy.p(0.0, z + 1.07, 0.0), 0.05)
        # travée centrale : bardage bois, fenêtre verticale étroite
        boite_f(B, M.bardage, Fy, 2.45, 4.75, z - 0.02, z + 2.65, -0.06, 0.0); fenetre_moderne(B, M, Fy, 3.25, 3.95, z + 0.55, z + 2.1, 0.20, rng, nvant=1, cadre=M.alu)
        boite_f(B, M.alu, Fy, 2.45, 4.75, z + 2.65, z + 2.69, -0.08, 0.0)
        # loggia à droite : fond vitré, murs latéraux, garde-corps de verre au nu de la façade
        fenetre_moderne(B, M, Fy, 5.15, 6.85, z + 0.05, z + 2.55, 1.5 - 0.12, rng, nvant=2)
        B.qo(M.verre_gc, [Fy.p(lg[0], z, 0.02), Fy.p(lg[1], z, 0.02), Fy.p(lg[1], z + 1.05, 0.02), Fy.p(lg[0], z + 1.05, 0.02)], Fy.n)
        B.barre(M.alu_c, Fy.p(lg[0], z + 1.07, 0.02), Fy.p(lg[1], z + 1.07, 0.02), 0.05)
        B.qo(M.accent, [Fy.p(lg[0], z, 1.5), Fy.p(lg[0], z + 2.65, 1.5), Fy.p(lg[1], z + 2.65, 1.5), Fy.p(lg[1], z, 1.5)], Fy.n) if False else None
        # façade latérale : trois baies ; balcon filant aux niveaux pairs
    ouvX = []
    for z in zf:
        for u in (1.0, 3.2, 5.3): ouvX.append((u, u + 1.5, z + 0.80, z + 2.45))
    mur(B, Fx, M.enduit, M.enduit, 0, D, 3.6, zt, ouvX, 0.2)
    for (a, b, c, d) in ouvX: fenetre_moderne(B, M, Fx, a, b, c, d, 0.18, rng, nvant=2); boite_f(B, M.beton, Fx, a - 0.08, b + 0.08, c - 0.1, c - 0.03, -0.12, 0.05)
    mur(B, Fx, M.pierre_s, M.pierre_s, 0, D, 0.0, 3.6, [(1.0, 2.5, 0.9, 2.6), (4.3, 5.8, 0.9, 2.6)], 0.2)
    for (a, b, c, d) in ((1.0, 2.5, 0.9, 2.6), (4.3, 5.8, 0.9, 2.6)): fenetre_moderne(B, M, Fx, a, b, c, d, 0.18, rng, nvant=2)
    # bandeau d'accent (couleur) sur l'angle et acrotère
    boite_f(B, M.accent, Fy, W - 0.0, W + 0.25, 3.6, zt, -0.30, 0.0) if False else boite_f(B, M.accent, Fx, -0.25, 0.0, 3.6, zt + 0.2, -0.2, 0.1)
    # attique en retrait, terrasse, pergola, panneaux solaires, toit végétalisé
    za = zt; ins = 1.6; xa0, xa1, ya0, ya1 = x0 + 0.0, x1 - pr - ins, y0 + pr + 0.9 + ins, y1 - 0.6
    B.cub(M.beton, x0 - 0.15, x1 + 0.15 - 0.0, y0 + 0.9 - 0.15, y1 + 0.15, zt, zt + 0.35, sans='z')
    B.cub(M.enduit, xa0 + 0.5, xa1 + 0.1, ya0, ya1, zt + 0.35, zt + 3.0)
    Fa = face_moins_y(ya0, xa0 + 0.5); Fax = face_plus_x(xa1 + 0.1, ya0)
    mur(B, Fa, M.enduit, M.enduit, 0, xa1 - xa0 - 0.4, zt + 0.35, zt + 3.0, [(0.4, xa1 - xa0 - 0.8, zt + 0.5, zt + 2.8)], 0.25)
    fenetre_moderne(B, M, Fa, 0.4, xa1 - xa0 - 0.8, zt + 0.5, zt + 2.8, 0.25, rng, nvant=3)
    B.cub(M.beton, xa0 + 0.3, xa1 + 0.35, ya0 - 1.4, ya1 + 0.3, zt + 3.0, zt + 3.18, sans='z')
    for u in (xa0 + 0.4, xa1 + 0.2):
        for v in (ya0 - 1.25, ya0 - 0.1): B.barre(M.alu, (u, v, zt + 0.35), (u, v, zt + 3.0), 0.12)
    for k in range(8): xx = xa0 + 0.35 + k * (xa1 - xa0) / 7.2; B.barre(M.pergola, (xx, ya0 - 1.35, zt + 3.28), (xx, ya0 + 0.2, zt + 3.28), 0.09)
    boite_f(B, M.beton, Fy, -0.15, W + 0.15, zt - 0.02, zt + 0.35, -0.18, 0.0) if False else None
    # panneaux solaires sur le toit bas (devant l'attique) en trois rangées
    for r in range(3):
        for c in range(3):
            px0 = x0 + 0.5 + c * 1.5; py0 = ya1 - 0.2 + 0.0 if False else y0 + 0.9 + 0.9 + r * 0.0
    for c in range(3):
        px = xa0 + 0.6 + c * 1.55
        B.plaque_haut(M.panneau, M.alu, [(px, ya1 - 1.0, zt + 0.55), (px + 1.35, ya1 - 1.0, zt + 0.55), (px + 1.35, ya1 - 0.1, zt + 0.95), (px, ya1 - 0.1, zt + 0.95)], 0.03)
    # toit végétalisé et édicule technique
    sol_plat(B, M.sedum, x0 + 0.3, x1 - pr - 0.2, y0 + 1.3, ya0 - 1.5, zt + 0.37) if False else None
    B.cub(M.sedum, x1 - pr - 2.2, x1 - pr - 0.45, ya0 - 1.45, ya0 + 0.3, zt + 0.35, zt + 0.45, sans='z')
    B.cub(M.alu_c, xa1 - 1.6, xa1 - 0.4, ya1 - 1.0, ya1 - 0.2, zt + 3.0, zt + 3.7); B.cyl(M.ventil, xa1 - 1.0, ya1 - 0.6, zt + 3.7, zt + 3.76, 0.35, 14)
    antenne_tv(B, M, xa0 + 2.5, ya1 - 0.5, zt + 3.0, 1.8)
    # pied : jardinières, arbres, rampe d'accès
    for (bx, by) in ((x0 + 0.6, -4.5), (x0 + 6.2, -4.45)): B.cub(M.pierre_s, bx - 0.45, bx + 0.45, by - 0.25, by + 0.25, 0.0, 0.42); buisson(B, M, bx, by, 0.45, rng, [M.fleur_b, M.fleur_r, M.fleur_j], h=0.8)
    arbre(B, M, 3.9, -2.3, 4.2, 0.95, rng); arbre(B, M, 3.85, 2.2, 3.4, 0.8, rng, 'conifere')
    sol_plat(B, M.gazon, x1 + 0.0, 4.05, y0 + 0.9, 4.05, 0.01)
    return dict()


# ================================================================================================================================================================
# Rendu
# ================================================================================================================================================================
def materiaux_extra(M):
    M.zinc = L.mat_zinc_joint('zinc_toit')
    M.zinc_m = C.mat_metal('zinc_gouttiere', (0.30, 0.31, 0.32), 0.55, bruit=0.18, bevel=0.006); M.alu_c = C.mat_metal('alu_mat', (0.42, 0.44, 0.45), 0.5, bruit=0.1)
    M.zinc_x = L.mat_zinc_joint('zinc_toit_x', axe_x=True)
    M.fleur_r = C.mat_simple('fleur_r', (0.75, 0.08, 0.07), 0.6, bevel=0); M.fleur_j = C.mat_simple('fleur_j', (0.9, 0.7, 0.1), 0.6, bevel=0); M.fleur_b = C.mat_simple('fleur_b', (0.8, 0.8, 0.85), 0.6, bevel=0)
    M.ventil = C.mat_simple('ventil', (0.12, 0.12, 0.13), 0.6, 0.6, bevel=0.004)
    M.bac = C.mat_simple('bac_vert', (0.10, 0.28, 0.14), 0.55, bevel=0.01); M.bac_c = C.mat_simple('bac_vert_c', (0.07, 0.2, 0.1), 0.55, bevel=0.005)
    return M


TYPES = {'maison': (maison, 10.5), 'rapport': (rapport, 21.5), 'haussmann': (haussmann, 24.5), 'boutique': (boutique, 13.0), 'tour': (tour, 46.0), 'residence': (residence, 25.0), }


def construire(typ, var, rng_seed=7):
    fn, hm = TYPES[typ]
    return fn, hm


def post(chemin, sat=1.10, contraste=0.10):
    """Étalonnage léger (appliqué à tous les sprites de la même façon) : saturation +10 %, courbe en S douce (+10 % de contraste autour du gris moyen) ; l'alpha n'est pas touché ; PNG optimisé."""
    import numpy as np
    from PIL import Image
    im = Image.open(chemin).convert('RGBA'); a = np.array(im).astype(np.float32) / 255.0; rgb = a[..., :3]
    g = rgb.mean(axis=2, keepdims=True); rgb = np.clip(g + (rgb - g) * sat, 0, 1)
    rgb = np.clip(rgb + contraste * (rgb - 0.5) * (1 - np.abs(rgb - 0.5) * 2) * 2.0, 0, 1)
    a[..., :3] = rgb; Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA').save(chemin, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', default='maison'); ap.add_argument('--var', default='a'); ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--samples', type=int, default=96)
    ap.add_argument('--out', default='/tmp/bat.png'); ap.add_argument('--zone', default=''); ap.add_argument('--mesures', action='store_true'); ap.add_argument('--blend', default='')
    ap.add_argument('--soleil', type=float, default=5.0); ap.add_argument('--ciel', type=float, default=0.03); ap.add_argument('--seed', type=int, default=7); ap.add_argument('--sans-post', action='store_true')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    fn, hm = TYPES[a.type]
    cam = C.camera_case(CASE_M, (1, 1), a.ppc, hm, marge_px=int(24 * a.ppc / 396))
    sc, co = L.preparer(cam, a.samples, a.soleil, a.ciel)
    ok, mes = C.verifier_camera(sc, co, cam, CASE_M, (1, 1), a.ppc)
    print('CAMERA', 'OK' if ok else 'ECHEC', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mes.items()})
    if not ok: sys.exit(1)
    M = materiaux_extra(L.materiaux_communs()); B = Bt(a.type); rng = random.Random(a.seed)
    fn(B, M, rng, a.var); B.finish(sc.collection, recalc=False)
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    if a.mesures: return
    zone = tuple(float(v) for v in a.zone.split(',')) if a.zone else None
    C.rendre(sc, a.out, zone)
    if not zone and not a.sans_post: post(a.out)
    print('RENDU', a.out, cam['res'])


if __name__ == '__main__':
    main()
