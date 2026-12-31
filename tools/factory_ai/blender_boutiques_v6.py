"""Magasins spécialisés vus de la rue : luxe, mode (1 case), numérique, sport, maison, bricolage (2×1), concession auto (2×2) ; marina (2×2).
Vitrines vraiment transparentes (intérieur meublé et éclairé). B.fum[0] = centre du bandeau d'enseigne (le nom est écrit par le jeu).
Usage : python3 blender_boutiques_v6.py [--id a,b] [--samples 32] --out DIR"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_vegetation_v6 as VG
import blender_mines_v6 as MI
import blender_iso_commun as C
import blender_bat_lib as L
from mathutils import Vector as V
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f


def enseigne(B, M, F, u0, u1, z0, z1, mat, prof=-.22):   # bandeau uni ; le jeu y peint le nom
    bf(B, mat, F, u0, u1, z0, z1, prof, 0); p = F.p((u0 + u1) / 2, (z0 + z1) / 2, prof); B.fum.append((p[0], p[1], p[2], (u1 - u0) * .92 * .7071))


def vitre(B, M, F, a, b, c, d, pas=1.6, cadre=None, e=.09, trav=()):   # châssis fins et vitre transparente
    k = cadre or M.gris_f; n = max(1, round((b - a) / pas)); bf(B, M.vitre, F, a, b, c, d, .05, .07); [bf(B, k, F, a + (b - a) * i / n - e / 2, a + (b - a) * i / n + e / 2, c, d, -.05, .1) for i in range(n + 1)]; [bf(B, k, F, a, b, z - e / 2, z + e / 2, -.05, .1) for z in (c, d) + tuple(trav)]


def salle(B, M, x0, x1, y0, y1, h, sol, fond, z=.12):   # volume intérieur visible : sol, deux murs du fond, plafond lumineux
    B.cub(sol, x0, x1, y0, y1, 0, z); B.cub(fond, x0, x1, y1 - .2, y1, z, h); B.cub(fond, x0, x0 + .2, y0, y1 - .2, z, h); B.cub(M.blanc, x0, x1, y0, y1, h, h + .25); n = max(2, round((x1 - x0) / 2.2))
    [B.cub(M.led, x0 + (x1 - x0) * (i + .3) / n, x0 + (x1 - x0) * (i + .7) / n, y0 + .8, y1 - .8, h - .06, h - .03) for i in range(n)]


def rayon(B, M, x0, x1, y, h, cols, rng, z=.12, prof=.5, ax=0):   # meuble mural garni
    n = max(2, round((x1 - x0) / .55)); ne = max(2, round(h / .62)); q = (lambda a, b, c, d, e, f, m: B.cub(m, a, b, c, d, e, f)) if not ax else (lambda a, b, c, d, e, f, m: B.cub(m, c, d, a, b, e, f))
    for j in range(ne):
        zz = z + .15 + j * (h - .2) / ne; q(x0, x1, y, y + prof, zz - .05, zz, M.lames5)
        for i in range(n):
            if rng.random() < .9: a = x0 + (x1 - x0) * i / n; q(a + .05, a + (x1 - x0) / n * rng.uniform(.6, .92), y + .08, y + prof - .1, zz, zz + rng.uniform(.22, .44), rng.choice(cols))


def mannequin(B, M, x, y, z, m, m2=None):
    B.cyl(M.gris_f, x, y, z, z + .05, .24, 12); B.cyl(m2 or M.noir, x, y, z + .05, z + .85, .13, 10); B.lathe(m, x, y, [(.23, z + .7), (.17, z + 1.05), (.24, z + 1.42), (.07, z + 1.52)], 12, closed=False); B.sphere(M.peau, x, y, z + 1.68, .12, 8)


def bac(B, M, x, y, rng, r=.42, z=.13, haut=False):
    B.cub(M.gris_f, x - r, x + r, y - r, y + r, z, z + .55)
    if haut: B.cyl(M.bois5, x, y, z + .55, z + 1.0, .05, 6); B.sphere(M.feuil6[0], x, y, z + 1.35, .46, 12); B.sphere(M.feuil6[1], x, y, z + 2.0, .3, 12)
    else: [B.sphere(M.feuil6[i % 2], x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), z + .75, .36, 9) for i in range(3)]


def velo(B, M, x, y, r, m):
    q = Loc(B, x, y, r)
    for u in (-.52, .52): ring = [V(q.p(u + .33 * math.cos(6.2832 * i / 14), 0, .34 + .33 * math.sin(6.2832 * i / 14))) for i in range(14)]; [B.barre(M.noir, ring[i], ring[(i + 1) % 14], .05) for i in range(14)]
    P = {'a': (-.52, 0, .34), 'b': (-.05, 0, .36), 's': (-.2, 0, .85), 'g': (.36, 0, .85), 'f': (.52, 0, .34)}; [B.barre(m, q.p(*P[i]), q.p(*P[j]), .055) for i, j in (('a', 'b'), ('a', 's'), ('b', 's'), ('s', 'g'), ('b', 'g'), ('g', 'f'))]; B.barre(M.noir, q.p(-.32, 0, .92), q.p(-.08, 0, .92), .09); B.barre(M.noir, q.p(.36, -.24, .98), q.p(.36, .24, .98), .05); B.barre(m, q.p(.36, 0, .85), q.p(.36, 0, .98), .05)


def appuis_velos(B, M, x, y, n, rng, cols):
    for i in range(n): B.barre(M.galva, (x + i * .85, y - .35, .13), (x + i * .85, y - .35, .85), .06); B.barre(M.galva, (x + i * .85, y - .35, .85), (x + i * .85, y + .35, .85), .06); B.barre(M.galva, (x + i * .85, y + .35, .85), (x + i * .85, y + .35, .13), .06); velo(B, M, x + i * .85 + .3, y, 1, rng.choice(cols)) if rng.random() < .8 else None


# ------------------------------------------------------------------------------------------------ une case
def luxe(B, M, rng):   # maison de luxe : hôtel de pierre claire, rez-de-chaussée de marbre sombre et laiton, stores crème, brisis d'ardoise
    U.terrain(B, M, 8, 8, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.6, 5.4, -4.4, 6.8; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, hf = 4.6, 3.4; H = hb + 2 * hf; B.cub(M.pierre_l, x0, x1, y0, y1, hb, H); r = 2.4
    B.cub(M.marbre, x0, x1, y0 + r, y1, 0, hb); B.cub(M.marbre, x0, x1 - r, y0 + r - .01, y1, 0, hb) if False else None; B.cub(M.parq, x0, x1, y0, y0 + r, 0, .3); B.cub(M.marbre, x0, x0 + .3, y0, y0 + r, .3, hb); B.cub(M.led, x0 + .6, x1 - .6, y0 + .5, y0 + r - .5, hb - .06, hb - .03); B.cub(M.velours, x0 + .3, x1 - .02, y0 + r - .06, y0 + r - .02, .3, hb - .2)
    for i, (u, w) in enumerate(((.3, 3.6), (4.6, 7.4), (8.4, 11.7))):
        if i != 1:
            vitre(B, M, A, u, w, .55, 3.35, 3.0, M.laiton, .08); x = x0 + (u + w) / 2; [(B.cub(M.blanc, x + dx - .3, x + dx + .3, y0 + .9, y0 + 1.5, .3, 1.15 + .25 * k), B.sphere(M.laiton, x + dx, y0 + 1.2, 1.32 + .25 * k, .16, 10)) for k, dx in enumerate((-1.0, 0, 1.0))]; bf(B, M.marbre, A, u - .1, w + .1, .3, .55, -.06, .1); U.store(B, M, A, u - .1, w + .1, 3.75, 1.15, M.creme)
        else: vitre(B, M, A, u + .5, w - .5, .3, 3.2, .9, M.laiton, .09); B.cub(M.marbre, x0 + u - .1, x0 + u + .4, y0 - .25, y0 + .1, 0, 3.6); B.cub(M.marbre, x0 + w - .4, x0 + w + .1, y0 - .25, y0 + .1, 0, 3.6); B.cub(M.pierre_l, x0 + u - .4, x0 + w + .4, y0 - 1.0, y0, 0, .15); B.cub(M.velours, x0 + u + .55, x0 + w - .55, y0 - 1.6, y0 + .1, .15, .19)
    bf(B, M.marbre, A, 0, W, 3.5, hb, -.05, .3); enseigne(B, M, A, 3.4, 8.6, 3.72, 4.42, M.marbre, -.16); [bf(B, M.laiton, A, 0, W, z, z + .06, -.2, 0) for z in (3.52, 4.52)]
    vitre(B, M, D, .3, 2.2, .55, 3.35, 2.0, M.laiton, .08); bf(B, M.marbre, D, 0, 2.4, 3.5, hb, -.05, .3)
    for i in range(3): u = 3.0 + i * 2.8; bf(B, M.laiton, D, u, u + 2.0, .8, 3.3, -.05, 0); bf(B, M.vit_int, D, u + .08, u + 1.92, .88, 3.22, -.08, 0); U.store(B, M, D, u - .1, u + 2.1, 3.7, 1.0, M.creme)
    [bf(B, M.laiton, D, 0, D_, z, z + .06, -.09, 0) for z in (3.52, 4.52)]; W6.corniche(B, M.pierre5, x0, x1, y0, y1, hb, .22, .22); W6.corniche(B, M.pierre5, x0, x1, y0, y1, H - .02, .5, .36)
    for F, w, n in ((A, W, 5), (D, D_, 4)): W6.etages(B, M, F, w, hb + .1, 2, hf, n, rng, M.pierre5, 1.2, 2.3, .55, True)
    T = W6.mansarde(B, M, x0, x1, y0, y1, H + .34, 1.3, 2.6); [W6.lucarne(B, M, A, 1.9 + (W - 3.8) * i / 3, H + .34, 1.3, 2.6) for i in range(4)]; [W6.lucarne(B, M, D, 1.9 + (D_ - 3.8) * i / 2, H + .34, 1.3, 2.6) for i in range(3)]; L.cheminee(B, M, x0 + 2.0, y1 - 1.5, T - .2, 1.7, 1.4, .7, 4, M.br_o)
    [bac(B, M, x, -5.4, rng, .4, .02, True) for x in (-3.0, 1.8)]; [B.cyl(M.laiton, x, -6.9, .1, .95, .07, 8) for x in (-6, -4.4, -2.8, 1.6, 3.2, 4.8)]


def mode(B, M, rng):   # boutique de mode : immeuble de brique claire, double vitrine sur deux niveaux, mannequins, logement au dernier étage et terrasse
    U.terrain(B, M, 8, 8, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.4, 5.4, -4.2, 6.6; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb = 7.2; H = 10.6; r = 2.6; cols = M.tissus
    B.cub(M.brique_c, x0, x1, y0 + r, y1, 0, H); B.cub(M.brique_c, x0, x1, y0, y0 + r - .001, hb, H); B.cub(M.parq, x0, x1, y0, y0 + r, 0, .25); B.cub(M.parq, x0 + .3, x1 - .15, y0 + .25, y0 + r, 3.55, 3.75); B.cub(M.brique_c, x0, x0 + .35, y0, y0 + r, .25, hb); [B.cub(M.led, x0 + .6, x1 - .6, y0 + .7, y0 + 1.5, z, z + .03) for z in (3.5, hb - .05)]; B.cub(M.creme, x0 + .35, x1 - .02, y0 + r - .06, y0 + r - .02, .25, hb)
    for z in (.25, 3.75):
        for i in range(6): x = x0 + 1.1 + i * 1.95; (mannequin(B, M, x, y0 + .8, z, cols[(i + int(z)) % len(cols)], cols[(i * 2 + 1) % len(cols)]) if (i + int(z)) % 3 else [B.cub(rng.choice(cols), x - .6 + .16 * k, x - .5 + .16 * k, y0 + .9, y0 + 1.3, z + .7, z + 1.5) for k in range(8)])
    [B.barre(M.noir, (x0 + .6, y0 + 1.1, z + 1.55), (x1 - .5, y0 + 1.1, z + 1.55), .04) for z in (.25, 3.75)]
    vitre(B, M, A, .35, 4.6, .3, hb - .1, 2.1, M.gris_f, .12, (3.65,)); vitre(B, M, A, 6.5, W - .02, .3, hb - .1, 2.1, M.gris_f, .12, (3.65,)); vitre(B, M, A, 4.6, 6.5, .1, 2.7, .95, M.gris_f, .1); vitre(B, M, A, 4.6, 6.5, 2.7, hb - .1, 2.1, M.gris_f, .1, (3.65,)); vitre(B, M, D, .02, r, .3, hb - .1, 2.6, M.gris_f, .12, (3.65,))
    enseigne(B, M, A, 1.6, W - 1.6, 3.18, 4.02, M.noir_m, -.2); bf(B, M.pierre5, A, -.1, W + .1, hb - .1, hb + .2, -.2, 0); bf(B, M.pierre5, D, -.1, D_ + .1, hb - .1, hb + .2, -.2, 0)
    W6.etages(B, M, A, W, hb + .1, 1, 3.3, 5, rng, M.pierre5, 1.2, 1.9, .7); W6.etages(B, M, D, D_, hb + .1, 1, 3.3, 4, rng, M.pierre5, 1.2, 1.9, .7); d2 = FX(x1, y0 + r); [U.vitrage_atelier(B, M, d2, .8 + 2.6 * i, 2.7 + 2.6 * i, z, z + 2.0, rng, -.04) for i in range(3) for z in (1.0, 4.5)]
    U.plat(B, M, M.brique_c, x0, x1, y0, y1, H + .04, .8, M.dalle, M.pierre5); [W6.plante(B, M, x, y0 + .9, H + .1, rng) for x in (-5.4, -3.6, -1.8, 0, 1.8, 3.6)]; [W6.plante(B, M, x1 - .9, y, H + .1, rng) for y in (-1.4, .6, 2.6)]; B.cub(M.enduit, x0 + 1.0, x0 + 4.2, y1 - 3.6, y1 - .6, H, H + 2.4); U.porte(B, M, FY(y1 - 3.6, x0 + 1.0), 1.0, .9, 2.0, M.t_anth, False)
    [B.cub(M.bois5, x, x + 1.7, -6.2, -5.75, .45, .53) for x in (-4.6, 2.0)]; [B.cub(M.gris_f, x + d, x + d + .1, -6.15, -5.8, .1, .45) for x in (-4.6, 2.0) for d in (.15, 1.45)]; [bac(B, M, x, -5.0, rng) for x in (-1.9, .9)]; U.arbre(B, M, 6.7, -6.6, 4.4, 1.15, rng); U.arbre(B, M, 6.7, 2.4, 4.4, 1.1, rng)


# ------------------------------------------------------------------------------------------------ deux cases (32 × 16 m)
def tech(B, M, rng):   # maison du numérique : pavillon de verre à toit de bois débordant, grandes tables d'essai, mur d'écrans
    U.terrain(B, M, 16, 8, M.dalle, 1.3); x0, x1, y0, y1, h = -13.6, 12.6, -3.8, 6.4, 5.2; W = x1 - x0; A, D = FY(y0, x0), FX(x1, y0); salle(B, M, x0, x1, y0, y1, h, M.parq, M.blanc)
    for i in range(6): bf(B, M.ecran[i % len(M.ecran)], FY(y1 - .2, x0), 1.6 + 4.1 * i, 4.9 + 4.1 * i, 1.9, 3.9, -.12, 0)
    for i in range(7):
        for y in (-1.8, 1.2): x = -12.4 + 3.5 * i; B.cub(M.bois_c, x, x + 2.5, y, y + 1.1, .95, 1.07); [B.cub(M.bois_c, x + a, x + a + .12, y + .1, y + 1.0, .12, .95) for a in (.1, 2.28)]; [(B.cub(M.gris_f, x + .3 + .55 * k, x + .62 + .55 * k, y + .3, y + .55, 1.07, 1.1), B.cub(M.ecran[(i + k) % len(M.ecran)], x + .28 + .55 * k, x + .64 + .55 * k, y + .56, y + .6, 1.1, 1.36)) for k in range(4)]
    vitre(B, M, A, 0, W * .44, .12, h, 2.3, M.galva, .1); vitre(B, M, A, W * .56, W, .12, h, 2.3, M.galva, .1); vitre(B, M, A, W * .44, W * .56, .12, 3.0, 1.0, M.gris_f, .12); vitre(B, M, A, W * .44, W * .56, 3.0, h, 3.2, M.galva, .1); vitre(B, M, D, 0, y1 - y0, .12, h, 2.1, M.galva, .1)
    B.cub(M.lames5, x0 - 1.4, x1 + 1.4, y0 - 1.6, y1 + .5, h + .25, h + 1.05); B.cub(M.memb_c, x0 - 1.2, x1 + 1.2, y0 - 1.4, y1 + .3, h + 1.05, h + 1.1); enseigne(B, M, FY(y0 - 1.6, x0 - 1.4), 6.5, 22.5, h + .3, h + 1.0, M.noir_m, -.06); U.solaire(B, M, x0 + 1, x1 - 9, y0 + .2, y1 - .6, h + 1.1, 2.0); U.cta(B, M, x1 - 4, 3.6, h + 1.1, 3.2, 1.8, 1.4); U.cta(B, M, x1 - 4, .8, h + 1.1, 3.2, 1.8, 1.4)
    [U.arbre(B, M, x, -6.6, 4.4, 1.15, rng) for x in (-14.4, -7.6, 7.0, 14.2)]; appuis_velos(B, M, -4.6, -6.6, 4, rng, M.tissus); [B.cub(M.bois5, x, x + 2.2, -6.0, -5.5, .45, .55) for x in (1.2, 10.0)]; [B.cub(M.beton_c, x + .2, x + 2.0, -5.9, -5.6, .1, .45) for x in (1.2, 10.0)]


def sport(B, M, rng):   # sport et loisirs : boîte bardée sombre à liseré orange, vitrine d'équipements, mur d'escalade en pignon, vélos d'essai
    U.terrain(B, M, 16, 8, M.dalle, 1.3); x0, x1, y0, y1, h = -13.8, 9.2, -3.4, 6.6, 7.4; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); r = 3.0; g = 4.2; salle(B, M, x0, x1, y0, y0 + r, g, M.sol_s, M.gris_f); B.cub(M.t_anth, x0, x1, y0 + r, y1, 0, h); B.cub(M.t_anth, x0, x1, y0, y0 + r, g + .25, h)
    rayon(B, M, x0 + .4, x1 - .4, y0 + r - .75, 3.0, M.tissus, rng); [velo(B, M, x0 + 2.0 + 2.0 * i, y0 + .9, 0, M.tissus[i % 5]) for i in range(3)]; [mannequin(B, M, x0 + 10.5 + 1.6 * i, y0 + .9, .12, M.tissus[i], M.noir) for i in range(3)]; [(B.sphere(M.tissus[(i + j) % 5], x0 + 17.0 + .8 * i, y0 + .9, .5 + .55 * j, .24, 10)) for i in range(5) for j in range(2)]
    vitre(B, M, A, 0, 14.6, .12, g, 2.4, M.gris_f, .1); vitre(B, M, A, 14.6, 17.2, .12, 3.0, 1.3, M.orange6, .14); vitre(B, M, A, 14.6, 17.2, 3.0, g, 2.6, M.gris_f, .1); vitre(B, M, A, 17.2, W, .12, g, 2.4, M.gris_f, .1); vitre(B, M, D, 0, r, .12, g, 3, M.gris_f, .1)
    [bf(B, M.orange6, F, 0, w, z, z + .22, -.1, 0) for F, w in ((A, W), (D, D_)) for z in (g + .3, h - .1)]; enseigne(B, M, A, 5.0, 18.0, 5.0, 6.5, M.noir_m, -.16); B.cub(M.orange6, x0 + 14.3, x0 + 17.5, y0 - 1.6, y0, 3.0, 3.2)
    bf(B, M.resine, D, r + .5, D_ - .3, .1, 6.6, -.35, 0); rn = random.Random(4); [B.sphere(M.tissus[rn.randrange(5)], x1 + .4, y0 + r + .8 + rn.random() * (D_ - r - 1.5), .5 + rn.random() * 5.8, .13, 7) for _ in range(46)]; B.cub(M.tapis6, x1 + .36, x1 + 2.6, y0 + r + .3, y1, .02, .32)   # mur d'escalade et tapis de réception
    U.plat(B, M, M.t_anth, x0, x1, y0, y1, h + .04, .5, M.memb_c); U.cta(B, M, -9, 3.6, h, 3.4, 1.8, 1.5); U.cta(B, M, -4, 3.6, h, 3.4, 1.8, 1.5); U.lanterneaux(B, M, -1, 7.6, -1.6, 5.2, h, 3, 2, 1.6, 1.1)
    B.cub(M.terrain_s, 9.9, 14.6, -6.4, -1.4, .0, .04) if False else None; appuis_velos(B, M, -12.6, -5.8, 6, rng, M.tissus); [U.arbre(B, M, x, y, 4.4, 1.15, rng) for x, y in ((14.2, -6.4), (14.2, 1.0), (-5.6, -6.7), (6.6, -6.7))]; U.voiture(B, M, 11.8, -4.6, 1, rng)


def maison(B, M, rng):   # maison et déco : ancienne manufacture de brique à sheds, vitrines meublées, terrasse d'exposition de meubles de jardin
    U.terrain(B, M, 16, 8, M.sol_cour, 1.5); x0, x1, y0, y1, h = -13.8, 8.6, -3.0, 6.6, 6.0; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); r = 2.8; g = 3.9; salle(B, M, x0, x1, y0, y0 + r, g, M.parq, M.creme); B.cub(M.br_r, x0, x1, y0 + r, y1, 0, h); B.cub(M.br_r, x0, x1, y0, y0 + r, g + .25, h); T = M.tissus; n = 5
    for i in range(n + 1): u = W * i / n; bf(B, M.br_r, A, max(0, u - .45), min(W, u + .45), 0, h, -.12, .3)
    def canape(x, y, m): B.cub(m, x, x + 2.0, y, y + .85, .25, .62); B.cub(m, x, x + 2.0, y + .65, y + .9, .62, 1.05); B.cub(m, x - .1, x + .12, y, y + .9, .25, .82); B.cub(m, x + 1.88, x + 2.1, y, y + .9, .25, .82)
    def lampad(x, y): B.cyl(M.noir, x, y, .12, 1.7, .03, 6); B.cyl(M.lampe, x, y, 1.7, 2.0, .22, 12)
    for i in range(n):
        x = x0 + W * i / n + 1.1
        if i == 2: vitre(B, M, A, W * i / n + .45, W * (i + 1) / n - .45, .12, 3.0, 1.0, M.gris_f, .11); vitre(B, M, A, W * i / n + .45, W * (i + 1) / n - .45, 3.0, g, 1.8, M.gris_f, .08); continue
        vitre(B, M, A, W * i / n + .45, W * (i + 1) / n - .45, .45, g, 1.2, M.gris_f, .08, (3.0,)); bf(B, M.br_r, A, W * i / n, W * (i + 1) / n, 0, .45, -.03, .2); canape(x, y0 + 1.1, T[i % len(T)]) if i % 2 else (B.cub(M.bois_c, x, x + 2.0, y0 + .8, y0 + 1.7, .8, .9), [B.cub(M.bois_c, x + a, x + a + .1, y0 + .9, y0 + 1.6, .12, .8) for a in (.1, 1.8)], [B.cub(T[k], x + .15 + a, x + .6 + a, y0 + .3, y0 + .7, .12, .95) for k, a in enumerate((0, 1.1))]); lampad(x + 2.6, y0 + 1.4)
    vitre(B, M, D, .3, r - .1, .45, g, 2.4, M.gris_f, .1); enseigne(B, M, A, 4.8, W - 4.8, 4.45, 5.45, M.creme, -.2); [bf(B, M.pierre5, F, -.1, w + .1, h - .15, h + .1, -.18, 0) for F, w in ((A, W), (D, D_))]; [U.vitrage_atelier(B, M, D, r + .6 + 2.2 * i, r + 2.3 + 2.2 * i, 1.2, 4.6, rng, -.04) for i in range(3)]
    U.sheds(B, M, M.br_r, x0, x1, y0, y1, h + .1, 5, 2.0, M.toit)
    B.cub(M.lames5, 9.4, 15.0, -4.6, 5.6, .02, .16)
    for x, y in ((12.2, 3.2), (12.2, -1.8)): B.cyl(M.bois_c, x, y, .8, .88, .75, 20); B.cyl(M.gris_f, x, y, .16, .8, .07, 8); B.cyl(M.galva, x, y, .88, 2.9, .04, 6); B.lathe(M.creme, x, y, [(1.9, 2.5), (.05, 3.15)], 8, closed=False); [B.cub(T[k % 3], x + a - .28, x + a + .28, y + b - .28, y + b + .28, .16, .62) for k, (a, b) in enumerate(((1.35, 0), (-1.35, 0), (0, 1.35), (0, -1.35)))]
    [bac(B, M, x, y, rng, .4, .16, k % 2 == 0) for k, (x, y) in enumerate(((9.9, .6), (14.5, .6), (14.5, 5.1), (9.9, 5.1)))]; [U.arbre(B, M, x, -6.5, 4.5, 1.2, rng) for x in (-14.4, -5.4, 4.6, 14.2)]; U.fourgon(B, M, 9.0, -6.0, 0, M.caisses[5]) if False else U.voiture(B, M, .2, -5.4, 0, rng); U.voiture(B, M, -10.2, -5.4, 0, rng)


def brico(B, M, rng):   # bricolage : halle bardée à deux pans, portail d'entrée vitré, serre de jardinerie, matériaux sur palettes, chariots
    U.terrain(B, M, 16, 8, None, 1.3); U.entree(B, M, 16, 8, 1.0, 5.6, 1.3); x0, x1, y0, y1, h = -14.0, 5.2, -1.2, 6.8, 6.6; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); U.murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.0); U.pignon(B, M, M.t_clair, x0, x1, y0, y1, h, 1.5, 'x', M.toit, sky=5); [bf(B, M.t_vert, F, 0, w, h - 1.6, h - .1, -.05, 0) for F, w in ((A, W), (D, D_))]
    px0, px1, py = -8.4, -1.6, y0 - 1.8; salle(B, M, px0, px1, py, y0, 4.8, M.dalle, M.blanc); rayon(B, M, px0 + .3, px1 - .3, y0 - .7, 2.6, M.tissus, rng); f = FY(py, px0); vitre(B, M, f, 0, 2.2, .12, 4.4, 1.1, M.gris_f, .1); vitre(B, M, f, 4.6, 6.8, .12, 4.4, 1.1, M.gris_f, .1); vitre(B, M, f, 2.2, 4.6, .12, 3.0, 1.2, M.gris_f, .12); vitre(B, M, f, 2.2, 4.6, 3.0, 4.4, 2.4, M.gris_f, .1); vitre(B, M, FX(px1, py), 0, 1.8, .12, 4.4, 1.8, M.gris_f, .1); B.cub(M.t_vert, px0 - .3, px1 + .3, py - .35, y0, 4.8, 6.3); enseigne(B, M, FY(py - .35, px0 - .3), .3, 7.1, 4.98, 6.12, M.noir_m, -.05)
    U.rideau(B, M, A, 14.6, 18.0, 4.0, M.t_gris, .02); U.vitrage_atelier(B, M, A, .8, 4.8, 1.4, 3.6, rng, -.03); U.vitrage_atelier(B, M, D, .8, D_ - .8, 2.2, 4.2, rng, -.03)
    gx0, gx1, gy0, gy1 = 6.0, 14.4, 0.2, 6.6; ym = (gy0 + gy1) / 2; B.cub(M.gravier6, gx0, gx1, gy0, gy1, 0, .06)   # serre de jardinerie
    for j in range(3): y = gy0 + .5 + 2.0 * j; B.cub(M.bois_c, gx0 + .5, gx1 - .5, y, y + 1.1, .7, .8); [B.sphere(rng.choice(M.feuil6 + tuple(M.fleurs)), gx0 + .8 + .5 * i, y + rng.uniform(.25, .85), 1.0, rng.uniform(.18, .3), 7) for i in range(14)]
    for i in range(8):
        x = gx0 + (gx1 - gx0) * i / 7
        for p, q in (((x, gy0, 0), (x, gy0, 2.8)), ((x, gy1, 0), (x, gy1, 2.8)), ((x, gy0, 2.8), (x, ym, 4.2)), ((x, gy1, 2.8), (x, ym, 4.2))): B.barre(M.galva, p, q, .09)
    [B.barre(M.galva, (gx0, y, z), (gx1, y, z), .09) for y, z in ((gy0, 2.8), (gy1, 2.8), (ym, 4.2), (gy0, 1.0))]; [B.qo(M.vitre, [(gx0, y, 2.8), (gx1, y, 2.8), (gx1, ym, 4.2), (gx0, ym, 4.2)], (0, s, 1)) for y, s in ((gy0, -1), (gy1, 1))]; [B.barre(M.galva, (gx1, y, 0), (gx1, y, 2.8 + 1.4 * (1 - abs(y - ym) / (ym - gy0))), .07) for y in (gy0 + 1.6, ym, gy1 - 1.6)]
    [(B.cub(M.bois5, x, x + 1.2, -3.6, -2.6, .02, .16), B.cub(m, x + .06, x + 1.14, -3.55, -2.65, .16, hh)) for x, m, hh in ((6.4, M.br_o, 1.1), (8.0, M.film, 1.0), (9.6, M.br_o, .9), (11.2, M.bois_c, 1.2), (12.8, M.film, .8))]; [B.cub(M.bois_c, -13.6, -9.6, -2.6 + .02 * j, -1.8 + .02 * j, .1 + .16 * j, .24 + .16 * j) for j in range(5)]
    U.places(B, M, rng, -13.6, -6.5, 5, 1, .7, 2.6, 4.2); [(B.cub(M.galva, .2 + .35 * i, .5 + .35 * i, -3.0, -2.2, .5, 1.0), B.barre(M.orange6, (.2 + .35 * i, -2.2, 1.05), (.5 + .35 * i, -2.2, 1.05), .06)) for i in range(5)]; [U.arbre(B, M, x, -6.3, 4.3, 1.1, rng) for x in (8.0, 14.2)]; U.fourgon(B, M, 11.0, -5.4, 0)


# ------------------------------------------------------------------------------------------------ quatre cases (32 × 32 m)
def auto(B, M, rng):   # concession automobile : halle d'exposition vitrée à toit débordant, atelier à portes levantes, parc de voitures neuves
    U.terrain(B, M, 16, 16, None, 1.4); U.entree(B, M, 16, 16, 9.0, 14.0, 1.4); x0, x1, y0, y1, h = -13.6, 6.4, -2.6, 7.0, 5.4; W = x1 - x0; A, D = FY(y0, x0), FX(x1, y0); salle(B, M, x0, x1, y0, y1, h, M.sol_b, M.blanc); vrng = random.Random(9)
    for i, (x, y, r) in enumerate(((-11.2, -.2, 1), (-7.6, -.2, 1), (-1.2, -.2, 1), (2.4, -.2, 1), (4.6, 4.2, 1), (-9.4, 4.4, 0))): B.cyl(M.blanc, x, y, .12, .2, 2.7, 36) if i in (1, 2) else None; U.voiture(B, M, x, y, r, vrng)
    B.cub(M.bois_c, -5.2, -3.4, 3.6, 4.4, .12, 1.15); [B.cub(M.gris_f, -5.6 + 1.5 * i, -5.0 + 1.5 * i, 2.2, 2.8, .12, .6) for i in range(3)]; bf(B, M.lames5, FY(y1 - .2, x0), 7.0, 12.0, .12, h, -.06, 0)
    vitre(B, M, A, 0, 8.4, .12, h, 2.8, M.gris_f, .1); vitre(B, M, A, 11.2, W, .12, h, 2.8, M.gris_f, .1); vitre(B, M, A, 8.4, 11.2, .12, 3.0, 1.4, M.gris_f, .14); vitre(B, M, A, 8.4, 11.2, 3.0, h, 2.8, M.gris_f, .1); vitre(B, M, D, 0, y1 - y0, .12, h, 2.6, M.gris_f, .1)
    B.cub(M.t_blanc6, x0 - .8, x1 + 1.2, y0 - 1.6, y1, h + .25, h + 1.6); B.cub(M.memb_c, x0 - .6, x1 + 1.0, y0 - 1.4, y1, h + 1.6, h + 1.65); enseigne(B, M, FY(y0 - 1.6, x0 - .8), 4.5, 17.0, h + .4, h + 1.45, M.noir_m, -.06); U.solaire(B, M, x0 + .6, x1 - 6.0, y0, y1 - 1.0, h + 1.65, 2.0); U.cta(B, M, x1 - 3, 4.6, h + 1.65, 3.2, 1.8, 1.4); U.cta(B, M, x1 - 3, 1.2, h + 1.65, 3.2, 1.8, 1.4)
    ax0, ax1, ay0, ay1, ah = -13.6, 14.0, 7.05, 14.8, 6.0; U.murs(B, M, M.t_anth, ax0, ax1, ay0, ay1, ah, M.beton, .8); U.plat(B, M, M.t_anth, ax0, ax1, ay0, ay1, ah, .5, M.memb); U.lanterneaux(B, M, ax0 + 1, ax1 - 1, ay0 + 1, ay1 - 1, ah, 6, 2, 1.8, 1.2); f = FY(ay0, 6.45); [U.rideau(B, M, f, .7 + 3.6 * i, 3.6 + 3.6 * i, 3.6, M.t_gris, .02) for i in range(2)]; U.vitrage_atelier(B, M, FX(ax1, ay0), .8, 7.0, 2.4, 4.4, rng, -.03); U.voiture(B, M, 9.0, 4.0, 1, rng)
    for i in range(8): [U.bande(B, M.pb, -14.0 + i * 2.7 - .05, -14.0 + i * 2.7 + .05, yy, yy + 4.6) for yy in (-14.2, -9.0)]; [U.voiture(B, M, -12.65 + i * 2.7, yy + 2.3, 3, vrng) for yy in (-14.2, -9.0) if i < 7 and vrng.random() < .93]
    U.massif(B, M, rng, 6.4, 7.9, -13.6, -5.0, 3, 4.0); U.massif(B, M, rng, 12.9, 14.4, -9.0, 5.4, 4, 4.0); [bac(B, M, x, y0 - 2.4, rng, .4, .02, True) for x in (-5.6, -2.0)]


def marina(B, M, rng):   # port à sec 2×2 : capitainerie de bois et de verre, atelier, bateaux sur bers, élévateur à sangles
    U.terrain(B, M, 16, 16, M.dalle, 1.2); x0, x1, y0, y1, h = -13.8, -3.4, 5.6, 13.6, 3.8; A, D = FY(y0, x0), FX(x1, y0); W, D_ = x1 - x0, y1 - y0; U.murs(B, M, M.lames5, x0, x1, y0, y1, h, M.beton, .4); vitre(B, M, A, 1.0, W - 1.0, .5, 3.2, 1.5, M.blanc, .1); bf(B, M.vit_int, A, 1.0, W - 1.0, .5, 3.2, -.01, 0); U.vitrage_atelier(B, M, D, 1.0, D_ - 1.0, 1.0, 3.0, rng, -.03, M.blanc); U.plat(B, M, M.blanc, x0, x1, y0, y1, h, .3, M.lames5); U.garde(B, M.blanc, x0 + .2, x1 - .2, y0 + .2, y1 - .2, h + .3, 1.0, False)
    vx0, vx1, vy0, vy1 = -11.4, -6.4, 8.2, 13.2; B.cub(M.blanc, vx0, vx1, vy0, vy1, h, h + .5); [vitre(B, M, F, 0, 5.0, h + .5, h + 2.9, 1.25, M.blanc, .12) for F in (FY(vy0, vx0), FX(vx1, vy0))]; B.cub(M.vit_ciel, vx0 + .2, vx1 - .2, vy0 + .2, vy1 - .2, h + .5, h + 2.9); B.cub(M.zinc5, vx0 - .9, vx1 + .9, vy0 - .9, vy1 + .9, h + 2.9, h + 3.15); B.cyl(M.blanc, -8.9, 10.7, h + 3.15, h + 6.4, .08, 8); B.barre(M.blanc, (-9.9, 10.7, h + 5.2), (-7.9, 10.7, h + 5.2), .06)
    ax0, ax1 = 1.0, 13.8; U.murs(B, M, M.t_bleu, ax0, ax1, 6.6, 14.2, 5.4, M.beton, .8); U.pignon(B, M, M.t_bleu, ax0, ax1, 6.6, 14.2, 5.4, 1.5, 'x', M.toit, sky=3); f = FY(6.6, ax0); U.rideau(B, M, f, .8, 5.6, 4.4, M.t_clair, .02, .0); U.rideau(B, M, f, 6.6, 11.4, 4.4, M.t_clair, .02); enseigne(B, M, A, 2.0, W - 2.0, 3.25, 3.85, M.bleu5, -.12)
    def bateau(x, y, l, m, voile=False, z=1.3):   # coque sur ber, étrave vers -Y
        b = l * .16; sec = []; n = 9
        for i in range(n):
            t = i / (n - 1); w = b * min(1, (t * 2.6 + .02) ** .7) * (1 - .15 * max(0, t - .6) / .4); yy = y - l / 2 + l * t; k = .55 * (1 - t) ** 3
            sec.append([V((x - w, yy, z + 1.35 + k)), V((x - w * .8, yy, z + .55 + k * .8)), V((x, yy, z + .02 + (1 - t) ** 4 * 1.1)), V((x + w * .8, yy, z + .55 + k * .8)), V((x + w, yy, z + 1.35 + k))])
        for P, Q in zip(sec, sec[1:]):
            for i in range(4): B.qo(M.antif if i in (1, 2) else m, [P[i], Q[i], Q[i + 1], P[i + 1]], ((P[i] + Q[i + 1]) / 2 - V((x, (P[i].y + Q[i].y) / 2, z + 1.2))))
            B.qo(M.pont, [P[0], Q[0], Q[4], P[4]], (0, 0, 1))
        B.ngon(m, [tuple(p) for p in sec[-1]]); c = z + 1.38; B.cub(M.blanc, x - b * .55, x + b * .55, y - l * .12, y + l * .2, c, c + .75); B.cub(M.v_sombre, x - b * .57, x + b * .57, y - l * .13, y + l * .14, c + .25, c + .55); B.cub(M.blanc, x - b * .6, x + b * .6, y - l * .14, y + l * .22, c + .75, c + .84)
        if voile: B.cyl(M.galva, x, y - l * .14, c, c + l * 1.05, .07, 8); B.barre(M.blanc, (x, y - l * .12, c + 1.5), (x, y + l * .32, c + 1.45), .2); B.cub(M.antif, x - .12, x + .12, y - .9, y + .7, z - .75, z + .2)
        else: B.barre(M.galva, (x - b * .5, y + l * .1, c + .8), (x - b * .5, y + l * .1, c + 1.6), .05); B.barre(M.galva, (x + b * .5, y + l * .1, c + .8), (x + b * .5, y + l * .1, c + 1.6), .05); B.barre(M.galva, (x - b * .5, y + l * .1, c + 1.6), (x + b * .5, y + l * .1, c + 1.6), .05)
        for t in (-.28, .22): B.barre(M.bleu5, (x - b - .1, y + l * t, .1), (x + b + .1, y + l * t, .1), .16); [B.barre(M.bleu5, (x + s * (b + .05), y + l * t, .1), (x + s * b * .72, y + l * t, z + .75), .13) for s in (-1, 1)]; B.cub(M.bois5, x - .25, x + .25, y + l * t - .15, y + l * t + .15, .1, z + .1)
    for i, (l, m, v) in enumerate(((8.6, M.blanc, True), (7.4, M.marine, False), (8.8, M.blanc, True), (7.0, M.rouge_c, False), (8.2, M.blanc, False))): bateau(-12.2 + 4.1 * i, -8.6, l, m, v, 1.55 if v else 1.0)
    ex, ey = 11.4, -4.6   # élévateur à sangles
    for sx in (-2.6, 2.6): [(B.barre(M.bleu5, (ex + sx, ey + sy, .7), (ex + sx, ey + sy, 6.2), .38), Loc(B, ex + sx, ey + sy, 1).roue(M.noir, 0, 0, .55, .45, M.galva)) for sy in (-3.4, 3.4)]; B.barre(M.bleu5, (ex + sx, ey - 3.6, 6.2), (ex + sx, ey + 3.6, 6.2), .46); B.barre(M.bleu5, (ex + sx, ey - 3.4, 1.3), (ex + sx, ey + 3.4, 1.3), .3)
    B.barre(M.bleu5, (ex - 2.6, ey + 3.4, 6.2), (ex + 2.6, ey + 3.4, 6.2), .42); bateau(ex, ey - .3, 7.8, M.blanc, False, 1.9); [(B.barre(M.gris_f, (ex - 2.4, ey + t, 6.0), (ex - 1.3, ey + t, 2.9), .12), B.barre(M.gris_f, (ex + 2.4, ey + t, 6.0), (ex + 1.3, ey + t, 2.9), .12)) for t in (-2.0, 1.8)]
    [U.voiture(B, M, x, 1.6, 1, rng) for x in (-12.6, -9.9, -4.5)]; [bac(B, M, x, 4.6, rng, .4, .02) for x in (-13.2, -8.6, -4.0)]; [B.cub(M.bois_c, 1.6 + 1.5 * i, 2.7 + 1.5 * i, 3.6, 4.6, .02, .9) for i in range(2)]


LOTS = {'luxe': (1, 1, luxe, 560), 'mode': (1, 1, mode, 560), 'tech': (2, 1, tech, 470), 'sport': (2, 1, sport, 470), 'maison': (2, 1, maison, 470), 'brico': (2, 1, brico, 470), 'auto': (2, 2, auto, 440), 'marina': (2, 2, marina, 440)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/bou'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat6():
        M = W6.plus(base()); M.vitre = S('vitre6', (.55, .66, .70), .06, alpha=.20, bevel=0); M.led = S('led6', (1, .93, .80), .5, emission=((1.0, .88, .70), 5.0), bevel=0); M.marbre = L.mat_enduit('marb6', (.045, .05, .05), (.065, .07, .07), rug=.25, salete=.1); M.laiton = C.mat_metal('lait6', (.55, .39, .16), .32, bruit=.1); M.creme = S('creme6', (.70, .64, .52), .85, bevel=0); M.velours = S('velo6', (.20, .035, .045), .9, bevel=0)
        M.pierre_l = L.mat_pierre2('pierl6', (.72, .67, .57), (.67, .62, .52), (.48, .44, .37), .5, 1.2, .015, salete=.15); M.brique_c = L.mat_brique('brc6', ((.56, .45, .34), (.48, .38, .28)), (.52, .47, .40), salete=.2); M.parq = L.mat_lames('parq6', (.46, .31, .18), (.40, .26, .15), .18); M.bois_c = S('boisc6', (.52, .37, .22), .6); M.noir_m = S('noirm6', (.055, .06, .068), .6, bevel=0); M.peau = S('peau6', (.55, .42, .33), .7, bevel=0)
        M.tissus = [S('tis%d' % i, c, .8, bevel=0) for i, c in enumerate(((.42, .07, .06), (.09, .19, .34), (.62, .42, .10), (.12, .28, .20), (.60, .56, .49)))]; M.ecran = [S('ecr%d' % i, c, .2, emission=(c, 1.3), bevel=0) for i, c in enumerate(((.10, .32, .55), (.45, .18, .35), (.12, .42, .30), (.62, .38, .12)))]; M.sol_s = S('sols6', (.36, .37, .38), .5, bevel=0); M.sol_b = S('solb6', (.62, .62, .60), .22, bevel=0); M.orange6 = S('ora6', (.62, .21, .04), .5, bevel=0); M.resine = L.mat_enduit('resi6', (.50, .47, .41), (.42, .40, .36), rug=.9, salete=.1)
        M.tapis6 = S('tapis6', (.06, .13, .25), .85); M.gravier6 = U.mat_sol('grav6', (.42, .39, .34), .3, .9); M.fleurs = [S('fl%d' % i, c, .8, bevel=0) for i, c in enumerate(((.55, .08, .12), (.62, .48, .08), (.40, .14, .38), (.66, .62, .58)))]; M.t_blanc6 = S('tbl6', (.74, .74, .72), .4); M.antif = S('antif6', (.28, .05, .045), .8, bevel=0); M.marine = S('marine6', (.045, .085, .18), .3, bevel=0); M.rouge_c = S('rougec6', (.36, .05, .045), .3, bevel=0); M.pont = S('pont6', (.52, .40, .26), .7, bevel=0); return M
    U.matieres = mat6
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
