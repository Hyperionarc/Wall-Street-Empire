"""Équipements publics, génération v6 : hôpital 3×3 (48 × 48 m). B.fum[0] = centre du bandeau d'enseigne (le nom est écrit par le jeu).
Usage : python3 blender_publics_v6.py [--id hopital] [--samples 32] --out DIR"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_boutiques_v6 as BO
import blender_iso_commun as C
import blender_bat_lib as L
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f


TR = {'L': [((0, 1), (0, 0)), ((0, 0), (1, 0))], 'Y': [((0, 1), (.5, .5)), ((1, 1), (.5, .5)), ((.5, .5), (.5, 0))], 'C': [((1, .85), (.75, 1)), ((.75, 1), (.25, 1)), ((.25, 1), (0, .75)), ((0, .75), (0, .25)), ((0, .25), (.25, 0)), ((.25, 0), (.75, 0)), ((.75, 0), (1, .15))], 'E': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((0, .5), (.8, .5)), ((0, 0), (1, 0))],
    'O': [((.25, 1), (.75, 1)), ((.75, 1), (1, .75)), ((1, .75), (1, .25)), ((1, .25), (.75, 0)), ((.75, 0), (.25, 0)), ((.25, 0), (0, .25)), ((0, .25), (0, .75)), ((0, .75), (.25, 1))], 'M': [((0, 0), (0, 1)), ((0, 1), (.5, .22)), ((.5, .22), (1, 1)), ((1, 1), (1, 0))], 'A': [((0, 0), (.5, 1)), ((.5, 1), (1, 0)), ((.22, .38), (.78, .38))], 'I': [((.5, 0), (.5, 1))], 'H': [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, .5), (1, .5))], 'T': [((0, 1), (1, 1)), ((.5, 1), (.5, 0))],
    'R': [((0, 0), (0, 1)), ((0, 1), (.75, 1)), ((.75, 1), (1, .85)), ((1, .85), (1, .6)), ((1, .6), (.75, .45)), ((.75, .45), (0, .45)), ((.5, .45), (1, 0))], 'P': [((0, 0), (0, 1)), ((0, 1), (.75, 1)), ((.75, 1), (1, .85)), ((1, .85), (1, .6)), ((1, .6), (.75, .45)), ((.75, .45), (0, .45))]}
TR['G'] = TR['C'][:-1] + [((.75, 0), (1, .2)), ((1, .2), (1, .45)), ((1, .45), (.6, .45))]
ACC = {'É': ('E', [((.35, 1.14), (.7, 1.34))]), 'È': ('E', [((.35, 1.34), (.7, 1.14))]), 'Ô': ('O', [((.25, 1.14), (.5, 1.34)), ((.5, 1.34), (.75, 1.14))])}


def lettres(B, M, F, u, z, t, h, prof=-.2):   # nom en lettres découpées blanches, centré en u, pied des lettres en z
    lg = [(.22 if c == 'I' else .86 if c == 'M' else .62) * h for c in t]; e = .24 * h; x = u - (sum(lg) + e * (len(t) - 1)) / 2
    for c, l in zip(t, lg):
        b, a = ACC.get(c, (c, []))
        for (p, q) in TR[b] + a: B.barre(M.blanc, F.p(x + p[0] * l, z + p[1] * h, prof - .05), F.p(x + q[0] * l, z + q[1] * h, prof - .05), .155 * h)
        x += l + e


def facade(B, M, F, W, z0, nf, hf, rng, lames, a=.6, b=None, dalle=True):   # étages de chambres : bandeaux de fenêtres, nez de dalle, brise-soleil verticaux colorés par groupes
    b = b or W - .6
    for k in range(nf):
        z = z0 + hf * k; U.bandeau_fen(B, M, F, a, b, z + .95, z + 2.75, rng, 1.35); bf(B, M.pierre5, F, -.05, W + .05, z - .12, z + .12, -.16, 0) if dalle else None
        u = a + .3
        while u < b - 1.2:
            n = rng.choice((2, 3, 3)); m = rng.choice(lames); [bf(B, m, F, u + .42 * i, u + .42 * i + .12, z + .7, z + 3.0, -.42, -.1) for i in range(n) if u + .42 * i < b - .2]; u += .42 * n + rng.choice((1.6, 2.6, 3.4))


def ambulance(B, M, x, y, r):   # véhicule de secours : fourgon blanc, bande jaune et rouge, rampe bleue
    q = Loc(B, x, y, r); U.fourgon(B, M, x, y, r, M.blanc); q.box(M.jaune6, -2.68, 1.3, -1.0, 1.0, .95, 1.2); q.box(M.rouge6, -2.69, 1.3, -1.01, 1.01, .78, .92); q.box(M.gyro, .35, .75, -.75, .75, 2.36, 2.52)


def panneau_h(B, M, F, u, z, t=1.0):   # panneau bleu à H blanc (signalisation hospitalière)
    bf(B, M.bleu6, F, u - t, u + t, z - t, z + t, -.22, -.02); k = t / 1.0; [bf(B, M.blanc, F, u + s * .5 * k - .13 * k, u + s * .5 * k + .13 * k, z - .65 * k, z + .65 * k, -.27, -.2) for s in (-1, 1)]; bf(B, M.blanc, F, u - .5 * k, u + .5 * k, z - .13 * k, z + .13 * k, -.27, -.2)


def hopital(B, M, rng):   # centre hospitalier : barre d'hospitalisation, aile de consultations sur socle de brique, hall vitré, urgences, héliport
    U.terrain(B, M, 24, 24, None, 1.6); U.entree(B, M, 24, 24, 8.5, 13.5, 1.6); hf = 3.5; V_, O_ = (M.lam_v, M.lam_v, M.lam_c), (M.lam_o, M.lam_o, M.lam_c)
    # barre d'hospitalisation
    x0, x1, y0, y1, hs = -21.6, 21.4, 8.4, 20.6, 4.4; W, D_ = x1 - x0, y1 - y0; H = hs + 4 * hf; A, D = FY(y0, x0), FX(x1, y0)
    U.murs(B, M, M.br_o, x0, x1, y0, y1, hs, M.pierre5, .5); B.cub(M.enduit_b, x0, x1, y0, y1, hs, H, 'zZ'); facade(B, M, A, W, hs, 4, hf, rng, V_, 17.4); facade(B, M, A, 12.0, hs + 2 * hf, 2, hf, rng, V_, .6, 11.4, False); facade(B, M, D, D_, hs, 4, hf, rng, V_); U.vitrage_atelier(B, M, D, 1.0, 5.0, 1.0, 3.4, rng, -.04); U.vitrage_atelier(B, M, D, 6.6, 11.2, 1.0, 3.4, rng, -.04)
    U.plat(B, M, M.enduit_b, x0, x1, y0, y1, H, .9, M.memb_c, M.t_gris)
    # circulation verticale vitrée, au croisement des deux ailes
    cx0, cx1, cy = -9.4, -4.6, 6.6; B.cub(M.t_gris, cx0, cx1, cy, y0 + 3, 0, H + 3.0, 'zZ'); W6.rideau_verre(B, M, FY(cy, cx0), cx1 - cx0, 8.2, H + 2.2, 1.6, hf, None, M.galva, M.t_gris, rng); W6.rideau_verre(B, M, FX(cx1, cy), y0 - cy, 8.2, H + 2.2, 1.8, hf, None, M.galva, M.t_gris, rng); U.plat(B, M, M.t_gris, cx0, cx1, cy, y0 + 3, H + 3.0, .4, M.memb_c); panneau_h(B, M, FY(cy, cx0), 2.4, H + 1.1, 1.15)
    # aile de consultations
    ax0, ax1, ay0, h2 = -21.6, -10.4, -8.6, 4.4 + 2 * hf; w, d = ax1 - ax0, y0 - ay0; P, Q = FY(ay0, ax0), FX(ax1, ay0); U.murs(B, M, M.br_o, ax0, ax1, ay0, y0, hs, M.pierre5, .5); B.cub(M.enduit_b, ax0, ax1, ay0, y0, hs, h2, 'zZ')
    facade(B, M, P, w, hs, 2, hf, rng, O_); facade(B, M, Q, d, hs, 2, hf, rng, O_, .6, d - 2.2); [U.vitrage_atelier(B, M, P, .9 + 3.4 * i, 3.4 + 3.4 * i, 1.0, 3.5, rng, -.04) for i in range(3)]; [U.vitrage_atelier(B, M, Q, .9 + 3.4 * i, 3.4 + 3.4 * i, 1.0, 3.5, rng, -.04) for i in range(2)]
    U.plat(B, M, M.enduit_b, ax0, ax1, ay0, y0, h2, 1.0, M.memb_c, M.t_gris)   # toit-terrasse planté
    B.cub(M.gazon, ax0 + .7, ax1 - .7, ay0 + .7, ay0 + 9.0, h2, h2 + .3); B.cub(M.lames5, ax0 + 3.4, ax1 - 3.4, ay0 + 1.6, ay0 + 8.6, h2 + .3, h2 + .4); [W6.plante(B, M, x, y, h2 + .35, rng) for x in (ax0 + 1.5, ax1 - 1.5) for y in [ay0 + 1.4 + .85 * k for k in range(9)]]; [B.cub(M.bois5, ax0 + 4.4, ax1 - 4.4, ay0 + 2.6 + 2.4 * k, ay0 + 3.1 + 2.4 * k, h2 + .75, h2 + .85) for k in range(3)]; [B.cub(M.gris_f, x, x + .12, ay0 + 2.65 + 2.4 * k, ay0 + 3.05 + 2.4 * k, h2 + .4, h2 + .75) for k in range(3) for x in (ax0 + 4.6, ax1 - 4.75)]
    U.solaire(B, M, ax0 + 1, ax1 - 1, ay0 + 10.2, y0 - 1.0, h2, 2.0)
    # hall d'accueil vitré à toit de bois débordant
    hx0, hx1, hy0, hh = -10.3, 5.6, .6, 6.6; G, K = FY(hy0, hx0), FX(hx1, hy0); BO.salle(B, M, hx0, hx1, hy0, y0, hh, M.parq, M.creme); B.cub(M.bois_c, -4.6, 1.2, 4.6, 5.6, .12, 1.25); [B.cub(M.tis_b, hx0 + 1.4 + 1.5 * i, hx0 + 2.3 + 1.5 * i, 2.6, 3.4, .12, .75) for i in range(3)]; [B.cub(M.tis_b, 1.9 + 1.4 * i, 2.8 + 1.4 * i, 2.6, 3.4, .12, .75) for i in range(2)]; BO.bac(B, M, hx1 - .9, 1.6, rng, .4, .12, True)
    BO.vitre(B, M, G, 0, 6.0, .12, hh, 2.0, M.galva, .1, (3.3,)); BO.vitre(B, M, G, 10.0, hx1 - hx0, .12, hh, 2.0, M.galva, .1, (3.3,)); BO.vitre(B, M, G, 6.0, 10.0, .12, 3.3, 1.33, M.gris_f, .13); BO.vitre(B, M, G, 6.0, 10.0, 3.3, hh, 2.0, M.galva, .1); BO.vitre(B, M, K, 0, y0 - hy0, .12, hh, 2.0, M.galva, .1, (3.3,))
    B.cub(M.lames5, hx0, hx1 + 1.4, hy0 - 3.4, y0, hh + .25, hh + 2.15); B.cub(M.memb_c, hx0 + .1, hx1 + 1.2, hy0 - 3.2, y0, hh + 2.15, hh + 2.2); [B.cyl(M.galva, x, hy0 - 2.7, .02, hh + .25, .14, 12) for x in (-8.6, -3.4, 1.8, 6.2)]; BO.enseigne(B, M, FY(hy0 - 3.4, hx0), 2.0, 15.2, hh + .02, hh + 2.98, M.bleu6, -.2); lettres(B, M, FY(hy0 - 3.4, hx0), 8.6, hh + .55, 'HÔPITAL', 1.45, -0.2); U.lanterneaux(B, M, hx0 + 1, hx1 - 1, 1.6, 6.0, hh + 2.2, 4, 1, 2.0, 1.4)
    # urgences : volume bas, auvent, ambulances à quai
    ux0, ux1, uy0, uh = 9.0, 21.4, 1.4, 4.6; E, R = FY(uy0, ux0), FX(ux1, uy0); U.murs(B, M, M.br_o, ux0, ux1, uy0, y0, uh, M.pierre5, .4); U.plat(B, M, M.br_o, ux0, ux1, uy0, y0, uh, .6, M.memb_c, M.t_gris); BO.vitre(B, M, E, 4.2, 8.2, .1, 3.2, 1.33, M.gris_f, .12); bf(B, M.v_allumee, E, 4.2, 8.2, .1, 3.2, -.02, .02); [U.vitrage_atelier(B, M, F, a, b, 1.0, 3.2, rng, -.04) for F, a, b in ((E, .8, 3.4), (E, 9.0, 11.6), (R, 1.0, 5.6))]
    B.cub(M.blanc, ux0 + .8, ux1 - .6, uy0 - 5.4, uy0, 3.7, 4.15); B.cub(M.rouge6, ux0 + .78, ux1 - .58, uy0 - 5.44, uy0 - 5.38, 3.74, 4.11); B.cub(M.rouge6, ux1 - .62, ux1 - .56, uy0 - 5.4, uy0, 3.74, 4.11); [B.cyl(M.galva, x, uy0 - 4.9, 0, 3.7, .13, 12) for x in (ux0 + 1.4, ux0 + 6.2, ux1 - 1.2)]
    ambulance(B, M, 12.7, -3.2, 1); ambulance(B, M, 17.6, -3.4, 3); [U.cta(B, M, 11.6 + 4.6 * i, 5.2, uh, 3.2, 1.8, 1.5) for i in range(2)]
    # toiture de la barre : héliport surélevé, locaux techniques
    px, py, r = 13.6, 14.5, 5.7; z = H + 2.3; [B.barre(M.galva, (px + a, py + b, H), (px + a * .9, py + b * .9, z), .28) for a in (-4.0, 4.0) for b in (-4.0, 4.0)]; [B.barre(M.galva, (px - 4, py + b, H + .2), (px + 4, py + b, z - .1), .14) for b in (-4, 4)]; B.cyl(M.t_gris, px, py, z, z + .35, r, 40); B.cyl(M.helip, px, py, z + .35, z + .38, r - .15, 40)
    B.cyl(M.blanc, px, py, z + .38, z + .395, r - .7, 40); B.cyl(M.helip, px, py, z + .395, z + .41, r - 1.05, 40); zt = z + .41; [B.cub(M.blanc, px + s * 1.35 - .32, px + s * 1.35 + .32, py - 2.1, py + 2.1, zt, zt + .02) for s in (-1, 1)]; B.cub(M.blanc, px - 1.03, px + 1.03, py - .32, py + .32, zt, zt + .02)
    B.cub(M.t_gris, 2.4, 6.4, 15.6, 20.0, H, z + 2.6, 'zZ'); U.plat(B, M, M.t_gris, 2.4, 6.4, 15.6, 20.0, z + 2.6, .25, M.memb_c); B.cub(M.t_gris, 6.4, 8.6, 16.6, 18.4, z, z + .3); [B.barre(M.galva, (6.4, y, z + 1.3), (8.4, y, z + 1.3), .07) for y in (16.7, 18.3)]
    [U.cta(B, M, -17.6 + 5.0 * i, 16.4, H, 3.6, 2.0, 1.7) for i in range(3)]; U.solaire(B, M, -20.4, -11.0, 9.8, 14.2, H, 2.0); [W6.ventouse(B, M, -2.0 + 1.1 * i, 18.6, H, 1.8) for i in range(3)]
    # parvis, jardin, parking
    B.cub(M.dalle, -9.4, 7.4, -13.4, .5, 0, .09); B.cub(M.dalle, -4.4, -.2, -22.4, -13.4, 0, .09); U.massif(B, M, rng, -21.8, -10.6, -21.8, -10.2, 0)
    [U.arbre(B, M, x, y, h, h * .29, rng) for x, y, h in ((-19.6, -19.4, 5.4), (-14.6, -20.0, 4.8), (-18.4, -13.6, 5.0), (-12.8, -13.0, 4.6), (-7.0, -19.8, 4.6), (22.6, -8.0, 4.4), (22.6, 4.0, 4.4), (22.6, 14.0, 4.4), (22.6, -20.0, 4.4))]
    [W6.plante(B, M, rng.uniform(-21, -11.4), rng.uniform(-21, -11), .18, rng) for _ in range(16)]; [U.massif(B, M, rng, x, x + 3.0, -11.6, -9.2, 1, 4.2) for x in (-8.6, 3.6)]; [(B.cub(M.bois5, x, x + 2.4, y, y + .5, .5, .58), [B.cub(M.gris_f, x + a, x + a + .12, y + .05, y + .45, .09, .5) for a in (.2, 2.08)]) for x, y in ((-7.6, -6.6), (3.6, -6.6), (-7.6, -14.8))]
    U.places(B, M, rng, 14.0, -21.8, 3, 1, 1); U.places(B, M, rng, 14.0, -13.4, 3, 1, 1, 2.6, 4.6); U.bande(B, M.pb, 11.0, 11.15, -20.0, -17.0); U.bande(B, M.pb, 11.0, 11.15, -14.0, -11.0); U.massif(B, M, rng, 1.0, 7.6, -21.6, -15.4, 2, 4.4)


def panier(B, M, x, y, r):   # panier de basket, tourné vers u > 0
    q = Loc(B, x, y, r); B.barre(M.gris_f, q.p(0, 0, 0), q.p(0, 0, 3.2), .16); B.barre(M.gris_f, q.p(0, 0, 3.1), q.p(.9, 0, 3.3), .12); q.box(M.blanc, .9, .98, -.9, .9, 2.9, 4.0); q.box(M.rouge6, .98, 1.0, -.28, .28, 3.42, 3.48); q.box(M.rouge6, 1.0, 1.45, -.24, .24, 3.02, 3.08)


def plateau(B, M, x0, x1, y0, y1, sol):   # plateau sportif tracé au sol, un panier à chaque bout
    U.sol_plat(B, sol, x0, x1, y0, y1, .010); e = .09; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; f = lambda a, b, c, d: U.bande(B, M.pb, a, b, c, d)
    f(x0 + .5, x1 - .5, y0 + .5, y0 + .5 + e); f(x0 + .5, x1 - .5, y1 - .5 - e, y1 - .5); f(x0 + .5, x0 + .5 + e, y0 + .5, y1 - .5); f(x1 - .5 - e, x1 - .5, y0 + .5, y1 - .5); f(xm - e / 2, xm + e / 2, y0 + .5, y1 - .5)
    for xx, k in ((x0 + .5, 1), (x1 - .5, -1)): a, b = sorted((xx, xx + k * 3.2)); f(a, b, ym - 1.6, ym - 1.6 + e); f(a, b, ym + 1.6 - e, ym + 1.6); c = xx + k * 3.2; f(c - e / 2, c + e / 2, ym - 1.6, ym + 1.6)
    panier(B, M, x0 + .3, ym, 0); panier(B, M, x1 - .3, ym, 2)


def velos(B, M, x, y, r, n=6):   # abri à vélos : toit de bois léger, arceaux
    q = Loc(B, x, y, r); l = n * .8; [B.barre(M.gris_f, q.p(u, -.9, 0), q.p(u, -.9, 2.3), .1) for u in (0, l / 2, l)]; q.box(M.lames5, -.2, l + .2, -1.1, 1.1, 2.3, 2.42)
    for i in range(n): u = .4 + .8 * i; c = (M.tis_b, M.rouge6, M.gris_f, M.blanc)[i % 4]; [q.roue(M.noir, 0, 0, 0, 0) if False else B.cylh(M.noir, q.p(u - .02, v, .34), q.p(u + .02, v, .34), .33, 14) if hasattr(B, 'cylh') and B.cylh else U.cylh(B, M.noir, q.p(u - .02, v, .34), q.p(u + .02, v, .34), .33, 14) for v in (-.5, .5)]; B.barre(c, q.p(u, -.5, .36), q.p(u, -.1, .85), .06); B.barre(c, q.p(u, -.1, .85), q.p(u, .5, .36), .06); B.barre(c, q.p(u, .4, .95), q.p(u, .5, .36), .06)


def banc(B, M, x, y, r, l=2.2): q = Loc(B, x, y, r); q.box(M.bois5, 0, l, -.25, .25, .44, .52); [q.box(M.gris_f, u, u + .12, -.2, .2, 0, .44) for u in (.2, l - .32)]


def lycee(B, M, rng):   # lycée 3×2 (48 × 32 m) : grande barre de brique, aile des sciences, gymnase de bois, portail couvert, cour et plateau sportif
    U.terrain(B, M, 24, 16, M.enr_cour, 1.6); hs, hf = 4.0, 3.5; A = FY(-9.4, -12.2); BO.enseigne(B, M, FY(-12.6, -12.4), .5, 8.1, 3.55, 5.55, M.bleu6, -.2); lettres(B, M, FY(-12.6, -12.4), 4.3, 3.88, 'LYCÉE', 1.0, -0.2)
    # barre principale, quatre niveaux
    x0, x1, y0, y1 = -22, 21.6, 5.4, 14.4; W, D_ = x1 - x0, y1 - y0; H = hs + 3 * hf; F, G = FY(y0, x0), FX(x1, y0); U.murs(B, M, M.br_r, x0, x1, y0, y1, H, M.pierre5, .6)
    for f, w, n in ((F, W, 9), (G, D_, 2)):
        for k in range(3):
            z = hs + hf * k + .15
            for i in range(n): p = w / n; U.bandeau_fen(B, M, f, p * i + .55, p * (i + 1) - .55, z + .85, z + 2.75, rng, 1.3); bf(B, M.pierre5, f, p * i + .4, p * (i + 1) - .4, z + .65, z + .85, -.18, 0); bf(B, M.pierre5, f, p * i + .4, p * (i + 1) - .4, z + 2.75, z + 3.0, -.1, 0)
        bf(B, M.pierre5, f, -.06, w + .06, hs - .15, hs + .15, -.14, 0)
    [U.vitrage_atelier(B, M, F, 11.2 + 4.0 * i, 14.2 + 4.0 * i, .9, 3.3, rng, -.04) for i in range(5)]; [U.vitrage_atelier(B, M, G, .8 + 4.2 * i, 3.8 + 4.2 * i, .9, 3.3, rng, -.04) for i in range(2)]; U.plat(B, M, M.br_r, x0, x1, y0, y1, H, .8, M.memb_c, M.pierre5); U.descentes(B, M, F, (9.7, 24.2, 38.8), H)
    U.solaire(B, M, -20.5, -6.0, 7.0, 13.0, H, 2.0); U.solaire(B, M, 6.6, 20.0, 7.0, 13.0, H, 2.0); B.cub(M.t_gris, -3.4, 3.2, 8.6, 13.0, H, H + 2.7, 'zZ'); U.plat(B, M, M.t_gris, -3.4, 3.2, 8.6, 13.0, H + 2.7, .25, M.memb_c); U.cta(B, M, 1.0, 6.9, H, 3.0, 1.6, 1.4)
    # aile des sciences, trois niveaux, sur la rue
    ax0, ax1, ay0 = -22, -12.4, -12.6; h2 = hs + 2 * hf; P, Q = FY(ay0, ax0), FX(ax1, ay0); w, d = ax1 - ax0, y0 - ay0; U.murs(B, M, M.br_r, ax0, ax1, ay0, y0, h2, M.pierre5, .6)
    for f, L_, n in ((P, w, 2), (Q, d, 4)):
        for k in range(3):
            z = (.15 if not k else hs + hf * (k - 1) + .15)
            for i in range(n): p = L_ / n; U.bandeau_fen(B, M, f, p * i + .55, p * (i + 1) - .55, z + .85, z + 2.75, rng, 1.3); bf(B, M.pierre5, f, p * i + .4, p * (i + 1) - .4, z + .65, z + .85, -.18, 0); bf(B, M.pierre5, f, p * i + .4, p * (i + 1) - .4, z + 2.75, z + 3.0, -.1, 0)
        bf(B, M.pierre5, f, -.06, L_ + .06, hs - .15, hs + .15, -.14, 0)
    U.plat(B, M, M.br_r, ax0, ax1, ay0, y0, h2, .8, M.memb_c, M.pierre5); [U.cta(B, M, -17.2, -8.6 + 5.4 * i, h2, 3.0, 1.8, 1.5) for i in range(2)]; [W6.ventouse(B, M, -20.6, -4 + 1.2 * i, h2, 1.8) for i in range(4)]
    # portail couvert sur la rue : grilles, portique, nom du lycée au fronton
    B.cub(M.beton_c, -12.4, -2.2, -12.6, -8.8, 3.3, 3.62); [B.cub(M.br_r, x, x + .7, -12.4, -11.7, 0, 3.3) for x in (-7.4, -2.95)]; [B.cub(M.br_r, x, x + .7, -9.7, -9.0, 0, 3.3) for x in (-7.4, -2.95)]; U.cloture(B, M, (-12.2, -11.0), (-7.4, -11.0), 2.6, 1.2); B.cub(M.lames5, -12.3, -2.3, -12.4, -9.0, 3.24, 3.3)
    U.cloture(B, M, (-2.2, -12.4), (9.6, -12.4), 2.2); B.cub(M.pierre5, -2.2, 9.6, -12.55, -12.25, 0, .5)
    # gymnase : soubassement de brique, bardage de bois, bandeau de lumière, voûte de zinc
    gx0, gx1, gy0, gy1, hg = 9.8, 21.8, -12.6, 2.4, 7.0; g, k = gx1 - gx0, gy1 - gy0; R, T = FY(gy0, gx0), FX(gx1, gy0); U.murs(B, M, M.lames5, gx0, gx1, gy0, gy1, hg, M.br_r, 2.6)
    n = 16; X = [gx0 - .3 + (g + .6) * i / n for i in range(n + 1)]; Z = lambda x: hg + 2.3 * math.sin(math.pi * (x - gx0 + .3) / (g + .6))
    for i in range(n): B.plaque_haut(M.zinc5, M.gris_f, [(X[i], gy0 - .5, Z(X[i])), (X[i + 1], gy0 - .5, Z(X[i + 1])), (X[i + 1], gy1 + .3, Z(X[i + 1])), (X[i], gy1 + .3, Z(X[i]))], .14)
    for y, o in ((gy0, -1), (gy1, 1)): B.qo(M.v_shed, [(x, y, Z(x) - .12) for x in X[1:-1]] + [(gx1, y, hg - .1), (gx0, y, hg - .1)], (0, o, 0))
    [B.barre(M.bois_c, (gx0 + g * i / 6, gy0 - .06, hg), (gx0 + g * i / 6, gy0 - .06, Z(gx0 + g * i / 6) - .1), .16) for i in range(1, 6)]; U.bandeau_fen(B, M, T, .8, k - .8, 4.6, 6.3, rng, 1.5); U.bandeau_fen(B, M, R, .8, g - .8, 4.6, 6.3, rng, 1.5); U.porte(B, M, R, g / 2, 2.2, 2.4, M.t_anth); [U.porte(B, M, T, u, 1.1, 2.2, M.t_anth, False) for u in (3.0,)]
    # cour
    plateau(B, M, -4.0, 9.0, -8.0, -.6, M.sol_sp); [U.arbre(B, M, x, y, h, h * .28, rng) for x, y, h in ((-10.4, -5.2, 5.6), (-10.2, .6, 5.2), (-7.0, 3.0, 5.0), (.8, 3.4, 5.4), (7.6, 3.2, 5.0))]; [B.cub(M.bordure, x - 1, x + 1, y - 1, y + 1, 0, .16) or B.cub(M.gazon, x - .86, x + .86, y - .86, y + .86, .16, .2) for x, y in ((-10.4, -5.2), (-10.2, .6), (-7.0, 3.0), (.8, 3.4), (7.6, 3.2))]
    velos(B, M, 2.6, -10.9, 0, 8); banc(B, M, -8.6, -6.2, 1); banc(B, M, -5.0, 1.6, 0); banc(B, M, 3.0, 1.6, 0); [U.arbre(B, M, x, -14.6, 4.8, 1.3, rng) for x in (-1.0, 4.4, 9.4)]; U.massif(B, M, rng, -21.6, -13.0, -14.2, -13.0, 0)


def college(B, M, rng):   # collège 2×2 (32 × 32 m) : socle de brique claire, étages d'enduit à brise-soleil de couleur, préau de bois, cour
    U.terrain(B, M, 16, 16, M.enr_cour, 1.6); hs, hf = 4.0, 3.4; BO.enseigne(B, M, FY(-10.4, -5.2), .3, 8.1, 3.4, 5.3, M.bleu6, -.2); lettres(B, M, FY(-10.4, -5.2), 4.2, 3.72, 'COLLÈGE', 0.95, -0.2); V_ = (M.lam_o, M.lam_j, M.lam_c); O_ = (M.lam_b, M.lam_b, M.lam_c)
    x0, x1, y0, y1 = -14.2, 13.6, 4.6, 14.2; W, D_ = x1 - x0, y1 - y0; H = hs + 2 * hf; F, G = FY(y0, x0), FX(x1, y0); U.murs(B, M, M.br_o, x0, x1, y0, y1, hs, M.pierre5, .5); B.cub(M.enduit_b, x0, x1, y0, y1, hs, H, 'zZ'); facade(B, M, F, W, hs, 2, hf, rng, V_, 9.4); facade(B, M, G, D_, hs, 2, hf, rng, V_)
    [U.vitrage_atelier(B, M, F, 10.0 + 4.4 * i, 13.4 + 4.4 * i, .8, 3.3, rng, -.04) for i in range(4)]; [U.vitrage_atelier(B, M, G, .8 + 4.4 * i, 4.2 + 4.4 * i, .8, 3.3, rng, -.04) for i in range(2)]; U.plat(B, M, M.enduit_b, x0, x1, y0, y1, H, .8, M.memb_c, M.t_gris); U.solaire(B, M, -12.6, 1.6, 6.0, 12.8, H, 2.0); [U.cta(B, M, 6.0 + 4.6 * i, 11.0, H, 3.0, 1.8, 1.5) for i in range(2)]; U.lanterneaux(B, M, 4.0, 12.6, 6.0, 8.6, H, 3, 1, 1.8, 1.2)
    # aile sur rue, deux niveaux, toit-jardin
    ax0, ax1, ay0 = -14.2, -5.4, -10.4; h2 = hs + hf; w, d = ax1 - ax0, y0 - ay0; P, Q = FY(ay0, ax0), FX(ax1, ay0); U.murs(B, M, M.br_o, ax0, ax1, ay0, y0, hs, M.pierre5, .5); B.cub(M.enduit_b, ax0, ax1, ay0, y0, hs, h2, 'zZ'); facade(B, M, P, w, hs, 1, hf, rng, O_); facade(B, M, Q, d, hs, 1, hf, rng, O_)
    [U.vitrage_atelier(B, M, P, .8 + 4.0 * i, 4.0 + 4.0 * i, .8, 3.3, rng, -.04) for i in range(2)]; [U.vitrage_atelier(B, M, Q, 4.6 + 3.6 * i, 7.4 + 3.6 * i, .8, 3.3, rng, -.04) for i in range(3)]; U.plat(B, M, M.enduit_b, ax0, ax1, ay0, y0, h2, 1.0, M.memb_c, M.t_gris); B.cub(M.gazon, ax0 + .6, ax1 - .6, ay0 + .6, y0 - .4, h2, h2 + .3); [W6.plante(B, M, rng.uniform(ax0 + 1.2, ax1 - 1.2), rng.uniform(ay0 + 1.2, y0 - 1.2), h2 + .3, rng) for _ in range(12)]
    # entrée couverte
    B.cub(M.beton_c, -5.4, 4.2, -10.4, -6.8, 3.2, 3.48); [B.cyl(M.galva, x, y, 0, 3.2, .12, 12) for x in (-.4, 3.8) for y in (-10.0, -7.2)]; U.cloture(B, M, (-5.2, -8.6), (-.4, -8.6), 2.4, 1.2); U.cloture(B, M, (4.2, -10.2), (13.8, -10.2), 2.0); U.cloture(B, M, (13.8, -10.05), (13.8, 4.4), 2.0)
    # préau : charpente de bois, toit de zinc
    px0, px1, py0, py1, hp = 7.0, 13.2, -4.4, 3.8, 3.6; [B.barre(M.bois_c, (x, y, 0), (x, y, hp), .28) for x in (px0 + .3, px1 - .3) for y in (py0 + .4, (py0 + py1) / 2, py1 - .4)]; [B.barre(M.bois_c, (px0 + .3, y, hp - .15), (px1 - .3, y, hp - .15), .24) for y in (py0 + .4, (py0 + py1) / 2, py1 - .4)]; U.pignon(B, M, M.lames5, px0, px1, py0, py1, hp, 1.3, 'y', M.zinc5, faitage=False); banc(B, M, 9.0, 2.2, 0); banc(B, M, 9.0, -2.2, 0)
    U.sol_plat(B, M.sol_sp, -4.6, 6.2, -5.6, 3.6, .008); [(B.cyl(c, x, y, .008, .022, r, 32), B.cyl(M.sol_sp, x, y, .022, .028, r - .14, 32)) for x, y, r, c in ((-1.0, -2.6, 1.7, M.pb), (3.4, .8, 1.4, M.lam_j))]; panier(B, M, -4.4, 1.4, 0); [U.bande(B, M.pb, a, b, c, e) for a, b, c, e in ((-4.4, 1.8, -.4, -.3), (-4.4, 1.8, 3.2, 3.3), (1.7, 1.8, -.4, 3.3))]
    [(B.cub(M.bordure, x - 1, x + 1, y - 1, y + 1, 0, .16), B.cub(M.gazon, x - .86, x + .86, y - .86, y + .86, .16, .2), U.arbre(B, M, x, y, h, h * .29, rng)) for x, y, h in ((-3.0, -4.6, 5.0), (5.2, 2.6, 5.2), (11.4, -7.8, 4.8))]; velos(B, M, 5.6, -8.8, 0, 6); U.massif(B, M, rng, -13.8, -6.0, -12.6, -11.0, 0); [U.arbre(B, M, x, -13.2, 4.8, 1.3, rng) for x in (-12.0, -7.6, 6.4, 11.6)]


def horloge(B, M, F, u, z, r=.85):   # cadran blanc cerclé, deux aiguilles
    c = lambda e: F.p(u, z, e); U.cylh(B, M.zinc5, c(.05), c(-.16), r + .14, 28); U.cylh(B, M.blanc, c(0), c(-.19), r, 28); B.barre(M.noir, F.p(u, z, -.22), F.p(u, z + r * .72, -.22), .08); B.barre(M.noir, F.p(u, z, -.22), F.p(u + r * .48, z - r * .18, -.22), .10)


def mairie(B, M, rng):   # hôtel de ville 2×2 (32 × 32 m) : corps de pierre 1900, avant-corps à horloge, comble d'ardoise à lucarnes, campanile sur le faîtage, place plantée
    U.terrain(B, M, 16, 16, M.dalle, 1.6); x0, x1, y0, y1 = -12.6, 12.6, -2.0, 11.6; W, D_ = x1 - x0, y1 - y0; hb, h1 = 4.8, 4.6; H = hb + h1; A, D = FY(y0, x0), FX(x1, y0); ex, ey = 4.4, -3.6; C_ = FY(ey, -ex); BO.enseigne(B, M, C_, 1.4, 7.4, hb - 1.05, hb + .5, M.bleu6, -.3); lettres(B, M, C_, 4.4, hb - .72, 'MAIRIE', 0.84, -0.3)
    U.murs(B, M, M.pierre5, x0, x1, y0, y1, H); U.murs(B, M, M.pierre5, -ex, ex, ey, y0, H + 2.6); B.cub(M.pierre5, -ex, ex, y0, y0 + 2.4, H, H + 2.6, 'zZ')
    faces = ((A, 0, x0 * -1 - ex, 3), (A, W / 2 + ex, W, 3), (D, 0, D_, 4))
    for F, a, b, n in faces:
        [bf(B, M.beton_c, F, a - (.08 if a == 0 else 0), b + (.08 if b in (W, D_) else 0), z, z + .5, -.09, 0) for z in [.6 + .6 * k for k in range(7)]]; bf(B, M.beton_c, F, a, b, hb - .1, hb + .2, -.3, 0)
        for i in range(n):
            u = a + (b - a) * (i + .5) / n; bf(B, M.beton_c, F, u - .95, u + .95, .9, 4.0, -.16, 0); bf(B, M.vit_int if (i + n) % 3 == 0 else M.verre, F, u - .72, u + .72, 1.1, 3.75, -.2, 0); bf(B, M.blanc, F, u - .04, u + .04, 1.1, 3.75, -.24, 0); bf(B, M.blanc, F, u - .72, u + .72, 2.9, 2.98, -.24, 0)
            z = hb + .7; bf(B, M.beton_c, F, u - 1.0, u + 1.0, z - .15, z + 3.25, -.12, 0); bf(B, rng.choice((M.v_sombre, M.verre, M.v_store, M.verre)), F, u - .72, u + .72, z, z + 2.85, -.16, 0); bf(B, M.blanc, F, u - .04, u + .04, z, z + 2.85, -.2, 0); bf(B, M.blanc, F, u - .72, u + .72, z + 1.95, z + 2.03, -.2, 0); bf(B, M.beton_c, F, u - 1.15, u + 1.15, z + 3.25, z + 3.45, -.35, 0); bf(B, M.beton_c, F, u - 1.05, u + 1.05, z - .35, z - .15, -.3, 0)
    # avant-corps : porte, perron, trois hautes baies, balcon, horloge au fronton
    [bf(B, M.beton_c, C_, -.08, 2 * ex + .08, z, z + .5, -.09, 0) for z in [.6 + .6 * k for k in range(5)]]; u = ex; bf(B, M.beton_c, C_, u - 1.6, u + 1.6, 0, 3.7, -.2, 0); bf(B, M.lames5, C_, u - 1.1, u + 1.1, .45, 2.9, -.26, 0); bf(B, M.v_allumee, C_, u - 1.1, u + 1.1, 2.95, 3.45, -.26, 0); bf(B, M.noir, C_, u - .03, u + .03, .45, 2.9, -.3, 0); [bf(B, M.beton_c, C_, u - 2.6 + .3 * k, u + 2.6 - .3 * k, 0, .15 * (k + 1), -1.8 + .45 * k, 0) for k in range(3)]
    for s in (-2.8, 2.8): bf(B, M.beton_c, C_, u + s - .8, u + s + .8, 1.0, 3.6, -.16, 0); bf(B, M.verre, C_, u + s - .58, u + s + .58, 1.2, 3.4, -.2, 0); bf(B, M.blanc, C_, u + s - .03, u + s + .03, 1.2, 3.4, -.24, 0)
    z = hb + 1.35
    for s in (-2.7, 0, 2.7): bf(B, M.beton_c, C_, u + s - 1.0, u + s + 1.0, z - .1, z + 2.95, -.12, 0); bf(B, M.vit_int if s == 0 else M.verre, C_, u + s - .72, u + s + .72, z, z + 2.6, -.16, 0); bf(B, M.blanc, C_, u + s - .04, u + s + .04, z, z + 2.6, -.2, 0); bf(B, M.blanc, C_, u + s - .72, u + s + .72, z + 1.75, z + 1.83, -.2, 0); bf(B, M.beton_c, C_, u + s - 1.15, u + s + 1.15, z + 2.95, z + 3.15, -.3, 0)
    bf(B, M.beton_c, C_, .2, 8.6, hb + .85, hb + 1.05, -.5, 0); [bf(B, M.gris_f, C_, .3 + .23 * k, .34 + .23 * k, hb + 1.05, hb + 1.95, -.46, -.42) for k in range(37)]; bf(B, M.gris_f, C_, .25, 8.55, hb + 1.95, hb + 2.02, -.49, -.39); [bf(B, M.gris_f, C_, a, a + .06, hb + 1.05, hb + 2.0, -.46, 0) for a in (.25, 8.49)]
    W6.corniche(B, M.beton_c, x0, x1, y0, y1, H - .05, .5, .4); T0 = H + 2.6; W6.corniche(B, M.beton_c, -ex, ex, ey, y0 + 2.4, T0 - .05, .35, .35); B.qo(M.pierre5, [(-ex + .2, ey - .02, T0 + .3), (ex - .2, ey - .02, T0 + .3), (0, ey - .02, T0 + 3.4)], (0, -1, 0))
    U.pignon(B, M, M.pierre5, -ex, ex, ey, y0 + 5.2, T0 + .3, 3.3, 'y', M.ard5, faitage=False, deb=.3); horloge(B, M, C_, ex, T0 + 1.35, .95)
    T = W6.mansarde(B, M, x0 - .2, x1 + .2, y0 - .2, y1 + .2, H + .35, 2.6, 3.9); [W6.lucarne(B, M, A, v, H + .35, 2.6, 3.9) for v in (3.4, 6.2, W - 6.2, W - 3.4)]; [W6.lucarne(B, M, D, 3.6 + (D_ - 7.2) * i / 2, H + .35, 2.6, 3.9) for i in range(3)]
    # campanile
    cy = (y0 + y1) / 2 + .6; q = 1.5; B.cub(M.pierre5, -q, q, cy - q, cy + q, T, T + 2.2); W6.corniche(B, M.beton_c, -q, q, cy - q, cy + q, T + 2.2, .22, .24); [B.cub(M.pierre5, a, a + .5, b, b + .5, T + 2.44, T + 4.7) for a in (-1.35, .85) for b in (cy - 1.35, cy + .85)]; B.cyl(M.bronze6, 0, cy, T + 2.9, T + 3.9, .55, 20); B.barre(M.gris_f, (0, cy - 1.2, T + 4.2), (0, cy + 1.2, T + 4.2), .14); B.barre(M.gris_f, (0, cy, T + 3.9), (0, cy, T + 4.2), .1)
    W6.corniche(B, M.beton_c, -1.35, 1.35, cy - 1.35, cy + 1.35, T + 4.7, .28, .25); k, zt = 1.6, T + 4.95; som = (0, cy, zt + 4.0); [B.qo(M.ard5, [(-k * s1, cy - k * s2, zt), (-k * s3, cy - k * s4, zt), som], n) for s1, s2, s3, s4, n in ((1, 1, -1, 1, (0, -1, .4)), (-1, 1, -1, -1, (1, 0, .4)), (-1, -1, 1, -1, (0, 1, .4)), (1, -1, 1, 1, (-1, 0, .4)))]; B.cyl(M.zinc5, 0, cy, zt + 3.8, zt + 4.5, .09, 8)
    [L.cheminee(B, M, x, y1 - 2.6, T - .2, 1.7, 1.6, .7, 4, M.br_o) for x in (x0 + 3.6, x1 - 3.6)]
    # place
    U.sol_plat(B, M.pav6, -4.6, 4.6, -14.4, ey - 1.8, .012); [U.massif(B, M, rng, a, b, -13.4, -6.4, 0) for a, b in ((-13.6, -6.0), (6.0, 13.6))]; [U.arbre(B, M, x, y, h, h * .3, rng) for x, y, h in ((-11.6, -11.4, 5.4), (-8.0, -8.2, 4.8), (11.6, -11.4, 5.4), (8.0, -8.2, 4.8), (14.4, 3.4, 4.8), (14.4, 9.0, 4.8))]; [banc(B, M, x, y, 1) for x, y in ((-5.4, -12.4), (-5.4, -9.0), (5.4, -12.4), (5.4, -9.0))]
    [(B.cyl(M.gris_f, x, y, 0, 3.6, .07, 10), B.sphere(M.lampe, x, y, 3.85, .26, 12)) for x, y in ((-4.4, -14.0), (4.4, -14.0), (-4.4, -7.0), (4.4, -7.0))]


def toboggan(B, M, x, y, r):   # petite structure de jeu : plate-forme, toit, glissière
    q = Loc(B, x, y, r); [B.barre(M.bois_c, q.p(u, v, 0), q.p(u, v, 2.5), .12) for u in (0, 1.2) for v in (0, 1.2)]; q.box(M.lames5, 0, 1.2, 0, 1.2, 1.1, 1.2); q.profil(M.rouge6, [(-.15, 2.4), (1.35, 2.4), (.6, 3.0)], -.1, 1.3); B.plaque_haut(M.lam_j, M.lam_j, [q.p(1.2, .3, 1.22), q.p(1.2, .9, 1.22), q.p(3.2, .9, .2), q.p(3.2, .3, .2)], .06); [B.barre(M.lam_j, q.p(1.2, v, 1.4), q.p(3.2, v, .36), .09) for v in (.3, .9)]; [B.barre(M.galva, q.p(-.5 + .1 * k, 0.6 + s, .1 + .27 * k), q.p(-.5 + .1 * k, .6 - s, .1 + .27 * k), .05) for k in range(5) for s in (.3,)]


def maternelle(B, M, rng):   # école maternelle, une case : trois pignons de bois et d'enduit, grandes baies, cour de jeu souple
    U.terrain(B, M, 8, 8, M.sol_souple, 1.2); BO.enseigne(B, M, FY(-1.5, -4.2), .2, 5.8, 2.95, 4.45, M.bleu6, -.16); lettres(B, M, FY(-1.5, -4.2), 3.0, 3.2, 'ÉCOLE', 0.78, -0.16); x0, y0, y1, h = -7.0, .4, 6.9, 3.5; w = 4.5
    for i, m in enumerate((M.lames5, M.enduit_b, M.lames5)):
        a, b = x0 + w * i, x0 + w * (i + 1); yy = y0 if i != 1 else y0 + .5; U.murs(B, M, m, a, b, yy, y1, h, M.pierre5, .3); F = FY(yy, a); U.pignon(B, M, m, a, b, yy, y1, h, 2.1, 'y', M.toit6[i], faitage=False, deb=.22)
        c = (M.lam_o, M.lam_j, M.lam_b)[i]; bf(B, c, F, .55, w - .55, .35, 3.0, -.14, 0); n = 3; [bf(B, M.vit_int if (k + i) % 3 == 1 else M.verre, F, .7 + (w - 1.4) * k / n + .05, .7 + (w - 1.4) * (k + 1) / n - .05, .5, 2.85, -.18, 0) for k in range(n)]; U.cylh(B, c, F.p(w / 2, h + .75, .04), F.p(w / 2, h + .75, -.12), .55, 22); U.cylh(B, M.verre, F.p(w / 2, h + .75, 0), F.p(w / 2, h + .75, -.15), .42, 22)
    G = FX(x0 + 3 * w, y0); [(bf(B, M.lam_b, G, u - .1, u + 1.6, .8, 2.9, -.12, 0), bf(B, M.verre, G, u, u + 1.5, .9, 2.8, -.16, 0)) for u in (.8, 2.7, 4.6)]
    B.cub(M.beton_c, -4.4, 2.2, -1.5, .5, 2.7, 2.95); [B.cyl(M.bois_c, x, -1.2, 0, 2.7, .1, 10) for x in (-4.1, -1.1, 1.9)]
    [(B.cyl(c, x, y, .004, .014, r, 32)) for x, y, r, c in ((-4.4, -4.2, 1.5, M.lam_b), (3.0, -4.6, 1.9, M.lam_o), (-.6, -3.2, .9, M.lam_j))]; toboggan(B, M, 2.0, -5.2, 0); B.cub(M.bois5, -5.9, -3.1, -5.4, -3.2, 0, .3); B.cub(M.sable6, -5.7, -3.3, -5.2, -3.4, .3, .32); [B.cub(c, x, x + .3, y, y + .3, .32, .56) for x, y, c in ((-5.2, -4.8, M.rouge6), (-4.3, -4.0, M.lam_b))]; B.cyl(M.lam_o, -.6, -5.4, .0, .45, .32, 14)
    [U.cloture(B, M, p, q, 1.3, 1.3) for p, q in (((-7.0, -6.6), (-1.6, -6.6)), ((.2, -6.6), (6.8, -6.6)), ((6.8, -6.45), (6.8, .3)), ((-7.0, -6.45), (-7.0, .3)))]; U.arbre(B, M, 5.7, -1.6, 4.6, 1.3, rng); U.arbre(B, M, -6.0, -1.6, 4.2, 1.15, rng); [U.buisson(B, M, x, -6.1, .4, rng) for x in (4.4, 5.2, 6.1, -6.4)]


def creche(B, M, rng):   # crèche, une case : volume de bois à toiture plantée, hublots de couleur, terrasse sous voile d'ombrage
    U.terrain(B, M, 8, 8, M.sol_souple, 1.2); x0, x1, y0, y1, h = -7.0, 6.8, 1.0, 6.9, 4.3; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); BO.enseigne(B, M, FY(-4.0, 1.4), -.1, 5.5, 2.65, 4.2, M.bleu6, -.16); lettres(B, M, FY(-4.0, 1.4), 2.7, 2.92, 'CRÈCHE', 0.8, -0.16); U.murs(B, M, M.enduit_b, x0, x1, y0, y1, h, M.pierre5, .3)
    U.plat(B, M, M.enduit_b, x0, x1, y0, y1, h, .7, M.memb_c, M.t_gris); B.cub(M.gazon, x0 + .5, x1 - .5, y0 + .5, y1 - .5, h, h + .35); [W6.plante(B, M, rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0 + 1, y1 - 1), h + .3, rng) for _ in range(9)]; U.lanterneaux(B, M, x0 + 2, x1 - 2, y0 + 2, y1 - 2, h + .3, 2, 1, 1.4, 1.2)
    # salle d'éveil de bois, en avant à droite
    bx0, by0, hb = 1.4, -4.0, 3.9; U.murs(B, M, M.lames5, bx0, x1, by0, y0, hb, M.pierre5, .3); U.plat(B, M, M.lames5, bx0, x1, by0, y0, hb, .4, M.memb_c, M.t_gris); U.solaire(B, M, bx0 + .5, x1 - .5, by0 + .6, y0 - .6, hb, 1.8); P, Q = FY(by0, bx0), FX(x1, by0); U.porte(B, M, P, 4.3, 1.1, 2.2, M.lam_o, False); U.bandeau_fen(B, M, P, .5, 3.2, .7, 2.3, rng, 1.3)
    def hublot(F, u, z, r, c): U.cylh(B, c, F.p(u, z, .04), F.p(u, z, -.16), r + .14, 26); U.cylh(B, M.verre if r > .5 else M.vit_int, F.p(u, z, 0), F.p(u, z, -.19), r, 26)
    [hublot(Q, u, z, r, c) for u, z, r, c in ((1.2, 1.9, .75, M.lam_o), (3.1, 2.4, .5, M.lam_j), (4.4, 1.5, .42, M.lam_b))]; [hublot(D, u, z, r, c) for u, z, r, c in ((1.6, 2.0, .7, M.lam_b), (3.6, 2.5, .5, M.lam_o), (4.9, 1.6, .45, M.lam_j))]
    [(bf(B, c, A, u - .12, u + 2.32, .3, 3.1, -.12, 0), [bf(B, M.vit_int if k == j % 2 else M.verre, A, u + 1.1 * k + .05, u + 1.1 * (k + 1) - .05, .42, 2.95, -.16, 0) for k in range(2)]) for j, (u, c) in enumerate(((.6, M.lam_o), (3.4, M.lam_b), (6.0, M.lam_j)))]
    # terrasse, voile, jeux
    B.cub(M.lames5, x0 + .1, bx0 - .3, -1.8, y0, 0, .16); V4 = [(-6.6, .8, 3.3), (-.2, .6, 3.0), (-.6, -3.4, 2.5), (-6.4, -3.0, 3.0)]; B.plaque_haut(M.voile6, M.voile6, V4, .04) if False else (B.qo(M.voile6, V4, (0, 0, 1)), B.qo(M.voile6, [(a, b, c - .03) for a, b, c in V4], (0, 0, -1))); [B.barre(M.galva, (a, b, 0), (a, b, c + .2), .1) for a, b, c in V4[2:]]
    B.cub(M.bois5, -6.4, -4.0, -6.0, -4.2, 0, .28); B.cub(M.sable6, -6.2, -4.2, -5.8, -4.4, .28, .3); [B.cyl(c, x, y, .004, .014, r, 32) for x, y, r, c in ((-1.6, -4.9, 1.2, M.lam_o), (-3.0, -3.2, .7, M.lam_j))]; toboggan(B, M, -2.4, -5.6, 0)
    [U.cloture(B, M, p, q, 1.2, 1.3) for p, q in (((-7.0, -6.6), (1.2, -6.6)), ((-7.0, -6.45), (-7.0, .9)), ((1.2, -6.45), (1.2, -4.1)))]; U.massif(B, M, rng, 2.0, 4.6, -6.4, -5.0, 0); U.arbre(B, M, -6.2, -2.2, 4.0, 1.1, rng) if False else None; U.massif(B, M, rng, 6.0, 6.8, -6.4, -5.0, 0)


LOTS = {'hopital': (3, 3, hopital, 412), 'lycee': (3, 2, lycee, 412), 'college': (2, 2, college, 470), 'mairie': (2, 2, mairie, 470), 'maternelle': (1, 1, maternelle, 560), 'creche': (1, 1, creche, 560)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/pub'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat7():
        M = W6.plus(base()); M.vitre = S('vitre6', (.55, .66, .70), .06, alpha=.20, bevel=0); M.led = S('led6', (1, .93, .80), .5, emission=((1.0, .88, .70), 5.0), bevel=0); M.creme = S('creme6', (.70, .64, .52), .85, bevel=0); M.parq = L.mat_lames('parq6', (.46, .31, .18), (.40, .26, .15), .18); M.bois_c = S('boisc6', (.52, .37, .22), .6)
        M.enduit_b = L.mat_enduit('endb7', (.71, .69, .64), (.66, .64, .59), rug=.85, salete=.14); M.lam_v = S('lamv7', (.13, .27, .22), .55, bevel=0); M.lam_o = S('lamo7', (.50, .30, .11), .55, bevel=0); M.lam_c = S('lamc7', (.60, .57, .50), .55, bevel=0); M.tis_b = S('tisb7', (.09, .19, .34), .8, bevel=0)
        M.rouge6 = S('rou7', (.50, .045, .035), .5, bevel=0); M.jaune6 = S('jau7', (.74, .60, .06), .5, bevel=0); M.gyro = S('gyr7', (.04, .16, .60), .3, emission=((.05, .25, 1.0), 1.2), bevel=0); M.bleu6 = S('ble7', (.02, .10, .36), .5, bevel=0); M.helip = S('hel7', (.17, .24, .22), .85, bevel=0)
        M.lam_j = S('lamj7', (.68, .44, .07), .55, bevel=0); M.lam_b = S('lamb7', (.09, .24, .42), .55, bevel=0); M.enr_cour = U.mat_sol('enrc7', (.24, .235, .225), .4, .7); M.sol_sp = U.mat_sol('spo7', (.13, .21, .27), .25, .4); M.sol_souple = U.mat_sol('sou7', (.42, .33, .22), .25, .5); M.sable6 = S('sab7', (.62, .52, .34), .95, bevel=0); M.pav6 = C.mat_pavage('pav7', (.46, .43, .38), (.40, .37, .33), (.27, .25, .23), dalle=(.8, .8), joint_taille=.03)
        M.bronze6 = C.mat_metal('bro7', (.24, .15, .06), .5, bruit=.3); M.voile6 = S('voi7', (.74, .66, .50), .8, bevel=0); M.toit6 = [L.mat_zinc_joint('zi7%d' % k, c, .6) for k, c in enumerate(((.30, .32, .335), (.36, .37, .37), (.30, .32, .335)))]; return M
    U.matieres = mat7
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
