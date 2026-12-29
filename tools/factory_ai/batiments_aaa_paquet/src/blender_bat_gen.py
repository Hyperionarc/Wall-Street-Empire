#!/usr/bin/env python3
"""Bâtiments AAA v2 (interrupteur ?batiments=aaa) : GÉNÉRATEUR PARAMÉTRIQUE de formes, au lieu de deux teintes par type.

Trois moteurs (maison_g, imm_g, moderne_g) construisent des volumes différents (gabarit, nombre d'étages, rythme des fenêtres, toiture, rez-de-chaussée, balcons, annexes, jardin) à partir d'un dictionnaire de
paramètres ; le CATALOGUE liste les variantes produites (identifiant -> moteur, paramètres, étages). Les modèles faits main de blender_batiments_aaa.py (haussmannien, boutique, maison) y figurent aussi.

  Rendu d'une variante :   python3 tools/factory_ai/blender_bat_gen.py --id mai_pig_t --ppc 396 --samples 64 --out /tmp/x.png
  Rendu d'un lot :         python3 tools/factory_ai/produire_batiments_lot.py --ppc 792 --samples 256 --sortie DOSSIER [--ids a,b,c]   (même script sur le Mac : voir ce fichier)

Hauteurs : ZK comprime les cotes verticales (étages ~2,6 m) pour rester dans l'échelle des sprites d'origine de la ville (4 étages = 0,83 largeur de losange, pas 1,4).
Projection, soleil, ancrage et dalle : identiques à blender_batiments_aaa.py (gabarit du jeu). Tout est procédural : aucune texture image, donc aucune licence tierce.
"""
import math, os, sys, argparse, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
import blender_batiments_aaa as V1
import blender_bat_equip as EQ
import blender_bat_equip2 as EQ2
import blender_bat_hab2 as HAB2
import blender_bat_indus as IND
from blender_bat_lib import Bt, face_moins_y, face_plus_x, mur, boite_f, appui, encadrement, fenetre, fenetre_moderne, volets, garde_corps_fer, balcon_dalle, gouttiere, descente, cheminee, clim, parabole, \
    antenne_tv, lucarne, lucarne_f, arbre, buisson, sol_plat, parcelle, haie
from blender_batiments_aaa import corniche, chainage, pans_rect, toit_croupe, B_BORD, materiaux_extra

CASE_M = 10.0
ZK = 0.84            # compression verticale globale (voir l'en-tête)
# Échelle verticale de la ville d'origine : ses immeubles sont « trapus » (6 étages = 1,10 largeur de losange de haut, contre 1,5 pour un rendu à l'échelle réelle) ; on compresse davantage les immeubles hauts
# (mesure : londonien 4 étages 1,08 ; haussmannien 6 étages 1,10 ; résidentiel 5 étages 1,11 ; maisons de 1 à 2 étages sans compression supplémentaire) pour que les nouveaux sprites s'alignent sur les anciens voisins
COMPRESSION = {1: 1.0, 2: 1.0, 3: 0.9, 4: 0.76, 5: 0.70, 6: 0.66, 7: 0.64}

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------- palettes (linéaire sRGB approx.)
ENDUIT = {'sable': ((0.88, 0.80, 0.64), (0.84, 0.76, 0.60)), 'blanc': ((0.86, 0.84, 0.78), (0.82, 0.80, 0.74)), 'ocre': ((0.80, 0.62, 0.38), (0.76, 0.58, 0.35)), 'rose': ((0.82, 0.66, 0.58), (0.78, 0.62, 0.54)),
          'gris': ((0.70, 0.72, 0.72), (0.66, 0.68, 0.68)), 'jaune': ((0.90, 0.80, 0.50), (0.86, 0.76, 0.47)), 'sauge': ((0.64, 0.70, 0.58), (0.60, 0.66, 0.54)), 'bleu': ((0.58, 0.66, 0.72), (0.54, 0.62, 0.68)),
          'creme': ((0.92, 0.88, 0.74), (0.88, 0.84, 0.70)), 'brique_peinte': ((0.62, 0.34, 0.26), (0.58, 0.31, 0.24))}
BRIQUE = {'rouge': ((0.40, 0.13, 0.08), (0.33, 0.10, 0.06)), 'orange': ((0.58, 0.22, 0.11), (0.49, 0.18, 0.09)), 'brune': ((0.38, 0.19, 0.12), (0.31, 0.15, 0.09)), 'jaune': ((0.76, 0.58, 0.30), (0.68, 0.51, 0.25)),
          'lie': ((0.36, 0.17, 0.15), (0.30, 0.14, 0.12)), 'rose': ((0.58, 0.32, 0.24), (0.50, 0.27, 0.20))}
PIERRE = {'blonde': ((0.84, 0.78, 0.65), (0.79, 0.73, 0.60)), 'grise': ((0.70, 0.69, 0.65), (0.65, 0.64, 0.60)), 'chaude': ((0.80, 0.68, 0.50), (0.74, 0.62, 0.45)), 'creme': ((0.88, 0.84, 0.72), (0.83, 0.79, 0.67))}
TUILE = {'terre': ((0.66, 0.27, 0.15), (0.55, 0.21, 0.12)), 'brune': ((0.50, 0.24, 0.14), (0.43, 0.19, 0.11)), 'orange': ((0.74, 0.38, 0.18), (0.64, 0.31, 0.14)), 'flammee': ((0.58, 0.30, 0.18), (0.66, 0.34, 0.20))}
ARDOISE = {'noire': ((0.17, 0.19, 0.23), (0.12, 0.14, 0.18)), 'bleutee': ((0.20, 0.23, 0.28), (0.15, 0.17, 0.22)), 'chaude': ((0.23, 0.21, 0.21), (0.17, 0.16, 0.16)), 'verte': ((0.18, 0.22, 0.21), (0.13, 0.17, 0.16))}
CADRE = {'blanc': (0.88, 0.87, 0.82), 'vert': (0.10, 0.24, 0.17), 'bleu': (0.12, 0.20, 0.34), 'anthracite': (0.14, 0.15, 0.17), 'bois': (0.40, 0.26, 0.14), 'rouge': (0.38, 0.10, 0.08), 'creme': (0.82, 0.78, 0.64)}
VOLET = {'vert': (0.22, 0.35, 0.30), 'bleu': (0.20, 0.30, 0.48), 'rouge': (0.48, 0.20, 0.17), 'gris': (0.50, 0.52, 0.52), 'blanc': (0.88, 0.86, 0.80), 'brun': (0.34, 0.22, 0.14), 'jaune': (0.78, 0.62, 0.22)}


def _t(c, k): return tuple(min(1.0, x * k) for x in c)


def mat_mur(nom, p, salete=0.3):
    """Matière de mur selon p['mat'] ∈ brique / pierre / enduit et p['teinte']."""
    m, t = p.get('mat', 'enduit'), p.get('teinte') or 'blanc'
    if m == 'brique': c = BRIQUE[t]; return L.mat_brique(nom, c, (0.62, 0.58, 0.50), salete=min(salete, 0.22))
    if m == 'pierre': c = PIERRE[t]; return L.mat_pierre2(nom, c[0], c[1], _t(c[0], 0.62), 0.56, 1.15, 0.018, 0.78, 0.8, False, min(salete, 0.22), 0.014, 0.7, 0.07)
    c = ENDUIT[t]; return L.mat_enduit(nom, c[0], c[1], salete=salete + 0.15)


def mat_toit(nom, kind, teinte, axe_x=False):
    if kind == 'tuile':
        c = TUILE[teinte]; return L.mat_tuiles(nom, c[0], c[1], (0.12, 0.05, 0.03), 0.20, 0.17, axe_x=axe_x)
    c = ARDOISE[teinte]; return L.mat_tuiles(nom, c[0], c[1], (0.03, 0.035, 0.05), 0.30, 0.21, axe_x, 0.016, 0.5)


def base_materiaux(B, M, p, rng):
    """Matériaux communs d'une variante : mur, pierre d'encadrement assortie, menuiseries, toit, volets, brique de cheminée."""
    M.mur = mat_mur('mur_' + p.get('id', 'x'), p); M.enduit = M.mur; M.enduit_c = M.mur
    if p.get('mat') == 'brique':
        M.brique = M.mur
    else:
        M.brique = L.mat_brique('brique_chem', (BRIQUE['orange'][0], BRIQUE['orange'][1]), (0.60, 0.57, 0.52))
    pc = PIERRE[p.get('pierre', 'creme')]
    M.pierre_l = L.mat_pierre2('pierre_enc', _t(pc[0], 1.03), pc[1], _t(pc[0], 0.7), 1.8, 3.0, 0.012, 0.7, 0.3, False, 0.12, 0.02, 0.5, 0.05)
    cc = CADRE[p.get('cadre', 'blanc')]; M.cadre_b = L.mat_bois('cadre', cc, _t(cc, 0.9), 0.45, 0.3, 0.008)
    vc = VOLET[p.get('volet', 'vert')]
    M.volet = L.mat_bois('volet_m', vc, _t(vc, 0.9), 0.55, 0.6, 0.006); M.volet_c = L.mat_bois('volet_lames_m', _t(vc, 0.85), _t(vc, 0.8), 0.55, 0.6, 0.004)
    M.porte = L.mat_bois('porte', CADRE[p.get('porte', 'bleu')], _t(CADRE[p.get('porte', 'bleu')], 0.85), 0.42, 0.4, 0.008)
    tk, tt = p.get('toit', ('tuile', 'terre'))
    M.tuile_y = mat_toit('toit_y', tk, tt); M.tuile_x = mat_toit('toit_x', tk, tt, True); M.ard_y, M.ard_x = M.tuile_y, M.tuile_x
    M.bord_toit = L.mat_bois('rive', (0.20, 0.15, 0.11), (0.17, 0.12, 0.09), 0.6, 0.4, 0.01) if (tk == 'tuile' or p.get('forme') or p.get('toit_forme') in ('pignon', None)) else M.zinc_m
    B_BORD[0] = M.bord_toit
    M.faitage = C.mat_simple('faitage', _t(TUILE[tt][0] if tk == 'tuile' else ARDOISE[tt][0], 0.9), 0.6, bevel=0.012)
    M.mur_l = L.mat_lames('lames', (0.48, 0.32, 0.18), (0.40, 0.26, 0.14)) if True else None
    cr = p.get('crepi', (0.80, 0.78, 0.72)); M.crepi = L.mat_enduit('crepi', cr, _t(cr, 0.94), salete=0.5)
    M.beton = L.mat_enduit('beton_b', (0.62, 0.62, 0.60), (0.56, 0.56, 0.54), rug=0.9, salete=0.5, grain=0.8)
    M.accent = L.mat_enduit('accent', p.get('accent', (0.78, 0.30, 0.18)), _t(p.get('accent', (0.78, 0.30, 0.18)), 0.92), salete=0.3)
    M.accent2 = L.mat_enduit('accent2', p.get('accent2', (0.16, 0.38, 0.46)), _t(p.get('accent2', (0.16, 0.38, 0.46)), 0.92), salete=0.3)
    M.verre_garde = L.mat_verre_v('verre_garde', (0.08, 0.16, 0.18), 0.03, coat=1.0)
    M.bardage = L.mat_lames('bardage', (0.50, 0.34, 0.20), (0.42, 0.28, 0.16), 0.16)
    M.bardage_c = L.mat_lames('bardage_c', (0.64, 0.58, 0.46), (0.58, 0.52, 0.40), 0.16)
    M.membrane = C.mat_simple('membrane', (0.16, 0.16, 0.17), 0.9, bevel=0.0)
    M.pv = C.mat_simple('pv', (0.025, 0.04, 0.09), 0.25, 0.7, bevel=0.004)
    M.gazon_f = M.gazon
    M.alu_c = C.mat_simple('alu_mat', (0.58, 0.59, 0.59), 0.5, 0.1, bevel=0.006)
    M.caisse = L.mat_bois('caisse', (0.62, 0.45, 0.27), (0.55, 0.39, 0.22), 0.7, 1.2, 0.01)
    M.pomme = C.mat_simple('pomme', (0.62, 0.06, 0.05), 0.35, bevel=0); M.orange = C.mat_simple('orange', (0.9, 0.42, 0.04), 0.4, bevel=0); M.salade = C.mat_simple('salade', (0.25, 0.5, 0.1), 0.6, bevel=0); M.citron = C.mat_simple('citron', (0.9, 0.78, 0.1), 0.4, bevel=0)


def porte_perron(B, M, rng, F, a, b, c, d, marches=3, large=True, pierre=True):
    """Porte pleine à panneaux + imposte vitrée + marches + marquise ; (a, b, c, d) = baie."""
    boite_f(B, M.porte, F, a + 0.02, b - 0.02, c, d - 0.42, 0.20, 0.27)
    for (ua, ub, za, zb) in ((a + 0.16, (a + b) / 2 - 0.05, c + 0.22, c + 0.95), ((a + b) / 2 + 0.05, b - 0.16, c + 0.22, c + 0.95), (a + 0.16, (a + b) / 2 - 0.05, c + 1.05, d - 0.8), ((a + b) / 2 + 0.05, b - 0.16, c + 1.05, d - 0.8)):
        boite_f(B, M.porte, F, ua, ub, za, zb, 0.16, 0.20)
    L.vitre(B, M, F, a + 0.04, b - 0.04, d - 0.40, d, 0.26, 'allumee', rng); boite_f(B, M.cadre_b, F, a, b, d - 0.43, d - 0.38, 0.14, 0.27)
    for k in range(marches): boite_f(B, M.pierre_l, F, a - 0.25, b + 0.25, c - 0.17 * (k + 1) * 0 - 0.0, c + 0.0, -0.0, 0.0, sans='z-u-u+z+n+n-') if False else None
    for k in range(marches): boite_f(B, M.pierre_l, F, a - 0.22, b + 0.22, max(0.0, c - 0.17 * (marches - k)), c, -0.22 * (k + 1) - 0.05 + 0.2 * 0, 0.0) if c > 0.2 else None
    boite_f(B, M.pierre_l, F, a - 0.3, b + 0.3, d + 0.02, d + 0.14, -0.35, 0.0)    # linteau saillant
    boite_f(B, M.fer, F, b + 0.3, b + 0.45, c + 1.0, c + 1.38, -0.04, 0.0)           # boîte aux lettres


# ================================================================================================================================================================
# MOTEUR 1 : MAISON INDIVIDUELLE
# ================================================================================================================================================================
def toit_pignon(B, M, kind, xe0, xe1, ye0, ye1, ze, zr, axe):
    """Toit à deux pans ; axe 'x' : faîtage selon X (versants ±Y, pignons ±X) ; axe 'y' : faîtage selon Y (versants ±X, pignons ±Y)."""
    if axe == 'x':
        ym = (ye0 + ye1) / 2
        B.plaque_haut(M.tuile_y, M.bord_toit, [(xe0, ye0, ze), (xe1, ye0, ze), (xe1, ym, zr), (xe0, ym, zr)], 0.13); B.plaque_haut(M.tuile_y, M.bord_toit, [(xe0, ye1, ze), (xe1, ye1, ze), (xe1, ym, zr), (xe0, ym, zr)], 0.13)
        B.barre(M.faitage, (xe0, ym, zr + 0.06), (xe1, ym, zr + 0.06), 0.17)
    else:
        xm = (xe0 + xe1) / 2
        B.plaque_haut(M.tuile_x, M.bord_toit, [(xe0, ye0, ze), (xe0, ye1, ze), (xm, ye1, zr), (xm, ye0, zr)], 0.13); B.plaque_haut(M.tuile_x, M.bord_toit, [(xe1, ye0, ze), (xe1, ye1, ze), (xm, ye1, zr), (xm, ye0, zr)], 0.13)
        B.barre(M.faitage, (xm, ye0, zr + 0.06), (xm, ye1, zr + 0.06), 0.17)


def grille_cols(W, n, marge=0.95):
    if n <= 1: return [W / 2]
    pas = (W - 2 * marge) / (n - 1); return [marge + i * pas for i in range(n)]


def jardin(B, M, rng, p, x0, x1, y0, y1):
    """Jardin de devant : pelouse, haie ou clôture basse, allée, massifs, arbre (côté et essence selon p), bac à ordures."""
    sol_plat(B, M.gazon, -4.05, 4.05, -4.05, y0 - 0.02, 0.01)
    if x1 < 3.9: sol_plat(B, M.gazon, x1, 4.05, y0 - 0.02, 4.05, 0.01)
    if y1 < 3.9: sol_plat(B, M.gazon, x0, x1, y1, 4.05, 0.01)
    if p.get('cloture', 'haie') == 'haie':
        haie(B, M, x0, x0 + p.get('porte_u', 1.0) - 0.45, -3.9, -3.55, 0.8); haie(B, M, x0 + p.get('porte_u', 1.0) + 0.5, x1 + 0.2, -3.9, -3.55, 0.8)
    elif p['cloture'] == 'muret':
        for (a, b) in ((x0, x0 + p.get('porte_u', 1.0) - 0.5), (x0 + p.get('porte_u', 1.0) + 0.5, x1 + 0.2)):
            B.cub(M.pierre_l, a, b, -3.95, -3.6, 0.0, 0.55); B.cub(M.crepi, a, b, -3.93, -3.62, 0.0, 0.5)
            for k in range(int((b - a) / 0.22)): B.barre(M.fer, (a + 0.1 + k * 0.22, -3.78, 0.55), (a + 0.1 + k * 0.22, -3.78, 1.1), 0.03)
            B.barre(M.fer, (a, -3.78, 1.1), (b, -3.78, 1.1), 0.045)
    elif p['cloture'] == 'lisses':
        for (a, b) in ((x0, x0 + p.get('porte_u', 1.0) - 0.5), (x0 + p.get('porte_u', 1.0) + 0.5, x1 + 0.2)):
            for k in range(int((b - a) / 0.75) + 1): B.cub(M.cadre_b, a + k * 0.75, a + k * 0.75 + 0.08, -3.83, -3.75, 0.0, 0.95)
            for zz in (0.35, 0.75): B.cub(M.cadre_b, a, b, -3.77, -3.73, zz, zz + 0.07)
    pu = p.get('porte_u', 1.0)
    for k in range(7):   # allée dallée
        yy = y0 - 0.25 - k * 0.5; B.cub(M.pierre_l, x0 + pu - 0.45 + rng.uniform(-0.05, 0.05), x0 + pu + 0.45, yy - 0.19, yy + 0.19, 0.0, 0.04)
    for (x, y, r, fl) in ((x0 + pu + 1.45, y0 - 0.5, 0.42, [M.fleur_r, M.fleur_j]), (x0 + pu - 1.1, y0 - 0.5, 0.45, [M.fleur_b, M.fleur_j]), (x0 + 3.9, y0 - 0.5, 0.4, [M.fleur_r, M.fleur_b])):
        if x0 + 0.3 < x < x1 + 0.2: buisson(B, M, x, y, r, rng, fl)
    ta = p.get('arbre', 'g')
    if ta in ('g', 'gd'): arbre(B, M, -2.9 if x0 > -3.6 else x0 - 0.3, -3.2, 4.2, 1.45, rng)
    if ta in ('d', 'gd'): arbre(B, M, 3.5, 3.0 if y1 < 3.0 else 3.4, 3.8, 1.2, rng)
    if p.get('conifere'): arbre(B, M, 3.55, y0 + 0.5, 3.4, 0.9, rng, 'conifere')
    if p.get('bac', True): B.cub(M.bac, x1 + 0.3, x1 + 0.72, y0 + 1.3, y0 + 1.75, 0.0, 0.95); B.cub(M.bac_c, x1 + 0.28, x1 + 0.74, y0 + 1.28, y0 + 1.77, 0.95, 1.03)


def maison_g(B, M, rng, p):
    """Maison individuelle. p : nf (1-3), W, D, x0, y0, cols (fenêtres en façade), colsx, toit_forme (croupe / pignon_x / pignon_y / plat / mono), lucarne, cheminees, garage, bow, porche, veranda, mat, teinte, toit, volet, cadre…"""
    base_materiaux(B, M, p, rng); parcelle(B, M)
    nf = p.get('nf', 2); W = p.get('W', 6.6); D = p.get('D', 5.4); x0 = p.get('x0', -3.7); y0 = p.get('y0', -2.0); x1 = x0 + W; y1 = y0 + D
    hf = 2.8; z0 = 0.35; ze = z0 + nf * hf + (0.25 if nf > 1 else 0.0); pr = 0.34
    forme = p.get('forme', 'croupe')
    pu = p.get('porte_u', 1.0); p['porte_u'] = pu
    jardin(B, M, rng, p, x0, x1, y0, y1)
    B.cub(M.mur, x0, x1 - pr, y0 + pr, y1, 0.0, ze); B.cub(M.mur, x0, x1, y0 + pr * 0.5, y1, 0.0, 0.01, sans='z')
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    cols = grille_cols(W, p.get('cols', 3), 0.95); colsx = grille_cols(D, p.get('colsx', 2), 1.2)
    lw = 0.62; ouvy = []; fy = []
    for k in range(nf):
        zb = z0 + k * hf + (0.25 if k > 0 else 0.0); sill, top = zb + 0.85, zb + 2.15
        for ci, c in enumerate(cols):
            if k == 0 and abs(c - pu) < 0.05: ouvy.append((c - 0.55, c + 0.55, z0, z0 + 2.2)); continue
            if k == 0 and p.get('garage_u') is not None and abs(c - p['garage_u']) < 0.05: continue
            ouvy.append((c - lw, c + lw, sill, top)); fy.append((c - lw, c + lw, sill, top, k))
    mur(B, Fy, M.mur, M.mur, 0, W, 0, ze, ouvy, 0.30)
    ouvx = []; fx = []
    for k in range(nf):
        zb = z0 + k * hf + (0.25 if k > 0 else 0.0)
        for c in colsx:
            if k == 0 and p.get('pas_porte_x') is None and False: continue
            ouvx.append((c - 0.6, c + 0.6, zb + 0.85, zb + 2.15)); fx.append((c - 0.6, c + 0.6, zb + 0.85, zb + 2.15, k))
    mur(B, Fx, M.mur, M.mur, 0, D, 0, ze, ouvx, 0.30)
    # soubassement et bandeau
    for (F, u1) in ((Fy, W), (Fx, D)): boite_f(B, M.pierre_l, F, 0, u1 + (0.045 if F is Fy else 0), 0.0, 0.5, -0.04, 0.0)
    if nf > 1:
        boite_f(B, M.pierre_l, Fy, 0, W + 0.05, z0 + hf + 0.0, z0 + hf + 0.12, -0.05, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, z0 + hf, z0 + hf + 0.12, -0.05, 0.0)
    chainage(B, M, Fy, W, 0.5, ze, M.pierre_l, 1, 0.42, 0.5) if p.get('chainage', True) else None
    chainage(B, M, Fx, 0.0, 0.5, ze, M.pierre_l, -1, 0.42, 0.5) if p.get('chainage', True) else None
    # fenêtres
    for (a, b, c, d, k) in fy:
        fenetre(B, M, Fy, a, b, c, d, 0.30, rng, croisillons=1 if p.get('petits_bois', 1) else 0); appui(B, M, Fy, a, b, c)
        if p.get('volets', True): volets(B, M, Fy, a, b, c, d, rng, ouverts=True, lames=7, ferme=(rng.random() < 0.12))
        elif p.get('linteaux'): boite_f(B, M.pierre_l, Fy, a - 0.1, b + 0.1, d, d + 0.18, -0.06, 0.0)
    for (a, b, c, d, k) in fx:
        fenetre(B, M, Fx, a, b, c, d, 0.30, rng); appui(B, M, Fx, a, b, c)
        if p.get('volets', True) and k == 0: volets(B, M, Fx, a, b, c, d, rng, ouverts=True, lames=7)
    # porte
    a = pu - 0.55; b = pu + 0.55; porte_perron(B, M, rng, Fy, a, b, z0, z0 + 2.2, 2)
    B.plaque_haut(M.zinc, M.bord_toit, [Fy.p(a - 0.3, z0 + 2.55, -0.85), Fy.p(b + 0.3, z0 + 2.55, -0.85), Fy.p(b + 0.3, z0 + 2.85, 0.0), Fy.p(a - 0.3, z0 + 2.85, 0.0)], 0.07)
    for u in (a - 0.22, b + 0.22): B.barre(M.fer, Fy.p(u, z0 + 2.58, -0.8), Fy.p(u, z0 + 2.2, -0.05), 0.04)
    # annexe : garage
    if p.get('garage'):
        gx0, gx1 = x1, min(4.0, x1 + p['garage']); gz = 2.5
        B.cub(M.mur, gx0, gx1, y0 + 0.4, y0 + 5.0, 0.0, gz)
        Fg = face_moins_y(y0 + 0.4, gx0)
        gw = gx1 - gx0
        boite_f(B, M.cadre_b, Fg, 0.25, gw - 0.2, 0.0, 2.1, -0.05, 0.05)
        for k in range(5): boite_f(B, M.beton, Fg, 0.32, gw - 0.27, 0.05 + k * 0.4, 0.05 + k * 0.4 + 0.36, -0.07, -0.03)
        B.cub(M.beton, gx0 - 0.15, gx1 + 0.15, y0 + 0.25, y0 + 5.1, gz, gz + 0.16)
        B.cub(M.membrane, gx0 - 0.05, gx1 + 0.05, y0 + 0.35, y0 + 5.0, gz + 0.16, gz + 0.19)
    # bow-window
    if p.get('bow') is not None:
        c = cols[p['bow']]; B.cub(M.mur, x0 + c - 0.95, x0 + c + 0.95, y0 - 0.65, y0 + 0.1, 0.0, 2.95, sans='Y')
        Fb = face_moins_y(y0 - 0.65, x0 + c - 0.95)
        fenetre(B, M, Fb, 0.25, 1.65, 0.85, 2.5, 0.12, rng, croisillons=1, traverse=0.0)
        B.plaque_haut(M.zinc, M.bord_toit, [(x0 + c - 1.05, y0 - 0.75, 2.95), (x0 + c + 1.05, y0 - 0.75, 2.95), (x0 + c + 1.05, y0 + 0.1, 3.2), (x0 + c - 1.05, y0 + 0.1, 3.2)], 0.08)
    # toiture
    eav = 0.55
    xe0, xe1, ye0, ye1 = x0 - eav, x1 + eav, y0 - eav, y1 + eav
    if forme == 'croupe':
        zr = ze + (min(xe1 - xe0, ye1 - ye0) / 2) * p.get('pente', 0.66); rcx = (xe0 + xe1) / 2; half = (xe1 - xe0) / 2 - (ye1 - ye0) / 2
        toit_croupe(B, M, M.tuile_y, M.tuile_x, xe0, xe1, ye0, ye1, ze, zr, rcx - half, rcx + half)
        ym = (ye0 + ye1) / 2; pente = (zr - ze) / (ym - ye0)
        if p.get('lucarne'):
            ylu = ye0 + 0.95; lc = x0 + p['lucarne']
            lucarne(B, M, lc, ylu, ze + (ylu - ye0) * pente - 0.08, 1.3, 1.35, 1.6, toit=M.zinc, mur_mat=M.mur, rng=rng, pente=0.6)
        for (cxx, cyy, h_, w_, np_) in p.get('chem', [(0.7, 0.45, 1.9, 0.8, 2)]):
            yy_ = ym + cyy; zc_ = ze + (min(yy_, ym) - ye0) * pente if yy_ < ym else zr
            cheminee(B, M, rcx + cxx * half if abs(cxx) <= 1 else x0 + cxx, yy_, zc_ - 0.35, h_, w_, 0.55, np_)
        topz = zr
        gout = [((xe0 + 0.05, ye0 - 0.04, ze - 0.12), (xe1 - 0.05, ye0 - 0.04, ze - 0.12), (0, -1, 0)), ((xe1 + 0.04, ye0 + 0.05, ze - 0.12), (xe1 + 0.04, ye1 - 0.05, ze - 0.12), (1, 0, 0))]
    elif forme in ('pignon_x', 'pignon_y'):
        axe = 'x' if forme == 'pignon_x' else 'y'; pe = p.get('pente', 0.78)
        zr = ze + ((ye1 - ye0) / 2 if axe == 'x' else (xe1 - xe0) / 2) * pe
        toit_pignon(B, M, 'tuile', xe0, xe1, ye0, ye1, ze, zr, axe); topz = zr
        if axe == 'x':   # pignon à droite (+X) : triangle de mur, œil-de-bœuf
            B.qo(M.mur, [Fx.p(0, ze), Fx.p(D, ze), Fx.p(D / 2, zr - 0.2)], Fx.n)
            ym = (ye0 + ye1) / 2; pente = (zr - ze) / (ym - ye0)
            if p.get('lucarne'):
                ylu = ye0 + 0.95; lucarne(B, M, x0 + p['lucarne'], ylu, ze + (ylu - ye0) * pente - 0.08, 1.3, 1.35, 1.6, toit=M.zinc, mur_mat=M.mur, rng=rng, pente=0.6)
            ch = p.get('chem', [(x0 + 1.2, ym + 0.35, 1.8, 0.7, 2)])
            for (cx_, cy_, h_, w_, np_) in ch: cheminee(B, M, cx_, cy_, ze + (ym - ye0) * pente * 0.9 - 0.2 if cy_ < ym + 0.6 else zr - 0.4, h_, w_, 0.55, np_)
        else:            # pignon sur la façade avant (−Y)
            B.qo(M.mur, [Fy.p(0, ze), Fy.p(W, ze), Fy.p(W / 2, zr - 0.2)], Fy.n)
            fenetre(B, M, Fy, W / 2 - 0.5, W / 2 + 0.5, ze + 0.55, ze + 1.65, 0.20, rng, croisillons=1, traverse=0.0) if zr - ze > 2.3 else None
            B.plaque_haut(M.zinc, M.bord_toit, [Fy.p(-0.05, ze + 0.02, -0.0), Fy.p(W + 0.05, ze + 0.02, 0.0), Fy.p(W + 0.05, ze + 0.1, 0.1), Fy.p(-0.05, ze + 0.1, 0.1)], 0.03) if False else None
            for (cx_, cy_, h_, w_, np_) in p.get('chem', [(x0 + 1.2, (y0 + y1) / 2 + 0.5, 1.8, 0.7, 2)]): cheminee(B, M, cx_, cy_, zr - 1.3, h_, w_, 0.55, np_)
        gout = [((xe0 + 0.05, ye0 - 0.04, ze - 0.12), (xe1 - 0.05, ye0 - 0.04, ze - 0.12), (0, -1, 0))] if axe == 'x' else [((xe1 + 0.04, ye0 + 0.05, ze - 0.12), (xe1 + 0.04, ye1 - 0.05, ze - 0.12), (1, 0, 0))]
    elif forme == 'mono':   # un seul versant vers l'avant, zinc : maison d'architecte
        zr = ze + 1.5
        B.plaque_haut(M.zinc, M.zinc_m, [(xe0, ye0, ze), (xe1, ye0, ze), (xe1, ye1, zr), (xe0, ye1, zr)], 0.16); topz = zr; gout = []
    else:   # plat : acrotère
        B.cub(M.beton, x0 - 0.12, x1 + 0.05, y0 - 0.1, y1 + 0.1, ze, ze + 0.22); B.cub(M.membrane, x0 - 0.05, x1 - 0.05, y0 - 0.0, y1 + 0.0, ze + 0.22, ze + 0.25)
        B.cub(M.alu_c, x0 + 1.0, x0 + 2.2, y0 + 1.4, y0 + 2.3, ze + 0.25, ze + 0.9); topz = ze + 0.9; gout = []
    for (a_, b_, s_) in gout: gouttiere(B, M, V(a_), V(b_), V(s_))
    descente(B, M, x1 + 0.06, y0 - 0.03, 0.05, ze - 0.1); descente(B, M, x0 + 0.1, y0 - 0.09, 0.05, ze - 0.1)
    clim(B, M, x1, y0 + 3.9, 1.05, 'X')
    if p.get('parabole', True): parabole(B, M, x1 - 0.06, y0 + 4.7, z0 + (hf if nf > 1 else 1.7) + 0.7)
    return dict(top=topz + 2.5)


# ================================================================================================================================================================
# MOTEUR 2 : IMMEUBLE URBAIN (brique, pierre, enduit)
# ================================================================================================================================================================
def devanture(B, M, rng, Fy, W, hr, zb0, p):
    """Rez-de-chaussée commerçant : soubassement, pilastres, deux vitrines à meneaux, porte vitrée, bandeau d'enseigne (sans texte), store banne rayé."""
    dev = p.get('dev', (0.09, 0.27, 0.19)); M.devanture = L.mat_bois('devanture', dev, _t(dev, 0.85), 0.35, 0.5, 0.01); M.devanture_c = L.mat_bois('devanture_cl', _t(dev, 1.9), _t(dev, 1.7), 0.4, 0.5, 0.01)
    M.dore = C.mat_metal('dore', (0.85, 0.62, 0.20), 0.3, bruit=0.1, bevel=0.004)
    tl = p.get('toile', ((0.78, 0.12, 0.10), (0.93, 0.89, 0.80))); M.toile = L.mat_toile('toile_store', tl[0], tl[1], 0.42)
    M.plaque_c = C.mat_simple('plaque_creme', (0.93, 0.88, 0.74), 0.5, 0.0, bevel=0.004)
    G = 0.35; zt = hr - 0.35
    B.qo(M.v_sombre, [Fy.p(0, zb0, G), Fy.p(W, zb0, G), Fy.p(W, zb0 + zt, G), Fy.p(0, zb0 + zt, G)], Fy.n)
    boite_f(B, M.devanture, Fy, 0.0, W, zb0, zb0 + 0.8, -0.06, 0.0)
    nb = 2; wb = (W - 1.3 - 0.5) / nb; pil = [(0.0, 0.45)] + [(0.45 + (wb + 0.0) * k + wb, 0.45 + (wb) * k + wb + 0.14) for k in range(nb - 1)]
    u = 0.45; segs = []
    for k in range(nb): segs.append((u, u + wb)); u += wb + 0.12
    portal = (u, u + 1.0); u += 1.0
    for (a, b) in [(0, 0.45)] + [(s[1], s[1] + 0.12) for s in segs[:-1]] + [(segs[-1][1], segs[-1][1] + 0.12), (portal[1], W)]:
        boite_f(B, M.devanture, Fy, a, b, zb0, zb0 + hr - 0.45, -0.15, 0.08); boite_f(B, M.devanture_c, Fy, a - 0.03, b + 0.03, zb0 + hr - 0.6, zb0 + hr - 0.45, -0.18, 0.08)
    for (a, b) in segs:
        L.vitre(B, M, Fy, a, b, zb0 + 0.8, zb0 + hr - 0.6, 0.28, 'allumee', rng)
        boite_f(B, M.devanture, Fy, a, b, zb0 + 0.77, zb0 + 0.88, -0.10, 0.26); boite_f(B, M.devanture, Fy, a, b, zb0 + hr - 0.67, zb0 + hr - 0.6, -0.10, 0.26)
        for kk in range(1, 3): uu = a + (b - a) * kk / 3; boite_f(B, M.devanture, Fy, uu - 0.035, uu + 0.035, zb0 + 0.8, zb0 + hr - 0.6, -0.09, 0.26)
    a, b = portal; boite_f(B, M.devanture, Fy, a, b, zb0, zb0 + hr - 0.6, 0.10, 0.18); L.vitre(B, M, Fy, a + 0.1, b - 0.1, zb0 + 0.85, zb0 + hr - 0.75, 0.07, 'allumee', rng)
    boite_f(B, M.devanture_c, Fy, a + 0.1, b - 0.1, zb0 + 0.12, zb0 + 0.78, 0.03, 0.10); B.barre(M.dore, Fy.p(b - 0.2, zb0 + 1.0, 0.0), Fy.p(b - 0.2, zb0 + 1.5, 0.0), 0.03)
    for k in range(2): boite_f(B, M.pierre_l, Fy, a - 0.25, b + 0.25, zb0, zb0 + 0.15 * (2 - k), -0.2 * (k + 1) - 0.1, 0.0)
    zs = zb0 + hr - 0.58
    boite_f(B, M.devanture, Fy, -0.1, W + 0.12, zs, zs + 0.55, -0.22, 0.10)
    boite_f(B, M.dore, Fy, 0.1, W - 0.1, zs + 0.06, zs + 0.10, -0.235, -0.215); boite_f(B, M.dore, Fy, 0.1, W - 0.1, zs + 0.45, zs + 0.49, -0.235, -0.215)
    boite_f(B, M.plaque_c, Fy, W / 2 - 1.1, W / 2 + 1.1, zs + 0.14, zs + 0.41, -0.245, -0.22)
    for k in range(5): B.sphere(M.dore, *Fy.p(W / 2 - 0.8 + k * 0.4, zs + 0.28, -0.27)[:2], Fy.p(0, zs + 0.28, 0)[2], 0.05, 6)
    uA, uB = 0.35, segs[-1][1] + 0.05; zA, zB, sa = zb0 + hr - 0.65, zb0 + hr - 1.25, 1.25
    B.plaque_haut(M.toile, M.toile, [Fy.p(uA, zA, -0.22), Fy.p(uB, zA, -0.22), Fy.p(uB, zB, -sa), Fy.p(uA, zB, -sa)], 0.012)
    B.qo(M.toile, [Fy.p(uA, zB, -sa), Fy.p(uB, zB, -sa), Fy.p(uB, zB - 0.28, -sa), Fy.p(uA, zB - 0.28, -sa)], Fy.n)
    for u0 in (uA, uB): B.barre(M.fer, Fy.p(u0, zA - 0.03, -0.2), Fy.p(u0, zB, -sa + 0.02), 0.025)


def imm_g(B, M, rng, p):
    """Immeuble urbain en brique, pierre ou enduit. p : nf (étages au-dessus du rez), W, D, x0, y0, cols/colsx (travées), rez (porche / commerce), bal (aucun / fer / filant / mixte), toit (ardoise / plat / pignon / mansarde),
    lucarnes, cornic, pilastres, aile (annexe basse), sol_bas (rez-de-chaussée surélevé de soupiraux)."""
    base_materiaux(B, M, p, rng); parcelle(B, M)
    nf = p.get('nf', 4); hf = p.get('hf', 3.05); hr = p.get('hr', 3.55) if p.get('rez') != 'commerce' else p.get('hr', 3.9)
    W = p.get('W', 7.5); D = p.get('D', 7.0); x0 = p.get('x0', -3.9); y0 = p.get('y0', -3.45); x1 = x0 + W; y1 = y0 + D; pr = 0.4
    zb0 = 1.0 if p.get('rez', 'porche') == 'porche' else 0.0
    zb = [zb0] + [zb0 + hr + k * hf for k in range(nf)]        # base de chaque niveau : 0 = rez, 1.. = étages
    zt = zb0 + hr + nf * hf - (0.0)
    B.cub(M.mur, x0, x1 - pr, y0 + pr, y1, 0.0, zt)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    cols = grille_cols(W, p.get('cols', 3), 1.3 if p.get('cols', 3) <= 3 else 1.0); colsx = grille_cols(D, p.get('colsx', 3), 1.2)
    lw = p.get('lw', 0.62); porte_ci = p.get('porte_col', len(cols) // 2)
    ouv = []; fen = []
    for li in range(nf + 1):
        z = zb[li]; hl = hr if li == 0 else hf
        for ci, c in enumerate(cols):
            if li == 0 and p.get('rez', 'porche') == 'commerce': continue
            if li == 0 and ci == porte_ci: ouv.append((c - 0.58, c + 0.58, z, z + 2.45)); continue
            sill = z + (0.95 if li == 0 else 0.85); top = z + (hl - 0.5 if li == 0 else hl - 0.3); ouv.append((c - lw, c + lw, sill, top)); fen.append((c - lw, c + lw, sill, top, li, ci))
    zmur0 = zb0 + (0.15 if p.get('rez', 'porche') == 'porche' else 0.0)
    if p.get('rez', 'porche') == 'commerce':
        mur(B, Fy, M.mur, M.mur, 0, W, zb[1] - 0.3, zt, [o for o in ouv if o[2] >= zb[1] - 0.3], 0.34)
    else:
        mur(B, Fy, M.mur, M.mur, 0, W, 1.15, zt, ouv, 0.34)
        sock = [(c - 0.5, c + 0.5, 0.25, 0.95) for ci, c in enumerate(cols) if ci != porte_ci]
        mur(B, Fy, M.pierre, M.pierre, 0, W, 0.0, 1.15, sock, 0.2)
        for (a, b, c, d) in sock:
            L.vitre(B, M, Fy, a, b, c, d, 0.14, 'sombre', rng)
            for k in range(7): B.barre(M.fer, Fy.p(a + (b - a) * (k + 0.5) / 7, c, -0.05), Fy.p(a + (b - a) * (k + 0.5) / 7, d, -0.05), 0.025)
    oux = []; fex = []
    for li in range(nf + 1):
        z = zb[li]; hl = hr if li == 0 else hf
        for c in colsx:
            if li == 0 and p.get('rez') == 'commerce' and False: continue
            oux.append((c - 0.6, c + 0.6, z + (0.95 if li == 0 else 0.85), z + (hl - 0.5 if li == 0 else hl - 0.3))); fex.append(oux[-1] + (li,))
    mur(B, Fx, M.mur, M.mur, 0, D, 1.15 if p.get('rez', 'porche') == 'porche' else 0.0, zt, oux, 0.34)
    if p.get('rez', 'porche') == 'porche': mur(B, Fx, M.pierre, M.pierre, 0, D, 0.0, 1.15, [], 0.2)
    # bandeaux et chaînage
    if p.get('rez', 'porche') == 'porche':
        boite_f(B, M.pierre_l, Fy, 0, W + 0.08, 1.05, 1.27, -0.08, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, 1.05, 1.27, -0.08, 0.0)
    for li in range(1, nf + 1):
        z = zb[li]
        if p.get('bandeaux', True): boite_f(B, M.pierre_l, Fy, 0, W + 0.045, z - 0.25, z - 0.12, -0.04, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, z - 0.25, z - 0.12, -0.04, 0.0)
    if p.get('chainage', True): chainage(B, M, Fy, W, 1.27 if zb0 else 0.5, zt, M.pierre_l, 1); chainage(B, M, Fx, 0.0, 1.27 if zb0 else 0.5, zt, M.pierre_l, -1)
    for (a, b, c, d, li, ci) in fen:
        fenetre(B, M, Fy, a, b, c, d, 0.36, rng, traverse=0.70); appui(B, M, Fy, a, b, c, 0.12, 0.08, 0.14)
        if p.get('encadre', True): boite_f(B, M.pierre_l, Fy, a - 0.12, b + 0.12, d, d + 0.22, -0.07, 0.0)
        if p.get('clef', True): boite_f(B, M.pierre_l, Fy, (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, d - 0.04, d + 0.30, -0.10, 0.0)
        if p.get('volets_i') and li > 0: volets(B, M, Fy, a, b, c, d, rng, ouverts=True, lames=8, ferme=(rng.random() < 0.1))
    for (a, b, c, d, li) in fex:
        if p.get('rez') == 'commerce' and li == 0 and False: continue
        fenetre(B, M, Fx, a, b, c, d, 0.36, rng, traverse=0.70); appui(B, M, Fx, a, b, c, 0.12, 0.08, 0.14)
        if p.get('encadre', True): boite_f(B, M.pierre_l, Fx, a - 0.12, b + 0.12, d, d + 0.22, -0.07, 0.0)
    # rez-de-chaussée
    if p.get('rez', 'porche') == 'commerce':
        devanture(B, M, rng, Fy, W, hr, zb0, p)
        boite_f(B, M.pierre_l, Fy, -0.14, W + 0.14, zb[1] - 0.35, zb[1] - 0.18, -0.12, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, zb[1] - 0.35, zb[1] - 0.18, -0.12, 0.0)
    else:
        c = cols[porte_ci]; a, b, cc, d = c - 0.58, c + 0.58, zb0, zb0 + 2.45
        boite_f(B, M.porte, Fy, a, b, cc, d - 0.5, 0.26, 0.33)
        for (ua, ub, za, zb_) in ((a + 0.1, (a + b) / 2 - 0.04, cc + 0.12, cc + 0.9), ((a + b) / 2 + 0.04, b - 0.1, cc + 0.12, cc + 0.9), (a + 0.1, (a + b) / 2 - 0.04, cc + 1.0, d - 0.65), ((a + b) / 2 + 0.04, b - 0.1, cc + 1.0, d - 0.65)):
            boite_f(B, M.porte, Fy, ua, ub, za, zb_, 0.2, 0.26)
        L.vitre(B, M, Fy, a + 0.05, b - 0.05, d - 0.48, d, 0.30, 'allumee', rng); boite_f(B, M.cadre_b, Fy, a, b, d - 0.5, d - 0.45, 0.2, 0.32)
        encadrement(B, M, Fy, a, b, cc, d, 0.22, 0.14, M.pierre_l, 0.22, True)
        for k in range(4): boite_f(B, M.pierre_l, Fy, a - 0.35, b + 0.35, 0.0, 1.30 - 0.325 * k, -0.30 * (k + 1) - 0.05, 0.0)
        for u in (a - 0.3, b + 0.3): B.barre(M.fer, Fy.p(u, 1.35, -0.28), Fy.p(u, 2.2, -0.28), 0.04); B.barre(M.fer, Fy.p(u, 2.2, -0.28), Fy.p(u, 1.0, -1.45), 0.04)
    # balcons
    bal = p.get('bal', 'fer')
    if bal in ('filant', 'mixte'):
        li = p.get('bal_niv', 1); z = zb[li]; c0, c1 = cols[0] - 0.9, cols[-1] + 0.9 if bal == 'filant' else cols[len(cols) // 2] + 1.1
        if bal == 'mixte': c0 = cols[len(cols) // 2] - 1.1
        balcon_dalle(B, M, Fy, c0, c1, z + 0.1, 0.6, 0.14); garde_corps_fer(B, M, Fy, c0, c1, z + 0.1, 0.98, 0.55)
    if bal in ('fer', 'mixte'):
        for (a, b, c, d, li, ci) in fen:
            if li >= 2 and (bal == 'fer' or li % 2 == 0): garde_corps_fer(B, M, Fy, a - 0.04, b + 0.04, c - 0.23, 0.86, 0.12, 0.13)
    # aile basse (annexe sur le côté GAUCHE, ensoleillé : le soleil vient de la gauche, une annexe à droite resterait dans l'ombre du bâtiment) : volume plus bas, fenêtres, toit-terrasse à acrotère
    if p.get('aile'):
        na = p['aile']; wa = p.get('aile_w', 2.4); za = zb0 + (hr if na == 1 else hr + (na - 1) * hf) - 0.2
        ax1, ax0, ay0, ay1 = x0, x0 - wa, y0 + p.get('aile_dy', 0.9), y1 - 0.3
        B.cub(M.mur, ax0, ax1, ay0 + 0.34, ay1, 0.0, za)
        Fa = face_moins_y(ay0, ax0)
        oa = [(wa / 2 - 0.55, wa / 2 + 0.55, zb0 + 0.9, zb0 + 2.35)] + ([(wa / 2 - 0.55, wa / 2 + 0.55, zb0 + hr + 0.85, zb0 + hr + 2.4)] if na > 1 else [])
        mur(B, Fa, M.mur, M.mur, 0, wa, 0, za, oa, 0.3)
        for (a_, b_, c_, d_) in oa: fenetre(B, M, Fa, a_, b_, c_, d_, 0.3, rng); appui(B, M, Fa, a_, b_, c_)
        B.cub(M.pierre_l, ax0 - 0.12, ax1 + 0.0, ay0 - 0.12, ay1 + 0.1, za, za + 0.22, sans='z'); B.cub(M.membrane, ax0 + 0.1, ax1 - 0.1, ay0 + 0.1, ay1 - 0.1, za + 0.22, za + 0.26)
        boite_f(B, M.pierre_l, Fa, -0.12, wa + 0.0, zb0 + hr - 0.35, zb0 + hr - 0.2, -0.06, 0.0) if na > 1 else None
        for k in range(5): B.barre(M.fer, (ax0 + 0.2 + k * (wa - 0.4) / 4, ay0 - 0.1, za + 0.26), (ax0 + 0.2 + k * (wa - 0.4) / 4, ay0 - 0.1, za + 0.26 + 0.75), 0.03) if p.get('aile_gc') else None
    # couronnement
    if p.get('cornic', True): corniche(B, M, Fy, -0.3, W, zt, None); corniche(B, M, Fx, 0, D + 0.3, zt, None)
    top = zt
    toit = p.get('toit_forme', 'ardoise')
    if p.get('cornic', True): zp = zt + 0.98
    else: zp = zt + 0.3
    if toit == 'ardoise':
        B.cub(M.mur, x0 - 0.02, x1 - pr, y0 + pr, y1, zt + 0.5, zp + 0.55, sans='zZ')
        B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, y0 - 0.1, y1 + 0.1, zp + 0.55, zp + 0.7, sans='z')
        xe0, xe1, ye0, ye1 = x0 + 0.3, x1 - 0.6, y0 + 0.8, y1 - 0.3; ze = zp + 0.55; zr = ze + p.get('rise', 2.3); ym = (ye0 + ye1) / 2
        pans_rect(B, M.ard_y, M.ard_x, (xe0, xe1, ye0, ye1), (xe0 + 1.5, xe1 - 1.5, ym - 0.2, ym + 0.2), ze, zr)
        B.cub(M.zinc_m, xe0 + 1.5, xe1 - 1.5, ym - 0.2, ym + 0.2, zr, zr + 0.06)
        for k, (cx_, cy_, h_, w_, n_) in enumerate(p.get('chem', [(x0 + 1.5, ym + 0.4, 2.2, 1.2, 3), (x1 - 2.4, ym - 0.3, 2.0, 1.0, 2), (0.2, ye1 - 0.9, 2.0, 0.9, 2)])):
            cheminee(B, M, cx_, cy_, zr - 0.6 if k < 2 else ze - 0.4, h_, w_, 0.6, n_)
        if p.get('lucarnes'):
            pente = (zr - ze) / (ym - 0.2 - ye0)
            for cx_ in p['lucarnes']:
                ylu = ye0 + 0.9; lucarne(B, M, x0 + cx_, ylu, ze + (ylu - ye0) * pente - 0.08, 1.2, 1.3, 1.5, toit=M.zinc, mur_mat=M.mur, rng=rng, pente=0.6)
        top = zr + 1.6
    elif toit == 'mansarde':
        B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, y0 - 0.1, y1 + 0.1, zt + 0.95, zt + 1.1, sans='z')
        ze = zt + 1.1; hm_ = 3.1; ins = 1.05
        pans_rect(B, M.zinc, M.zinc_x, (x0 - 0.05, x1 + 0.03, y0 - 0.05, y1 + 0.03), (x0 + ins, x1 - ins - 0.3, y0 + ins, y1 - ins), ze, ze + hm_, 0.12)
        B.cub(M.zinc, x0 + ins, x1 - ins - 0.3, y0 + ins, y1 - ins, ze + hm_, ze + hm_ + 0.08)
        for cx_ in p.get('lucarnes', [1.2, 3.75, 6.3][:len(cols)]):
            lucarne_f(B, M, Fy, cx_, 1.25, ze + 0.5, 1.45, 1.7, toit=M.zinc, mur_mat=M.pierre_l, rng=rng, pente=0.5)
        for (cx_, cy_, h_, w_, n_) in p.get('chem', [(x0 + 1.5, (y0 + y1) / 2, 2.0, 1.0, 3), (x1 - 2.4, (y0 + y1) / 2 + 0.3, 1.9, 0.9, 2)]): cheminee(B, M, cx_, cy_, ze + hm_ - 0.5, h_, w_, 0.6, n_)
        top = ze + hm_ + 2.4
    elif toit == 'pignon':
        zr = zt + 0.55 + (W / 2 + 0.3) * p.get('pente', 0.62)
        B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, y0 - 0.1, y1 + 0.1, zt + 0.5, zt + 0.62, sans='z')
        xe0, xe1, ye0, ye1 = x0 - 0.3, x1 + 0.3, y0 - 0.4, y1 + 0.4; zs = zt + 0.62
        toit_pignon(B, M, 'ardoise', xe0, xe1, ye0, ye1, zs, zs + (xe1 - xe0) / 2 * p.get('pente', 0.62), 'y')
        zr = zs + (xe1 - xe0) / 2 * p.get('pente', 0.62)
        B.qo(M.mur, [Fy.p(-0.25, zt + 0.5), Fy.p(W + 0.25, zt + 0.5), Fy.p(W / 2, zr - 0.05)], Fy.n)
        encadrement(B, M, Fy, W / 2 - 0.5, W / 2 + 0.5, zt + 1.0, zt + 2.0, 0.12, 0.08, M.pierre_l, 0.1, True) if False else None
        fenetre(B, M, Fy, W / 2 - 0.5, W / 2 + 0.5, zt + 1.0, zt + 2.1, 0.2, rng, croisillons=1, traverse=0.0)
        for (cx_, cy_, h_, w_, n_) in p.get('chem', [(x1 - 1.3, (y0 + y1) / 2 + 0.6, 2.0, 0.9, 2)]): cheminee(B, M, cx_, cy_, zr - 1.6, h_, w_, 0.6, n_)
        top = zr + 2.0
    else:   # plat : acrotère, local technique, climatisations (tout est POSÉ sur la membrane : L.controle_toit)
        B.cub(M.mur, x0 - 0.02, x1 - pr, y0 + pr, y1, zt + 0.5, zp + 0.1, sans='zZ')
        mx0, mx1, my0, my1 = x0 + 0.3, x1 - 0.6, y0 + 0.6, y1 - 0.3          # membrane
        B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, y0 - 0.1, my0, zp + 0.1, zp + 0.5, sans='z'); B.cub(M.pierre_l, x0 - 0.1, x1 + 0.0, my1, y1 + 0.1, zp + 0.1, zp + 0.5, sans='z')
        B.cub(M.pierre_l, x0 - 0.1, mx0, my0, my1, zp + 0.1, zp + 0.5, sans='z'); B.cub(M.pierre_l, mx1, x1 + 0.0, my0, my1, zp + 0.1, zp + 0.5, sans='z')
        B.cub(M.membrane, mx0, mx1, my0, my1, zp + 0.1, zp + 0.14)
        R = L.Toit(B, 'imm_plat', zp + 0.14, mx0, mx1, my0, my1, acrotere=0.0)
        top = L.edicule_toit(B, M, R, 'edicule', x0 + 0.85, x0 + 2.65, y1 - 2.4, y1 - 1.0, 1.6)
        for k in range(2): L.clim_toit(B, M, R, 'clim%d' % k, x1 - 1.5 - 0.0, y0 + 1.7 + k * 1.2, 'X')
        for (cx_, cy_, h_, w_, n_) in p.get('chem', [(x1 - 1.7, y1 - 1.15, 1.6, 0.9, 2)]):
            cheminee(B, M, cx_, cy_, zp + 0.14, h_, w_, 0.6, n_); R.reg('cheminee', zp + 0.14, cx_ - w_ / 2, cx_ + w_ / 2, cy_ - 0.3, cy_ + 0.3)
        top = zp + 2.8
    # descentes, équipements, pied
    descente(B, M, x0 + 0.14, y0 - 0.06, 0.05, zt - 0.2, 0.055); descente(B, M, x1 + 0.07, y1 - 0.5, 0.05, zt - 0.2, 0.055)
    for (c, li) in ((cols[0], nf), (cols[-1], max(1, nf - 1))): clim(B, M, Fy.p(c + 0.95, zb[li] + 1.1, 0)[0], y0 - 0.02, zb[li] + 1.0, 'Y', 0.7, 0.5, 0.28)
    clim(B, M, x1, y0 + 4.5, zb[nf] + 0.6, 'X', 0.8, 0.5, 0.28); parabole(B, M, x1 - 0.1, y0 + 2.4, zb[max(1, nf - 1)] + 2.0)
    buisson(B, M, x0 + 0.6, y0 - 0.2, 0.42, rng, [M.fleur_r, M.fleur_j]); buisson(B, M, x1 - 0.9, y0 - 0.3, 0.38, rng, [M.fleur_b])
    if p.get('rez', 'porche') == 'porche':
        for k in range(22): B.barre(M.fer, (x0 + 0.1 + k * (W - 0.4) / 21, -3.88, 0.12), (x0 + 0.1 + k * (W - 0.4) / 21, -3.88, 1.05), 0.03)
        B.barre(M.fer, (x0 + 0.1, -3.88, 1.05), (x1 - 0.3, -3.88, 1.05), 0.05); B.barre(M.fer, (x0 + 0.1, -3.88, 0.2), (x1 - 0.3, -3.88, 0.2), 0.04)
    sol_plat(B, M.gazon, x1 + 0.05, 4.05, y0 + 1.0, 4.05, 0.01); buisson(B, M, 3.85, 2.5, 0.38, rng, [M.fleur_r]); arbre(B, M, 3.85, -1.0, p.get('arbre_h', 3.2), 0.65, rng, 'conifere' if p.get('conifere', True) else 'feuillu')
    if p.get('rez') == 'commerce':   # étal et jardinières sur le trottoir
        for (sx0, mats) in ((x0 + 0.2, [M.pomme, M.orange]), (x0 + 1.7, [M.salade, M.citron])):
            B.cub(M.caisse, sx0, sx0 + 1.3, -4.55, -3.85, 0.65, 0.70, sans='z')
            for k in (0.05, 1.18): B.cub(M.caisse, sx0 + k, sx0 + k + 0.07, -4.53, -3.87, 0.0, 0.65)
            for r in range(3):
                xx = sx0 + 0.18 + r * 0.45; B.cub(M.caisse, xx - 0.19, xx + 0.19, -4.47, -3.93, 0.70, 0.88, sans='Z')
                for q in range(7): B.sphere(mats[(r + q) % 2], xx - 0.12 + (q % 3) * 0.12, -4.35 + (q // 3) * 0.15, 0.90 + rng.uniform(0, 0.04), 0.075, 6)
    return dict(top=top)


# ================================================================================================================================================================
# MOTEUR 3 : IMMEUBLE MODERNE (logements à loggias, barre à panneaux colorés, bureaux à bandeaux vitrés)
# ================================================================================================================================================================
def moderne_g(B, M, rng, p):
    """p : style (loggias / barre / bureaux), nf, W, D, cols, mat (béton / enduit), accent, attique (dernier niveau en retrait), toit (terrasse / pergola)."""
    base_materiaux(B, M, p, rng); parcelle(B, M)
    st = p.get('style', 'loggias'); nf = p.get('nf', 5); hf = p.get('hf', 3.0); hr = p.get('hr', 3.6)
    W = p.get('W', 7.4); D = p.get('D', 6.8); x0 = p.get('x0', -3.8); y0 = p.get('y0', -3.4); x1 = x0 + W; y1 = y0 + D; pr = 0.4
    mc = M.crepi if p.get('mur_c', 'crepi') == 'crepi' else (M.beton if p['mur_c'] == 'beton' else M.mur)
    zb = [0.0] + [hr + k * hf for k in range(nf)]; zt = hr + nf * hf
    ncol = p.get('cols', 3); cols = grille_cols(W, ncol, 1.2); colsx = grille_cols(D, p.get('colsx', 3), 1.1)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    att = p.get('attique', False); zcore = zt - (hf if att else 0.0)
    B.cub(mc, x0, x1 - pr, y0 + pr, y1, 0.0, zcore)
    ouv = []; fen = []
    wl = p.get('wl', 0.95) if st != 'barre' else 0.62
    if st == 'bureaux':
        # bandeaux vitrés continus par niveau, allèges en panneaux, brise-soleil horizontaux
        for li in range(1, nf):
            z = zb[li]; ouv.append((0.45, W - 0.45, z + 0.95, z + hf - 0.35))
        for li in range(1, nf): fen.append(li)
    else:
        for li in range(0, nf):
            z = zb[li]; hl = hr if li == 0 else hf
            for ci, c in enumerate(cols):
                if li == 0: continue
                if att and li == nf - 1: continue
                ouv.append((c - wl, c + wl, z + 0.55, z + hl - 0.35)); fen.append((c - wl, c + wl, z + 0.55, z + hl - 0.35, li, ci))
    mur(B, Fy, mc, mc, 0, W, hr - 0.45 if st != 'bureaux' else 0.0, zcore, ouv if st != 'bureaux' else ouv, 0.28)
    oux = []; fex = []
    for li in range(1, nf):
        z = zb[li]
        if att and li == nf - 1: continue
        if st == 'bureaux':
            oux.append((0.5, D - 0.5, z + 0.95, z + hf - 0.35)); continue
        for c in colsx: oux.append((c - wl * 0.85, c + wl * 0.85, z + 0.6, z + hf - 0.4)); fex.append(oux[-1] + (li,))
    mur(B, Fx, mc, mc, 0, D, hr - 0.45 if st != 'bureaux' else 0.0, zcore, oux, 0.28)
    # rez-de-chaussée : vitrine continue (le fond de la baie était noir) : verre éclairé, meneaux d'aluminium, soubassement
    hg = hr - 0.55
    for (F, Wf, vr) in ((Fy, W, 'allumee'), (Fx, D, 'sombre')):
        L.vitre(B, M, F, 0.55, Wf - 0.55, 0.45, hg, 0.22, vr, rng)
        for k in range(int((Wf - 1.1) / 1.5) + 2): u = 0.55 + k * (Wf - 1.1) / (int((Wf - 1.1) / 1.5) + 1); boite_f(B, M.alu, F, u - 0.04, u + 0.04, 0.0, hg, -0.04, 0.24)
        boite_f(B, M.alu, F, 0.5, Wf - 0.5, hg - 0.05, hg + 0.02, -0.04, 0.24); boite_f(B, M.beton, F, 0.0, Wf, 0.0, 0.45, -0.06, 0.0)
    # dalles saillantes (chaque niveau) et acrotère
    for li in range(1, nf + (0 if att else 1)):
        z = zb[li] if li < len(zb) else zt
        boite_f(B, M.beton, Fy, -0.02, W + 0.16, z - 0.22, z + 0.02, -0.16, 0.0); boite_f(B, M.beton, Fx, 0, D, z - 0.22, z + 0.02, -0.16, 0.0)
    # fenêtres / bandeaux
    if st == 'bureaux':
        M.verre_b = L.mat_verre_facade('verre_bur', p.get('verre', (0.05, 0.12, 0.16)), 0.02, 1.0)
        for (F, Wf) in ((Fy, W), (Fx, D)):
            for li in range(1, nf):
                if att and li == nf - 1: continue
                z = zb[li]; a, b, c, d = (0.45, W - 0.45, z + 0.95, z + hf - 0.35) if F is Fy else (0.5, D - 0.5, z + 0.95, z + hf - 0.35)
                B.qo(M.verre_b, [F.p(a, c, 0.18), F.p(b, c, 0.18), F.p(b, d, 0.18), F.p(a, d, 0.18)], F.n)
                n = int((b - a) / 1.45) + 1
                for k in range(n + 1): u = a + (b - a) * k / n; boite_f(B, M.alu, F, u - 0.035, u + 0.035, c, d, -0.03, 0.2)
                boite_f(B, M.alu, F, a, b, c - 0.04, c + 0.06, -0.03, 0.2); boite_f(B, M.alu, F, a, b, d - 0.06, d + 0.0, -0.03, 0.2)
                for k in range(2): boite_f(B, M.alu_c, F, a - 0.2, b + 0.2, d + 0.12 + k * 0.14, d + 0.16 + k * 0.14, -0.62, -0.02)   # brise-soleil
                boite_f(B, M.accent if (li % 3 == 0 and p.get('accent_b')) else M.beton, F, a - 0.45, b + 0.45, z + 0.02, z + 0.92, -0.05, 0.0)    # allège pleine
    else:
        for (a, b, c, d, li, ci) in fen:
            fenetre_moderne(B, M, Fy, a, b, c, d, 0.20, rng, nvant=2, cadre=M.alu)
            boite_f(B, M.beton, Fy, a - 0.04, b + 0.04, c - 0.06, c + 0.02, -0.06, 0.0)
            var = (li + ci) % 3
            if st == 'loggias' and var == 0:       # balcon-loggia : dalle + garde-corps de verre + côtés pleins
                bz = c - 0.45; boite_f(B, M.beton, Fy, a - 0.2, b + 0.2, bz - 0.12, bz, -0.95, 0.0); boite_f(B, M.verre_garde, Fy, a - 0.18, b + 0.18, bz + 0.0, bz + 1.0, -0.93, -0.90); boite_f(B, M.alu_c, Fy, a - 0.2, b + 0.2, bz + 1.0, bz + 1.04, -0.95, -0.88)
                for u in (a - 0.2, b + 0.2 - 0.04): boite_f(B, M.accent if p.get('accent_l', True) else M.beton, Fy, u, u + 0.04, bz, bz + 1.0, -0.95, 0.0)
            elif st == 'loggias' and var == 1:    # fenêtre avec allège bardée
                boite_f(B, M.bardage if p.get('bardage', True) else M.accent, Fy, a - 0.02, b + 0.02, c - 0.55, c - 0.04, -0.06, 0.0)
            elif st == 'barre' and (li + ci) % 2 == 0: boite_f(B, M.accent, Fy, a - 0.0, b + 0.0, c - 0.5, c - 0.04, -0.07, 0.0)
        for (a, b, c, d, li) in fex:
            fenetre_moderne(B, M, Fx, a, b, c, d, 0.20, rng, nvant=2, cadre=M.alu); boite_f(B, M.beton, Fx, a - 0.04, b + 0.04, c - 0.06, c + 0.02, -0.06, 0.0)
            if st == 'barre' and li % 2 == 1: boite_f(B, M.accent2, Fx, a, b, c - 0.5, c - 0.04, -0.07, 0.0)
        # bande verticale d'accent et escalier vitré à l'angle
        if p.get('accent_v', True):
            boite_f(B, M.accent2, Fy, W - 0.5, W + 0.1, hr - 0.4, zcore, -0.12, 0.0)
    # rez-de-chaussée : hall vitré, auvent, bardage
    B.qo(M.v_sombre, [Fy.p(0, 0, 0.5), Fy.p(W, 0, 0.5), Fy.p(W, hr - 0.45, 0.5), Fy.p(0, hr - 0.45, 0.5)], Fy.n)
    M.verre_h = L.mat_verre_facade('verre_hall', (0.05, 0.11, 0.15), 0.02, 0.6)
    n = int((W - 0.6) / 1.6) + 1
    for k in range(n):
        a = 0.3 + (W - 0.6) * k / n; b = 0.3 + (W - 0.6) * (k + 1) / n - 0.06
        B.qo(M.verre_h if k != n // 2 else M.v_allumee, [Fy.p(a, 0.2, 0.0), Fy.p(b, 0.2, 0.0), Fy.p(b, hr - 0.6, 0.0), Fy.p(a, hr - 0.6, 0.0)], Fy.n)
        boite_f(B, M.alu, Fy, a - 0.04, a + 0.04, 0.0, hr - 0.45, -0.05, 0.1)
    boite_f(B, M.alu, Fy, 0.0, W, hr - 0.62, hr - 0.45, -0.07, 0.1); boite_f(B, M.beton, Fy, 0.0, W + 0.16, 0.0, 0.25, -0.1, 0.1)
    boite_f(B, M.beton, Fy, W / 2 - 1.6, W / 2 + 1.6, hr - 0.55, hr - 0.4, -1.6, 0.0)     # auvent
    for u in (W / 2 - 1.5, W / 2 + 1.5): B.barre(M.alu, Fy.p(u, hr - 0.55, -1.5), Fy.p(u, 0.0, -1.5), 0.08)
    boite_f(B, M.beton, Fx, 0, D, 0.0, 0.25, -0.1, 0.1)
    # attique en retrait + toiture
    top = zt
    if att:
        ra = 1.1; B.cub(M.accent if p.get('att_acc') else mc, x0 + ra, x1 - ra - pr, y0 + ra + pr, y1 - ra, zcore, zt); top = zt
        Fa = face_moins_y(y0 + ra, x0 + ra); Wa = W - 2 * ra
        oa = [(0.35, Wa / 2 - 0.1, zcore + 0.2, zt - 0.35), (Wa / 2 + 0.1, Wa - 0.35, zcore + 0.2, zt - 0.35)]
        mur(B, Fa, M.accent if p.get('att_acc') else mc, mc, 0, Wa, zcore, zt, oa, 0.2)
        for (a, b, c, d) in oa: fenetre_moderne(B, M, Fa, a, b, c, d, 0.16, rng, nvant=2, cadre=M.alu)
        B.cub(M.beton, x0 - 0.1, x1 - pr + 0.0 + 0.1, y0 - 0.1, y1 + 0.1, zcore, zcore + 0.05, sans='z')
        B.cub(M.membrane, x0 + 0.1, x1 - pr - 0.1, y0 + 0.1 + 0.0, y0 + ra, zcore + 0.05, zcore + 0.09)
    B.cub(M.beton, x0 - 0.12, x1 + 0.08, y0 - 0.1, y1 + 0.1, zt, zt + 0.35, sans='z') if not att else B.cub(M.beton, x0 + 0.9, x1 - ra, y0 + 0.9, y1 - 0.9, zt, zt + 0.25, sans='z')
    zr0 = zt + (0.35 if not att else 0.25)
    if not att: B.cub(M.membrane, x0 + 0.1, x1 - 0.2, y0 + 0.2, y1 - 0.1, zr0, zr0 + 0.04)
    if p.get('toit_m', 'terrasse') == 'pergola' and not att:
        for (u, v) in ((x0 + 0.5, y0 + 0.5), (x1 - 1.2, y0 + 0.5), (x0 + 0.5, y0 + 3.0), (x1 - 1.2, y0 + 3.0)): B.cub(M.alu, u, u + 0.1, v, v + 0.1, zr0, zr0 + 2.5)
        for k in range(10): B.cub(M.bardage, x0 + 0.4, x1 - 1.1, y0 + 0.45 + k * 0.27, y0 + 0.6 + k * 0.27, zr0 + 2.5, zr0 + 2.6)
        B.cub(M.gazon, x0 + 0.6, x1 - 1.4, y0 + 3.4, y1 - 0.6, zr0 + 0.04, zr0 + 0.12)
        top = zr0 + 2.8
    else:
        # toit-terrasse : TOUT est posé sur la membrane (L.controle_toit) ; édicule + climatiseur sur plots au fond à droite, champ photovoltaïque régulier sur longrines devant
        if att: rx0, rx1, ry0, ry1, zrm = x0 + 0.9, x1 - ra, y0 + 0.9, y1 - 0.9, zr0
        else: rx0, rx1, ry0, ry1, zrm = x0 + 0.1, x1 - 0.2, y0 + 0.2, y1 - 0.1, zr0 + 0.04
        R = L.Toit(B, 'mod_toit', zrm, rx0, rx1, ry0, ry1, acrotere=0.0); zx0, zx1, zy0, zy1 = R.zone
        ex1 = zx1 - 0.06; ex0 = ex1 - 1.7; ey1 = zy1 - 0.06; ey0 = ey1 - 1.4
        te = L.edicule_toit(B, M, R, 'edicule', ex0, ex1, ey0, ey1, 1.7); yc_ = (ey0 + ey1) / 2
        L.clim_toit(B, M, R, 'clim', ex0 - 1.2, yc_, 'X'); L.gaine_toit(B, M, R, 'gaine', (ex0 - 0.85, yc_), (ex0, yc_))
        if p.get('pv', True):
            pw_, pd_, ec_, pas_ = 1.4, 0.95, 0.06, 1.35; ncol_ = int((zx1 - zx0 + ec_) / (pw_ + ec_)); nrow_ = int((ey0 - 0.4 - zy0 - pd_) / pas_) + 1 if ey0 - 0.4 - zy0 >= pd_ else 0
            if ncol_ >= 2 and nrow_ >= 1: L.pv_champ(B, M, R, 'pv', zx0 + (zx1 - zx0 - (ncol_ * pw_ + (ncol_ - 1) * ec_)) / 2, zy0, ncol_, nrow_, pw_, pd_, ec_, pas_)
        top = te + 0.4 if not att else te + 0.4
    if p.get('mat_lat'): pass
    # pied : massifs, arbres d'alignement, vélos
    sol_plat(B, M.gazon, x1 + 0.0, 4.05, y0 + 0.9, 4.05, 0.01)
    for (bx, by) in ((x0 + 0.6, -4.5), (x0 + 6.2, -4.45)): B.cub(M.pierre_l, bx - 0.45, bx + 0.45, by - 0.25, by + 0.25, 0.0, 0.42); buisson(B, M, bx, by, 0.45, rng, [M.fleur_b, M.fleur_r, M.fleur_j], h=0.8)
    arbre(B, M, 3.9, -2.3, p.get('arbre_h', 4.4), 1.0, rng); arbre(B, M, 3.85, 2.2, 3.5, 0.85, rng, 'conifere' if p.get('conifere') else 'feuillu')
    return dict(top=top)


# ================================================================================================================================================================
# CATALOGUE : identifiant -> moteur + paramètres + nombre d'étages visibles (celui de BATI_V du jeu). Les teintes, toits, jardins et gabarits diffèrent d'une variante à l'autre.
# ================================================================================================================================================================
def _m(fl, **k): k['eng'] = 'maison'; k['fl'] = fl; return k
def _i(fl, **k): k['eng'] = 'imm'; k['fl'] = fl; return k
def _o(fl, **k): k['eng'] = 'mod'; k['fl'] = fl; return k
def _h(fl, typ, var): return dict(eng='v1', fl=fl, typ=typ, var=var)


CATALOGUE = {
    # --- maisons à toit d'ardoise (familles pavillon/ardoise)
    'mai_h_b': _h(2, 'maison', 'b'),
    'mai_h_a': _h(2, 'maison', 'a'),
    'rap4_h_a': _h(4, 'rapport', 'a'), 'rap4_h_b': _h(4, 'rapport', 'b'),
    'mai_cr_a': _m(2, forme='croupe', nf=2, W=6.6, D=5.4, cols=3, colsx=2, mat='enduit', teinte='blanc', toit=('ardoise', 'bleutee'), volet='bleu', porte='vert', lucarne=2.1, arbre='g'),
    'mai_pgx_a': _m(2, forme='pignon_x', nf=2, W=6.8, D=5.2, cols=3, colsx=2, mat='enduit', teinte='gris', toit=('ardoise', 'noire'), volet='rouge', cadre='blanc', arbre='d', cloture='muret', chem=[(-1.2, -0.2, 1.8, 0.7, 2)]),
    'mai_pgy_a': _m(2, forme='pignon_y', nf=2, W=5.6, D=6.0, cols=2, colsx=3, mat='enduit', teinte='sable', toit=('ardoise', 'chaude'), volet='vert', porte='rouge', arbre='g', porte_u=1.2, cloture='lisses'),
    'mai_bg_a': _m(1, forme='croupe', nf=1, W=7.6, D=4.8, x0=-3.9, cols=4, colsx=2, mat='enduit', teinte='creme', toit=('ardoise', 'noire'), volet='gris', volets=True, arbre='d', conifere=True, pente=0.55, chainage=False, porte_u=1.1),
    'mai_gar_a': _m(1, forme='pignon_x', nf=1, W=5.2, D=5.6, x0=-3.8, cols=2, colsx=2, mat='brique', teinte='rouge', toit=('ardoise', 'bleutee'), volet='blanc', cadre='blanc', garage=2.9, arbre='g', cloture='haie', chainage=False, porte_u=1.0),
    'mai_bow_a': _m(2, forme='croupe', nf=2, W=6.8, D=5.4, cols=3, colsx=2, mat='enduit', teinte='sauge', toit=('ardoise', 'verte'), volet='blanc', porte='bleu', bow=2, arbre='gd', porte_u=1.1, chem=[(0.6, 0.4, 1.9, 0.8, 2)]),
    # --- maisons à toit de tuiles (familles pavillon/tuile)
    'mai_cr_t': _m(2, forme='croupe', nf=2, W=6.6, D=5.4, cols=3, colsx=2, mat='enduit', teinte='ocre', toit=('tuile', 'terre'), volet='vert', porte='bleu', lucarne=3.4, arbre='g'),
    'mai_pgx_t': _m(2, forme='pignon_x', nf=2, W=6.8, D=5.2, cols=3, colsx=2, mat='enduit', teinte='rose', toit=('tuile', 'brune'), volet='bleu', arbre='d', cloture='lisses', chem=[(-1.2, -0.2, 1.8, 0.7, 2)]),
    'mai_pgy_t': _m(2, forme='pignon_y', nf=2, W=5.6, D=6.0, cols=2, colsx=3, mat='enduit', teinte='blanc', toit=('tuile', 'orange'), volet='rouge', porte='vert', arbre='gd', porte_u=1.2, cloture='muret'),
    'mai_bg_t': _m(1, forme='croupe', nf=1, W=7.6, D=4.8, x0=-3.9, cols=4, colsx=2, mat='enduit', teinte='jaune', toit=('tuile', 'flammee'), volet='brun', arbre='g', pente=0.6, chainage=False, porte_u=1.1),
    'mai_gar_t': _m(1, forme='pignon_x', nf=1, W=5.2, D=5.6, x0=-3.8, cols=2, colsx=2, mat='enduit', teinte='sable', toit=('tuile', 'terre'), volet='vert', garage=2.9, arbre='d', cloture='haie', chainage=False, porte_u=1.0),
    'mai_bow_t': _m(2, forme='croupe', nf=2, W=6.8, D=5.4, cols=3, colsx=2, mat='brique', teinte='orange', toit=('tuile', 'brune'), volet='blanc', cadre='blanc', porte='vert', bow=0, arbre='gd', lucarne=4.6, porte_u=1.6, chem=[(0.6, 0.4, 1.9, 0.8, 2)]),
    # --- maisons modernes (quartiers modernes)
    'mai_cube_a': _m(2, forme='plat', nf=2, W=6.4, D=5.6, cols=2, colsx=2, mat='enduit', teinte='blanc', cadre='anthracite', volets=False, linteaux=False, toit=('ardoise', 'noire'), porte='anthracite', arbre='gd', cloture='haie', chainage=False, petits_bois=0, porte_u=1.1),
    'mai_cube_b': _m(1, forme='mono', nf=1, W=7.2, D=5.0, cols=3, colsx=2, mat='enduit', teinte='gris', cadre='anthracite', volets=False, toit=('ardoise', 'noire'), porte='bois', arbre='d', cloture='haie', conifere=True, garage=2.6, chainage=False, petits_bois=0, porte_u=1.0),
    'mai_cube_c': _m(3, forme='plat', nf=3, W=5.4, D=5.2, x0=-3.5, cols=2, colsx=2, mat='enduit', teinte='creme', cadre='anthracite', volets=False, porte='rouge', arbre='d', cloture='lisses', chainage=False, petits_bois=0, porte_u=1.1),
    # --- maisons de ville (R+2) : travée étroite, pignon ou toit plat
    'mdv_br_a': _i(3, nf=2, W=5.4, D=6.4, x0=-3.5, y0=-3.3, cols=2, colsx=3, mat='brique', teinte='rouge', pierre='creme', cadre='blanc', porte='vert', toit_forme='pignon', toit=('ardoise', 'noire'), bal='aucun', cornic=False, bandeaux=True, encadre=True, clef=False, volets_i=False, arbre_h=2.6),
    'mdv_en_a': _i(3, nf=2, W=5.4, D=6.4, x0=-3.5, y0=-3.3, cols=2, colsx=3, mat='enduit', teinte='sable', pierre='creme', cadre='vert', porte='bleu', toit_forme='ardoise', toit=('ardoise', 'bleutee'), bal='fer', cornic=True, bandeaux=True, rise=1.9, chem=[(-1.2, 0.6, 2.0, 0.9, 2)]),
    'mdv_br_b': _i(3, nf=2, W=5.6, D=6.4, x0=-3.6, y0=-3.3, cols=2, colsx=3, mat='brique', teinte='jaune', pierre='blonde', cadre='anthracite', porte='rouge', toit_forme='plat', bal='mixte', cornic=True, bandeaux=True, volets_i=False),
    # --- immeubles de rapport 4 niveaux (rez + 3)
    'rap4_br_a': _i(4, nf=3, cols=3, mat='brique', teinte='rouge', pierre='creme', cadre='vert', porte='vert', toit_forme='ardoise', toit=('ardoise', 'noire'), bal='mixte', bal_niv=1),
    'rap4_en_a': _i(4, nf=3, cols=2, W=5.5, x0=-1.6, D=6.6, aile=1, aile_w=2.2, mat='enduit', teinte='sable', pierre='blonde', cadre='blanc', porte='bleu', toit_forme='plat', bal='filant', bal_niv=1, volets_i=True, volet='vert'),
    'rap4_pi_a': _i(4, nf=3, cols=3, mat='pierre', teinte='grise', pierre='creme', cadre='anthracite', porte='anthracite', toit_forme='ardoise', toit=('ardoise', 'bleutee'), bal='fer', lucarnes=[1.4, 5.9], rise=2.0),
    'rap4_br_c': _i(4, nf=3, cols=3, D=6.0, y0=-3.2, mat='brique', teinte='jaune', pierre='blonde', cadre='blanc', porte='rouge', toit_forme='pignon', toit=('ardoise', 'chaude'), bal='aucun', volets_i=False),
    'rap4_co_a': _i(4, nf=3, cols=3, rez='commerce', mat='brique', teinte='brune', pierre='creme', cadre='creme', toit_forme='ardoise', toit=('ardoise', 'noire'), bal='fer', dev=(0.09, 0.27, 0.19), toile=((0.78, 0.12, 0.10), (0.93, 0.89, 0.80))),
    'rap4_co_b': _i(4, nf=3, cols=3, rez='commerce', mat='enduit', teinte='creme', pierre='blonde', cadre='vert', toit_forme='plat', bal='mixte', dev=(0.08, 0.16, 0.32), toile=((0.12, 0.28, 0.58), (0.93, 0.89, 0.80)), volets_i=True, volet='bleu'),
    # --- immeubles 5 niveaux (rez + 4)
    'rap5_br_a': _i(5, nf=4, cols=3, mat='brique', teinte='orange', pierre='creme', cadre='blanc', porte='bleu', toit_forme='ardoise', toit=('ardoise', 'bleutee'), bal='fer', lucarnes=[3.6]),
    'rap5_en_a': _i(5, nf=4, cols=3, W=5.6, x0=-1.7, D=7.2, aile=2, aile_w=2.2, mat='enduit', teinte='gris', pierre='blonde', cadre='blanc', toit_forme='plat', bal='mixte', bal_niv=2, cornic=True),
    'rap5_pi_a': _i(5, nf=4, cols=3, mat='pierre', teinte='blonde', pierre='creme', cadre='anthracite', toit_forme='mansarde', bal='mixte', bal_niv=2, lucarnes=[1.3, 3.75, 6.2]),
    'rap5_br_b': _i(5, nf=4, cols=4, W=7.7, D=6.2, y0=-3.0, mat='brique', teinte='lie', pierre='grise', cadre='anthracite', porte='anthracite', toit_forme='plat', bal='fer'),
    'rap5_en_b': _i(5, nf=4, cols=3, mat='enduit', teinte='jaune', pierre='creme', cadre='vert', toit_forme='ardoise', toit=('ardoise', 'chaude'), bal='filant', bal_niv=2, volets_i=True, volet='vert'),
    # --- immeubles 3 niveaux (rez + 2)
    'rap3_br_a': _i(3, nf=2, cols=3, mat='brique', teinte='brune', pierre='creme', cadre='blanc', porte='rouge', toit_forme='ardoise', toit=('ardoise', 'noire'), bal='fer', rise=1.9),
    'rap3_en_a': _i(3, nf=2, cols=2, W=5.6, x0=-1.7, aile=1, aile_w=2.0, mat='enduit', teinte='rose', pierre='creme', cadre='blanc', porte='bleu', toit_forme='plat', bal='mixte', volets_i=True, volet='gris'),
    'rap3_br_b': _i(3, nf=2, cols=4, W=7.8, mat='brique', teinte='rouge', pierre='blonde', cadre='vert', toit_forme='pignon', toit=('ardoise', 'bleutee'), bal='aucun', volets_i=False),
    # --- haussmanniens (6 niveaux) : les deux modèles faits main + deux variantes générées
    'hau6_a': _h(6, 'haussmann', 'a'), 'hau6_b': _h(6, 'haussmann', 'b'),
    'hau6_pi_a': _i(6, nf=5, cols=3, mat='pierre', teinte='creme', pierre='blonde', cadre='anthracite', toit_forme='mansarde', bal='filant', bal_niv=2, lucarnes=[1.3, 3.75, 6.2]),
    'hau6_pi_b': _i(6, nf=5, cols=4, W=7.8, mat='pierre', teinte='chaude', pierre='creme', cadre='blanc', toit_forme='mansarde', bal='mixte', bal_niv=2, lucarnes=[1.0, 2.9, 4.8, 6.7][:4]),
    # --- résidences modernes
    'res5_lo_a': _o(5, style='loggias', nf=5, cols=3, mur_c='crepi', crepi=(0.90, 0.80, 0.62), accent=(0.78, 0.30, 0.18), attique=False, toit_m='pergola'),
    'res5_lo_b': _o(5, style='loggias', nf=5, cols=3, mur_c='beton', accent=(0.16, 0.38, 0.46), accent_l=True, attique=True, bardage=True),
    'res6_lo_c': _o(6, style='loggias', nf=6, cols=3, W=7.6, mur_c='crepi', crepi=(0.88, 0.70, 0.46), accent=(0.86, 0.66, 0.20), accent_v=True, attique=True, att_acc=True),
    'res5_ba_a': _o(5, style='barre', nf=5, cols=4, W=7.8, D=5.6, y0=-2.8, mur_c='crepi', crepi=(0.86, 0.66, 0.58), accent=(0.74, 0.28, 0.20), accent2=(0.18, 0.36, 0.52), toit_m='terrasse', accent_v=False),
    'res5_ba_b': _o(5, style='barre', nf=5, cols=4, W=7.8, D=5.6, y0=-2.8, mur_c='beton', accent=(0.24, 0.52, 0.44), accent2=(0.86, 0.72, 0.30), toit_m='terrasse', accent_v=False),
    'res4_lo_d': _o(4, style='loggias', nf=4, cols=3, W=7.0, mur_c='crepi', crepi=(0.62, 0.70, 0.74), accent=(0.30, 0.50, 0.30), attique=False, toit_m='terrasse', bardage=False),
    # --- bureaux bas (4 niveaux)
    'bur4_a': _o(4, style='bureaux', nf=4, mur_c='crepi', crepi=(0.74, 0.70, 0.62), verre=(0.04, 0.10, 0.16), attique=False, toit_m='terrasse'),
    'bur4_b': _o(4, style='bureaux', nf=4, mur_c='crepi', crepi=(0.46, 0.48, 0.52), verre=(0.06, 0.13, 0.11), accent=(0.78, 0.30, 0.18), accent_b=True, toit_m='terrasse'),
    'bur4_c': _o(4, style='bureaux', nf=4, mur_c='beton', verre=(0.09, 0.12, 0.17), W=7.8, D=6.4, toit_m='pergola'),
    # --- boutiques de quartier (R+1 / R+2)
    'bou3_a': _h(3, 'boutique', 'a'), 'bou3_b': _h(3, 'boutique', 'b'),
    'bou3_c': _i(3, nf=2, W=6.6, D=6.4, x0=-3.5, cols=2, rez='commerce', mat='brique', teinte='rouge', pierre='creme', cadre='blanc', toit_forme='pignon', toit=('tuile', 'terre'), bal='aucun', dev=(0.30, 0.12, 0.10), toile=((0.10, 0.30, 0.20), (0.93, 0.89, 0.80)), cornic=False),
    'bou3_d': _i(3, nf=2, W=7.0, D=6.4, x0=-3.6, cols=3, rez='commerce', mat='enduit', teinte='bleu', pierre='creme', cadre='blanc', toit_forme='plat', bal='fer', dev=(0.16, 0.16, 0.18), toile=((0.85, 0.65, 0.12), (0.93, 0.89, 0.80)), volets_i=True, volet='blanc'),
}


def _e(fl, modele, cx=1, cy=1, **k): k.update(eng='eq', fl=fl, cx=cx, cy=cy, modele=modele); return k


def eq_g(B, M, rng, p):
    base_materiaux(B, M, p, rng); EQ.mat_ep(M, p); EQ2.mat2(M, p)
    (EQ2.RECETTES_B if p.get('plan') == 'b' else EQ.RECETTES)[p['modele']](B, M, rng, p)


def eq2_g(B, M, rng, p):
    base_materiaux(B, M, p, rng); EQ.mat_ep(M, p); EQ2.mat2(M, p); EQ2.RECETTES[p['modele']](B, M, rng, p)


def hab2_g(B, M, rng, p):
    base_materiaux(B, M, p, rng); EQ.mat_ep(M, p); EQ2.mat2(M, p); HAB2.H['mat_mur'] = mat_mur; HAB2.PLANS[p['plan_h']](B, M, rng, p)


def _h(fl, plan_h, **k): k.update(eng='hab2', fl=fl, cx=1, cy=1, plan_h=plan_h); k.setdefault('zk', None); return k


def _s(fl, modele, cx=1, cy=1, zk=None, **k): k.update(eng='eq2', fl=fl, cx=cx, cy=cy, modele=modele); k['zk'] = zk; return k


_ARD = ('ardoise', 'bleutee')
CATALOGUE.update({
    # --- équipements publics
    'eq_police_a': _e(3, 'police', mat='pierre', teinte='grise', pierre='grise', toit=_ARD, cadre='anthracite'),
    'eq_police_b': _e(3, 'police', mat='brique', teinte='brune', pierre='creme', toit=('ardoise', 'noire'), cadre='blanc', forme='croupe', plan='b'),
    'eq_pompiers_a': _e(2, 'pompiers', mat='brique', teinte='rouge', pierre='creme', toit=('ardoise', 'noire'), cadre='blanc'),
    'eq_pompiers_b': _e(2, 'pompiers', mat='brique', teinte='orange', pierre='grise', toit=('ardoise', 'chaude'), cadre='anthracite', forme='pignon', plan='b'),
    'eq_maternelle_a': _e(1, 'maternelle', mat='enduit', teinte='jaune', pierre='creme', toit=('tuile', 'orange'), cadre='blanc', panneau=(0.92, 0.78, 0.36)),
    'eq_maternelle_b': _e(1, 'maternelle', mat='enduit', teinte='sauge', pierre='creme', toit=('tuile', 'terre'), cadre='blanc', panneau=(0.60, 0.74, 0.60), plan='b'),
    'eq_creche_a': _e(1, 'creche', mat='enduit', teinte='creme', pierre='creme', toit=('tuile', 'orange'), cadre='blanc', panneau=(0.60, 0.78, 0.62), panneau2=(0.92, 0.62, 0.30)),
    'eq_creche_b': _e(1, 'creche', mat='enduit', teinte='rose', pierre='creme', toit=('tuile', 'terre'), cadre='blanc', panneau=(0.58, 0.72, 0.82), panneau2=(0.88, 0.58, 0.60), plan='b'),
    'eq_college_a': _e(3, 'college', cx=2, cy=2, mat='brique', teinte='orange', pierre='creme', toit=('ardoise', 'noire'), cadre='blanc', panneau=(0.86, 0.84, 0.78), panneau2=(0.18, 0.32, 0.50)),
    'eq_college_b': _e(3, 'college', cx=2, cy=2, mat='enduit', teinte='sable', pierre='creme', toit=('tuile', 'terre'), cadre='blanc', panneau=(0.86, 0.84, 0.78), panneau2=(0.20, 0.42, 0.30), plan='b'),
    'eq_lycee_a': _e(4, 'lycee', cx=3, cy=2, mat='pierre', teinte='blonde', pierre='creme', toit=_ARD, cadre='blanc'),
    'eq_lycee_b': _e(4, 'lycee', cx=3, cy=2, mat='brique', teinte='jaune', pierre='creme', toit=('ardoise', 'noire'), cadre='blanc', plan='b'),
    'eq_mairie_a': _e(4, 'mairie', cx=2, cy=2, mat='pierre', teinte='creme', pierre='creme', toit=_ARD, cadre='blanc'),
    'eq_mairie_b': _e(4, 'mairie', cx=2, cy=2, mat='pierre', teinte='chaude', pierre='creme', toit=('ardoise', 'verte'), cadre='blanc', plan='b'),
    'eq_hopital_a': _e(6, 'hopital', cx=3, cy=3, mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.90, 0.91, 0.92), panneau2=(0.14, 0.34, 0.56)),
    'eq_hopital_b': _e(6, 'hopital', cx=3, cy=3, mat='enduit', teinte='creme', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.90, 0.88, 0.82), panneau2=(0.12, 0.44, 0.42), plan='b'),
    # --- commerces
    'eq_super_a': _e(1, 'supermarche', cx=2, cy=2, mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.90, 0.90, 0.88), panneau2=(0.80, 0.14, 0.10)),
    'eq_super_b': _e(1, 'supermarche', cx=2, cy=2, mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.88, 0.88, 0.84), panneau2=(0.12, 0.40, 0.22), plan='b'),
    'eq_hyper_a': _e(1, 'hypermarche', cx=3, cy=3, mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.90, 0.90, 0.88), panneau2=(0.12, 0.24, 0.52)),
    'eq_hyper_b': _e(1, 'hypermarche', cx=3, cy=3, mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.88, 0.88, 0.84), panneau2=(0.86, 0.46, 0.08), plan='b'),
    'eq_marche_a': _e(1, 'marche', mat='brique', teinte='jaune', pierre='creme', toit=_ARD, cadre='vert'),
    'eq_marche_b': _e(1, 'marche', mat='enduit', teinte='ocre', pierre='creme', toit=('ardoise', 'chaude'), cadre='bois', plan='b'),
    'eq_banque_a': _e(3, 'banque', mat='pierre', teinte='creme', pierre='creme', toit=_ARD, cadre='blanc'),
    'eq_banque_b': _e(3, 'banque', mat='pierre', teinte='grise', pierre='grise', toit=_ARD, cadre='anthracite', plan='b'),
    'eq_agence_a': _e(3, 'agence', mat='enduit', teinte='creme', pierre='creme', toit=_ARD, cadre='anthracite', panneau2=(0.12, 0.30, 0.50)),
    'eq_agence_b': _e(3, 'agence', mat='brique', teinte='rose', pierre='creme', toit=_ARD, cadre='blanc', panneau2=(0.60, 0.14, 0.12), plan='b'),
    # --- tertiaire et logistique (équipements du joueur)
    'eq_siege_a': _e(11, 'siege', cx=2, cy=2, mat='pierre', teinte='grise', pierre='grise', toit=_ARD, cadre='anthracite', verre=(0.04, 0.09, 0.13)),
    'eq_rd_a': _e(3, 'rd', mat='enduit', teinte='blanc', pierre='grise', toit=_ARD, cadre='anthracite', panneau=(0.90, 0.91, 0.90), panneau2=(0.24, 0.28, 0.33)),
    'eq_entrepot_a': _e(1, 'entrepot', mat='enduit', teinte='gris', pierre='grise', toit=_ARD, cadre='anthracite', acier=(0.50, 0.54, 0.56), acier2=(0.14, 0.24, 0.40)),
    'eq_entrepot_b': _e(1, 'entrepot', mat='enduit', teinte='gris', pierre='grise', toit=_ARD, cadre='anthracite', acier=(0.60, 0.58, 0.50), acier2=(0.50, 0.14, 0.10), plan='b'),
    'eq_datacenter_a': _e(2, 'datacenter', cx=5, cy=4, mat='enduit', teinte='gris', pierre='grise', toit=_ARD, cadre='anthracite', acier=(0.46, 0.50, 0.54), acier2=(0.10, 0.12, 0.16)),
})


def _tw(fl, tour, zk, **k): return _s(fl, 'tour', zk=zk, tour=tour, **k)


CATALOGUE.update({
    # --- tours et gratte-ciel (1 case, hautes : compression propre)
    'tw12_a': _tw(12, 'tw12_a', 0.60, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, panneau=(0.84, 0.83, 0.78), panneau2=(0.16, 0.30, 0.46), verre=(0.05, 0.10, 0.14)),
    'tw12_b': _tw(12, 'tw12_b', 0.60, mat='pierre', teinte='creme', pierre='creme', cadre='blanc', toit=_ARD, verre=(0.04, 0.11, 0.16)),
    'tw_vitre_a': _tw(8, 'tw_vitre', 0.64, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, verre=(0.05, 0.14, 0.16)),
    'tw_verre_a': _tw(14, 'tw_verre', 0.58, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, verre=(0.05, 0.12, 0.18)),
    'tw25_a': _tw(25, 'tw25_a', 0.51, mat='pierre', teinte='blonde', pierre='creme', cadre='blanc', toit=_ARD, verre=(0.05, 0.11, 0.15)),
    'tw25_b': _tw(25, 'tw25_b', 0.51, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, panneau=(0.82, 0.80, 0.74), panneau2=(0.50, 0.14, 0.10), verre=(0.06, 0.12, 0.14)),
    'tw40_a': _tw(40, 'tw40_a', 0.505, mat='pierre', teinte='chaude', pierre='creme', cadre='blanc', toit=_ARD, verre=(0.05, 0.10, 0.15)),
    'tw40_b': _tw(40, 'tw40_b', 0.505, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, panneau2=(0.14, 0.34, 0.56), verre=(0.04, 0.12, 0.18)),
    'tw60_a': _tw(60, 'tw60_a', 0.485, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, verre=(0.04, 0.10, 0.16)),
    'tw60_b': _tw(60, 'tw60_b', 0.485, mat='pierre', teinte='blonde', pierre='creme', cadre='blanc', toit=_ARD, panneau=(0.86, 0.80, 0.66)),
    'tw_log_a': _tw(16, 'tw_log', 0.55, mat='enduit', teinte='creme', pierre='creme', cadre='blanc', toit=_ARD),
    'tw_tech_a': _tw(18, 'tw_tech', 0.54, mat='pierre', teinte='grise', pierre='grise', cadre='anthracite', toit=_ARD, accent2=(0.12, 0.46, 0.50), verre=(0.03, 0.07, 0.11)),
    'tw_bur_a': _tw(20, 'tw_bur', 0.53, mat='pierre', teinte='chaude', pierre='creme', cadre='blanc', toit=_ARD, panneau=(0.82, 0.78, 0.68)),
    # --- bâtiments spéciaux
    'spc_hotel_a': _s(8, 'hotel', zk=0.66, mat='pierre', teinte='creme', pierre='creme', cadre='blanc', toit=('ardoise', 'bleutee')),
    'spc_gare_a': _s(2, 'gare', cx=3, cy=2, mat='pierre', teinte='blonde', pierre='creme', cadre='blanc', toit=_ARD, verre=(0.07, 0.13, 0.15)),
    'spc_eglise_a': _s(3, 'eglise', zk=0.82, mat='pierre', teinte='blonde', pierre='creme', cadre='blanc', toit=_ARD),
    'spc_stade_a': _s(2, 'stade', cx=2, cy=2, mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_parking_a': _s(5, 'parking', zk=0.70, mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD, panneau2=(0.12, 0.28, 0.52)),
    'spc_station_a': _s(1, 'station', mat='enduit', teinte='blanc', pierre='grise', cadre='anthracite', toit=_ARD, panneau=(0.90, 0.90, 0.88)),
    'spc_recharge_a': _s(1, 'recharge', mat='enduit', teinte='blanc', pierre='grise', cadre='anthracite', toit=_ARD, panneau=(0.90, 0.91, 0.90)),
    'spc_usine1_a': _s(1, 'usine', taille=1, mat='brique', teinte='brune', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_usine2_a': _s(1, 'usine', cx=2, taille=2, mat='brique', teinte='rouge', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_usine3_a': _s(1, 'usine', cx=2, cy=2, taille=3, mat='brique', teinte='brune', pierre='grise', cadre='anthracite', toit=_ARD, tole=(0.60, 0.62, 0.60), tole2=(0.22, 0.34, 0.46)),
    'spc_usine4_a': _s(1, 'usine', cx=3, cy=3, taille=4, mat='brique', teinte='orange', pierre='grise', cadre='anthracite', toit=_ARD, tole=(0.56, 0.58, 0.58), tole2=(0.40, 0.14, 0.10)),
    'spc_fonderie_a': _s(1, 'usine', taille=0, mat='brique', teinte='lie', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_port_a': _s(1, 'port', cx=2, cy=2, mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_plant_a': _s(1, 'energie', cx=2, centrale='plant', mat='brique', teinte='brune', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_nuclear_a': _s(1, 'energie', cx=3, cy=3, centrale='nuclear', mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_wind_a': _s(1, 'energie', centrale='wind', mat='enduit', teinte='blanc', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_pylon_a': _s(1, 'energie', centrale='pylon', mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_solar_a': _s(1, 'energie', cx=5, cy=4, centrale='solar', mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_puits_a': _s(1, 'puits', puits='oil', mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'spc_gaz_a': _s(1, 'puits', puits='gaz', mat='enduit', teinte='gris', pierre='grise', cadre='anthracite', toit=_ARD),
    'eq_mall_a': _s(2, 'mall', cx=2, cy=2, mat='enduit', teinte='creme', pierre='creme', cadre='anthracite', toit=_ARD, panneau=(0.90, 0.86, 0.78), panneau2=(0.55, 0.38, 0.16)),
    'spc_tv_a': _s(2, 'tv', mat='enduit', teinte='blanc', pierre='grise', cadre='anthracite', toit=_ARD, panneau=(0.88, 0.88, 0.90), panneau2=(0.14, 0.18, 0.40)),
})


# --- habitat v4 (audit ville entière) : volumes réellement différents (rangées de maisons de ville, barres, plots, résidences en cour, immeubles d'angle à tourelle, lofts, chalets, villas en L, bungalows, maisons à cubes décalés)
CATALOGUE.update({
    'hab_rg_a': _h(4, 'rangee', xs=(-4.0, -1.0, 1.4, 4.0), nfs=(3, 4, 3), rises=(1.6, 2.4, 1.4), toits=('pignon_y', 'ardoise', 'pignon_y'), murs=[('brique', 'rouge'), ('enduit', 'creme'), ('brique', 'brune')], toit=('ardoise', 'noire'), cadre='blanc', salete=0.34),
    'hab_rg_b': _h(3, 'rangee', xs=(-4.0, -1.6, 0.7, 4.0), nfs=(2, 3, 2), rises=(1.8, 1.6, 2.0), toits=('pignon_y', 'pignon_y', 'pignon_y'), murs=[('enduit', 'rose'), ('enduit', 'blanc'), ('enduit', 'sauge')], toit=('tuile', 'terre'), cadre='blanc', salete=0.4, balcon=False),
    'hab_rg_c': _h(5, 'rangee', xs=(-4.0, -2.2, 0.6, 4.0), nfs=(4, 5, 3), rises=(1.4, 1.4, 2.2), toits=('plat', 'plat', 'pignon_y'), murs=[('brique', 'orange'), ('enduit', 'gris'), ('brique', 'jaune')], toit=('ardoise', 'bleutee'), cadre='anthracite', salete=0.3),
    'hab_mi_a': _h(3, 'mitoyen_b', murs=[('brique', 'orange'), ('enduit', 'blanc')], toit=('ardoise', 'bleutee'), cadre='vert', salete=0.36),
    'hab_mi_b': _h(3, 'mitoyen_b', murs=[('enduit', 'ocre'), ('brique', 'rose')], toit=('tuile', 'brune'), cadre='blanc', salete=0.42),
    'hab_ba_a': _h(5, 'barre', nf=5, murs=[('enduit', 'blanc')], salete=0.45, accent=(0.74, 0.28, 0.20), accent2=(0.18, 0.36, 0.52)),
    'hab_ba_b': _h(4, 'barre', nf=4, murs=[('brique', 'orange')], salete=0.35),
    'hab_pl_a': _h(7, 'plot', nf=7, murs=[('enduit', 'creme'), ('enduit', 'gris')], salete=0.35),
    'hab_pl_b': _h(6, 'plot', nf=6, murs=[('brique', 'rose'), ('enduit', 'sable')], salete=0.4),
    'hab_co_a': _h(4, 'cour', nf=4, toit_t='plat', toit=('ardoise', 'noire'), murs=[('brique', 'rouge'), ('brique', 'orange')], salete=0.3),
    'hab_co_b': _h(5, 'cour', nf=5, toit_t='ardoise', toit=('ardoise', 'bleutee'), murs=[('enduit', 'blanc'), ('pierre', 'creme')], salete=0.35, pierre='creme'),
    'hab_an_a': _h(5, 'angle', nf=5, murs=[('pierre', 'blonde'), ('pierre', 'blonde')], toit=('ardoise', 'bleutee'), pierre='blonde', salete=0.3),
    'hab_an_b': _h(4, 'angle', nf=4, murs=[('brique', 'rouge'), ('enduit', 'creme')], toit=('ardoise', 'noire'), salete=0.38),
    'hab_ma_a': _h(4, 'mansard', murs=[('pierre', 'grise')], toit=('ardoise', 'noire'), pierre='creme', salete=0.3),
    'hab_ma_b': _h(4, 'mansard', murs=[('enduit', 'jaune')], toit=('ardoise', 'chaude'), salete=0.36),
    'hab_lo_a': _h(4, 'loft', murs=[('brique', 'brune')], toit=('ardoise', 'noire'), cadre='anthracite', salete=0.4),
    'hab_ch_a': _h(2, 'chalet', murs=[('enduit', 'blanc')], toit=('tuile', 'brune'), cadre='bois', salete=0.35),
    'hab_vl_a': _h(2, 'villa_l', murs=[('enduit', 'sable'), ('enduit', 'blanc')], toit=('tuile', 'orange'), cadre='blanc', salete=0.3),
    'hab_vl_b': _h(2, 'villa_l', murs=[('brique', 'jaune'), ('enduit', 'gris')], toit=('ardoise', 'verte'), cadre='anthracite', salete=0.34),
    'hab_bu_a': _h(1, 'bungalow', murs=[('enduit', 'rose')], toit=('tuile', 'terre'), cadre='blanc', salete=0.3),
    'hab_bu_b': _h(1, 'bungalow', murs=[('brique', 'brune')], toit=('ardoise', 'chaude'), cadre='bois', salete=0.34),
    'hab_cu_a': _h(2, 'cubes', murs=[('enduit', 'blanc')], toit=('ardoise', 'noire'), cadre='anthracite', salete=0.25),
})


# --- industrie et énergie v4 (audit ville entière) : halls de teintes différentes, tuyauteries, cuves, colonnes, passerelles, panaches de fumée/vapeur, tours à nervures
_I = dict(mat='brique', teinte='brune', pierre='grise', cadre='anthracite', toit=_ARD)
CATALOGUE.update({
    'spc_usine1_b': _s(1, 'ind_usine', taille=1, pal='b', **_I), 'spc_usine1_c': _s(1, 'ind_usine', taille=1, pal='c', **_I),
    'spc_usine2_b': _s(1, 'ind_usine', cx=2, taille=2, pal='b', **_I), 'spc_usine2_c': _s(1, 'ind_usine', cx=2, taille=2, pal='d', **_I),
    'spc_usine3_b': _s(1, 'ind_usine', cx=2, cy=2, taille=3, pal='c', **_I), 'spc_usine3_c': _s(1, 'ind_usine', cx=2, cy=2, taille=3, pal='d', **_I),
    'spc_usine4_b': _s(1, 'ind_usine', cx=3, cy=3, taille=4, pal='b', **_I), 'spc_usine4_c': _s(1, 'ind_usine', cx=3, cy=3, taille=4, pal='c', **_I),
    'spc_gymnase_a': _s(2, 'gymnase', cx=2, cy=2, pal='c', **_I),
    'spc_fonderie_b': _s(1, 'ind_usine', taille=0, pal='d', **_I),
    'spc_plant_b': _s(1, 'ind_thermique', cx=2, pal='c', **_I), 'spc_nuclear_b': _s(1, 'ind_nucleaire', cx=3, cy=3, pal='c', **_I),
})


def construire_scene(id_, ppc, samples, hm, soleil, ciel):
    """Crée la scène (caméra du jeu, soleil) et le Builder rempli pour la variante ; renvoie (sc, co, cam, B)."""
    cases = (CATALOGUE[id_].get('cx', 1), CATALOGUE[id_].get('cy', 1))
    cam = C.camera_case(CASE_M, cases, ppc, hm, marge_px=int(24 * ppc / 396))
    sc, co = L.preparer(cam, samples, soleil, ciel)
    ok, mes = C.verifier_camera(sc, co, cam, CASE_M, cases, ppc)
    if not ok: raise RuntimeError('CAMERA ECHEC %s' % (mes,))
    if GPU: _gpu(sc)
    cat = dict(CATALOGUE[id_]); eng = cat.pop('eng'); cat.pop('fl', None); cat.pop('zk', None)
    M = materiaux_extra(L.materiaux_communs()); B = Bt(id_); rng = random.Random(abs(hash(id_)) % 1000 + 7 if False else sum(map(ord, id_)) + 7)
    if eng == 'v1':
        fn, _ = V1.TYPES[cat['typ']]; fn(B, M, rng, cat['var'])
    else:
        cat['id'] = id_; fn = {'maison': maison_g, 'imm': imm_g, 'mod': moderne_g, 'eq': eq_g, 'eq2': eq2_g, 'hab2': hab2_g}[eng]; fn(B, M, rng, cat)
    n_toit = L.controle_toit(B, id_, os.path.join(os.environ['U2_CONTROLE_TOIT'], id_ + '.json') if os.environ.get('U2_CONTROLE_TOIT') else None)   # contact membrane + emprise (lève RuntimeError sinon)
    B._n_toit = n_toit
    # compression verticale globale (échelle des sprites d'origine)
    zk = ZK * COMPRESSION.get(CATALOGUE[id_]['fl'], COMPRESSION[7]) if CATALOGUE[id_]['fl'] <= 7 else ZK * COMPRESSION[7]
    if CATALOGUE[id_].get('zk'): zk = ZK * CATALOGUE[id_]['zk']      # tours : compression propre à la hauteur (le sprite d'origine fait 2,2 / 3,6 / 5,2 largeurs pour 25 / 40 / 60 étages)
    for sl in B.g.values(): sl['v'] = [(x, y, z * zk) for (x, y, z) in sl['v']]
    return sc, co, cam, B


GPU = False   # rendu sur carte graphique (Metal sur Mac) : activé par --gpu (sinon processeur)


def _gpu(sc):
    """Cycles sur GPU : Metal (Mac), sinon OptiX/CUDA/HIP si présents ; repli silencieux sur le processeur."""
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for t in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                pr.compute_device_type = t; pr.get_devices()
                gp = [d for d in pr.devices if d.type != 'CPU']
                if gp:
                    for d in pr.devices: d.use = True
                    sc.cycles.device = 'GPU'; return
            except Exception: continue
    except Exception as e: print('GPU indisponible :', e)


def hauteur_max(B):
    return max((z for sl in B.g.values() for (_, _, z) in sl['v']), default=10.0)


# Étalonnage : calé sur la luminance moyenne des sprites de la ville d'origine (voir mesurer_ville.py) ; GAIN > 1 éclaircit, SAT règle la saturation
POST_GAIN = 0.76     # exposant (courbe gamma) : < 1 éclaircit les tons moyens en gardant les hautes lumières ; calé sur la luminance moyenne des sprites d'origine (0,557 ; p5 0,18 ; p95 0,89 ; saturation 0,32)
POST_SAT = 1.38
POST_CHAUD = (1.035, 1.0, 0.94)   # léger virage chaud (le ciel de la scène est bleu ; les sprites d'origine sont plus chauds)


def _remplir_bords(rgb, opaque, tours=10):
    """RVB des pixels non opaques := RVB du pixel opaque voisin le plus proche (propagation par couronnes de 1 px, numpy seul : Blender n'embarque ni scipy ni PIL)."""
    import numpy as np
    rgb = rgb.copy(); connu = opaque.copy()
    for _ in range(tours):
        if connu.all(): break
        acc = np.zeros_like(rgb); nb = np.zeros(connu.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                c = np.roll(np.roll(connu, dy, 0), dx, 1); r = np.roll(np.roll(rgb, dy, 0), dx, 1)
                acc += r * c[..., None]; nb += c
        nouveau = (~connu) & (nb > 0)
        rgb[nouveau] = acc[nouveau] / nb[nouveau][:, None]; connu = connu | nouveau
    return rgb


def post(chemin, gain=None, sat=None, contraste=0.08):
    """Étalonnage commun + nettoyage des bords, en numpy seul (tourne dans le Python de Blender, sur Mac comme dans le conteneur) :
    (1) courbe d'exposition, saturation, courbe en S douce, virage chaud ; (2) RVB des pixels translucides = RVB du pixel opaque le plus proche (plus de liseré sombre aux bords : le dé-bruiteur
    assombrit les contours) ; l'alpha n'est pas touché. L'image est relue et réécrite par bpy en 'Non-Color' (valeurs brutes, sans conversion de profil)."""
    import numpy as np
    gain = POST_GAIN if gain is None else gain; sat = POST_SAT if sat is None else sat
    im = bpy.data.images.load(chemin); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); rgb = a[..., :3].copy(); al = a[..., 3].copy()
    opaque = al >= 0.97
    if opaque.any() and (~opaque & (al > 0)).any(): rgb = _remplir_bords(rgb, opaque)
    rgb = np.clip(rgb, 0, 1) ** gain
    g = rgb.mean(axis=2, keepdims=True); rgb = np.clip(g + (rgb - g) * sat, 0, 1)
    rgb = np.clip(rgb + contraste * (rgb - 0.5) * (1 - np.abs(rgb - 0.5) * 2) * 2.0, 0, 1)
    rgb = np.clip(rgb * np.array(POST_CHAUD, dtype=np.float32), 0, 1)
    a[..., :3] = rgb; a[..., 3] = al
    out = bpy.data.images.new('post', w, h, alpha=True); out.colorspace_settings.name = 'Non-Color'; out.alpha_mode = 'STRAIGHT'
    out.pixels.foreach_set(a.reshape(-1)); out.filepath_raw = chemin; out.file_format = 'PNG'; out.save()
    bpy.data.images.remove(out); bpy.data.images.remove(im)


def rendre_un(id_, ppc=396, samples=64, out='/tmp/bat.png', soleil=5.0, ciel=0.03, zone=None, sans_post=False, gain=None):
    """Rend un sprite (2 passes : mesure de la hauteur, puis scène à la bonne taille). Renvoie (hauteur du sommet en m, résolution)."""
    sc, co, cam, B = construire_scene(id_, 220, 8, 30.0, soleil, ciel); top = hauteur_max(B); hm = top / 0.8660254 * 0.8660254 + 1.0
    sc, co, cam, B = construire_scene(id_, ppc, samples, hm, soleil, ciel)
    B.finish(sc.collection, recalc=False)
    C.rendre(sc, out, zone)
    if not zone and not sans_post: post(out, gain)
    return top, cam['res']


def main():
    global GPU
    ap = argparse.ArgumentParser()
    ap.add_argument('--id', default='mai_cr_a'); ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--samples', type=int, default=64)
    ap.add_argument('--out', default='/tmp/bat.png'); ap.add_argument('--zone', default=''); ap.add_argument('--soleil', type=float, default=5.0); ap.add_argument('--ciel', type=float, default=0.03)
    ap.add_argument('--sans-post', action='store_true'); ap.add_argument('--gain', type=float, default=None); ap.add_argument('--liste', action='store_true'); ap.add_argument('--gpu', action='store_true')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    if a.liste:
        for k, v in CATALOGUE.items(): print(k, v['fl'], v.get('cx', 1), v.get('cy', 1))
        return
    GPU = a.gpu
    zone = tuple(float(v) for v in a.zone.split(',')) if a.zone else None
    top, res = rendre_un(a.id, a.ppc, a.samples, a.out, a.soleil, a.ciel, zone, a.sans_post, a.gain)
    print('RENDU', a.out, res, 'hauteur', round(top, 1), 'm')


if __name__ == '__main__':
    main()
