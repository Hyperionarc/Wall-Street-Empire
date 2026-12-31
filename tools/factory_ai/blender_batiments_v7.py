"""Deuxième lot v7 (une case = 16 m) : tour de bureaux tech, barre HLM rénovée, affinerie d'or, mine de sel souterraine.
Usage : python3 blender_batiments_v7.py [--id a,b] [--ppc 260] [--samples 30] --out DIR   ->  u5_<id>.png / .json
Le .json sépare `enseigne` (centre et demi-largeur de chaque nom) de `fum` (vraies cheminées seulement)."""
import argparse, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_commerces_v7 as CO
import blender_mines_v6 as MI
import blender_boutiques_v6 as BO
import blender_publics_v6 as PU
import blender_vegetation_v6 as VG
from mathutils import Vector as V
U, L, C, W6, S, Loc = CO.U, CO.L, CO.C, CO.W6, CO.S, CO.U.Loc
bf, FX, FY = L.boite_f, U.FX, U.FY


def enseigne(B, *a, **k): CO.enseigne(B, *a, **k); B.ens.append(B.fum.pop())


def pose_arbre(B, M, rng, x, y, h, r, ess='hetre', z=0): VG.feuillu(B, M, VG.teintes(), x, y, h, r, rng, ess)


def grille_arbre(B, M, x, y, e=.62): U.sol_plat(B, M.gris_f, x - e, x + e, y - e, y + e, .135 if max(abs(x), abs(y)) > 6.4 else .02)


def siege(B, M, x, y, z, r, m):   # chaise posée à la hauteur z (balcon, terrasse)
    q = Loc(B, x, y, r); q.box(m, -.24, .24, -.24, .24, z + .42, z + .48); q.box(m, -.28, -.22, -.24, .24, z + .48, z + .98); [q.box(M.gris_f, u, u + .05, v, v + .05, z, z + .42) for u in (-.24, .19) for v in (-.24, .19)]


def table(B, M, x, y, z, m, l=.75):   # table de terrasse et ses deux bancs
    B.cub(m, x - l, x + l, y - .4, y + .4, z + .70, z + .77); [B.cub(M.gris_f, x + u - .04, x + u + .04, y - .3, y + .3, z, z + .70) for u in (-l + .2, l - .2)]
    for v in (-.75, .75): B.cub(m, x - l, x + l, y + v - .17, y + v + .17, z + .40, z + .46); [B.cub(M.gris_f, x + u - .04, x + u + .04, y + v - .12, y + v + .12, z, z + .40) for u in (-l + .2, l - .2)]


# ------------------------------------------------------------------------------------------------ tour de bureaux
def facade(B, M, F, W, z0, n, rng, nb, genre, hf=3.0):
    """Mur-rideau posé sur le noyau. genre 'lame' : montants saillants de métal clair ; 'bande' : allèges de métal clair filantes."""
    p = W / nb
    for j in range(n):
        z = z0 + j * hf; bas = .75 if genre == 'bande' else .34
        bf(B, M.alu7 if genre == 'bande' else M.dalle7, F, 0, W, z, z + bas, -.10, 0)
        for i in range(nb):
            q = rng.random(); m = M.v_jour if q < .045 else M.v_tech2 if q < .42 else M.v_tech
            bf(B, m, F, i * p + .03, (i + 1) * p - .03, z + bas, z + hf, -.03, 0)
            if q > .86: bf(B, M.store7, F, i * p + .06, (i + 1) * p - .06, z + hf - rng.choice((.7, 1.1, 1.6)), z + hf, -.045, -.031)
        if genre == 'bande': bf(B, M.alu_f, F, 0, W, z + hf - .05, z + hf, -.06, 0); [bf(B, M.alu_f, F, i * p - .03, i * p + .03, z + bas, z + hf - .05, -.07, 0) for i in range(1, nb)]
    if genre == 'lame': [bf(B, M.alu7, F, max(0, i * p - .07), min(W, i * p + .07), z0, z0 + n * hf, -.42, 0) for i in range(nb + 1)]


def tourtech(B, M, rng):   # deux volumes accolés : 18 niveaux à bandeaux derrière, 12 niveaux à lames devant, coiffés de la terrasse plantée
    CO.lot(B, M, M.dalle_p); x0, x1, y0, ym, y1 = -6.7, 5.3, -3.6, 1.2, 6.9; W = x1 - x0; hr = 6.0; n1, n2 = 11, 17; zt, H = hr + n1 * 3, hr + n2 * 3
    # hall double hauteur, en retrait de 1,2 m sous le volume avant
    r = 1.2; xi = x1 - r; yi = y0 + r; Fi, Gi = FY(yi, x0), FX(xi, yi); Wi, Di = xi - x0, ym - yi
    U.sol_plat(B, M.sol_b, x0, x1, y0, ym, .05); B.cub(M.creme, x0, x1, ym - .1, ym, 0, hr); B.cub(M.led, x0 + .5, xi - .5, yi + .5, ym - .6, hr - .12, hr - .08); B.cub(M.bois_c, x0 + 1.2, x0 + 9.6, ym - .35, ym - .12, .05, 4.6)
    B.cub(M.blanc_l, -1.2, 1.6, ym - 2.2, ym - 1.5, .05, 1.1); B.cub(M.bois_f, -1.25, 1.65, ym - 2.25, ym - 1.45, 1.1, 1.16); [CO.boule(B, M, x, ym - 1.0, 1.1, .5, rng) for x in (-5.4, 3.0)]; [B.cub(M.gris_f, x - .35, x + .35, ym - 1.35, ym - .65, .05, .75) for x in (-5.4, 3.0)]
    BO.vitre(B, M, Fi, 0, Wi, .12, hr - .3, Wi / 7, M.alu_f, .08, (3.0,)); BO.vitre(B, M, Gi, 0, Di, .12, hr - .3, Di / 3, M.alu_f, .08, (3.0,)); [bf(B, M.alu_f, f, 0, w, 0, .12, -.05, .1) for f, w in ((Fi, Wi), (Gi, Di))]
    B.cub(M.alu7, x0, x1, y0, ym, hr - .3, hr, ''); [B.cyl(M.alu7, x, y, 0, hr - .3, .26, 18) for x, y in ((x0 + .4, y0 + .4), (x0 + 4.1, y0 + .4), (x0 + 7.9, y0 + .4), (x1 - .4, y0 + .4), (x1 - .4, ym - .4))]
    B.cub(M.creme, x0, x0 + .15, yi + .1, ym - .1, .05, hr - .3); B.cub(M.alu7, x1, x1 + .12, y0 - .12, y0, hr, zt)   # mitoyen du hall, arêtier d'angle
    # entrée : tambour vitré et auvent sur deux poteaux
    ue = x0 + 6.0; B.cub(M.alu_f, ue - 2.3, ue + 2.3, y0 - 1.9, yi, 3.25, 3.5); B.cub(M.led, ue - 1.8, ue + 1.8, y0 - 1.5, yi - .3, 3.2, 3.245); [B.cyl(M.alu_f, ue + s * 2.05, y0 - 1.65, 0, 3.25, .08, 12) for s in (-1, 1)]
    bf(B, M.alu_f, Fi, ue - x0 - 1.25, ue - x0 + 1.25, 2.75, 2.95, -.12, .1); [bf(B, M.alu_f, Fi, ue - x0 + s - .05, ue - x0 + s + .05, .05, 2.75, -.12, .1) for s in (-1.2, 0, 1.2)]; [B.barre(M.gris_f, Fi.p(ue - x0 + s, .9, -.16), Fi.p(ue - x0 + s, 1.7, -.16), .06) for s in (-.16, .16)]; U.sol_plat(B, M.gris_f, ue - 1.6, ue + 1.6, y0 - 1.2, yi - .05, .06)
    # volume avant
    B.cub(M.dalle7, x0, x1, y0, ym, hr, zt, 'zZ'); facade(B, M, FY(y0, x0), W, hr, n1, rng, 8, 'lame'); facade(B, M, FX(x1, y0), ym - y0, hr, n1, rng, 3, 'lame')
    # volume arrière
    B.cub(M.dalle7, x0, x1, ym, y1, 0, H, 'zZ'); facade(B, M, FX(x1, ym), y1 - ym, 0, 2 + n2, rng, 4, 'bande'); facade(B, M, FY(ym, x0), W, zt, (n2 - n1), rng, 8, 'bande')
    # terrasse plantée : posée sur la dalle du 12e niveau, garde-corps de verre, bacs, bois et mobilier
    B.cub(M.alu7, x0 - .42, x1 + .42, y0 - .42, ym - .01, zt, zt + .18); U.sol_plat(B, M.plancher, x0 + .2, x1 - .2, y0 + .2, ym - .1, zt + .19); z = zt + .19
    for p, q in (((x0 + .05, y0 - .3), (x1 + .3, y0 - .3)), ((x1 + .3, y0 - .3), (x1 + .3, ym - .1))): a, b = V((*p, z)), V((*q, z)); h = V((0, 0, 1.05)); B.qo(M.vitre, [a, b, b + h, a + h], (b - a).cross(h)); B.barre(M.alu_f, a + h, b + h, .07); k = 6 if p[1] == q[1] else 3; [B.barre(M.alu_f, a + (b - a) * i / k, a + (b - a) * i / k + h, .05) for i in range(k + 1)]
    B.cub(M.alu_f, x0 + .3, x1 - 3.4, y0 + .15, y0 + 1.15, z, z + .5); U.sol_plat(B, M.gazon, x0 + .38, x1 - 3.48, y0 + .23, y0 + 1.07, z + .505); [L.buisson(B, M, x0 + .9 + i * 1.02, y0 + .65, .52, rng) if False else CO.boule(B, M, x0 + .9 + i * 1.02, y0 + .65, z + .75, .42, rng) for i in range(8)]
    B.cub(M.alu_f, x1 - 1.5, x1 - .2, y0 + .9, ym - .5, z, z + .5); U.sol_plat(B, M.gazon, x1 - 1.42, x1 - .28, y0 + .98, ym - .58, z + .505)
    for x, y, h in ((x1 - .85, y0 + 1.7, 2.7), (x1 - .85, y0 + 3.4, 3.1), (x0 + 1.4, y0 + .7, 2.6), (x0 + 5.1, y0 + .7, 2.4)): B.barre(M.bois_f, (x, y, z + .4), (x, y, z + h * .6), .09); CO.boule(B, M, x, y, z + h * .72, h * .30, rng)
    [table(B, M, x, ym - 1.75, z, M.blanc_l) for x in (x0 + 2.2, x0 + 5.2, x0 + 8.2)]
    # toit technique : enceinte de lames, groupes froids, centrale d'air et machinerie à l'intérieur, plus bas que l'écran
    U.sol_plat(B, M.memb, x0, x1, ym, y1, H + .02); hs = 3.3; e = .3
    for a, b, c, d in ((x0, x1, ym, ym + .14), (x1 - .14, x1, ym + .14, y1), (x0, x0 + .14, ym + .14, y1), (x0 + .14, x1 - .14, y1 - .14, y1)): B.cub(M.alu_f, a, b, c, d, H, H + hs)
    for f, w in ((FY(ym, x0), W), (FX(x1, ym), y1 - ym)):
        [bf(B, M.alu7, f, 0, w, H + .1 + i * .32, H + .28 + i * .32, -.10, 0) for i in range(10)]; bf(B, M.alu7, f, 0, w, H + hs - .02, H + hs + .12, -.12, .2)
    [B.cub(M.alu7, x0, x0 + .2, ym + .2, y1, H + hs, H + hs + .12), B.cub(M.alu7, x0 + .2, x1 - .2, y1 - .2, y1, H + hs, H + hs + .12)]
    U.cta(B, M, x0 + 3.0, y1 - 1.6, H + .02, 4.2, 1.8, 2.0); B.cub(M.alu7, x1 - 3.6, x1 - .8, y1 - 2.6, y1 - .5, H + .02, H + 2.7); [(B.cub(M.gaine, x0 + 1.0 + i * 2.2, x0 + 2.8 + i * 2.2, ym + .8, ym + 2.6, H + .02, H + 1.9), B.cyl(M.gris_f, x0 + 1.9 + i * 2.2, ym + 1.7, H + 1.9, H + 2.05, .7, 20), B.cyl(M.noir, x0 + 1.9 + i * 2.2, ym + 1.7, H + 2.0, H + 2.07, .6, 20)) for i in range(3)]
    enseigne(B, FY(ym, x0), .5, W - .5, H + .42, H + hs - .35, M.gris_n, M.blanc_l, 'TECH', 1.75, -.16)
    # parvis
    BO.appuis_velos(B, M, 1.7, -5.55, 4, rng, (M.tissus[0], M.tissus[1], M.blanc, M.vert_f)); [pose_arbre(B, M, rng, x, y, h, c) for x, y, h, c in ((-6.6, -6.7, 5.4, 1.5), (7.0, -1.2, 4.4, 1.05), (7.0, 1.4, 4.8, 1.1))]; [grille_arbre(B, M, x, y) for x, y in ((-6.6, -6.7), (7.0, -1.2), (7.0, 1.4))]
    PU.banc(B, M, -5.4, -5.3, 0, 2.2); [CO.boule(B, M, 5.95, y, .55, .42, rng) for y in (2.9, 3.8, 4.7, 5.6)]; B.cub(M.alu_f, 5.5, 6.35, 2.4, 6.1, 0, .4)


# ------------------------------------------------------------------------------------------------ barre HLM
def jeux(B, M, x, y):   # petite aire de jeux : sol souple, toboggan, balançoire, jeu sur ressort
    U.sol_plat(B, M.souple, x, x + 6.6, y, y + 3.7, .03); U.sol_plat(B, M.souple2, x + .5, x + 2.9, y + .5, y + 2.9, .036)
    a, b = x + 1.2, y + 2.3; [B.barre(M.bois_c, (a + u, b + v, 0), (a + u, b + v, 2.7), .11) for u in (-.55, .55) for v in (-.55, .55)]; B.cub(M.bois_c, a - .6, a + .6, b - .6, b + .6, 1.32, 1.42); B.plaque_haut(M.tissus[1], M.tissus[1], [(a - .75, b - .75, 2.6), (a + .75, b - .75, 2.6), (a + .75, b, 3.15), (a - .75, b, 3.15)], .06); B.plaque_haut(M.tissus[1], M.tissus[1], [(a - .75, b + .75, 2.6), (a + .75, b + .75, 2.6), (a + .75, b, 3.15), (a - .75, b, 3.15)], .06)
    P = [(a, b - .6, 1.42), (a, b - 1.9, .42), (a, b - 2.35, .3)]
    for p, q in zip(P, P[1:]): B.plaque_haut(M.tissus[2], M.tissus[2], [(a - .3, p[1], p[2]), (a + .3, p[1], p[2]), (a + .3, q[1], q[2]), (a - .3, q[1], q[2])], .06); [B.barre(M.tissus[2], (a + s, p[1], p[2] + .12), (a + s, q[1], q[2] + .12), .09) for s in (-.33, .33)]
    [B.barre(M.gris_f, (a + s, b + .6, 0), (a + s, b + .6, 1.42), .06) for s in (-.25, .25)]
    x2, y2 = x + 3.4, y + 1.9; [B.barre(M.tissus[0], (x2 + s, y2 + t, 0), (x2 + s, y2, 2.3), .09) for s in (0, 2.6) for t in (-.7, .7)]; B.barre(M.tissus[0], (x2, y2, 2.3), (x2 + 2.6, y2, 2.3), .11)
    for u in (.8, 1.8): [B.barre(M.gris_f, (x2 + u + s, y2, 2.3), (x2 + u + s, y2, .5), .03) for s in (-.2, .2)]; B.cub(M.noir, x2 + u - .24, x2 + u + .24, y2 - .13, y2 + .13, .44, .5)


def hlm(B, M, rng):   # barre de 8 niveaux rénovée : isolation claire, travée d'escalier ocre rouge doux, balcons superposés à garde-corps pleins et barreaudés
    CO.lot(B, M, M.dalle_p); x0, x1, y0, y1 = -7.1, 6.0, -.1, 7.1; W, D = x1 - x0, y1 - y0; n, hf = 8, 3.0; H = n * hf; A, G = FY(y0, x0), FX(x1, y0)
    ec0, ec1 = 5.35, 7.75; um = (ec0 + ec1) / 2; pf = lambda j: j * hf + .12
    bl = [(u, pf(j), l, 2.3) for j in range(1, n) for u, l in ((2.35, 2.3), (W - 2.35, 2.3))] + [(u, pf(j) + .95, .95, 1.3) for j in range(n) for u in (4.55, W - 4.55)] + [(u, 1.07, 1.9, 1.3) for u in (2.35, W - 2.35)]
    # façade en trois bandes jointives : logements, escalier, logements
    CO.mur_perce(B, M, A, ec0, M.iso_c, .5, H, [b for b in bl if b[0] < ec0], rng, moderne=True, cadre=M.blanc, prof=.3)
    F2 = FY(y0, x0 + ec1); CO.mur_perce(B, M, F2, W - ec1, M.iso_c, .5, H, [(b[0] - ec1, *b[1:]) for b in bl if b[0] > ec1], rng, moderne=True, cadre=M.blanc, prof=.3)
    F3 = FY(y0 - .18, x0 + ec0); lw = ec1 - ec0; CO.mur_perce(B, M, F3, lw, M.iso_t, 3.0, H, [(lw / 2, j * hf + 1.2, 1.5, 1.35) for j in range(1, n)], rng, moderne=True, cadre=M.gris_f, prof=.3); B.cub(M.iso_t, x0 + ec0, x0 + ec1, y0 - .18, y0 - .002, H, H + .02); B.qo(M.iso_t, [(x0 + ec1, y0 - .18, 3), (x0 + ec1, y0, 3), (x0 + ec1, y0, H), (x0 + ec1, y0 - .18, H)], (1, 0, 0))
    # pignon à l'ombre : deux colonnes de petites baies
    CO.mur_perce(B, M, G, D, M.iso_c, .5, H, [(u, j * hf + 1.07, l, 1.3) for j in range(n) for u, l in ((2.0, 1.15), (5.3, 1.15))], rng, moderne=True, cadre=M.blanc, prof=.3)
    CO.dos(B, M.iso_c, x0, x1, y0, y1, 0, H); [bf(B, M.socle, f, a, b, 0, .5, -.03, .3) for f, a, b in ((A, 0, ec0), (A, ec1, W), (G, 0, D))]; [bf(B, M.iso_t, G, 3.05, 4.25, .5, H, -.05, 0)]
    # balcons
    for j in range(1, n):
        z = j * hf
        for u in (2.35, W - 2.35):
            a, b, s = u - 1.75, u + 1.75, 1.35; bf(B, M.beton_c, A, a, b, z - .1, z + .1, -s, 0); q = A.p; bf(B, M.iso_t, A, a + .9, b - .9, z + .18, z + 1.05, -s + .02, -s + .07)
            for c, d in ((a + .03, a + .9), (b - .9, b - .03)): CO.garde(B, M, A, c, d, z + .1, .95, s - .05, .13, False, M.gris_f)
            for w in (a + .03, b - .03): [B.barre(M.gris_f, q(w, zz, -s + .05), q(w, zz, 0), .05) for zz in (z + 1.05, z + .2)]; [B.barre(M.gris_f, q(w, z + .1, -s * t), q(w, z + 1.05, -s * t), .03) for t in (.15, .3, .45, .6, .75, .9)]
            B.barre(M.gris_f, q(a, z + 1.07, -s + .05), q(b, z + 1.07, -s + .05), .07); k = rng.random()
            if k < .35: [CO.boule(B, M, q(a + .4 + i * .5, 0, 0).x, y0 - .95, z + .55, .22, rng) for i in range(2)]; bf(B, M.tissus[4], A, a + .15, a + 1.15, z + .1, z + .4, -1.12, -.78)
            elif k < .6: siege(B, M, q(b - .6, 0, 0).x, y0 - .7, z + .1, 2, M.bois_c)
            elif k < .75: [B.barre(M.blanc, q(a + .3 + i * .28, z + 1.0, -.6), q(a + .3 + i * .28, z + 1.0, -1.1), .02) for i in range(4)]; bf(B, rng.choice(M.tissus), A, a + .3, a + .75, z + .3, z + 1.0, -.66, -.64); bf(B, M.blanc_l, A, a + .85, a + 1.3, z + .35, z + 1.0, -.9, -.88)
    # hall d'entrée : sas vitré éclairé, auvent, boîtes aux lettres
    CO.piece(B, M, x0 + ec0, x0 + ec1, y0 + .1, y0 + 2.4, 2.8, M.sol_b, M.creme); bf(B, M.iso_t, F3, 0, lw, 2.65, 3.0, 0, .3); BO.vitre(B, M, F3, .12, lw - .12, .14, 2.65, .72, M.gris_f, .09, (2.15,)); [bf(B, M.iso_t, F3, a, b, 0, 2.65, 0, .3) for a, b in ((0, .12), (lw - .12, lw))]; bf(B, M.pierre5, F3, .0, lw, 0, .14, -.5, .3)
    B.cub(M.gris_f, x0 + ec0 - .35, x0 + ec1 + .35, y0 - 2.2, y0 - .18, 2.78, 2.98); B.cub(M.led, x0 + um - .6, x0 + um + .6, y0 - 1.5, y0 - .8, 2.74, 2.775); [B.cyl(M.gris_f, x0 + u, y0 - 2.0, 0, 2.78, .07, 10) for u in (ec0 - .1, ec1 + .1)]
    # toiture : membrane, acrotère, garde-corps, machinerie d'ascenseur, extracteurs, panneaux solaires
    U.plat(B, M, M.iso_c, x0, x1, y0, y1, H, .45, M.memb_c, M.rive); gz = H + .53; U.garde(B, M.rive, x0 + .15, x1 - .15, y0 + .15, y1 - .15, gz, .75, False)
    xa, xb, ya, yb = x0 + ec0 - .3, x0 + ec1 + .5, y0 + 2.2, y0 + 5.6; B.cub(M.iso_t, xa, xb, ya, yb, H, H + 2.9, 'z'); B.cub(M.rive, xa - .12, xb + .12, ya - .12, yb + .12, H + 2.9, H + 3.05); U.porte(B, M, FX(xb, ya), 1.0, .9, 2.05, M.gris_f, False) if False else bf(B, M.gris_f, FX(xb, ya), .6, 1.55, H + .1, H + 2.15, -.05, 0); [bf(B, M.gris_f, FY(ya, xa), .5 + i * 0, 2.4, H + 1.3 + i * .2, H + 1.4 + i * .2, -.05, 0) for i in range(5)]
    U.tourelles(B, M, x0 + 1.2, y1 - 1.4, H, 2, 2.0); U.tourelles(B, M, x1 - 3.0, y1 - 1.4, H, 2, 1.8); L.antenne_tv(B, M, xa + .5, yb - .5, H + 3.05, 1.8); U.solaire(B, M, x1 - 4.2, x1 - .7, y0 + 1.0, y0 + 5.0, H + .02)
    # pied d'immeuble : allée, aire de jeux, abri vélos, arbres, haies basses sous les fenêtres
    B.cub(M.bordure, .2, 6.2, -2.0, -1.6, 0, .02); U.sol_plat(B, M.gazon, x0 + .1, x0 + ec0 - .5, -1.5, y0 - .05, .05); U.sol_plat(B, M.gazon, x0 + ec1 + .5, x1, -1.5, y0 - .05, .05); [CO.boule(B, M, x, y0 - .75, .42, .42, rng) for x in (-6.4, -5.5, -4.6, -3.7, 2.0, 2.9, 3.8, 4.7, 5.4)]
    jeux(B, M, -.4, -6.15); PU.velos(B, M, -6.6, -4.0, 0, 5) if False else abri(B, M, -6.9, -4.6, rng); PU.banc(B, M, -2.9, -5.9, 0, 1.9); pose_arbre(B, M, rng, -6.9, -6.9, 4.4, 1.25); grille_arbre(B, M, -6.9, -6.9); pose_arbre(B, M, rng, 7.15, 4.2, 5.2, 1.1); pose_arbre(B, M, rng, 7.15, .4, 4.6, 1.0)
    [grille_arbre(B, M, 7.15, y, .5) for y in (4.2, .4)]


def abri(B, M, x, y, rng, n=4):   # abri à vélos ouvert : quatre poteaux, toit plat, arceaux
    l = n * .85 + .2; [B.barre(M.gris_f, (x + u, y + v, 0), (x + u, y + v, 2.2), .08) for u in (0, l) for v in (0, 1.9)]; B.cub(M.t_anth, x - .15, x + l + .15, y - .15, y + 2.05, 2.2, 2.3); BO.appuis_velos(B, M, x + .25, y + .95, n, rng, (M.tissus[0], M.tissus[1], M.blanc, M.tissus[3]))


# ------------------------------------------------------------------------------------------------ affinerie d'or
def camera(B, M, x, y, h=5.2, d=(1, -1)):   # mât, deux caméras, projecteur
    B.cyl(M.beton, x, y, 0, .12, .25, 10); B.cyl(M.rive, x, y, .1, h, .075, 10); B.barre(M.rive, (x - .45, y, h - .1), (x + .45, y, h - .1), .07)
    for s in (-1, 1): c = V((x + s * .42, y, h - .32)); w = V((s * .8, -.7, -.35)).normalized() * .30; B.barre(M.blanc_l, c - w, c + w, .19); B.barre(M.noir, c + w, c + w * 1.12, .15); B.barre(M.rive, c, c + V((0, 0, .22)), .05)
    B.cub(M.gris_f, x - .16, x + .16, y - .16, y - .06, h, h + .26)


def blinde(B, M, x, y, r):   # fourgon blindé : caisse haute, petites vitres épaisses, meurtrières, filet doré, gyrophare
    q = Loc(B, x, y, r); c = M.blinde7; q.profil(c, [(-3.0, .55), (3.0, .55), (3.1, 1.25), (2.45, 1.5), (2.0, 2.6), (1.8, 2.75), (-3.0, 2.75)], -1.1, 1.1); q.box(M.or7, -3.02, 2.3, -1.12, 1.12, 1.28, 1.44)
    q.profil(M.v_sombre, [(2.47, 1.55), (2.09, 2.46), (2.03, 2.44), (2.40, 1.53)], -.85, .85); q.box(M.v_sombre, 1.2, 1.85, -1.13, 1.13, 1.75, 2.3); [q.box(M.v_sombre, u, u + .42, -1.125, 1.125, 2.05, 2.25) for u in (-2.3, -1.0)]; q.box(M.gris_f, -3.05, -2.99, -.02, .02, .7, 2.6); q.box(M.gris_f, 2.95, 3.22, -1.08, 1.08, .4, .8); q.box(M.feu_or, 1.5, 1.75, -.5, .5, 2.75, 2.88); [q.box(M.blanc_l, 3.0, 3.13, v - .15, v + .15, .92, 1.1) for v in (-.8, .8)]; q.box(M.gris_f, -2.4, .4, -.5, .5, 2.75, 2.85)
    [q.roue(M.noir, u, v, .47, .3, M.gris_f) for u in (-1.85, 1.95) for v in (-.95, .95)]


def affinerie(B, M, rng):   # bâtiment bas et clos : soubassement de béton clair, bardage anthracite, bandeau vitré haut, sas blindé, file de lavage des gaz à droite
    a = 8.0; U.sol_plat(B, M.enrobe, -a, a, -a, a, 0); x0, x1, y0, y1, hb, h = -6.6, 3.2, -.2, 6.9, 3.0, 7.2; W, D = x1 - x0, y1 - y0; A, G = FY(y0, x0), FX(x1, y0)
    B.cub(M.beton_p, x0, x1, y0, y1, 0, hb, 'zZ'); B.cub(M.t_anth, x0, x1, y0, y1, hb, h, 'zZ'); [bf(B, M.rive, f, 0, w, hb - .04, hb + .06, -.06, 0) for f, w in ((A, W), (G, D))]; [bf(B, M.joint7, f, u - .02, u + .02, .1, hb - .04, -.012, 0) for f, w, k in ((A, W, 5), (G, D, 3)) for u in [w * i / k for i in range(1, k)]]
    for f, u0, u1 in ((A, .7, W - .7), (G, .7, D - .7)):   # bandeau vitré haut
        n = round((u1 - u0) / .95); bf(B, M.gris_f, f, u0 - .1, u1 + .1, 4.25, 5.2, -.05, 0); [bf(B, M.v_jour if rng.random() < .6 else M.v_tech2, f, u0 + (u1 - u0) * i / n + .04, u0 + (u1 - u0) * (i + 1) / n - .04, 4.33, 5.12, -.07, 0) for i in range(n)]
    U.plat(B, M, M.t_anth, x0, x1, y0, y1, h, .45, M.memb_c, M.rive); U.cta(B, M, -4.4, 4.9, h + .02, 2.8, 1.6, 1.4); U.tourelles(B, M, -1.6, 5.2, h + .02, 3, 1.5); U.lanterneaux(B, M, -5.6, 2.0, 1.2, 3.4, h + .02, 3, 1, 1.5, 1.0)
    enseigne(B, A, .4, W - .4, 5.55, 7.05, M.gris_n, M.or_l, "AFFINERIE D'OR", 1.0, -.16)
    # sas pour fourgon : avancée de béton, porte relevée, seconde porte fermée au fond, feux et bornes
    sx0, sx1, sy = -6.3, -2.5, -3.0; e = .35; B.cub(M.beton_p, sx0, sx0 + e, sy, y0, 0, 4.0); B.cub(M.beton_p, sx1 - e, sx1, sy, y0, 0, 4.0); B.cub(M.beton_p, sx0 + e, sx1 - e, sy, y0, 3.35, 4.0); B.cub(M.rive, sx0 - .06, sx1 + .06, sy - .06, y0 - .08, 4.0, 4.1); S0 = FY(y0 - .02, sx0 + e); wv = sx1 - sx0 - 2 * e
    [bf(B, M.rive, S0, 0, wv, i * .55 + .02, i * .55 + .52, -.06, 0) for i in range(6)]; B.cub(M.led, sx0 + 1.0, sx1 - 1.0, sy + .6, y0 - .7, 3.29, 3.34); Q = FY(sy, sx0); bf(B, M.gris_f, Q, e, e + wv, 2.95, 3.35, -.03, .1); [bf(B, M.pj if i % 2 else M.noir, Q, e - .2, e, i * .3, i * .3 + .3, -.02, 0) for i in range(5)]; [bf(B, M.pj if i % 2 else M.noir, Q, e + wv, e + wv + .2, i * .3, i * .3 + .3, -.02, 0) for i in range(5)]
    [B.cyl(M.jaune, x, sy - .35, 0, 1.0, .1, 10) for x in (sx0 + .1, sx1 - .1)]; bf(B, M.feu_v, Q, wv + e + .08, wv + e + .24, 2.2, 2.4, -.08, 0); blinde(B, M, -4.4, -4.2, 3)
    # porte du personnel, sas vitré blindé
    U.porte(B, M, A, 6.4, 1.1, 2.2, M.gris_f); bf(B, M.gris_n, A, 7.25, 7.5, 1.2, 1.55, -.06, 0)
    # file des gaz : gaine sortant du bâtiment, filtre à manches, laveur à garnissage, ventilateur, cheminée fine
    zg = 5.6; filtre7(B, M, 5.0, .7, 5.4); U.conduite(B, M.gaine, [(x1, .7, 5.0), (4.0, .7, 5.0)], .26); xl, yl = 5.0, 3.7
    B.cub(M.beton, xl - 1.1, xl + 1.1, yl - 1.1, yl + 1.1, 0, .3); B.cyl(M.laveur7, xl, yl, .3, 5.3, .85, 28); B.frustum(M.laveur7, xl, yl, 5.3, 5.9, .85, .3, 28); [B.cyl(M.rive, xl, yl, z, z + .1, .9, 28) for z in (1.2, 2.9, 4.6, 5.2)]; U.conduite(B, M.gaine, [(5.0, 1.8, 3.2), (5.0, 2.95, 3.2)], .26); [B.cyl(M.bleu_c, xl + .87, yl + v, .8 + z, 1.0 + z, .0, 8) for v, z in ()]
    U.conduite(B, M.bleu_c, [(xl - .55, yl - .8, .55), (xl - .55, yl - 1.25, .55), (xl - .55, yl - 1.25, 4.9), (xl - .55, yl - .6, 4.9)], .07); B.cub(M.bleu_c, xl - .8, xl - .3, yl - 1.45, yl - 1.1, .02, .5)
    xc, yc, hc = 5.0, 6.1, 15.5; B.cub(M.beton, xc - .7, xc + .7, yc - .7, yc + .7, 0, .35); B.cyl(M.rive, xc, yc, .35, hc, .30, 22, caps=False); B.cyl(M.noir, xc, yc, hc - .4, hc - .3, .28, 16); [B.cyl(M.gris_f, xc, yc, z, z + .1, .35, 22) for z in (3.4, 6.2, 9.2, 12.2, 15.1)]; U.conduite(B, M.gaine, [(xl, yl, 5.85), (xl, yl, 6.7), (xc, yc, 6.7)], .24); B.fum.append((xc, yc, hc, .34)); [B.barre(M.rive, (xc, yc, 11.0), p, .04) for p in ((x1 - .2, 6.7, h + .5), (x1 - .2, 3.6, h + .5))]
    # double clôture : intérieure et extérieure, chemin de ronde gravillonné ; portail coulissant et barrière
    o, i_ = 7.75, 6.75; U.sol_plat(B, M.gravier7, -o, o, -o, -i_, .01); U.sol_plat(B, M.gravier7, i_, o, -i_, o, .01); g0, g1 = -6.2, -2.2; U.sol_plat(B, M.enrobe, g0, g1, -8, -i_, .02)
    for w, hh in ((o, 2.5), (i_, 2.8)):
        cl(B, M, (-o, -w), (g0, -w), hh); cl(B, M, (g1, -w), (w, -w), hh); cl(B, M, (w, -w + .16), (w, o), hh); cl(B, M, (-w, w), (-w, -w + .16), hh) if w == o else None
    for w in (o, i_):   # portails coulissants entrouverts côté ville, ouverts côté cour
        d = 0 if w == i_ else 3.6; [B.cub(M.gris_f, x - .1, x + .1, -w - .1, -w + .1, 0, 2.9) for x in (g0, g1)]; X = g0 + .1 + (4.0 if d == 0 else 0); portail(B, M, X, X + 3.8, -w + .14)
    # poste de garde
    px0, px1, py0, py1 = -1.6, .9, -6.2, -4.2; B.cub(M.beton_p, px0, px1, py0, py1, 0, 1.05, 'zZ'); B.cub(M.t_anth, px0 + .12, px1 - .12, py0 + .12, py1 - .12, 1.05, 2.6, 'zZ')
    for f, w in ((FY(py0, px0), px1 - px0), (FX(px1, py0), py1 - py0)): bf(B, M.v_jour, f, .1, w - .1, 1.05, 2.45, -.0, .05); k = 3; [bf(B, M.gris_f, f, max(0, w * i / k - .05), min(w, w * i / k + .05), 1.05, 2.45, -.03, .1) for i in range(k + 1)]; bf(B, M.gris_f, f, 0, w, 2.45, 2.62, -.03, .1)
    B.cub(M.rive, px0 - .45, px1 + .3, py0 - .3, py1 + .3, 2.62, 2.8); B.cub(M.beton, g0 + .15, g0 + .45, -5.6, -5.3, 0, 1.0) if False else None
    B.cub(M.jaune, px0 - .75, px0 - .4, -5.4, -5.05, 0, 1.05); [B.barre(M.rouge if i % 2 else M.blanc, (px0 - .57 - i * .55 * 0, -5.22 + 0, 1.0 + i * .55), (px0 - .57, -5.22, 1.0 + (i + 1) * .55), .1) for i in range(5)]
    [camera(B, M, *p) for p in ((-7.25, -7.25), (7.25, -7.25, 5.6), (7.25, 6.4, 6.0))]; U.voiture(B, M, 3.9, -3.9, 1, rng); [U.bande(B, M.pb, x - .05, x + .05, -6.3, -1.6) for x in (2.6, 5.2)]; B.cub(M.or7, .1, .1, 0, 0, 0, 0) if False else None


def cl(B, M, p, q, h):   # clôture rigide et bavolet à fils
    if math.hypot(q[0] - p[0], q[1] - p[1]) < .3: return
    U.cloture(B, M, p, q, h, 2.4); a, b = V((*p, h)), V((*q, h)); [B.barre(M.gris_f, a + V((.12 * k, -.12 * k, .14 * k)), b + V((.12 * k, -.12 * k, .14 * k)), .03) for k in (1, 2)]; n = max(1, round((b - a).length / 2.4)); [B.barre(M.gris_f, a + (b - a) * i / n, a + (b - a) * i / n + V((.25, -.25, .30)), .05) for i in range(n + 1)]


def portail(B, M, xa, xb, y): [B.barre(M.gris_f, (x, y, .12), (x, y, 2.4), .045) for x in [xa + (xb - xa) * i / 16 for i in range(17)]]; [B.barre(M.gris_f, (xa, y, z), (xb, y, z), .10) for z in (.15, 2.4)]


def filtre7(B, M, x, y, h):   # filtre à manches : caisson clair, trémies, big-bag de poussières sous la trémie
    B.cub(M.t_gris, x - 1.1, x + 1.1, y - 1.15, y + 1.15, h - 2.9, h); B.cub(M.rive, x - 1.18, x + 1.18, y - 1.23, y + 1.23, h, h + .1); [B.barre(M.rive, (x + u, y + v, 0), (x + u, y + v, h - 2.9), .16) for u in (-1, 1) for v in (-1.05, 1.05)]; B.frustum(M.t_gris, x, y, h - 4.1, h - 2.9, .22, 1.5, 4, rot=.785, smooth=False); B.cub(M.blanc_l, x - .5, x + .5, y - .5, y + .5, .02, 1.15); U.echelle(B, M.rive, x + .7, y - 1.27, .1, h + .5, False)


# ------------------------------------------------------------------------------------------------ mine de sel gemme
def galerie(B, M, p0, p1, larg=1.5, haut=1.7, pieds=(.5,), fen=5):   # convoyeur sous galerie fermée : caisson de bardage, toit, hublots, palées
    p0, p1 = V(p0), V(p1); d = p1 - p0; w = V((-d.y, d.x, 0)).normalized() * larg / 2; h = V((0, 0, haut)); m = M.t_bleu7
    for s in (-1, 1): B.qo(m, [p0 + w * s, p1 + w * s, p1 + w * s + h, p0 + w * s + h], w * s)
    for p, k in ((p0, -1), (p1, 1)): B.qo(m, [p - w, p + w, p + w + h, p - w + h], d * k)
    B.qo(M.gris_f, [p0 - w, p0 + w, p1 + w, p1 - w], (0, 0, -1)); W_ = w * 1.12; B.plaque_haut(M.rive, M.rive, [tuple(p0 - W_ + h), tuple(p1 - W_ + h), tuple(p1 + h * 1.18), tuple(p0 + h * 1.18)], .07); B.plaque_haut(M.rive, M.rive, [tuple(p0 + W_ + h), tuple(p1 + W_ + h), tuple(p1 + h * 1.18), tuple(p0 + h * 1.18)], .07)
    for i in range(fen):
        a, b = p0 + d * ((i + .3) / fen), p0 + d * ((i + .7) / fen)
        for s in (-1, 1): o = w * s * 1.02; B.qo(M.v_sombre, [a + o + h * .45, b + o + h * .45, b + o + h * .75, a + o + h * .75], w * s)
    for s in (-1, 1): B.barre(M.acier7, p0 + w * s, p1 + w * s, .16)
    for t in pieds: c = p0 + d * t; [B.barre(M.acier7, c + w * s, V((c.x, c.y, 0)) + w * s * 1.5, .18) for s in (-1, 1)]; [B.barre(M.acier7, V((c.x, c.y, c.z * k0)) - w * (1.5 - .5 * k0), V((c.x, c.y, c.z * k1)) + w * (1.5 - .5 * k1), .08) for k0, k1 in ((.1, .5), (.5, .9))]


def benne(B, M, x, y, r, charge, l=5.4):   # tracteur et semi-benne : caisse d'aluminium ouverte, chargement en dôme
    q = Loc(B, x, y, r); U.camion(B, M, x, y, r, M.gaine, M.cab7, l, 'benne'); n = 14; k = 6; P = []; F = []
    q.box(charge, .12, l - .12, -1.16, 1.16, 2.6, 2.83)
    for i in range(n + 1):
        for j in range(k + 1):
            u, v = i / n, j / k; z = 2.84 + .78 * (math.sin(math.pi * u) ** .55) * (math.sin(math.pi * v) ** .7) * (1 + .18 * MI.bruit(u * 5, v * 3, 1.3, 9)); P.append(q.p(.12 + u * (l - .24), -1.16 + 2.32 * v, z))
    F = [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]; B.add(charge, P, F, False)


def sel(B, M, rng):   # sel gemme : chevalement, machinerie, galeries couvertes vers le hangar ouvert (tas blanc) et le silo de chargement, camion plein
    w = M.sel7; MI.site(B, M, MI.m_(M, 'selsol7', (.33, .315, .29), .3), 153); U.sol_plat(B, M.dalle, -.9, 7.3, -5.0, 2.7, .16); hx, hy, hh = -3.9, 4.6, 12.4
    MI.chevalement(B, M, hx, hy, hh, M.acier7, 0, 1.75); x2 = 3.0
    MI.bati(B, M, rng, x2, 7.1, 3.6, 7.0, 4.0, M.t_bleu7, M.toit_f, 1.0, 'x')   # machine d'extraction
    # recette : bardage au pied du chevalement, porte de descente du personnel
    B.cub(M.t_bleu7, hx - 1.9, hx + 1.9, hy - 1.9, hy + 1.9, 0, 4.6); B.cub(M.rive, hx - 2.0, hx + 2.0, hy - 2.0, hy + 2.0, 4.6, 4.75); U.rideau(B, M, FY(hy - 1.9, hx - 1.9), .5, 2.5, 2.8, M.rive, .02); U.bandeau_fen(B, M, FX(hx + 1.9, hy - 1.9), .5, 3.3, 2.6, 3.6, rng, .9)
    # hangar ouvert : portiques d'acier, muret de béton, toit à deux pans, tas de sel
    x0, x1, y0, y1, h = -.7, 7.1, -3.2, 2.5, 6.3; ym = (y0 + y1) / 2; rz = 1.3
    for i in range(4):
        x = x0 + .15 + (x1 - x0 - .3) * i / 3; [B.barre(M.acier7, (x, y, 0), (x, y, h), .24) for y in (y0 + .1, y1 - .1)]; B.barre(M.acier7, (x, y0 + .1, h), (x, ym, h + rz - .1), .2); B.barre(M.acier7, (x, y1 - .1, h), (x, ym, h + rz - .1), .2); B.barre(M.acier7, (x, y0 + .1, h), (x, y1 - .1, h), .12)
    [B.barre(M.acier7, (x0, y, h), (x1, y, h), .16) for y in (y0 + .1, y1 - .1)]; T = M.toit_s; kz = rz / (ym - y0)
    for s, ye in ((-1, y0 - .3), (1, y1 + .3)): B.plaque_haut(T, M.rive, [(x0 - .3, ye, h + .15 - .3 * kz), (x1 + .3, ye, h + .15 - .3 * kz), (x1 + .3, ym, h + rz + .15), (x0 - .3, ym, h + rz + .15)], .12)
    B.cub(M.rive, x0 - .3, x1 + .3, ym - .2, ym + .2, h + rz + .08, h + rz + .28); B.cub(M.beton, x0, x1, y1 - .3, y1, .1, 2.6); B.cub(M.beton, x0, x0 + .3, y0 + 1.2, y1 - .3, .1, 2.6); B.qo(M.t_bleu7, [(x0, y1, 2.6), (x1, y1, 2.6), (x1, y1, h), (x0, y1, h)], (0, -1, 0))
    MI.tas(B, w, 3.7, -1.3, 3.45, 5.0, 5, 110, 34); MI.tas(B, w, 5.7, -1.0, 1.9, 2.7, 7, 70, 20); MI.tas(B, w, 1.0, -.6, 1.8, 2.6, 3, 70, 20)
    # silo de chargement sur pieds et galeries
    sx, sy = -5.7, -2.2; R = 1.4; zs, zh = 5.6, 10.2; U.sol_plat(B, M.beton, sx - 1.7, sx + 1.7, sy - 1.7, sy + 1.7, .17); K = [(sx + R * .93 * c, sy + R * .93 * d) for c, d in ((-.72, -.72), (.72, -.72), (.72, .72), (-.72, .72))]
    for i, (a, b) in enumerate(K): c, d = K[(i + 1) % 4]; B.barre(M.acier7, (a, b, 0), (a, b, zs + .5), .22); [B.barre(M.acier7, (a, b, z), (c, d, z), .13) for z in (2.8, zs)]; B.barre(M.acier7, (a, b, .3), (c, d, 2.8), .08); B.barre(M.acier7, (a, b, 2.8), (c, d, zs), .08)
    B.frustum(M.blanc_s, sx, sy, 4.3, zs, .26, R, 26); B.cyl(M.blanc_s, sx, sy, zs, zh, R, 30); B.frustum(M.blanc_s, sx, sy, zh, zh + .6, R, .5, 30); [B.cyl(M.rive, sx, sy, z, z + .09, R + .04, 30) for z in (zs, zs + 1.5, zs + 3.0, zh - .05)]; U.echelle(B, M.rive, sx + .4, sy - R - .1, zs, zh + .5, False)
    U.cylh(B, M.rive, (sx, sy, 4.45), (sx + .1, -5.3, 3.95), .22, 12); B.cyl(M.noir, sx + .1, -5.35, 3.72, 4.1, .2, 12)   # goulotte au-dessus de la benne
    galerie(B, M, (hx - .9, hy - 1.2, 5.0), (sx, sy + .2, zh + .55), 1.2, 1.4, (), 6)
    # alimentation du hangar : galerie qui monte jusqu'au lanterneau de faîtage, où la bande déverse sur toute la longueur
    zr = h + rz + .1; galerie(B, M, (hx + 1.0, hy - 1.6, 4.9), (x0 + .5, ym + .1, zr), 1.2, 1.4, (), 4); B.cub(M.t_bleu7, x0 + .1, x1 - .5, ym - .7, ym + .7, zr - .45, zr + 1.35); Fz = FY(ym - .7, x0 + .1); [bf(B, M.v_sombre, Fz, .5 + i * 1.2, 1.2 + i * 1.2, zr + .55, zr + 1.0, -.03, 0) for i in range(6)]
    for s in (-1, 1): B.plaque_haut(M.rive, M.rive, [(x0 - .05, ym + s * .9, zr + 1.3), (x1 - .35, ym + s * .9, zr + 1.3), (x1 - .35, ym, zr + 1.62), (x0 - .05, ym, zr + 1.62)], .07)
    benne(B, M, -7.0, -5.9, 0, w, 5.4); [B.sphere(w, rng.uniform(1.5, 6.8), rng.uniform(-5.6, -4.7), .1, rng.uniform(.06, .16), 5) for _ in range(16)]


def matieres_b(base):
    M = CO.matieres7(base); lis = lambda nom, c, r=.45, **k: S(nom, c, r, bevel=0, **k)
    M.alu7 = lis('alu7', (.56, .58, .59), .42); M.alu_f = lis('aluf7', (.30, .32, .34), .42); M.dalle7 = lis('dal7', (.20, .22, .235), .5); M.gris_n = lis('grn7', (.035, .042, .05), .4); M.store7 = lis('sto7', (.50, .52, .52), .7)
    M.v_tech = L.mat_verre_facade('vtech7', (.055, .115, .155)); M.v_tech2 = L.mat_verre_facade('vtech7b', (.10, .185, .235)); M.v_jour = lis('vjour7', (.60, .47, .29), .25, emission=((1.0, .74, .42), .22)); M.dalle_p = U.mat_sol('dalp7', (.44, .425, .39), .2, .3, 1.0)
    M.iso_c = L.mat_enduit('isoc7', (.70, .68, .63), (.66, .64, .59), rug=.88, salete=.16); M.iso_t = L.mat_enduit('isot7', (.40, .20, .135), (.36, .18, .12), rug=.88, salete=.12); M.socle = L.mat_enduit('soc7', (.16, .165, .17), (.13, .135, .14), salete=.2); M.souple = lis('sou7', (.34, .13, .075), .9); M.souple2 = lis('sou7b', (.16, .27, .32), .9)
    M.beton_p = L.mat_enduit('betp7', (.60, .59, .56), (.55, .54, .51), rug=.9, salete=.25, grain=.5); M.joint7 = lis('joi7', (.20, .20, .19), .9); M.or7 = C.mat_metal('or7', (.70, .44, .10), .3, bruit=.1); M.or_l = lis('orl7', (.86, .56, .13), .35); M.blinde7 = lis('bli7', (.10, .135, .165), .35); M.feu_or = lis('feo7', (1, .5, .1), .4, emission=((1, .45, .05), 1.5)); M.feu_v = lis('fev7', (.1, .8, .2), .4, emission=((.05, .8, .15), 1.6)); M.laveur7 = lis('lav7', (.30, .40, .42), .4); M.bleu_c = lis('blc7', (.08, .22, .36), .45); M.gravier7 = C.mat_gravier('grv7', (.42, .40, .36), (.32, .30, .27))
    M.grille = S('grille7', (.14, .155, .155), .7, alpha=.13, bevel=0); M.sel7 = U.mat_sol('sel7m', (.80, .80, .78), .08, .35, 0, .8); M.t_bleu7 = U.mat_tole('tbl7b', (.24, .30, .33), salete=.25); M.acier7 = C.mat_metal('aci7', (.075, .115, .13), .6, bruit=.3); M.toit_s = U.mat_tole('tois7', (.42, .45, .47), pas=.5, rug=.6, metal=.1, salete=.35, axe_y=False); M.blanc_s = lis('bls7', (.62, .64, .64), .5); M.cab7 = lis('cab7', (.10, .22, .38), .35)
    return M


LOTS = {'tourtech7': (1, 1, tourtech, 470), 'hlm7': (1, 1, hlm, 560), 'affinerie7': (1, 1, affinerie, 560), 'sel7': (1, 1, sel, 560)}


def rendre(id_, ppc, samples, out):
    cx, cy, fn, p0 = LOTS[id_]; garde_ = []
    def f(B, M, rng): B.ens = []; garde_.append(B); fn(B, M, rng); B.n_ens = len(B.ens); B.fum[:] = B.ens + B.fum
    U.CAT[id_] = (cx, cy, f, p0); U.rendre(id_, ppc, samples, out); j = os.path.join(out, 'u5_%s.json' % id_); d = json.load(open(j)); n = garde_[-1].n_ens; d['enseigne'] = d['fum'][:n]; d['fum'] = d['fum'][n:]; json.dump(d, open(j, 'w'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=30); ap.add_argument('--out', default='/dev/shm/g1'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); base = U.matieres; U.matieres = lambda: matieres_b(base)
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
