"""Énergie, génération v6 : centrale à charbon 3×3 (48 × 48 m), Europe de l'Ouest.
Usage : python3 blender_energie_v6.py [--samples 32] --out DIR   ->  u5_charbonnage.png / .json"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_mines_v6 as MI
import blender_iso_commun as C
from mathutils import Vector as V
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f


def aero(B, M, cx, cy, R, H):   # tour de refroidissement : coque de béton en hyperbole sur poteaux croisés, bassin au pied
    f = lambda z: 5.2 * math.sqrt(1 + ((z - .75 * H) / (.546 * H)) ** 2) * R / 8.86; N = 40
    for i in range(N):
        t0, t1 = 6.2832 * i / N, 6.2832 * (i + .5) / N; r = f(0)
        for t in (t1, 2 * t0 - t1): B.barre(M.beton, (cx + r * math.cos(t0), cy + r * math.sin(t0), 0), (cx + f(2.4) * math.cos(t), cy + f(2.4) * math.sin(t), 2.4), .24)
    B.cyl(M.eau, cx, cy, 0, .25, f(0) + .4, 44); B.lathe(M.beton_t, cx, cy, [(f(z), z) for z in [2.3 + (H - 2.3) * k / 18 for k in range(19)]], 60, closed=False)
    B.lathe(M.beton_t, cx, cy, [(f(H) + .25, H - .5), (f(H) + .25, H), (f(H) - .35, H), (f(H) - .6, H - 5)], 60, closed=False); B.cyl(M.noir, cx, cy, H - 5.2, H - 5, f(H - 5) - .2, 44); B.fum.append((cx, cy, H, f(H) * .8))


def benne_levee(B, M, x, y, r, m, cab, ch, a=36, l=7.4):   # semi-remorque qui vide sa benne : l'arrière est en (x, y), l'avant vers r
    q = Loc(B, x, y, r); t = math.radians(a); R = lambda u, z: (u * math.cos(t) - z * math.sin(t) + .3, 1.15 + u * math.sin(t) + z * math.cos(t))
    q.box(M.gris_f, .2, l + 2.4, -.5, .5, .75, 1.05); q.profil(m, [R(0, 0), R(l, 0), R(l, 1.75), R(.5, 1.75)], -1.24, 1.24); q.profil(ch, [R(.35, 1.2), R(l * .55, 1.2), R(l * .5, 1.86), R(.35, 1.62)], -1.1, 1.1)
    for k in range(8): u = .7 + k * (l - 1.1) / 7; q.profil(m, [R(u - .06, .05), R(u + .06, .05), R(u + .06, 1.7), R(u - .06, 1.7)], -1.31, 1.31)
    e = R(l * .72, 0); [B.barre(M.galva, q.p(l * .62, s, 1.1), q.p(e[0], s, e[1]), .2) for s in (-.3, .3)]
    q.profil(cab, [(l + .7, .75), (l + 2.75, .55), (l + 2.8, 1.7), (l + 2.55, 2.9), (l + 1.9, 3.15), (l + .7, 3.35)], -1.2, 1.2); q.profil(M.v_sombre, [(l + 2.82, 1.78), (l + 2.6, 2.72), (l + 2.5, 2.72), (l + 2.7, 1.78)], -1.05, 1.05); q.box(M.v_sombre, l + 1.55, l + 2.35, -1.22, 1.22, 1.75, 2.55); q.box(M.noir, l + 2.62, l + 2.86, -1.2, 1.2, .5, .95)
    [q.roue(M.noir, u, v, .5, .34, M.galva) for u in (.9, 2.15, l + .55, l + 2.05) for v in (-.98, .98)]


def galerie(B, M, p0, p1, pieds=(.3, .62, .92)):   # galerie couverte du convoyeur : caisson de tôle, fenêtres, béquilles en treillis
    p0, p1 = V(p0), V(p1); d = p1 - p0; n = V((-d.y, d.x, 0)).normalized() * 1.15; u = V((0, 0, 2.1))
    for s in (-1, 1): B.qo(M.t_gris, [p0 + n * s, p1 + n * s, p1 + n * s + u, p0 + n * s + u], n * s); B.barre(M.acier, p0 + n * s * 1.03, p1 + n * s * 1.03, .22); B.barre(M.acier, p0 + n * s * 1.03 + u, p1 + n * s * 1.03 + u, .16)
    B.qo(M.gris_f, [p0 - n, p1 - n, p1 + n, p0 + n], (0, 0, -1)); B.plaque_haut(M.toit, M.gris_f, [tuple(p0 - n * 1.12 + u), tuple(p1 - n * 1.12 + u), tuple(p1 + n * 1.12 + u), tuple(p0 + n * 1.12 + u)], .12); B.qo(M.noir, [p0 - n * .9, p0 + n * .9, p0 + n * .9 + u * .9, p0 - n * .9 + u * .9], -d)
    k = round(d.length / 2.2)
    for i in range(k):
        a, b = p0 + d * ((i + .28) / k), p0 + d * ((i + .72) / k)
        for s in (-1, 1): B.qo(M.v_shed, [a + n * s * 1.02 + u * .48, b + n * s * 1.02 + u * .48, b + n * s * 1.02 + u * .8, a + n * s * 1.02 + u * .8], n * s)
    for t in pieds:
        c = p0 + d * t; w = d.normalized() * .55; w.z = 0
        for s in (-1, 1):
            for o in (-1, 1): B.barre(M.acier, c + n * s * .9 + w * o, V((c.x, c.y, 0)) + n * s * 1.35 + w * o, .2)
        k = max(1, round(c.z / 2.6))
        for i in range(k): z0, z1 = c.z * i / k, c.z * (i + 1) / k; g = lambda s, z: V((c.x, c.y, z)) + n * s * (1.35 - .45 * z / c.z) - w; B.barre(M.acier, g(-1, z0), g(1, z1), .1); B.barre(M.acier, g(1, z0), g(-1, z1), .1); B.barre(M.acier, g(-1, z1), g(1, z1), .1)


def charbonnage(B, M, rng):   # centrale à charbon : parc à charbon, galerie, chaufferie, salle des turbines, filtre, cheminée, tour de refroidissement, départ de ligne
    a = 24.0; ch = MI.m_(M, 'houille', (.0065, .0065, .0078), .35); sol = MI.m_(M, 'poussier', (.060, .058, .056), .7)
    U.terrain(B, M, a, a, M.dalle, .9); U.sol_plat(B, M.enrobe, -23.0, 23.0, -22.9, -16.8, .01); U.entree(B, M, a, a, 6.0, 12.0, .9); U.sol_plat(B, sol, -22.8, 2.4, -18.4, -5.2, .014)
    aero(B, M, -12.6, 12.0, 9.6, 27.0)
    # parc à charbon : trois tas qui se recouvrent, murets de béton au fond et à gauche
    from blender_mines_v7 import tas   # cônes d'éboulis fins et lissés (les anciens montraient leurs facettes en damier)
    tas(B, ch, -14.8, -11.6, 7.0, 7.0, 5); tas(B, ch, -8.4, -11.6, 5.4, 5.0, 9); tas(B, ch, -18.9, -13.2, 3.9, 3.8, 3); tas(B, ch, -4.6, -14.4, 2.5, 1.5, 2)
    [B.cub(M.beton, -23.0 + i * 2.05, -21.0 + i * 2.05, -4.9, -4.5, 0, 2.2) for i in range(7)]; [B.cub(M.beton, -23.0, -22.6, -17.0 + i * 2.05, -15.0 + i * 2.05, 0, 2.2) for i in range(6)]
    benne_levee(B, M, -4.6, -14.6, 0, M.t_gris, M.caisses[4], ch); MI.chargeuse(B, M, -1.4, -9.2, 2, None, ch)
    # reprise du charbon : trémie enterrée au pied du tas, puis la galerie monte aux soutes
    B.frustum(M.acier_e, -7.6, -5.6, .2, 2.6, .9, 2.0, 4, rot=.785, smooth=False); [B.cub(M.jaune, x - .1, x + .1, y - .1, y + .1, 0, 2.6) for x in (-9.0, -6.2) for y in (-7.0, -4.2)]; MI.tas(B, ch, -7.6, -5.6, 1.3, .1, 4, 20, 3) if False else B.cub(ch, -8.8, -6.4, -6.8, -4.4, 2.35, 2.62)
    galerie(B, M, (-9.4, -2.6, .7), (6.0, -2.6, 12.6), (.36, .62, .86)); B.cub(M.t_gris, -10.2, -7.4, -4.2, -1.0, 0, 3.6); B.plaque_haut(M.toit, M.gris_f, [(-10.4, -4.4, 3.6), (-7.2, -4.4, 3.6), (-7.2, -.8, 3.9), (-10.4, -.8, 3.9)], .12)
    # chaufferie : haut volume bardé, soutes à charbon devant, ossature et passerelles apparentes
    x0, x1, y0, y1, h = 4.4, 16.4, 4.6, 16.6, 27.0; U.murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.6); U.plat(B, M, M.t_clair, x0, x1, y0, y1, h, .8, None, M.t_anth); F, G = FY(y0, x0), FX(x1, y0)
    for f, w in ((F, x1 - x0), (G, y1 - y0)):
        bf(B, M.t_bleu, f, 0, w, 20.4, 25.6, -.08, 0); [bf(B, M.t_bleu, f, w * k / 4 - .22, w * k / 4 + .22, 1.6, 20.4, -.14, 0) for k in range(5)]
    for k in range(4): U.bandeau_fen(B, M, G, .7 + 2.9 * k, 2.9 + 2.9 * k, 12.6, 18.8, rng, 1.1, M.v_shed); U.bandeau_fen(B, M, G, .7 + 2.9 * k, 2.9 + 2.9 * k, 4.0, 10.4, rng, 1.1, M.v_shed)
    U.cta(B, M, 7.4, 13.6, h, 3.2, 1.8, 1.6); U.lanterneaux(B, M, 6.0, 15.0, 6.2, 10.6, h, 3, 2, 2.0, 1.1); [U.tourelles(B, M, 11.6, 13.6, h, 3, 1.5)]
    bx0, bx1, by0, by1, bh = 4.4, 16.4, -3.9, 4.6, 16.4; U.murs(B, M, M.t_gris, bx0, bx1, by0, by1, bh, M.beton, 1.6); U.plat(B, M, M.t_gris, bx0, bx1, by0, by1, bh, .6, None, M.t_anth); P, Q = FY(by0, bx0), FX(bx1, by0)
    bf(B, M.t_bleu, P, 0, 12, 12.8, 14.2, -.08, 0); bf(B, M.t_bleu, Q, 0, 8.5, 12.8, 14.2, -.08, 0); U.bandeau_fen(B, M, P, .8, 11.2, 9.0, 11.2, rng, 1.4, M.v_shed); U.rideau(B, M, P, 1.4, 5.0, 5.2, M.t_gris, .02); U.porte(B, M, P, 8.6, 2.0, 2.3, M.t_anth)
    for z in (5.0, 9.4, 14.6): U.garde(B, M.jaune, 16.4, 17.6, -3.6, 4.4, z, 1.0, True)
    U.echelle(B, M.acier, 17.4, -3.8, .3, 15.4, False); [B.barre(M.acier, (17.5, y, 0), (17.5, y, 14.6), .18) for y in (-3.4, .4, 4.2)]
    # filtre à fumées et cheminée
    B.cub(M.t_clair, 17.4, 22.6, 6.0, 12.6, 5.0, 12.6); [B.cub(M.t_bleu, 17.34, 22.66, 5.94, 12.66, z, z + .7, 'zZ') for z in (11.2,)]; [B.barre(M.acier, (x, y, 0), (x, y, 5.0), .3) for x in (17.7, 20.0, 22.3) for y in (6.3, 9.3, 12.3)]; [B.frustum(M.t_gris, 18.7 + 2.6 * i, 7.6 + 3.2 * j, 2.4, 5.0, .3, 1.75, 4, rot=.785, smooth=False) for i in range(2) for j in range(2)]
    U.garde(B, M.jaune, 17.4, 22.6, 6.0, 12.6, 12.62, 1.0, False); U.conduite(B, M.t_gris, [(16.4, 14.2, 15.0), (18.6, 14.2, 15.0), (19.6, 12.4, 11.0)], .9); U.conduite(B, M.t_gris, [(20.0, 12.6, 9.0), (20.0, 18.6, 9.0)], 1.0)
    x, y, H = 19.8, 19.2, 46.0; B.frustum(M.beton_t, x, y, 0, H - 9, 2.2, 1.62, 32); [B.frustum(m, x, y, H - 9 + 3 * k, H - 6 + 3 * k, 1.62 - .05 * k, 1.57 - .05 * k, 32) for k, m in enumerate((M.rouge, M.blanc, M.rouge))]; B.cyl(M.noir, x, y, H, H + .06, 1.3, 28); [B.cyl(M.gris_f, x, y, z, z + .16, 2.27 - .0157 * z, 32) for z in (12, 24, 36)]; B.fum.append((x, y, H, 1.3))
    # salle des turbines, devant à droite, puis transformateurs et départ de ligne
    U.murs(B, M, M.t_bleu, -3.2, 4.4, 1.6, 16.6, 9.6, M.beton, 1.2); U.plat(B, M, M.t_bleu, -3.2, 4.4, 1.6, 16.6, 9.6, .5, None, M.t_anth); U.bandeau_fen(B, M, FY(1.6, -3.2), .8, 6.8, 5.6, 7.8, rng, 1.4, M.v_shed); U.rideau(B, M, FY(1.6, -3.2), 2.0, 5.0, 4.4, M.t_gris, .02)
    for i in range(3):
        X = 9.2 + 4.6 * i; B.cub(M.gravier, X - 1.9, X + 1.9, -10.9, -7.4, 0, .14); B.cub(M.t_vert, X - 1.2, X + 1.2, -10.0, -8.2, .3, 2.7); [B.cub(M.gris_f, X - 1.15 + .4 * k, X - .95 + .4 * k, -10.45, -10.0, .6, 2.4) for k in range(6)]
        [(B.cyl(M.br_b, X + s, -9.1, 2.7, 4.0, .15, 10), B.cyl(M.br_b, X + s, -9.1, 3.0, 3.1, .27, 10), B.cyl(M.br_b, X + s, -9.1, 3.4, 3.5, .27, 10), B.barre(M.noir, (X + s, -9.1, 4.0), (X + s, -12.6, 8.0), .07)) for s in (-.8, 0, .8)]
        if i < 2: B.cub(M.beton, X + 2.1, X + 2.45, -11.0, -7.2, 0, 3.6)
    for X in (7.0, 13.8, 20.6): B.barre(M.galva, (X, -12.6, 0), (X, -12.6, 9.4), .3); B.barre(M.galva, (X, -11.6, 0), (X, -12.6, 8.4), .16)
    for z in (8.3, 9.0): B.barre(M.galva, (7.0, -12.6, z), (20.6, -12.6, z), .16)
    k = 14; [B.barre(M.galva, (7 + 13.6 * i / k, -12.6, 8.3 if i % 2 else 9.0), (7 + 13.6 * (i + 1) / k, -12.6, 9.0 if i % 2 else 8.3), .09) for i in range(k)]; [B.barre(M.br_b, (9.2 + 4.6 * i + s, -12.6, 8.3), (9.2 + 4.6 * i + s, -12.6, 7.5), .16) for i in range(3) for s in (-.8, 0, .8)]
    U.cloture(B, M, (5.6, -13.6), (22.4, -13.6), 2.2); U.cloture(B, M, (22.43, -13.45), (22.43, 4.4), 2.2); U.cloture(B, M, (5.6, -13.6), (5.6, -6.4), 2.2)
    U.cloture(B, M, (-23.0, -22.9), (5.4, -22.9), 2.1); U.cloture(B, M, (12.6, -22.9), (22.9, -22.9), 2.1); U.places(B, M, rng, 13.6, -22.4, 3, 1, .8); [U.arbre(B, M, x, -21.6, 4.6, 1.3, rng) for x in (-20.5, -16, -11.5, -7, -2.5, 2)]; U.massif(B, M, rng, -22.4, 4.6, -22.5, -20.6, 0)


LOTS = {'charbonnage': (3, 3, charbonnage, 412)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/ene'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat8():
        M = W6.plus(base()); M.acier_e = C.mat_metal('acie8', (.16, .17, .18), .55, bruit=.3); M.gravier = MI.m_(M, 'ballast', (.36, .35, .33), .3, 1.4); return M
    U.matieres = mat8; U.rendre('charbonnage', a.ppc, a.samples, a.out)
