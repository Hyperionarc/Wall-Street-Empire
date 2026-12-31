#!/usr/bin/env python3
"""Équipements, énergie, bureaux et stations, génération v6 : mêmes matières, caméra et lumière que les usines v5 (blender_usines_v5.py), sorties u5_<id>.png posées par le même mécanisme du jeu.
  python3 tools/factory_ai/blender_ville_v6.py --id banque,stade --samples 48 --out DOSSIER   (--liste : identifiants)
Une case = 16 m ; façades visibles : −Y (éclairée) et +X (à l'ombre). Aucun texte, logo ni drapeau."""
import math, os, sys, argparse, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
from blender_usines_v5 import *
from blender_usines_v5 import S
import blender_bat_lib as L
import blender_iso_commun as C


def corniche(B, m, x0, x1, y0, y1, z, e=0.35, h=0.35): B.cub(m, x0 - e, x1 + e, y0 - e, y1 + e, z, z + h)


def etages(B, M, F, W, z0, nf, hf, n, rng, mat_enc=None, l=1.15, h=1.95, appui=0.75, balcon=False):
    """Façade ordinaire : n fenêtres par étage, encadrement de pierre, appui saillant."""
    for f in range(nf):
        for i in range(n):
            u = W * (i + 0.5) / n; z = z0 + f * hf + appui; e = mat_enc or M.pierre5
            boite_f(B, e, F, u - l / 2 - 0.18, u + l / 2 + 0.18, z - 0.1, z + h + 0.2, -0.07, 0); boite_f(B, rng.choice((M.v_sombre, M.verre, M.v_store, M.verre, M.v_allumee)), F, u - l / 2, u + l / 2, z, z + h, -0.09, 0)
            boite_f(B, M.blanc, F, u - 0.035, u + 0.035, z, z + h, -0.12, 0); boite_f(B, M.blanc, F, u - l / 2, u + l / 2, z + h * 0.68, z + h * 0.68 + 0.06, -0.12, 0); boite_f(B, e, F, u - l / 2 - 0.28, u + l / 2 + 0.28, z - 0.18, z - 0.04, -0.2, 0)
            if balcon and f and i % 2 == 0:
                boite_f(B, e, F, u - 1.0, u + 1.0, z - 0.42, z - 0.28, -0.75, 0); [boite_f(B, M.gris_f, F, u - 0.97 + k * 0.161, u - 0.94 + k * 0.161, z - 0.28, z + 0.6, -0.73, -0.70) for k in range(13)]; boite_f(B, M.gris_f, F, u - 1.0, u + 1.0, z + 0.6, z + 0.66, -0.75, -0.68)


def rideau_verre(B, M, F, W, z0, z1, pas_u=1.5, hf=3.4, mat=None, cadre=None, allege=None, rng=None):
    """Mur-rideau : panneaux de verre par travée et par étage, nez de dalle et montants saillants."""
    n = max(1, round(W / pas_u)); k = max(1, round((z1 - z0) / hf)); cadre = cadre or M.galva
    boite_f(B, mat or M.verre, F, 0.05, W - 0.05, z0, z1, -0.05, 0)
    for j in range(k + 1): z = z0 + (z1 - z0) * j / k; boite_f(B, allege or M.t_anth, F, 0, W, z - 0.28 if j else z, z + 0.28 if j < k else z, -0.09, 0)
    if rng:
        for j in range(k):
            for i in range(n):
                q = rng.random(); m = M.v_store if q < 0.22 else M.v_allumee if q < 0.30 else M.vit_ciel if q < 0.62 else None
                if m: a = z0 + (z1 - z0) * j / k; boite_f(B, m, F, W * i / n + 0.05, W * (i + 1) / n - 0.05, a + (0.28 if j else 0) + (rng.choice((0, 0.9, 1.6)) if m is M.v_store else 0), a + (z1 - z0) / k - (0.28 if j < k - 1 else 0), -0.07, 0)
    for i in range(n + 1): u = W * i / n; boite_f(B, cadre, F, max(0, u - 0.05), min(W, u + 0.05), z0, z1, -0.22, 0)


def mansarde(B, M, x0, x1, y0, y1, h, r=1.5, hm=3.0, mat=None):
    m = mat or M.ard5; P = lambda a, b, z: (a, b, z); X0, X1, Y0, Y1 = x0 + r, x1 - r, y0 + r, y1 - r; T = h + hm
    B.qo(m, [P(x0, y0, h), P(x1, y0, h), P(X1, Y0, T), P(X0, Y0, T)], (0, -1, 0.5)); B.qo(m, [P(x1, y0, h), P(x1, y1, h), P(X1, Y1, T), P(X1, Y0, T)], (1, 0, 0.5)); B.qo(m, [P(x0, y1, h), P(x1, y1, h), P(X1, Y1, T), P(X0, Y1, T)], (0, 1, 0.5)); B.qo(m, [P(x0, y0, h), P(x0, y1, h), P(X0, Y1, T), P(X0, Y0, T)], (-1, 0, 0.5))
    B.cub(M.zinc5, X0 - 0.12, X1 + 0.12, Y0 - 0.12, Y1 + 0.12, T, T + 0.16); return T


def lucarne(B, M, F, u, z, r, hm):   # lucarne de pierre dans le brisis : face avant en retrait, toit de zinc
    boite_f(B, M.pierre5, F, u - 0.75, u + 0.75, z + 0.15, z + 2.05, 0.12, 1.3); boite_f(B, M.v_sombre, F, u - 0.45, u + 0.45, z + 0.45, z + 1.75, 0.08, 0.3); boite_f(B, M.blanc, F, u - 0.03, u + 0.03, z + 0.45, z + 1.75, 0.05, 0.3); boite_f(B, M.zinc5, F, u - 0.9, u + 0.9, z + 2.05, z + 2.22, 0.0, 1.5)


def plante(B, M, x, y, z, rng):   # arbuste en bac ou en pleine terre sur une terrasse
    r = rng.uniform(0.4, 0.75); [B.sphere(M.feuil6[(k + int(10 * r)) % 2], x + rng.uniform(-0.3, 0.3) * r, y + rng.uniform(-0.3, 0.3) * r, z + r * (0.4 + 0.35 * k), r * (1 - 0.25 * k), 10) for k in range(2)]


def ventouse(B, M, x, y, z, h=1.6, r=0.16): B.cyl(M.galva, x, y, z, z + h, r, 12); B.cyl(M.gris_f, x, y, z + h, z + h + 0.12, r * 1.5, 12)


def plus(M):
    M.ard5 = C.mat_ardoise('ard5', (0.12, 0.135, 0.155), (0.17, 0.185, 0.21)); M.zinc5 = L.mat_zinc_joint('zinc5', (0.30, 0.32, 0.335), 0.6); M.bleu5 = S('bleu5', (0.05, 0.13, 0.27), 0.4); M.vertg = S('vertg', (0.05, 0.20, 0.13), 0.45); M.orange5 = S('orange5', (0.60, 0.22, 0.05), 0.5)
    M.feuil6 = (S('feuil6a', (0.07, 0.17, 0.03), 0.9, bevel=0), S('feuil6b', (0.11, 0.23, 0.05), 0.9, bevel=0)); M.vit_ciel = S('vit_ciel', (0.20, 0.31, 0.40), 0.12, bevel=0); M.eau = S('eau6', (0.05, 0.14, 0.17), 0.05, bevel=0); M.siege_a, M.siege_b = S('siege_a', (0.10, 0.17, 0.29), 0.6, bevel=0), S('siege_b', (0.55, 0.55, 0.52), 0.6, bevel=0); M.beton_t = U.mat_sol('beton_t', (0.56, 0.55, 0.52), 0.5, 0.4, 9.0); M.piste6 = U.mat_sol('piste6', (0.36, 0.13, 0.085), 0.25, 0.4); M.gaz2 = C.mat_gazon('gaz2', (0.13, 0.25, 0.06), (0.17, 0.30, 0.08)); M.gaz3 = C.mat_gazon('gaz3', (0.17, 0.30, 0.08), (0.21, 0.35, 0.10)); return M


# ------------------------------------------------------------------------------------------------ une case
def banque(B, M, rng):   # agence bancaire dans un immeuble de pierre 1900 : soubassement à refends, trois étages, brisis d'ardoise
    terrain(B, M, 8, 8, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.8, 5.6, -4.6, 6.8; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, hf = 4.7, 3.5; H = hb + 2 * hf
    murs(B, M, M.pierre5, x0, x1, y0, y1, H)
    for z in [0.55 + 0.6 * k for k in range(7)]: [boite_f(B, M.beton_c, F, -0.09, w + 0.09, z, z + 0.52, -0.09, 0) for F, w in ((A, W), (D, D_))]
    corniche(B, M.beton_c, x0, x1, y0, y1, hb - 0.1, 0.28, 0.32); corniche(B, M.beton_c, x0, x1, y0, y1, H - 0.05, 0.6, 0.42); B.cub(M.beton_c, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, H - 0.4, H - 0.05)
    for F, w, n in ((A, W, 5), (D, D_, 4)):
        for i in range(n):
            u = w * (i + 0.5) / n
            if F is A and i == n // 2: boite_f(B, M.beton_c, F, u - 1.15, u + 1.15, 0, 3.95, -0.3, 0); boite_f(B, M.v_allumee, F, u - 0.75, u + 0.75, 0.3, 3.2, -0.34, 0); boite_f(B, M.bleu5, F, u - 0.06, u + 0.06, 0.3, 3.2, -0.4, 0); boite_f(B, M.beton_c, F, u - 1.4, u + 1.4, 3.95, 4.2, -0.7, 0); [boite_f(B, M.beton_c, F, u - 1.5, u + 1.5, 0, 0.15 + 0.15 * k, -1.2 + 0.35 * k, 0) for k in range(2)]
            else: boite_f(B, M.beton_c, F, u - 0.95, u + 0.95, 0.9, 3.75, -0.15, 0); boite_f(B, M.vit_int if (i + n) % 2 else M.verre, F, u - 0.75, u + 0.75, 1.1, 3.5, -0.18, 0); boite_f(B, M.gris_f, F, u - 0.04, u + 0.04, 1.1, 3.5, -0.22, 0); boite_f(B, M.bleu5, F, u - 0.95, u + 0.95, 3.5, 3.72, -0.7, 0)
        etages(B, M, F, w, hb, 2, hf, n, rng, M.beton_c, 1.15, 2.2, 0.6, True)
    T = mansarde(B, M, x0, x1, y0, y1, H + 0.35, 1.3, 2.7); [lucarne(B, M, A, 2.3 + (W - 4.6) * i / 3, H + 0.35, 1.3, 2.7) for i in range(4)]; [lucarne(B, M, D, 2.3 + (D_ - 4.6) * i / 2, H + 0.35, 1.3, 2.7) for i in range(3)]
    L.cheminee(B, M, x0 + 2.2, y1 - 1.6, T - 0.2, 1.9, 1.5, 0.7, 4, M.br_o); L.cheminee(B, M, x1 - 2.0, y1 - 1.6, T - 0.2, 1.9, 1.5, 0.7, 4, M.br_o)
    [arbre(B, M, x, -6.8, 4.3, 1.15, rng) for x in (-6.6, 6.6)]; [B.cyl(M.gris_f, x, -7.3, 0.1, 0.95, 0.09, 8) for x in (-4, -2.4, 0.9, 2.5, 4.1)]


def agence(B, M, rng):   # agence immobilière : rez-de-chaussée vitré, deux étages de logements d'enduit clair, toit de zinc
    terrain(B, M, 8, 8, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.6, 5.0, -4.2, 6.6; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, H = 3.9, 10.1; murs(B, M, M.enduit, x0, x1, y0, y1, H, M.pierre5, 0.4)
    for F, w in ((A, W), (D, D_)):
        boite_f(B, M.t_anth, F, 0.15, w - 0.15, 0.05, 3.7, -0.10, 0); vitrine(B, M, F, 0.6, w * 0.40, 0.55, 2.95, rng, M.gris_f, 1.6, 1.1); vitrine(B, M, F, w * 0.60, w - 0.6, 0.55, 2.95, rng, M.gris_f, 1.6, 1.1); boite_f(B, M.v_allumee, F, w * 0.44, w * 0.56, 0.1, 2.7, -0.14, 0); boite_f(B, M.lames5, F, 0.1, w - 0.1, 3.1, 3.7, -0.2, 0); boite_f(B, M.pierre5, F, -0.1, w + 0.1, 3.72, 3.95, -0.22, 0)
        for k in range(5): u = 0.9 + k * (w * 0.4 - 1.6) / 4; [boite_f(B, M.film, F, u - 0.17 + q, u + 0.17 + q, 1.25 + 0.62 * j, 1.7 + 0.62 * j, -0.11, -0.05) for j in range(2) for q in (0, w * 0.6 - 0.2)]
        etages(B, M, F, w, hb, 2, 3.05, 4, rng, M.pierre5, 1.15, 1.9, 0.7, True); boite_f(B, M.pierre5, F, -0.2, w + 0.2, H - 0.1, H + 0.15, -0.35, 0)
    pignon(B, M, M.enduit, x0, x1, y0, y1, H + 0.1, 2.6, 'x', M.zinc5, sky=3, faitage=False); L.cheminee(B, M, x0 + 1.6, y1 - 3.6, H + 1.4, 2.4, 1.3, 0.7, 3, M.br_o); descentes(B, M, A, (0.12, W - 0.12), H)
    arbre(B, M, 6.7, -6.6, 4.5, 1.25, rng); arbre(B, M, -6.8, -6.7, 4.5, 1.25, rng); [B.cub(M.bois5, x, x + 1.7, -6.2, -5.75, 0.45, 0.53) for x in (-3.5, 1.2)]; voiture(B, M, 6.6, 1.5, 1, rng)


def labo(B, M, rng):   # centre de R&D : plateau de laboratoires, serre d'essais, cheminées d'extraction
    terrain(B, M, 8, 8, M.dalle, 1.3); x0, x1, y0, y1, h = -6.9, 5.4, -1.6, 6.9, 10.4; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 0.4)
    rideau_verre(B, M, A, W * 0.62, 0.4, h - 0.2, 1.5, 3.3, None, M.blanc, M.t_anth); [bandeau_fen(B, M, A, W * 0.66, W - 0.5, 1.3 + 3.3 * f, 2.9 + 3.3 * f, rng, 1.2) for f in range(3)]; [boite_f(B, M.lames5, A, W * 0.62 + 0.08, W * 0.62 + 0.32, 0.4, h, -0.3, 0)]
    [bandeau_fen(B, M, D, 0.7, D_ - 0.7, 1.3 + 3.3 * f, 2.9 + 3.3 * f, rng, 1.3) for f in range(3)]; plat(B, M, M.t_clair, x0, x1, y0, y1, h, 0.7, M.memb_c, M.t_anth)
    [ventouse(B, M, -5.8 + 0.75 * i, 5.8, h, 2.9, 0.2) for i in range(6)]; B.cub(M.galva, -6.1, -1.7, 5.35, 6.25, h, h + 0.9); cta(B, M, 2.4, 4.9, h, 3.6, 1.9, 1.6); cta(B, M, 2.4, 2.0, h, 3.0, 1.7, 1.5); solaire(B, M, -6.0, -0.6, 0.0, 4.2, h, 1.9)
    gx0, gx1, gy0, gy1 = -6.6, -0.6, -6.2, -2.6; B.cub(M.beton_c, gx0, gx1, gy0, gy1, 0, 0.5); B.cub(M.gazon, gx0 + 0.4, gx1 - 0.4, gy0 + 0.4, gy1 - 0.4, 0.5, 0.75); [buisson(B, M, gx0 + 0.8 + 0.62 * i, gy0 + 0.9 + 0.9 * j, 0.34, rng) for i in range(8) for j in range(3)]   # serre d'essais : châssis blancs, vitrage clair
    ym = (gy0 + gy1) / 2
    for i in range(9):
        x = gx0 + (gx1 - gx0) * i / 8
        for p, q in (((x, gy0, 0.5), (x, gy0, 2.4)), ((x, gy1, 0.5), (x, gy1, 2.4)), ((x, gy0, 2.4), (x, ym, 3.5)), ((x, gy1, 2.4), (x, ym, 3.5))): B.barre(M.blanc, p, q, 0.08)
    for (y, z) in ((gy0, 0.5), (gy0, 1.45), (gy0, 2.4), (gy1, 2.4), (ym, 3.5), ((gy0 + ym) / 2, 2.95), ((gy1 + ym) / 2, 2.95)): B.barre(M.blanc, (gx0, y, z), (gx1, y, z), 0.08)
    [B.barre(M.blanc, (gx1, y, 0.5), (gx1, y, 2.4 + 1.1 * (1 - abs(y - ym) / (ym - gy0))), 0.07) for y in (gy0, (gy0 + ym) / 2, ym, (gy1 + ym) / 2, gy1)]
    B.lathe(M.blanc, 6.55, 5.4, [(0.05, 0.6), (0.6, 0.65), (0.85, 0.95), (0.85, 4.5), (0.62, 4.9), (0.04, 5.05)], 28, closed=False); [B.cyl(M.galva, 6.55, 5.4, z, z + 0.08, 0.88, 28) for z in (1.6, 3.6)]; B.cyl(M.bleu5, 6.55, 5.4, 2.4, 2.85, 0.862, 28, caps=False); [B.barre(M.acier, (6.6 + a, 5.4 + b, 0), (6.6 + a, 5.4 + b, 0.7), 0.14) for a in (-0.6, 0.6) for b in (-0.6, 0.6)]; massif(B, M, rng, 1.0, 5.4, -4.6, -3.2, 2, 4.0); voiture(B, M, 3.4, -5.7, 0, rng); arbre(B, M, 6.7, -6.6, 4.2, 1.1, rng); [arbre(B, M, 6.6, y, 3.9, 0.9, rng) for y in (-1.5, 1.6)]


def station_essence(B, M, rng):   # station-service : auvent, deux îlots, boutique vitrée
    terrain(B, M, 8, 8, M.dalle, 1.0); entree(B, M, 8, 8, -7.0, -3.4, 1.0); entree(B, M, 8, 8, 2.6, 6.2, 1.0); x0, x1, y0, y1 = -6.6, 5.6, 3.6, 7.2; murs(B, M, M.t_clair, x0, x1, y0, y1, 3.6, M.beton, 0.3); plat(B, M, M.t_anth, x0, x1, y0, y1, 3.6, 0.6, M.memb_c); A = FY(y0, x0)
    vitrine(B, M, A, 0.7, 11.5, 0.4, 2.8, rng, M.gris_f, 1.5, 1.6); boite_f(B, M.vertg, A, 0, x1 - x0, 3.0, 4.1, -0.16, 0); cta(B, M, 2.6, 5.4, 3.6, 2.2, 1.3, 1.1); [B.cub(M.blanc, x0 + 0.5 + k * 1.0, x0 + 1.3 + k * 1.0, y0 - 0.75, y0 - 0.25, 0, 1.5) for k in range(2)]
    ax0, ax1, ay0, ay1, z = -6.2, 5.8, -5.0, 2.0, 5.0
    for x in (-3.4, 3.0):
        B.cub(M.beton_c, x - 0.6, x + 0.6, -4.2, 1.2, 0, 0.18)
        for y in (-3.3, 0.3): B.cub(M.blanc, x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0.18, z)
        for y in (-2.1, -0.9): B.cub(M.blanc, x - 0.36, x + 0.36, y - 0.42, y + 0.42, 0.18, 1.75); B.cub(M.vertg, x - 0.38, x + 0.38, y - 0.44, y + 0.44, 1.45, 1.8); B.cub(M.noir, x + 0.3, x + 0.39, y - 0.25, y + 0.25, 0.95, 1.35); [U.conduite(B, M.noir, [(x + 0.4, y + q, 1.2), (x + 0.6, y + q, 0.5), (x + 0.42, y + q, 0.45)], 0.035) for q in (-0.2, 0.2)]
        [B.cyl(M.jaune, x, y, 0.18, 1.0, 0.09, 8) for y in (-4.0, 1.05)]
    B.cub(M.blanc, ax0, ax1, ay0, ay1, z, z + 0.75); B.cub(M.vertg, ax0 - 0.04, ax1 + 0.04, ay0 - 0.04, ay1 + 0.04, z + 0.12, z + 0.42); B.cub(M.memb_c, ax0 + 0.25, ax1 - 0.25, ay0 + 0.25, ay1 - 0.25, z + 0.75, z + 0.77); [B.cub(M.lampe, x - 0.5, x + 0.5, y - 0.35, y + 0.35, z - 0.04, z) for x in (-4.8, -1.8, 1.4, 4.4) for y in (-3.4, -0.2)]; solaire(B, M, ax0 + 0.8, ax1 - 0.8, ay0 + 0.7, ay1 - 0.4, z + 0.77, 1.9)
    voiture(B, M, -1.4, -1.6, 1, rng); voiture(B, M, 4.9, -1.2, 3, rng); [ventouse(B, M, 6.6, 3.9 + 0.5 * k, 0, 3.4, 0.05) for k in range(3)]
    B.cub(M.gris_f, 6.3, 6.6, -7.2, -5.9, 0, 5.4); B.cub(M.blanc, 6.24, 6.66, -7.25, -5.85, 2.6, 5.4); [B.cub(M.noir, 6.2, 6.7, -7.1, -6.0, 2.8 + 0.6 * k, 3.2 + 0.6 * k) for k in range(3)]; B.cub(M.vertg, 6.2, 6.7, -7.25, -5.85, 4.7, 5.45); massif(B, M, rng, -2.6, 1.8, -7.0, -5.9, 0)


def station_recharge(B, M, rng):   # bornes de recharge : auvent de bois lamellé à toiture solaire, six places, petit abri
    terrain(B, M, 8, 8, M.enrobe, 1.0); entree(B, M, 8, 8, -5.6, 3.6, 1.0); y0, y1 = -0.2, 6.4
    for i in range(6): bande(B, M.pb, -7.0 + i * 2.7 - 0.05, -7.0 + i * 2.7 + 0.05, 0.4, 5.4)
    for i in range(5): sol_plat(B, M.vertg, -6.85 + i * 2.7, -4.45 + i * 2.7, 0.6, 5.2, 0.008); B.cub(M.blanc, -5.85 + i * 2.7, -5.45 + i * 2.7, 5.75, 6.05, 0, 1.9); B.cub(M.v_sombre, -5.8 + i * 2.7, -5.5 + i * 2.7, 5.72, 5.8, 1.2, 1.65); B.cub(M.vertg, -5.86 + i * 2.7, -5.44 + i * 2.7, 5.74, 6.06, 1.9, 2.0)
    for i in (0, 1, 3, 4): voiture(B, M, -5.65 + i * 2.7, 3.0, 1, rng); U.conduite(B, M.noir, [(-5.7 + i * 2.7, 5.75, 1.1), (-5.0 + i * 2.7, 5.5, 0.35), (-4.9 + i * 2.7, 4.6, 0.7)], 0.035)
    for x in (-6.9, -1.6, 3.7, 6.6): B.barre(M.bois5, (x, 6.5, 0), (x, 6.5, 4.5), 0.3); B.barre(M.bois5, (x, 6.7, 4.42), (x, -0.6, 2.85), 0.32); B.barre(M.bois5, (x, 6.5, 1.6), (x, 3.4, 3.6), 0.2)
    for y, z in ((6.6, 4.62), (4.2, 4.1), (1.8, 3.58), (-0.4, 3.1)): B.barre(M.bois5, (-7.3, y, z), (7.0, y, z), 0.2)
    P = lambda x, t: (x, 7.0 - 7.9 * t, 4.86 - 1.7 * t)
    for j in range(5):
        for i in range(13): a, b = -7.3 + i * 1.1, -7.3 + (i + 1) * 1.1 - 0.05; B.plaque_haut(M.pv, M.galva, [P(a, j / 5 + 0.004), P(b, j / 5 + 0.004), P(b, (j + 1) / 5 - 0.004), P(a, (j + 1) / 5 - 0.004)], 0.07)
    B.cub(M.lames5, 3.6, 6.4, -4.6, -2.4, 0, 2.6); B.cub(M.t_anth, 3.4, 6.6, -4.9, -2.2, 2.6, 2.78); vitrine(B, M, FY(-4.6, 3.6), 0.3, 2.5, 0.3, 2.3, rng, M.gris_f, 1.1, 1.6); B.cub(M.t_vert, -7.0, -5.0, -4.4, -2.6, 0, 1.9); B.cub(M.gris_f, -7.05, -4.95, -4.45, -2.55, 1.9, 2.0); massif(B, M, rng, -6.6, -6.0, -6.8, -5.0, 1, 4.0); massif(B, M, rng, 4.2, 6.6, -6.7, -5.7, 1, 4.0); [B.cub(M.bois5, 0.2, 2.2, -4.4, -3.9, 0.44, 0.52)]


def media(B, M, rng):   # station média : studios bas, pylône haubané à paraboles
    terrain(B, M, 8, 8, M.dalle, 1.2); x0, x1, y0, y1, h = -6.9, 2.6, -2.8, 6.8, 7.2; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); murs(B, M, M.t_anth, x0, x1, y0, y1, h, M.beton, 0.4); rideau_verre(B, M, A, W * 0.55, 0.4, h - 0.1, 1.5, 3.4, None, M.blanc); boite_f(B, M.lames5, A, W * 0.55, W, 0.4, h + 0.2, -0.12, 0); porte(B, M, A, W * 0.76, 1.8, 2.5, M.v_allumee)
    [bandeau_fen(B, M, D, 0.8, D_ - 0.8, 1.2 + 3.4 * f, 2.8 + 3.4 * f, rng, 1.4) for f in range(2)]; plat(B, M, M.t_anth, x0, x1, y0, y1, h, 0.6, M.memb_c); cta(B, M, -4.6, 5.0, h, 3.0, 1.8, 1.5); cta(B, M, -4.6, 1.0, h, 2.6, 1.6, 1.4)
    def parabole(x, y, z, r, a=-0.8):
        d = V((math.cos(a) * 0.75, math.sin(a) * 0.75, 0.66)).normalized(); u = d.cross(V((0, 0, 1))).normalized(); w = u.cross(d); c = V((x, y, z)); R = [[c + (u * math.cos(t) + w * math.sin(t)) * r * k + d * (r * 0.42 * k * k) for t in [6.2832 * i / 24 for i in range(24)]] for k in (0.02, 0.35, 0.7, 1.0)]
        for q0, q1 in zip(R, R[1:]): B.add(M.blanc, [tuple(p) for p in q0 + q1], [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], True)
        B.barre(M.gris_f, c, c + d * r * 0.95, 0.07); B.sphere(M.gris_f, *(c + d * r * 0.95), 0.12, 8); B.barre(M.acier, c - V((0, 0, r * 1.05)), c, 0.2)
    parabole(-0.6, 4.6, h + 1.7, 1.5); parabole(0.6, 0.6, h + 1.3, 1.1, -0.6)
    cx, cy, H = 5.6, 5.0, 27.0; e = lambda z: 1.25 - 0.95 * z / H; K = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; n = 13; B.cub(M.beton, cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7, 0, 0.35)
    for i in range(n):
        z0, z1 = 0.3 + (H - 0.3) * i / n, 0.3 + (H - 0.3) * (i + 1) / n; m = M.rouge if (i // 2) % 2 == 0 else M.blanc
        for j in range(4): a, b = K[j], K[(j + 1) % 4]; p = lambda k, z: (cx + k[0] * e(z), cy + k[1] * e(z), z); B.barre(m, p(a, z0), p(a, z1), 0.15); B.barre(m, p(a, z0), p(b, z1), 0.07); B.barre(m, p(b, z0), p(a, z1), 0.07); B.barre(m, p(a, z1), p(b, z1), 0.08)
    B.barre(M.blanc, (cx, cy, H), (cx, cy, H + 3.2), 0.14); [B.cyl(M.blanc, cx + s * 0.9, cy - 0.5, z, z + 0.55, 0.45, 16) for s, z in ((1, 17.5), (-1, 20.0), (1, 22.5))]; [B.cub(M.blanc, cx + s * 0.55 - 0.1, cx + s * 0.55 + 0.1, cy - 0.65, cy - 0.45, 24.0, 25.8) for s in (-1, 1)]
    fourgon(B, M, 5.0, -3.4, 1, M.blanc); parabole(5.0, -4.0, 3.3, 0.7); massif(B, M, rng, -6.4, -1.0, -6.0, -4.6, 2, 4.2); arbre(B, M, 6.8, -6.7, 4.2, 1.1, rng); cloture(B, M, (3.4, 2.6), (7.2, 2.6), 1.8); cloture(B, M, (3.4, 2.6), (3.4, 7.2), 1.8)


def caserne(B, M, rng):   # caserne : trois remises à portes rouges, logis de brique, tour de séchage
    terrain(B, M, 8, 8, M.enrobe, 1.0); entree(B, M, 8, 8, -6.6, 3.0, 1.0); x0, x1, y0, y1 = -7.0, 3.0, -0.4, 6.9; A, D = FY(y0, x0), FX(x1, y0); murs(B, M, M.br_r, x0, x1, y0, y1, 5.0, M.pierre5, 0.4); plat(B, M, M.br_r, x0, x1, y0, y1, 5.0, 0.6, None, M.beton_c)
    for i in range(3):
        a = 0.4 + i * 3.2; boite_f(B, M.beton_c, A, a, a + 2.85, 0, 4.35, -0.1, 0); u0, u1 = a + 0.25, a + 2.6
        if i == 1: boite_f(B, M.noir, A, u0, u1, 0.02, 4.0, -0.13, 0); boite_f(B, M.rouge, A, u0, u1, 3.45, 4.0, -0.22, 0)
        else: boite_f(B, M.rouge, A, u0, u1, 0.02, 4.0, -0.15, 0); [boite_f(B, M.gris_f, A, u0, u1, z, z + 0.04, -0.17, 0) for z in (0.8, 1.6, 2.4, 3.2)]; [boite_f(B, M.v_sombre, A, u0 + 0.15 + 0.73 * k, u0 + 0.75 + 0.73 * k, 2.5, 3.1, -0.18, 0) for k in range(3)]
    boite_f(B, M.beton_c, A, 0, 10, 4.5, 4.75, -0.2, 0)
    q = Loc(B, -2.0, -3.4, 3); q.box(M.rouge, -2.6, 2.4, -1.15, 1.15, 0.6, 2.7); q.box(M.rouge, 2.4, 4.0, -1.15, 1.15, 0.55, 2.6); q.box(M.v_sombre, 3.0, 4.04, -1.05, 1.05, 1.6, 2.35); q.box(M.v_sombre, 2.6, 3.5, -1.17, 1.17, 1.6, 2.3); q.box(M.blanc, -2.62, 4.02, -1.17, 1.17, 1.1, 1.28); q.box(M.bleu5, 2.9, 3.2, -0.9, 0.9, 2.6, 2.8); q.box(M.galva, -2.4, 1.6, -0.35, 0.35, 2.85, 2.95); [q.box(M.galva, -2.3 + 0.35 * k, -2.24 + 0.35 * k, -0.35, 0.35, 2.92, 3.0) for k in range(12)]
    [q.roue(M.noir, u, v, 0.52, 0.34, M.galva) for u in (-1.6, 2.7) for v in (-0.98, 0.98)]
    lx0, lx1, ly0, ly1, h = 3.0, 6.9, -2.0, 6.9, 9.6; murs(B, M, M.br_r, lx0, lx1, ly0, ly1, h, M.pierre5, 0.5); F, G_ = FY(ly0, lx0), FX(lx1, ly0); etages(B, M, F, 3.9, 0, 3, 3.1, 2, rng, M.beton_c, 1.0, 1.6, 1.0); etages(B, M, G_, 8.9, 0, 3, 3.1, 4, rng, M.beton_c, 1.0, 1.6, 1.0); plat(B, M, M.br_r, lx0, lx1, ly0, ly1, h, 0.6, None, M.beton_c); cta(B, M, 5.0, 2.0, h, 2.4, 1.5, 1.3, 1)
    tx, ty, H = -5.4, 5.4, 16.5; B.cub(M.br_o, tx - 1.4, tx + 1.4, ty - 1.4, ty + 1.4, 5.0, H, 'z'); [boite_f(B, M.noir, FY(ty - 1.4, tx - 1.4), 0.5 + 0.7 * k, 0.9 + 0.7 * k, H - 3.2, H - 0.9, -0.03, 0) for k in range(3)]; [boite_f(B, M.noir, FX(tx + 1.4, ty - 1.4), 0.5 + 0.7 * k, 0.9 + 0.7 * k, H - 3.2, H - 0.9, -0.03, 0) for k in range(3)]; corniche(B, M.beton_c, tx - 1.4, tx + 1.4, ty - 1.4, ty + 1.4, H, 0.25, 0.3); [corniche(B, M.beton_c, tx - 1.4, tx + 1.4, ty - 1.4, ty + 1.4, z, 0.08, 0.2) for z in (9.0, 12.6)]
    arbre(B, M, 6.4, -5.6, 4.4, 1.2, rng); massif(B, M, rng, 4.2, 6.8, -4.4, -3.2, 0); [bande(B, M.pb, -7 + 0.8 * i, -6.6 + 0.8 * i, -6.4, -5.9) for i in range(12)]


def police(B, M, rng):   # commissariat : bâtiment contemporain de brique claire et bandeau bleu, cour close, voitures
    terrain(B, M, 8, 8, M.sol_cour, 1.3); x0, x1, y0, y1, h = -6.9, 3.0, -3.0, 6.8, 10.2; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); murs(B, M, M.br_o, x0, x1, y0, y1, h, M.pierre5, 0.6)
    for F, w in ((A, W), (D, D_)): [bandeau_fen(B, M, F, 0.7, w - 0.7, 5.08 + 2.9 * f, 6.6 + 2.9 * f, rng, 1.25) for f in range(2)]; boite_f(B, M.bleu5, F, -0.08, w + 0.08, 3.5, 4.05, -0.14, 0); boite_f(B, M.beton_c, F, -0.1, w + 0.1, h - 0.15, h + 0.1, -0.16, 0)
    bandeau_fen(B, M, D, 0.7, D_ - 0.7, 1.2, 2.8, rng, 1.25); bandeau_fen(B, M, A, 0.7, 3.2, 1.2, 2.8, rng, 1.25); bandeau_fen(B, M, A, 6.8, W - 0.6, 1.2, 2.8, rng, 1.25); boite_f(B, M.v_allumee, A, 4.0, 6.0, 0.3, 2.9, -0.1, 0); boite_f(B, M.gris_f, A, 4.96, 5.04, 0.3, 2.9, -0.16, 0); boite_f(B, M.t_anth, A, 3.4, 6.6, 3.05, 3.3, -1.9, 0); [B.cyl(M.gris_f, *A.p(u, 0, -1.7)[:2], 0, 3.05, 0.08, 10) for u in (3.6, 6.4)]
    plat(B, M, M.br_o, x0, x1, y0, y1, h, 0.7, M.memb_c, M.beton_c); cta(B, M, -4.4, 4.6, h, 3.2, 1.8, 1.5); solaire(B, M, -6.2, 1.8, -2.2, 2.4, h, 1.9); [B.barre(M.galva, (1.6 + 0.6 * k, 5.6, h), (1.6 + 0.6 * k, 5.6, h + 3.2 + k * 0.6), 0.07) for k in range(2)]
    boite_f(B, M.bleu5, A, 2.0, 8.0, 3.3, 4.9, -0.24, 0); e = A.p(5.0, 4.1, -0.24); B.fum.append((e[0], e[1], e[2], 6.0 * 0.92 * 0.7071)); from blender_publics_v6 import lettres; lettres(B, M, A, 5.0, 3.68, 'POLICE', 0.85, -0.24); caisses, M.caisses = M.caisses, [M.blanc]   # enseigne (le jeu y écrit POLICE) ; voitures blanches à bande bleue
    for y in (-0.6, 2.4, 5.4):
        q = Loc(B, 5.3, y, 0); voiture(B, M, 5.3, y, 0, random.Random(3)); q.box(M.bleu5, -1.85, 1.85, -0.9, 0.9, 0.56, 0.80); q.box(M.gris_f, -0.62, -0.42, -0.55, 0.55, 1.45, 1.52); q.box(M.bleu5, -0.64, -0.40, -0.55, -0.12, 1.5, 1.63); q.box(M.bleu5, -0.64, -0.40, 0.12, 0.55, 1.5, 1.63)
    M.caisses = caisses; cloture(B, M, (3.2, -2.4), (7.0, -2.4), 1.9); massif(B, M, rng, -6.5, -3.6, -6.2, -4.8, 1, 4.2); massif(B, M, rng, 0.6, 5.6, -6.2, -4.8, 2, 4.2); [B.cyl(M.gris_f, x, -6.9, 0.1, 0.95, 0.1, 8) for x in (-2.6, -1.6, -0.6)]


# ------------------------------------------------------------------------------------------------ deux cases et plus
def centrale(B, M, rng):   # centrale thermique 2×1 : salle des chaudières de brique, turbine bardée, haute cheminée, parc à charbon et convoyeur, transformateurs
    a, b = 16.0, 8.0; terrain(B, M, a, b); entree(B, M, a, b, -4.0, 0.5)
    bx0, bx1, by0, by1, h = -4.6, 4.6, -1.0, 7.0, 13.0; murs(B, M, M.br_r, bx0, bx1, by0, by1, h, M.pierre5, 0.8); plat(B, M, M.br_r, bx0, bx1, by0, by1, h, 0.7, None, M.beton_c); A, D = FY(by0, bx0), FX(bx1, by0)
    for F, w, n in ((A, 9.2, 4), (D, 8.0, 3)):
        for i in range(n + 1): u = w * i / n; boite_f(B, M.br_b, F, max(0, u - 0.25), min(w, u + 0.25), 0, h, -0.16, 0)
        for i in range(n): vitrage_atelier(B, M, F, w * i / n + 0.55, w * (i + 1) / n - 0.55, 2.2, 7.0, rng, -0.03); vitrage_atelier(B, M, F, w * i / n + 0.55, w * (i + 1) / n - 0.55, 8.2, 11.6, rng, -0.03)
        boite_f(B, M.beton_c, F, 0, w, h - 0.5, h - 0.1, -0.24, 0)
    tx0, tx1, ty0, ty1, th = 4.8, 14.6, -1.6, 6.8, 7.4; murs(B, M, M.t_bleu, tx0, tx1, ty0, ty1, th, M.beton, 1.0); pignon(B, M, M.t_bleu, tx0, tx1, ty0, ty1, th, 1.2, 'x', sky=4); vitrage_atelier(B, M, FY(ty0, tx0), 0.6, 9.2, 4.6, 6.4, rng, -0.03); rideau(B, M, FY(ty0, tx0), 5.6, 8.6, 3.8, M.t_gris, 0.02); bandeau_fen(B, M, FX(tx1, ty0), 0.8, 7.6, 4.6, 6.4, rng, 1.4, M.v_shed)
    chem_brique(B, M, -7.0, 5.4, 32.0, 1.55, M.br_o); conduite(B, M.t_gris, [(-4.6, 5.0, 9.0), (-6.4, 5.2, 9.0)], 0.75); filtre(B, M, -7.0, 1.6, 7.0, 1); lanterneaux(B, M, -3.8, 3.8, 0.4, 6.2, h, 2, 2, 2.2, 1.2)
    B.cub(M.beton, -15.0, -9.0, 1.0, 1.35, 0, 2.2); B.cub(M.beton, -15.0, -9.0, 6.9, 7.25, 0, 2.2); [B.lathe(M.mineral[1], x, y, [(r, 0.0), (r * 0.55, h_ * 0.55), (r * 0.12, h_)], 22, closed=False) for x, y, r, h_ in ((-12.8, 4.2, 2.6, 2.9), (-10.6, 3.6, 2.2, 2.3))]
    p0, p1 = V((-11.6, 0.2, 1.2)), V((-3.6, 0.2, 10.6)); 
    for s in (-0.6, 0.6): B.barre(M.acier, p0 + V((0, s, 0)), p1 + V((0, s, 0)), 0.18); B.barre(M.acier, p0 + V((0, s, 1.5)), p1 + V((0, s, 1.5)), 0.12)
    B.plaque_haut(M.t_gris, M.gris_f, [tuple(p0 + V((0, -0.8, 1.6))), tuple(p1 + V((0, -0.8, 1.6))), tuple(p1 + V((0, 0.8, 1.6))), tuple(p0 + V((0, 0.8, 1.6)))], 0.1); B.qo(M.t_gris, [p0 + V((0, -0.7, 0)), p1 + V((0, -0.7, 0)), p1 + V((0, -0.7, 1.5)), p0 + V((0, -0.7, 1.5))], (0, -1, 0)); [B.barre(M.acier, p0 + (p1 - p0) * t, V(((p0 + (p1 - p0) * t).x, 0.2, 0)), 0.22) for t in (0.3, 0.6)]
    for i in range(3): x = 6.4 + i * 3.0; B.cub(M.beton, x - 1.1, x + 1.1, -5.3, -3.2, 0, 0.3); B.cub(M.t_vert, x - 0.8, x + 0.8, -4.9, -3.6, 0.3, 2.1); [B.cub(M.gris_f, x - 0.75 + 0.3 * k, x - 0.62 + 0.3 * k, -5.2, -4.9, 0.5, 1.9) for k in range(6)]; [(B.cyl(M.br_b, x + s, -4.25, 2.1, 2.9, 0.12, 10), B.cyl(M.br_b, x + s, -4.25, 2.3, 2.4, 0.2, 10)) for s in (-0.5, 0, 0.5)]
    cloture(B, M, (4.8, -6.2), (15.0, -6.2), 2.0); cloture(B, M, (4.8, -6.2), (4.8, -2.4), 2.0); [B.barre(M.galva, (x, -5.9, 0), (x, -5.9, 5.6), 0.2) for x in (5.4, 14.0)]; B.barre(M.galva, (5.4, -5.9, 5.4), (14.0, -5.9, 5.4), 0.2)
    camion(B, M, -7.0, -4.4, 2, M.t_gris, M.caisses[4], 6.2, 'benne'); massif(B, M, rng, -15.0, -9.6, -1.6, -0.4, 0); voiture(B, M, 2.6, -4.6, 1, rng); voiture(B, M, -0.6 + 0.6, -4.6, 1, rng)


def nucleaire(B, M, rng):   # centrale nucléaire 3×3 : deux aéroréfrigérants, bâtiment réacteur, salle des machines, poste électrique
    a = 24.0; terrain(B, M, a, a, M.gazon, 0.9); sol_plat(B, M.enrobe, -22.5, 22.5, -20.0, -14.6, 0.01); sol_plat(B, M.dalle, -22.0, 21.5, -14.6, 4.6, 0.012); entree(B, M, a, a, -3.0, 3.0, 0.9); sol_plat(B, M.enrobe, -3, 3, -23.2, -20, 0.012)
    for cx, cy in ((-12.0, 13.2), (9.6, 13.4)):
        R, H = 9.0, 26.0; f = lambda z: 5.2 * math.sqrt(1 + ((z - 19.5) / 14.2) ** 2) * R / 8.86; N = 44
        for i in range(N): t0, t1 = 6.2832 * i / N, 6.2832 * (i + 0.5) / N; r = f(0) * 1.0; B.barre(M.beton, (cx + r * math.cos(t0), cy + r * math.sin(t0), 0), (cx + f(2.4) * math.cos(t1), cy + f(2.4) * math.sin(t1), 2.4), 0.24); B.barre(M.beton, (cx + r * math.cos(t0), cy + r * math.sin(t0), 0), (cx + f(2.4) * math.cos(2 * t0 - t1), cy + f(2.4) * math.sin(2 * t0 - t1), 2.4), 0.24)
        B.cyl(M.eau, cx, cy, 0, 0.25, f(0) + 0.4, 44); B.lathe(M.beton_t, cx, cy, [(f(z), z) for z in [2.3 + (H - 2.3) * k / 18 for k in range(19)]], 60, closed=False); B.lathe(M.beton_t, cx, cy, [(f(H) + 0.25, H - 0.5), (f(H) + 0.25, H), (f(H) - 0.35, H), (f(H) - 0.6, H - 5.0)], 60, closed=False); B.cyl(M.noir, cx, cy, H - 5.2, H - 5.0, f(H - 5) - 0.2, 44); B.fum.append((cx, cy, H, f(H) * 0.8))
    cx, cy = -14.2, -5.6; B.cyl(M.beton_c, cx, cy, 0, 11.0, 5.0, 48); prof = [(5.0 * math.cos(t), 11.0 + 3.6 * math.sin(t)) for t in [math.pi / 2 * k / 8 for k in range(9)]]; prof[-1] = (0.02, 14.6); B.lathe(M.beton_c, cx, cy, prof, 48, closed=False); [B.cyl(M.galva, cx, cy, z, z + 0.14, 5.07, 48) for z in (3.4, 7.2, 10.9)]
    murs(B, M, M.t_gris, -20.6, -7.6, -12.6, -8.6, 7.6, M.beton, 1.0); plat(B, M, M.t_gris, -20.6, -7.6, -12.6, -8.6, 7.6, 0.6); bandeau_fen(B, M, FY(-12.6, -20.6), 1.0, 12.0, 4.6, 5.9, rng, 1.5); chem_acier(B, M, -7.0, -2.8, 21.0, 0.7, fumee=False)
    x0, x1, y0, y1, h = -5.6, 12.6, -11.6, -1.6, 10.6; murs(B, M, M.t_bleu, x0, x1, y0, y1, h, M.beton, 1.4); pignon(B, M, M.t_bleu, x0, x1, y0, y1, h, 1.5, 'x', sky=6); vitrage_atelier(B, M, FY(y0, x0), 1.0, 17.2, 7.2, 9.2, rng, -0.03, None, 0.9, 0.9); boite_f(B, M.t_clair, FY(y0, x0), 0, 18.2, 5.6, 6.2, -0.06, 0); rideau(B, M, FY(y0, x0), 2.0, 6.0, 4.8, M.t_gris, 0.02); bandeau_fen(B, M, FX(x1, y0), 1.0, 9.0, 7.2, 9.0, rng, 1.5, M.v_shed); rack(B, M, (-9.2, -5.6), (-5.4, -5.6), 5.4, 4, 0.24)
    for i in range(3): y = -10.4 + i * 3.6; B.cub(M.beton, 14.2, 17.2, y - 1.2, y + 1.2, 0, 0.3); B.cub(M.t_vert, 14.7, 16.7, y - 0.8, y + 0.8, 0.3, 2.5); [B.cyl(M.br_b, 15.0 + 0.65 * k, y, 2.5, 3.5, 0.13, 10) for k in range(3)]
    for x in (18.6, 21.2):
        for y in (-12.0, -7.4, -2.8): B.barre(M.galva, (x, y, 0), (x, y, 7.4), 0.24)
        B.barre(M.galva, (x, -12.0, 7.2), (x, -2.8, 7.2), 0.26); [(B.barre(M.br_b, (x, y, 7.1), (x, y, 6.1), 0.14)) for y in (-10.6, -9.0, -6.0, -4.4)]
    cloture(B, M, (13.4, -13.2), (22.4, -13.2), 2.0); cloture(B, M, (22.4, -13.2), (22.4, 0), 2.0); bureaux(B, M, rng, -21.4, -12.0, -19.4 + 5.6, -19.4 + 5.7, 1) if False else None
    places(B, M, rng, 5.0, -19.8, 6, 1, 0.75); [arbre(B, M, x, -21.8, 4.6, 1.4, rng) for x in (-21, -17, -13, -9, 8, 12, 16, 20)]; [arbre(B, M, 21.6, y, 4.8, 1.4, rng) for y in (4, 8, 12, 16, 20)]; cloture(B, M, (-22.6, -22.7), (-3.4, -22.7), 2.1); cloture(B, M, (3.4, -22.7), (22.6, -22.7), 2.1); cloture(B, M, (22.9, -22.7), (22.9, 22.6), 2.1)


def solaire_parc(B, M, rng):   # parc solaire 5×4 : rangées de tables sur pieux, allées d'herbe, postes de conversion, clôture
    a, b = 40.0, 32.0; terrain(B, M, a, b, M.herbe6, 0.5); U.sol_plat(B, M.sol_cour, -38.5, 38.5, -30.6, -27.0, 0.012); U.sol_plat(B, M.sol_cour, -1.8, 1.8, -27.0, 30.6, 0.012)
    y = -24.6
    while y < 28.0:
        for x0, x1 in ((-37.4, -3.2), (3.2, 37.4)):
            n = int((x1 - x0) / 5.8)
            for k in range(n):
                xa = x0 + k * 5.8; za, zb = 0.75, 2.15; ya, yb = y, y + 3.1
                B.plaque_haut(M.pv, M.galva, [(xa, ya, za), (xa + 5.6, ya, za), (xa + 5.6, yb, zb), (xa, yb, zb)], 0.07); P = lambda u, t: (xa + u, ya + (yb - ya) * t, za + (zb - za) * t + 0.025)
                for u in [0.93 * i for i in range(7)]: B.qo(M.galva, [P(u, 0), P(u + 0.05, 0), P(u + 0.05, 1), P(u, 1)], (0, 0, 1))
                for t in (0, 0.495, 0.985): B.qo(M.galva, [P(0, t), P(5.6, t), P(5.6, t + 0.015), P(0, t + 0.015)], (0, 0, 1))
                for u in (1.0, 4.6): B.barre(M.acier, (xa + u, ya + 0.6, 0), (xa + u, ya + 0.6, za + 0.25), 0.12); B.barre(M.acier, (xa + u, ya + 2.5, 0), (xa + u, ya + 2.5, za + 1.1), 0.12)
        y += 5.3
    for x, yy in ((-7.0, -29.4), (8.0, -29.4)): B.cub(M.t_vert, x - 3.0, x + 3.0, yy - 1.1, yy + 1.1, 0.1, 2.7); B.cub(M.beton_c, x - 3.15, x + 3.15, yy - 1.25, yy + 1.25, 2.7, 2.85); [boite_f(B, M.gris_f, FY(yy - 1.1, x - 3.0), 0.5 + 1.9 * k, 1.9 + 1.9 * k, 0.4, 2.3, -0.06, 0) for k in range(3)]
    fourgon(B, M, -13.0, -28.7, 0); cloture(B, M, (-39.3, -31.3), (39.3, -31.3), 2.0, 3.0); cloture(B, M, (39.3, -31.3), (39.3, 31.3), 2.0, 3.0); [arbre(B, M, x, -28.8, 4.6, 1.5, rng) for x in (-35, -30, -25, 20, 26, 32)]


def datacenter(B, M, rng):   # campus de serveurs 5×4 : deux grandes halles aveugles, groupes froids en toiture, groupes électrogènes, bureaux vitrés, poste électrique
    a, b = 40.0, 32.0; terrain(B, M, a, b, M.gazon, 1.2); sol_plat(B, M.enrobe, -38.0, 38.0, -25.6, -19.6, 0.012); sol_plat(B, M.enrobe, 26.0, 32.0, -19.6, 30, 0.012); sol_plat(B, M.dalle, -38, 25.6, -17.6, 30.4, 0.01); entree(B, M, a, b, -2, 5, 1.2); sol_plat(B, M.enrobe, -2, 5, -30.8, -25.6, 0.012)
    for y0, y1 in ((-9.6, 7.4), (12.6, 29.6)):
        x0, x1, h = -37.0, 22.0, 11.2; murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.2); plat(B, M, M.t_anth, x0, x1, y0, y1, h, 1.0, M.memb_c); A, D = FY(y0, x0), FX(x1, y0)
        for k in range(12): u = 1.4 + k * 4.85; boite_f(B, M.t_anth, A, u, u + 3.4, 1.6, 9.6, -0.12, 0); [boite_f(B, M.gris_f, A, u + 0.1, u + 3.3, 2.0 + 0.55 * j, 2.25 + 0.55 * j, -0.24, 0) for j in range(13)] if k % 3 == 1 else None
        for k in range(3): u = 1.2 + k * 5.3; boite_f(B, M.t_anth, D, u, u + 4.0, 1.6, 9.6, -0.12, 0)
        for i in range(13):
            for yy in (y0 + 4.2, y1 - 4.2): x = x0 + 4.0 + i * 4.25; B.cub(M.gris_f, x - 1.6, x + 1.6, yy - 1.6, yy + 1.6, h, h + 0.35); B.cub(M.galva, x - 1.55, x + 1.55, yy - 1.55, yy + 1.55, h + 0.35, h + 2.3); [B.cub(M.gris_f, x - 1.58, x + 1.58, yy - 1.58, yy + 1.58, h + 0.7 + 0.32 * j, h + 0.82 + 0.32 * j) for j in range(4)]; [(B.cyl(M.gris_f, x + s, yy + t, h + 2.3, h + 2.55, 0.66, 16), B.cyl(M.noir, x + s, yy + t, h + 2.5, h + 2.57, 0.56, 16)) for s in (-0.75, 0.75) for t in (-0.75, 0.75)]
        U.cylh(B, M.galva, (x0 + 3, (y0 + y1) / 2, h + 0.7), (x1 - 3, (y0 + y1) / 2, h + 0.7), 0.35, 12); U.cylh(B, M.t_vert, (x0 + 3, (y0 + y1) / 2 + 1, h + 0.7), (x1 - 3, (y0 + y1) / 2 + 1, h + 0.7), 0.3, 12)
    for i in range(9): x = -34.6 + i * 4.6; B.cub(M.beton, x - 1.7, x + 1.7, -16.6, -11.4, 0, 0.35); B.cub(M.t_vert if i % 2 else M.t_gris, x - 1.4, x + 1.4, -16.2, -11.9, 0.35, 3.3); [boite_f(B, M.gris_f, FY(-16.2, x - 1.4), 0.3, 2.5, 0.8 + 0.4 * j, 1.0 + 0.4 * j, -0.05, 0) for j in range(5)]; B.cyl(M.galva, x + 0.7, -12.8, 3.3, 5.2, 0.24, 12); B.cyl(M.gris_f, x - 0.5, -14.8, 3.3, 3.5, 0.75, 16)
    x0, x1, y0, y1, h = 8.0, 24.6, -18.6, -10.4, 7.6; murs(B, M, M.t_anth, x0, x1, y0, y1, h, M.beton, 0.4); rideau_verre(B, M, FY(y0, x0), 16.6, 0.4, h - 0.2, 1.65, 3.6, None, M.blanc); rideau_verre(B, M, FX(x1, y0), 8.2, 0.4, h - 0.2, 1.6, 3.6, None, M.blanc, None, rng); plat(B, M, M.t_anth, x0, x1, y0, y1, h, 0.6, M.memb_c); boite_f(B, M.lames5, FY(y0, x0), 6.6, 10.0, 3.3, 3.6, -2.2, 0); solaire(B, M, x0 + 1, x1 - 1, y0 + 0.8, y1 - 0.8, h)
    for i in range(3):
        for j in range(2): x, y = 35.0, 4.0 + i * 8.0 + j * 3.4; B.cub(M.beton, x - 1.7, x + 1.7, y - 1.3, y + 1.3, 0, 0.3); B.cub(M.t_vert, x - 1.2, x + 1.2, y - 0.9, y + 0.9, 0.3, 2.7); [B.cyl(M.br_b, x - 0.8 + 0.8 * k, y, 2.7, 3.7, 0.13, 10) for k in range(3)]
    [B.barre(M.galva, (37.6, y, 0), (37.6, y, 7.4), 0.26) for y in (1.5, 9.5, 17.5, 25.5)]; B.barre(M.galva, (37.6, 1.5, 7.2), (37.6, 25.5, 7.2), 0.26); cloture(B, M, (33.0, 0.6), (38.4, 0.6), 2.1); cloture(B, M, (33.0, 0.6), (33.0, 27.0), 2.1)
    places(B, M, rng, 8.2, -25.2 + 0.0, 6, 1, 0.7); [arbre(B, M, x, -28.4, 5.0, 1.6, rng) for x in list(range(-36, -3, 5)) + list(range(9, 38, 5))]; cloture(B, M, (-38.6, -30.6), (-2.6, -30.6), 2.2, 3.0); cloture(B, M, (5.6, -30.6), (38.6, -30.6), 2.2, 3.0); cloture(B, M, (38.9, -30.6), (38.9, 30.4), 2.2, 3.0); camion(B, M, 29.0, -6.0, 1, M.blanc, M.caisses[3], 6.4)


def siege(niv):
    def f(B, M, rng):   # siège social : immeuble de bureaux de 5, 10 ou 18 étages sur socle, parvis planté
        a = 16.0; terrain(B, M, a, a, M.sol_cour, 1.6); sx0, sx1, sy0, sy1, hs = -13.6, 12.6, -6.6, 13.8, 5.2 if niv > 1 else 4.6; pierre = (M.pierre5, M.beton_c, M.pierre5)[niv - 1]
        murs(B, M, pierre, sx0, sx1, sy0, sy1, hs, M.pierre5, 0.4); plat(B, M, pierre, sx0, sx1, sy0, sy1, hs, 0.7, M.memb_c, M.t_anth); A, D = FY(sy0, sx0), FX(sx1, sy0)
        for F, w in ((A, 26.2), (D, 20.4)): n = round(w / 5.2); [vitrine(B, M, F, w * i / n + 0.6, w * (i + 1) / n - 0.6, 0.4, hs - 1.1, rng, M.gris_f, 1.5, 0.9) for i in range(n)]
        boite_f(B, M.t_anth, A, 10.4, 15.8, 3.6, 3.85, -3.0, 0); boite_f(B, M.v_allumee, A, 11.4, 14.8, 0.3, 3.4, -0.12, 0); [B.cyl(M.galva, *A.p(u, 0, -2.7)[:2], 0, 3.6, 0.11, 12) for u in (10.8, 15.4)]
        tx0, tx1, ty0, ty1 = ((-13.0, 6.0, -6.0, 7.4), (-9.0, 6.4, -4.6, 9.2), (-7.4, 7.2, -4.4, 10.0))[niv - 1]; nf = (4, 9, 17)[niv - 1]; hf = 3.5; H = hs + nf * hf; mur = (M.enduit, M.t_anth, M.beton_c)[niv - 1]; W, D_ = tx1 - tx0, ty1 - ty0; murs(B, M, mur, tx0, tx1, ty0, ty1, H, z0=hs); F, G_ = FY(ty0, tx0), FX(tx1, ty0)
        if niv == 1:
            for Q, w in ((F, W), (G_, D_)): [bandeau_fen(B, M, Q, 0.7, w - 0.7, hs + 1.0 + hf * k, hs + 2.8 + hf * k, rng, 1.45) for k in range(nf)]; [boite_f(B, M.pierre5, Q, -0.05, w + 0.05, hs + hf * k - 0.1, hs + hf * k + 0.12, -0.14, 0) for k in range(1, nf)]
        else:
            for Q, w in ((F, W), (G_, D_)):
                rideau_verre(B, M, Q, w, hs + 0.3, H - 0.3, 1.55, hf, None, M.galva if niv == 2 else M.blanc, M.t_anth if niv == 2 else M.t_gris, rng)
                if niv == 3: [boite_f(B, M.beton_c, Q, u - 0.35, u + 0.35, hs, H, -0.5, 0) for u in [0.35 + (w - 0.7) * i / 4 for i in range(5)]]
        plat(B, M, mur, tx0, tx1, ty0, ty1, H, 1.0, M.memb_c, M.t_anth); mx, my = (tx0 + tx1) / 2, (ty0 + ty1) / 2
        if niv > 1: B.cub(M.t_gris, mx - 4.4, mx + 4.4, my - 3.0, my + 3.6, H, H + 3.2, 'zZ'); U.plat(B, M, M.t_gris, mx - 4.4, mx + 4.4, my - 3.0, my + 3.6, H + 3.2, 0.3, M.memb_c); [boite_f(B, M.gris_f, FY(my - 3.0, mx - 4.4), 0.4, 8.4, H + 0.6 + 0.4 * j, H + 0.8 + 0.4 * j, -0.05, 0) for j in range(6)]
        else: solaire(B, M, tx0 + 1.2, tx1 - 7.0, ty0 + 1.2, ty1 - 1.2, H)
        [cta(B, M, tx1 - 3.2, ty0 + 3.0 + 4.4 * k, H, 3.2, 2.0, 1.7) for k in range(2)] if niv == 1 else None; B.barre(M.galva, (mx + 2, my + 1, H + (3.2 if niv > 1 else 0)), (mx + 2, my + 1, H + (9.5 if niv > 1 else 4)), 0.14)
        gx0 = tx1 + 0.9   # terrasse plantée sur le socle
        B.cub(M.gazon, gx0, sx1 - 0.7, sy0 + 0.8, sy1 - 0.8, hs, hs + 0.35); B.cub(M.bois5, gx0 + 0.5, sx1 - 1.4, sy0 + 7.0, sy0 + 11.0, hs + 0.35, hs + 0.47); [plante(B, M, gx0 + 0.8 + rng.random() * (sx1 - 2.4 - gx0), y, hs + 0.35, rng) for y in [sy0 + 1.6 + 0.62 * k for k in range(28)] if not sy0 + 6.4 < y < sy0 + 11.6]
        for x in (-12.6, -7.4, 4.6, 9.8): massif(B, M, rng, x - 1.8, x + 1.8, -11.6, -9.8, 2 if abs(x) > 8 else 1, 4.8)
        B.cub(M.pierre5, -3.6, 0.8, -12.4, -9.6, 0, 0.5); B.cub(M.eau, -3.3, 0.5, -12.1, -9.9, 0.42, 0.52); [B.cub(M.bois5, x, x + 2.2, -13.6, -13.1, 0.42, 0.5) for x in (-9.0, -3.4, 5.0)]; [arbre(B, M, 14.6, y, 4.6, 1.2, rng) for y in (-9, -4, 1, 6, 11)]; voiture(B, M, 9.0, -14.0, 0, rng) if False else None
    return f


def btp(B, M, rng):   # entreprise de BTP 2×1 : hangar, bureaux modulaires, matériaux en casiers, pelle, toupie, grue mobile
    a, b = 16.0, 8.0; terrain(B, M, a, b, M.dalle); entree(B, M, a, b, -3.0, 2.0); x0, x1, y0, y1, h = -15.0, -4.0, -0.6, 7.0, 6.0; murs(B, M, M.t_gris, x0, x1, y0, y1, h, M.beton, 1.0); pignon(B, M, M.t_gris, x0, x1, y0, y1, h, 1.3, 'x', sky=4); A = FY(y0, x0); [rideau(B, M, A, 0.7 + 3.5 * k, 3.7 + 3.5 * k, 4.4, M.jaune if k == 1 else M.t_anth, 0.02, 0.75 if k == 1 else 0) for k in range(3)]; bandeau_fen(B, M, FX(x1, y0), 0.8, 6.8, 3.6, 4.8, rng, 1.3)
    for k in range(4): x = -2.4 + k * 3.1; B.cub(M.beton, x - 0.15, x + 0.15, 3.0, 7.0, 0, 2.0); 
    B.cub(M.beton, -2.55, 7.05, 6.8, 7.1, 0, 2.0)
    for k, m in enumerate((M.mineral[2], C.mat_gravier('grav6', (0.40, 0.40, 0.40), (0.30, 0.30, 0.31)), M.mineral[0])): B.lathe(m, -0.85 + k * 3.1, 5.2, [(1.32, 0.02), (0.75, 0.95), (0.12, 1.75)], 20, closed=False)
    for lv in range(2): B.cub(M.blanc, 8.6, 14.8, 3.6, 6.4, 0.2 + 2.7 * lv, 2.75 + 2.7 * lv); B.cub(M.gris_f, 8.55, 14.85, 3.55, 6.45, 2.75 + 2.7 * lv, 2.9 + 2.7 * lv); F = FY(3.6, 8.6); [boite_f(B, M.v_sombre, F, 0.5 + 2.1 * k, 1.7 + 2.1 * k, 1.1 + 2.7 * lv, 2.1 + 2.7 * lv, -0.05, 0) for k in range(3)]; boite_f(B, M.jaune, F, 0, 6.2, 0.25 + 2.7 * lv, 0.5 + 2.7 * lv, -0.03, 0); boite_f(B, M.v_sombre, FX(14.8, 3.6), 0.8, 2.0, 1.1 + 2.7 * lv, 2.1 + 2.7 * lv, -0.05, 0)
    def pelle(x, y, r):
        q = Loc(B, x, y, r); [q.box(M.noir, -1.7, 1.7, s * 1.05 - 0.28, s * 1.05 + 0.28, 0.05, 0.85) for s in (-1, 1)]; q.box(M.jaune, -1.7, 1.1, -1.15, 1.15, 0.95, 2.0); q.box(M.gris_f, -1.9, -1.5, -1.1, 1.1, 1.0, 2.1); q.box(M.v_sombre, 0.1, 1.15, 0.2, 1.12, 1.95, 3.0); q.box(M.jaune, 0.05, 1.2, 0.15, 1.17, 3.0, 3.12)
        P = [q.p(1.0, -0.3, 1.7), q.p(3.2, -0.3, 4.0), q.p(5.0, -0.3, 2.9), q.p(5.2, -0.3, 1.0)]; B.barre(M.jaune, P[0], P[1], 0.5); B.barre(M.jaune, P[1], P[2], 0.42); B.barre(M.jaune, P[2], P[3], 0.34); B.barre(M.galva, q.p(1.3, -0.3, 1.5), q.p(2.6, -0.3, 3.2), 0.16); q.box(M.gris_f, 4.6, 5.5, -0.85, 0.25, 0.2, 1.0)
    pelle(3.0, -0.6, 2); q = Loc(B, -9.0, -4.0, 0); q.box(M.gris_f, -3.6, 3.6, -1.0, 1.0, 0.7, 1.0); q.box(M.jaune, 2.2, 4.0, -1.15, 1.15, 0.7, 2.9); q.box(M.v_sombre, 3.0, 4.04, -1.05, 1.05, 1.8, 2.6); [q.roue(M.noir, u, v, 0.52, 0.34, M.galva) for u in (-2.6, -1.3, 2.7) for v in (-0.95, 0.95)]
    pts = [V(q.p(u, 0, z)) for u, z in ((-3.8, 3.1), (-2.8, 2.9), (-0.6, 2.35), (1.6, 1.75))]; rr = (0.55, 1.15, 1.35, 0.75)
    for (p, r0), (p2, r1) in zip(zip(pts, rr), list(zip(pts, rr))[1:]):
        d = (p2 - p).normalized(); u_ = d.cross(V((0, 0, 1))).normalized(); w_ = u_.cross(d); N = 22; ring = lambda c, r: [tuple(c + (u_ * math.cos(6.2832 * i / N) + w_ * math.sin(6.2832 * i / N)) * r) for i in range(N)]; B.add(M.blanc, ring(p, r0) + ring(p2, r1), [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], True)
    palettes(B, M, rng, 6.4, 12.6, -2.0, 1.2, 1.6, 2); [U.cylh(B, M.beton, (8.4 + 0.0 * k, -5.8 + 1.0 * k, 0.5), (12.8, -5.8 + 1.0 * k, 0.5), 0.48, 18) for k in range(2)]; U.cylh(B, M.beton, (8.4, -5.3, 1.35), (12.8, -5.3, 1.35), 0.48, 18); fourgon(B, M, 13.6, -1.0, 1, M.jaune); massif(B, M, rng, -15.0, -14.0, -6.6, -2.2, 1, 4.2); cloture(B, M, (3.0, -7.2), (15.0, -7.2), 1.9)


def stade(B, M, rng):   # stade municipal 3×3 : terrain rayé, piste, quatre tribunes couvertes, mâts d'éclairage
    a = 24.0; terrain(B, M, a, a, M.dalle, 1.4); pcs = 11; px, py = 13.0, 8.4
    sol_plat(B, M.piste6, -17.0, 17.0, -12.4, 12.4, 0.02)
    for i in range(pcs): sol_plat(B, (M.gaz2, M.gaz3)[i % 2], -px - 1 + (2 * px + 2) * i / pcs, -px - 1 + (2 * px + 2) * (i + 1) / pcs, -py - 0.8, py + 0.8, 0.04)
    l = lambda x0, x1, y0, y1: sol_plat(B, M.pb, x0, x1, y0, y1, 0.06); e = 0.12
    for y in (-py, py - e): l(-px, px, y, y + e)
    for x in (-px, -e / 2, px - e): l(x, x + e, -py, py)
    for s in (-1, 1): xa, xb = sorted((s * px, s * (px - 3.6))); [l(xa, xb, y, y + e) for y in (-4.6, 4.6 - e)]; l(s * (px - 3.6) - e / 2, s * (px - 3.6) + e / 2, -4.6, 4.6); [B.barre(M.blanc, (s * px, y, 0), (s * px, y, 1.5), 0.12) for y in (-1.5, 1.5)]; B.barre(M.blanc, (s * px, -1.5, 1.5), (s * px, 1.5, 1.5), 0.12)
    N = 40; [B.qo(M.pb, [(r * math.cos(t), r * math.sin(t), 0.06) for r, t in ((2.6, 6.2832 * i / N), (2.72, 6.2832 * i / N), (2.72, 6.2832 * (i + 1) / N), (2.6, 6.2832 * (i + 1) / N))], (0, 0, 1)) for i in range(N)]
    def trib(axe, s, p0, w, rangs, toit):   # axe 'y' : tribune le long de X, du côté s ; gradins montant vers l'extérieur
        for k in range(rangs):
            d0, d1, z = p0 + k * 0.75, p0 + (k + 1) * 0.75, 0.6 + k * 0.48; b0, b1 = sorted((s * d0, s * d1))
            bx = (lambda m, u0, u1, q0, q1, z0, z1: B.cub(m, u0, u1, q0, q1, z0, z1)) if axe == 'y' else (lambda m, u0, u1, q0, q1, z0, z1: B.cub(m, q0, q1, u0, u1, z0, z1))
            bx(M.beton, -w, w, b0, b1, 0, z)
            n = int(2 * w / 0.62)
            for i in range(n):
                if i % 12 == 11: continue
                m = M.siege_a if (i // 12 + 0) % 2 == 0 else M.siege_b; u = -w + 0.2 + i * 0.62; c0, c1 = sorted((s * (d0 + 0.25), s * (d1 - 0.12))); bx(m, u, u + 0.46, c0, c1, z, z + 0.34)
        dz = 0.6 + rangs * 0.48; q0, q1 = sorted((s * (p0 + rangs * 0.75), s * (p0 + rangs * 0.75 + 0.35))); bx(M.t_gris, -w, w, q0, q1, 0, dz + (3.2 if toit else 0.9))
        if toit:
            de, di = p0 + rangs * 0.75 + 0.4, p0 + 0.6; Pt = (lambda u, d, z: (u, s * d, z)) if axe == 'y' else (lambda u, d, z: (s * d, u, z)); B.plaque_haut(M.toit_f if axe == 'x' else M.t_clair, M.gris_f, [Pt(-w - 0.4, de, dz + 3.2), Pt(w + 0.4, de, dz + 3.2), Pt(w + 0.4, di, dz + 4.2), Pt(-w - 0.4, di, dz + 4.2)], 0.22)
            for i in range(int(w / 2.6) + 1): u = -w + 0.3 + (2 * w - 0.6) * i / int(w / 2.6); B.barre(M.blanc, Pt(u, de - 0.3, dz), Pt(u, di + 0.4, dz + 4.0), 0.2); B.barre(M.blanc, Pt(u, de, dz + 3.3), Pt(u, di + 0.2, dz + 4.35), 0.24)
    trib('y', 1, 13.2, 17.0, 10, True); trib('x', -1, 17.6, 11.6, 6, True); trib('y', -1, 13.2, 17.0, 5, False); trib('x', 1, 17.6, 11.6, 5, False)
    for x in (-20.6, 20.6):
        for y in (-20.4, 20.6):
            s, t = -1 if x > 0 else 1, -1 if y > 0 else 1; B.frustum(M.galva, x, y, 0, 20.5, 0.42, 0.22, 14); d = V((s, t, 0)).normalized(); n_ = V((-d.y, d.x, 0)); c = V((x, y, 21.4)); [B.barre(M.gris_f, c - n_ * 2.0 + V((0, 0, z)), c + n_ * 2.0 + V((0, 0, z)), 0.14) for z in (-0.9, 0, 0.9)]
            for i in range(5):
                for z in (-0.9, 0, 0.9): p = c + n_ * (-1.7 + 0.85 * i) + V((0, 0, z)); B.barre(M.gris_f, p, p + d * 0.35, 0.62); B.barre(M.lampe, p + d * 0.35, p + d * 0.4, 0.5)
    [arbre(B, M, x, -21.6, 4.4, 1.3, rng) for x in (-15, -10, -5, 5, 10, 15)]; [arbre(B, M, 22.0, y, 4.4, 1.3, rng) for y in (-14, -8, 8, 14)]; B.cub(M.br_o, -3.0, 3.0, -20.0, -18.2, 0, 3.4); B.cub(M.t_anth, -3.4, 3.4, -20.6, -18.0, 3.4, 3.7); [boite_f(B, M.v_allumee, FY(-20.0, -3.0), 0.5 + 1.8 * k, 1.8 + 1.8 * k, 1.0, 2.4, -0.05, 0) for k in range(3)]


def eolienne(B, M, rng):   # éolienne : mât conique et nacelle ; les pales sont dessinées et animées par le jeu au point « moyeu » (premier point de fumée)
    terrain(B, M, 8, 8, M.herbe6, 0.4); sol_plat(B, M.sol_cour, -3.6, 3.6, -7.6, 3.4, 0.012); H = 33.0; B.cyl(M.beton, 0, 0, 0, 0.45, 2.3, 36); B.cyl(M.galva, 0, 0, 0.45, 0.6, 1.5, 36); mat = S('mat_eol', (0.80, 0.81, 0.82), 0.4)
    B.lathe(mat, 0, 0, [(1.15, 0.55), (0.62, H - 0.6)], 40, closed=False); [B.cyl(M.galva, 0, 0, z, z + 0.07, 1.17 - 0.0165 * z, 40) for z in (11.0, 22.0)]; n = V((0.5, -0.866, 0)); c = V((0, 0, H)); boite_f(B, M.gris_f, FY(-1.13, -0.45), 0, 0.9, 0.6, 2.6, -0.05, 0.3)
    U.cylh(B, mat, c - n * 2.6, c + n * 1.5, 0.85, 24); B.sphere(mat, *(c - n * 2.6), 0.85, 20); B.sphere(M.blanc, *(c + n * 1.9), 0.72, 20); B.barre(M.galva, c - n * 2.2, c - n * 2.2 + V((0, 0, 1.7)), 0.08); h = c + n * 2.1; B.fum.append((h.x, h.y, h.z, 0.7))
    B.cub(M.t_vert, 4.2, 6.4, -5.4, -3.6, 0, 2.1); B.cub(M.beton_c, 4.05, 6.55, -5.55, -3.45, 2.1, 2.25); boite_f(B, M.gris_f, FY(-5.4, 4.2), 0.3, 1.9, 0.3, 1.8, -0.05, 0); [arbre(B, M, x, y, 3.6, 1.1, rng) for x, y in ((-6.4, 5.6), (-5.2, 6.6), (6.4, 5.8))]


CAT = {'eolienne': (1, 1, eolienne, 560), 'banque': (1, 1, banque, 560), 'agence': (1, 1, agence, 560), 'labo': (1, 1, labo, 560), 'essence': (1, 1, station_essence, 560), 'recharge': (1, 1, station_recharge, 560), 'media': (1, 1, media, 560), 'caserne': (1, 1, caserne, 560), 'police': (1, 1, police, 560),
       'centrale': (2, 1, centrale, 470), 'btp': (2, 1, btp, 470), 'nucleaire': (3, 3, nucleaire, 350), 'stade': (3, 3, stade, 350), 'siege_n1': (2, 2, siege(1), 430), 'siege_n2': (2, 2, siege(2), 430), 'siege_n3': (2, 2, siege(3), 430), 'solaire': (5, 4, solaire_parc, 250), 'datacenter': (5, 4, datacenter, 250)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=48); ap.add_argument('--out', default='/tmp/v6'); ap.add_argument('--liste', action='store_true'); a = ap.parse_args()
    if a.liste: print(' '.join(CAT)); sys.exit()
    U.CAT.update(CAT); base = U.matieres
    def mat6(): M = plus(base()); M.herbe6 = C.mat_gazon('herbe6', (0.20, 0.27, 0.09), (0.27, 0.33, 0.13)); return M
    U.matieres = mat6; os.makedirs(a.out, exist_ok=True)
    for i in (a.id.split(',') if a.id else CAT):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
