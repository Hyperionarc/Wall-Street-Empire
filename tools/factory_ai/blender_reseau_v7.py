"""Réseau électrique et marché de quartier, génération v7 (une case = 16 m) : même caméra, même lumière et mêmes matières que les lots v5/v6.
Usage : python3 blender_reseau_v7.py [--id pylone7,pylone7_y,pylone7_a,pylone7_b,poste7,marche7] [--ppc 560] [--samples 30] --out DIR   ->  u5_<id>.png / .json
pylone7 : ligne le long de l'axe X du jeu (bras sur Y) ; pylone7_y : ligne le long de Y (bras sur X) ; pylone7_a et pylone7_b : angles et diagonales (bras à l'horizontale ou à la verticale de l'écran).
Le JSON des pylônes donne « accroches » : bas des chaînes d'isolateurs et câble de garde, en pixels de l'image."""
import argparse, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_mines_v6 as MI
import blender_vegetation_v6 as VG
import blender_bat_lib as L
import blender_iso_commun as C
from blender_iso_commun import _n, _lk
from mathutils import Vector as V
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f


# ------------------------------------------------------------------------------------------------ matières et petites pièces
def mat_pre(): return C.mat_gazon('pre7', (.095, .148, .036), (.152, .212, .058))   # herbe du pied de pylône ; son bord est fondu dans le terrain du jeu par finir_pylone


def anneaux(B, m, p0, p1, prof, seg=12):   # pièce de révolution autour d'un axe quelconque ; prof = [(rayon, part de la longueur)]
    p0, p1 = V(p0), V(p1); d = p1 - p0; n = d.normalized(); a = n.orthogonal().normalized(); b = n.cross(a)
    B.loft(m, [[p0 + d * t + a * r * math.cos(6.2832 * i / seg) + b * r * math.sin(6.2832 * i / seg) for i in range(seg)] for r, t in prof])


def isolateur(B, m, p0, p1, r=.15, n=8, ame=.45, met=None, seg=12):   # isolateur à jupes (porcelaine, verre) entre deux ferrures
    prof = []
    for i in range(n): t = i / n; prof += [(r * ame, t), (r, t + .30 / n), (r * .96, t + .52 / n), (r * ame, t + .74 / n)]
    anneaux(B, m, p0, p1, prof + [(r * ame, 1)], seg)
    if met: d = (V(p1) - V(p0)).normalized(); U.cylh(B, met, V(p0) - d * .10, V(p0) + d * .03, r * .7, 10); U.cylh(B, met, V(p1) - d * .03, V(p1) + d * .10, r * .7, 10)


def fil(B, m, p0, p1, f=.2, e=.045, n=8):   # conducteur avec sa flèche
    p0, p1 = V(p0), V(p1); P = [p0.lerp(p1, i / n) - V((0, 0, 4 * f * (i / n) * (1 - i / n))) for i in range(n + 1)]; [B.barre(m, a, b, e) for a, b in zip(P, P[1:])]


def touffe(B, ms, x, y, h, rng, n=9, r=.22):   # herbe haute : lames fines penchées
    for _ in range(n):
        a = rng.uniform(0, 6.283); d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * rng.uniform(.018, .034); p = V((x, y, 0)) + d * rng.uniform(0, r); q = h * rng.uniform(.6, 1.1); o = d * q * rng.uniform(.12, .5)
        B.qo(rng.choice(ms), [p - w, p + w, p + w * .7 + o * .45 + V((0, 0, q * .62)), p + o + V((0, 0, q)), p - w * .7 + o * .45 + V((0, 0, q * .62))], d * .4 + V((.3, -.6, .5)))


# ------------------------------------------------------------------------------------------------ pylône
SOL = [True]   # à False : rendu sans le sol, pour connaître la part de l'image couverte par l'ouvrage


def pylone(ang):   # pylône « Danube » 90 kV à deux circuits : fût en treillis, deux consoles inégales, trois phases par côté, câble de garde en tête
    def f(B, M, rng):
        ca, sa = math.cos(ang), math.sin(ang); P = lambda u, v, z: V((u * ca - v * sa, u * sa + v * ca, z)); G, H = M.galva7, 29.0; zt = 24.6
        w = lambda z: 2.35 + (.72 - 2.35) * z / 17.0 if z < 17 else .72 + (.50 - .72) * (z - 17) / (zt - 17) if z <= zt else .50 * (H - z) / (H - zt) + .03
        N = [.35, 5.0, 8.7, 11.8, 14.5, 17.0, 18.7, 20.5, 22.5, zt]; K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; c = lambda k, z: P(K[k % 4][0] * w(z), K[k % 4][1] * w(z), z)
        if SOL[0]: B.qo(M.pre7, [(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)], (0, 0, 1))
        for k in range(4):
            q = c(k, 0); B.frustum(M.beton, q.x, q.y, -.05, .30, .62, .56, 20); B.frustum(M.beton_c, q.x, q.y, .30, .42, .34, .30, 16)   # massifs de béton
            B.barre(G, c(k, .35), c(k, 17), .235); B.barre(G, c(k, 17), c(k, zt), .185); B.barre(G, c(k, zt), P(0, 0, H), .13)
            for i, (a, b) in enumerate(zip(N, N[1:])):
                e = .115 if i < 2 else .095 if i < 5 else .08; m0, m1 = c(k, a), c(k + 1, b); n0, n1 = c(k + 1, a), c(k, b)
                B.barre(G, m0, m1, e); B.barre(G, n0, n1, e)
                if i in (0, 1, 4, 6, 8): B.barre(G, c(k, b), c(k + 1, b), e)
                if i < 3:   # barres secondaires : elles tiennent les diagonales et les membrures
                    t = w(a) / (w(a) + w(b)); x = m0.lerp(m1, t); zx = x.z
                    for kk, a0 in ((k, m0), (k + 1, n0)): h = (a0 + x) / 2; B.barre(G, h, c(kk, h.z), .06); B.barre(G, h, c(kk, zx), .06)
                    if i == 0: B.barre(G, (m0 + x) / 2, (n0 + x) / 2, .06)
            for z in (zt + 1.5, zt + 2.9): B.barre(G, c(k, z), c(k + 1, z), .055)
            B.barre(G, c(k, zt), c(k + 1, zt + 1.5), .055); B.barre(G, c(k + 1, zt + 1.5), c(k, zt + 2.9), .055)
        for z in (5.0, 17.0, 20.5): B.barre(G, c(0, z), c(2, z), .07); B.barre(G, c(1, z), c(3, z), .07)   # entretoises horizontales
        A = []
        def console(z, l, h, at):   # console triangulaire en treillis : deux membrures basses, deux tirants, triangulation
            for s in (-1, 1):
                tip = P(0, s * l, z + .06); n = max(3, round((l - w(z)) / 1.15))
                bas = [P(d * w(z), s * w(z), z) for d in (-1, 1)]; ht = [P(d * w(z + h), s * w(z + h), z + h) for d in (-1, 1)]
                for j in (0, 1): B.barre(G, bas[j], tip, .135); B.barre(G, ht[j], tip, .12)
                for i in range(n):
                    t0, t1 = i / n, (i + 1) / n; b0 = [q.lerp(tip, t0) for q in bas]; b1 = [q.lerp(tip, t1) for q in bas]; h0 = [q.lerp(tip, t0) for q in ht]; h1 = [q.lerp(tip, t1) for q in ht]
                    B.barre(G, b0[i % 2], b1[1 - i % 2], .06)
                    if i: B.barre(G, b0[0], b0[1], .06); [B.barre(G, b0[j], h0[j], .06) for j in (0, 1)]
                    if i < n - 1: [B.barre(G, h0[j], b1[j], .06) for j in (0, 1)]
                for y in at:   # chaînes de suspension en verre, pince et conducteur au ras de la pince
                    p = P(0, s * y, z); B.barre(G, P(-.5 * (1 - (y - w(z)) / (l - w(z))) - .06, s * y, z), P(.5 * (1 - (y - w(z)) / (l - w(z))) + .06, s * y, z), .10); B.barre(M.gris_f, p, p - V((0, 0, .32)), .07); isolateur(B, M.verre7, p - V((0, 0, .32)), p - V((0, 0, 1.75)), .150, 9, .42)
                    q = p - V((0, 0, 1.96)); B.barre(M.gris_f, p - V((0, 0, 1.72)), q, .08); B.barre(M.gris_f, q - P(.32, 0, 0), q + P(.32, 0, 0), .11); A.append((q.x, q.y, q.z, 0))
        console(17.0, 6.5, 1.7, (3.45, 6.35)); console(20.5, 4.75, 2.0, (4.6,)); q = P(0, 0, H); B.barre(M.gris_f, q - V((0, 0, .15)), q + V((0, 0, .22)), .12); A.append((q.x, q.y, q.z + .2, 0)); B.fum = A
        i0 = max(range(4), key=lambda k: c(k, 0).x - c(k, 0).y)   # pied le plus proche de la vue
        for j in (i0 - 1, i0):   # plaque triangulaire jaune de danger, sur les deux faces visibles
            a, b = c(j, 3.05), c(j + 1, 3.05); m = (a + b) / 2; o = V((m.x, m.y, 0)).normalized() * .17; d = (b - a).normalized(); B.barre(G, a, b, .06); B.qo(M.jaune, [m + o - d * .42 - V((0, 0, .32)), m + o + d * .42 - V((0, 0, .32)), m + o + V((0, 0, .42))], o); B.qo(M.noir, [m + o * 1.2 - d * .10 - V((0, 0, .2)), m + o * 1.2 + d * .12 - V((0, 0, .02)), m + o * 1.2 + V((0, 0, .22)), m + o * 1.2 - d * .03 - V((0, 0, .02))], o)
        hh = M.herbes7   # la faucheuse passe autour : herbe haute seulement entre les pieds et contre les massifs
        for _ in range(620):
            x, y = rng.uniform(-2.7, 2.7), rng.uniform(-2.7, 2.7); q = P(x, y, 0); r = max(abs(x), abs(y))
            if rng.random() < (1 if r < 2.3 else .45): touffe(B, hh, q.x, q.y, rng.uniform(.28, .62), rng, 7, .2)
        for k in range(4):
            q = c(k, 0); [touffe(B, hh, q.x + rr * math.cos(t), q.y + rr * math.sin(t), rng.uniform(.3, .6), rng, 7, .16) for rr, t in [(rng.uniform(.62, 1.05), rng.uniform(0, 6.283)) for _ in range(34)]]
        for _ in range(420):   # herbe rase au-delà
            x, y = rng.uniform(-5.6, 5.6), rng.uniform(-5.6, 5.6)
            if (abs(x) ** 3 + abs(y) ** 3) ** (1 / 3) < 5.0: touffe(B, hh, x, y, rng.uniform(.10, .2), rng, 5, .2)
    return f


# ------------------------------------------------------------------------------------------------ poste de transformation
def transfo(B, M, x, y):   # transformateur de puissance : cuve raidie, radiateurs à ailettes et ventilateurs, conservateur, bornes haute et moyenne tension ; renvoie les têtes des bornes
    g, d = M.gris7, M.gris7b; B.cub(M.beton, x - 2.25, x + 2.25, y - 1.95, y + 1.75, 0, .24); B.cub(M.gravier, x - 2.05, x + 2.05, y - 1.75, y + 1.55, .2, .26); [B.cub(M.acier, x - 1.9, x + 1.9, y + v - .09, y + v + .09, .24, .46) for v in (-.6, .6)]
    B.cub(g, x - 1.35, x + 1.35, y - .85, y + .85, .46, 2.75); B.cub(d, x - 1.45, x + 1.45, y - .95, y + .95, 2.62, 2.80)
    [B.cub(d, x + u - .05, x + u + .05, y - .93, y + .93, .5, 2.62) for u in (-1.2, -.4, .4, 1.2)]; [B.cub(d, x - 1.43, x + 1.43, y + v - .05, y + v + .05, .5, 2.62) for v in (-.6, 0, .6)]
    for s, n in ((-1, 9), (1, 9)):   # radiateurs sur les deux petits côtés : panneaux parallèles, collecteurs haut et bas
        a = x + s * 1.45; [B.cub(g, min(a, a + s * .62), max(a, a + s * .62), y - .82 + .195 * i, y - .82 + .195 * i + .075, .72, 2.5) for i in range(n)]; [U.cylh(B, d, (a + s * .30, y - .9, z), (a + s * .30, y + .9, z), .10, 10) for z in (.86, 2.36)]; [B.barre(d, (a - s * .1, y, z), (a + s * .3, y, z), .14) for z in (.86, 2.36)]
    for i in range(4):   # radiateur de façade
        a = x - 1.02 + .55 * i; [B.cub(g, a + .12 * j, a + .12 * j + .05, y - 1.50, y - .95, .78, 2.35) for j in range(4)]
    U.cylh(B, d, (x - 1.1, y - 1.22, 2.22), (x + 1.1, y - 1.22, 2.22), .08, 10); U.cylh(B, d, (x - 1.1, y - 1.22, .92), (x + 1.1, y - 1.22, .92), .08, 10)
    U.cylh(B, g, (x - 1.1, y - .55, 3.62), (x + .75, y - .55, 3.62), .34, 18, .10); [B.barre(d, (x + u, y - .55, 2.8), (x + u, y - .55, 3.34), .12) for u in (-.8, .45)]; U.conduite(B, d, [(x + .95, y - .55, 3.45), (x + 1.12, y - .55, 3.2), (x + 1.12, y - .3, 2.8)], .06)   # conservateur d'huile et son tuyau
    T = []
    for i in range(3):
        u = x - .95 + .95 * i; a, b = V((u, y + .35, 2.8)), V((u + (i - 1) * .16, y + .62, 4.65)); d_ = b - a; U.cylh(B, d, a - d_ * .02, a + d_ * .16, .20, 14); isolateur(B, M.porc7, a + d_ * .16, b, .185, 8, .55); U.cylh(B, M.galva, b, b + d_.normalized() * .22, .055, 8); T.append(b + d_.normalized() * .2)
    for i in range(3): u = x - .55 + .42 * i; B.cyl(d, u, y - .02, 2.8, 2.9, .13, 10); isolateur(B, M.porc7, (u, y - .02, 2.9), (u, y - .02, 3.35), .115, 4, .55, None, 10); B.cyl(M.galva, u, y - .02, 3.35, 3.5, .04, 6)
    return T


def chassis(B, M, x, y, z, w=.34):   # support d'appareil : petit châssis en treillis sur plot de béton
    B.cub(M.beton, x - .42, x + .42, y - .42, y + .42, 0, .22); [B.barre(M.galva7, (x + a * w / 2, y + b * w / 2, .2), (x + a * w / 2, y + b * w / 2, z), .075) for a in (-1, 1) for b in (-1, 1)]; n = 3
    for i in range(n):
        a, b = .3 + (z - .3) * i / n, .3 + (z - .3) * (i + 1) / n; h = w / 2; [B.barre(M.galva7, p, q, .045) for p, q in (((x - h, y - h, a), (x + h, y - h, b)), ((x + h, y - h, a), (x + h, y + h, b)))]
    B.cub(M.galva7, x - w * .7, x + w * .7, y - w * .7, y + w * .7, z, z + .09)


def portique(B, M, xs, y, h, barre_h=.62):   # portique d'arrivée de ligne : poteaux et traverse en treillis
    G = M.galva7; e = .30
    for x in xs:
        B.cub(M.beton, x - .6, x + .6, y - .6, y + .6, 0, .3); pt = lambda k, z: V((x + (-1, 1, 1, -1)[k % 4] * (.42 - .14 * z / h), y + (-1, -1, 1, 1)[k % 4] * (.42 - .14 * z / h), z)); n = 8
        for k in range(4):
            B.barre(G, pt(k, .25), pt(k, h), .115)
            for i in range(n): a, b = .3 + (h - .3) * i / n, .3 + (h - .3) * (i + 1) / n; B.barre(G, pt(k + i % 2, a), pt(k + 1 - i % 2, b), .06); B.barre(G, pt(k, b), pt(k + 1, b), .05)
        B.barre(G, (x, y, h), (x, y, h + 1.9), .10); B.barre(M.gris_f, (x, y, h + 1.9), (x, y, h + 2.6), .05)   # pointe de protection contre la foudre
    x0, x1 = xs[0] - .3, xs[-1] + .3; n = round((x1 - x0) / .7); z0, z1 = h - barre_h, h
    [B.barre(G, (x0, y + v, z), (x1, y + v, z), .105) for v in (-e, e) for z in (z0, z1)]
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; [B.barre(G, (a, y + v, z0 if i % 2 else z1), (b, y + v, z1 if i % 2 else z0), .055) for v in (-e, e)]; [B.barre(G, (a, y - e if i % 2 else y + e, z), (b, y + e if i % 2 else y - e, z), .05) for z in (z0, z1)]


def fourgonnette(B, M, x, y, r, m, ouvert=True):   # petite fourgonnette de livraison (4,3 m × 1,85 m de haut), portes arrière ouvertes sur les cagettes
    q = Loc(B, x, y, r); q.profil(m, [(-2.1, .34), (2.05, .34), (2.14, .72), (1.95, .98), (1.22, 1.12), (.62, 1.76), (.38, 1.84), (-2.1, 1.84)], -.86, .86); q.profil(M.v_sombre, [(1.25, 1.15), (.67, 1.73), (.60, 1.70), (1.18, 1.12)], -.74, .74); q.box(M.v_sombre, .22, .82, -.875, .875, 1.12, 1.58)
    q.box(M.noir, -2.14, 2.17, -.80, .80, .30, .46); q.box(M.gris_f, -2.0, .1, -.875, .875, .62, .70); [q.box(M.gris_f, u, u + .025, -.87, .87, .5, 1.72) for u in (-1.0, .14)]; q.box(M.gris_f, -.95, .05, -.872, .872, 1.08, 1.11); q.box(M.galva, -.1, .06, -.885, .885, .94, .98); q.box(M.noir, .88, 1.02, -1.0, 1.0, 1.08, 1.24)
    [q.box(M.blanc, 2.04, 2.13, v - .14, v + .14, .74, .88) for v in (-.62, .62)]; [q.roue(M.noir, u, v, .31, .2, M.galva) for u in (-1.35, 1.35) for v in (-.76, .76)]
    if not ouvert: q.box(M.gris_f, -2.115, -2.09, -.012, .012, .5, 1.74); [q.box(M.v_sombre, -2.12, -2.09, min(a, a + .56 * z), max(a, a + .56 * z), 1.18, 1.62) for a, z in ((.10, 1), (-.10, -1))]
    else: q.box(M.noir, -2.12, -2.09, -.76, .76, .52, 1.74)
    for s_ in (-1, 1) if ouvert else (): q.box(m, -2.80, -2.1, s_ * .84 - .03, s_ * .84 + .03, .45, 1.78); q.box(M.v_sombre, -2.66, -2.24, s_ * .84 - .035, s_ * .84 + .035, 1.18, 1.62)
    [q.box(M.bois7, u, u + 1.7, v - .02, v + .02, 1.88, 1.94) for u in (-1.8,) for v in (-.6, 0, .6)]; [q.box(M.gris_f, u, u + .05, -.72, .72, 1.83, 1.89) for u in (-1.6, -.4)]


def grillage(B, M, pts, h=2.2, plein=()):   # clôture continue, un seul poteau par angle ; panneaux de maille pour les côtés listés dans `plein`, fils tendus ailleurs (fond transparent derrière)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b, up = V((*a, 0)), V((*b, 0)), V((0, 0, 1)); n = max(1, round((b - a).length / 2.4)); [B.barre(M.gris_f, a + (b - a) * i / n, a + (b - a) * i / n + up * (h + .08), .08) for i in range(0 if k == 0 else 1, n + 1) if not (k == len(pts) - 2 and i == n and pts[0] == pts[-1])]
        if k in plein: B.qo(M.grille, [a + up * .1, b + up * .1, b + up * h, a + up * h], (b - a).cross(up)); [B.barre(M.gris_f, a + up * z, b + up * z, .045) for z in (h, h * .55, .12)]
        else: [B.barre(M.gris_f, a + up * (.15 + (h - .15) * i / 9), b + up * (.15 + (h - .15) * i / 9), .028) for i in range(10)]


def poste(B, M, rng):   # poste source : arrivée sur portique, sectionneurs, disjoncteurs, parafoudres, deux transformateurs séparés par un mur coupe-feu, bâtiment de commande
    U.sol_plat(B, M.gravier, -8, 8, -8, 8, 0); [U.sol_plat(B, M.pre7, *k, .02) for k in ((-8, 3.7, -8, -7.35), (7.0, 8, -8, -7.35), (7.35, 8, -7.35, 8), (-8, -7.35, -7.35, 8), (-7.35, 7.35, 7.35, 8))]; [B.cub(M.bordure, *k, 0, .14) for k in ((-7.4, 3.7, -7.4, -7.26), (7.0, 7.4, -7.4, -7.26), (7.26, 7.4, -7.26, 7.4), (-7.4, -7.26, -7.26, 7.4), (-7.26, 7.26, 7.26, 7.4))]
    U.sol_plat(B, M.enrobe, 3.7, 7.0, -8.0, -.2, .02)
    portique(B, M, (-6.75, -2.05, 2.65), 5.7, 8.2)
    for X in (-4.4, .3):
        T = transfo(B, M, X, -3.6)
        for i in range(3):
            u = X - 1.25 + 1.25 * i; Z = 8.2 - .62
            a = V((u, 5.7 - .3, Z)); b = V((u, 5.7 - 1.35, Z - .35)); isolateur(B, M.verre7, a, b, .15, 7, .4)   # chaîne d'ancrage au portique
            # sectionneur : deux colonnes, bras ouvert ou fermé
            for y in (3.55, 2.35): chassis(B, M, u, y, 2.0); isolateur(B, M.porc7, (u, y, 2.09), (u, y, 3.35), .17, 6, .5, M.galva)
            B.barre(M.alu7, (u, 3.6, 3.5), (u, 2.3, 3.5), .10); [B.cub(M.alu7, u - .09, u + .09, y - .12, y + .12, 3.42, 3.6) for y in (3.55, 2.35)]
            # disjoncteur : colonne isolante, chambre de coupure au-dessus, armoire de commande au pied
            y = .55; chassis(B, M, u, y, 1.7); isolateur(B, M.porc7, (u, y, 1.8), (u, y, 3.1), .17, 6, .55, M.galva); B.cyl(M.galva, u, y, 3.1, 3.3, .16, 12); isolateur(B, M.porc7, (u, y, 3.3), (u, y, 4.35), .20, 5, .6, M.galva); B.cub(M.gris7, u - .24, u + .24, y - .55, y - .2, .75, 1.55) if i == 1 else None
            c = V((u, y, 4.45)); fil(B, M.cuivre7, b, (u, 3.6, 3.6), -.12); fil(B, M.cuivre7, (u, 2.3, 3.6), c, .10); fil(B, M.cuivre7, (u, y, 3.2), T[i], -.15)
        [B.barre(M.galva7, (X - 1.25, y, 1.9), (X + 1.25, y, 1.9), .09) for y in (3.55, 2.35)]
    U.murs(B, M, M.beton, -2.25, -1.85, -5.5, -1.7, 3.9); B.cub(M.beton_c, -2.31, -1.79, -5.56, -1.64, 3.9, 4.0)   # mur coupe-feu
    # bâtiment de commande et cellules moyenne tension
    x0, x1, y0, y1, h = 3.9, 7.0, .1, 6.6, 3.2; U.murs(B, M, M.enduit, x0, x1, y0, y1, h, M.beton, .5); U.plat(B, M, M.enduit, x0, x1, y0, y1, h, .35, None, M.beton_c); F, G = FY(y0, x0), FX(x1, y0)
    bf(B, M.t_vert, F, .5, 1.9, .16, 2.35, -.06, 0); bf(B, M.gris_f, F, 1.17, 1.23, .16, 2.35, -.08, 0); bf(B, M.galva, F, 2.25, 2.8, 1.5, 2.2, -.05, 0); bf(B, M.t_vert, G, .6, 1.6, .16, 2.3, -.06, 0)
    for u in (2.6, 4.4): [bf(B, M.galva, G, u, u + 1.2, 1.35 + .16 * k, 1.44 + .16 * k, -.07, 0) for k in range(6)]; bf(B, M.gris_f, G, u, u + 1.2, 1.3, 2.32, -.02, 0)
    B.cub(M.galva, 4.9, 6.0, 4.1, 5.0, h + .1, h + .85); B.cyl(M.noir, 5.45, 4.55, h + .85, h + .87, .32, 18); [B.cub(M.gris_f, 5.99, 6.02, 4.2, 4.9, h + .2 + .12 * k, h + .26 + .12 * k) for k in range(5)]
    B.cub(M.beton_c, 2.9, 3.35, -6.6, 6.9, 0, .19); [B.cub(M.beton, 2.9, 3.35, -6.6 + 1.0 * k, -6.57 + 1.0 * k, .19, .195) for k in range(14)]; B.cub(M.beton_c, 3.35, 3.9, 1.2, 1.65, 0, .19)   # caniveau à câbles couvert, vers le bâtiment
    fourgonnette(B, M, 5.4, -3.6, 1, M.blanc, False)
    grillage(B, M, [(3.7, -7.33), (-7.33, -7.33), (-7.33, 7.33), (7.33, 7.33), (7.33, -7.33), (7.0, -7.33)], 2.2, (0, 3))
    for a, b in ((3.75, 5.3), (5.4, 6.95)):   # portail à deux vantaux
        [B.barre(M.vert7, (a, -7.33, z), (b, -7.33, z), .08) for z in (.3, 1.2, 2.1)]; [B.barre(M.vert7, (a + (b - a) * i / 10, -7.33, .3), (a + (b - a) * i / 10, -7.33, 2.1), .035) for i in range(1, 10)]; [B.barre(M.vert7, (u, -7.33, .1), (u, -7.33, 2.2), .11) for u in (a, b)]
    for u in (-5.2, .4): B.cub(M.jaune, u - .28, u + .28, -7.40, -7.37, 1.25, 1.75); B.qo(M.noir, [(u - .16, -7.41, 1.33), (u + .16, -7.41, 1.33), (u, -7.41, 1.66)], (0, -1, 0))


# ------------------------------------------------------------------------------------------------ marché
def passant(B, M, x, y, a, haut, bas, rng, sac=None, assis=False, tab=None, jupe=False, k=1.0, z0=0.0):   # personnage simple, tourné vers l'angle a (degrés)
    t = math.radians(a); P = lambda u, v, z: V((x + (u * math.cos(t) - v * math.sin(t)) * k, y + (u * math.sin(t) + v * math.cos(t)) * k, z0 + z * k)); pas = rng.uniform(.10, .24) * rng.choice((-1, 1)); pe = rng.choice(M.peau7); ch = rng.choice(M.chev7)
    an = lambda m, L_: B.loft(m, [[P(o + ru * math.cos(6.2832 * i / 12), rv * math.sin(6.2832 * i / 12), z) for i in range(12)] for z, ru, rv, o in L_])
    for s in (-1, 1):
        g, p = P(.02 + pas * s * .5, s * .10, .46), P(pas * s, s * .11, .07); U.cylh(B, bas if not jupe else pe, P(0, s * .09, .88), g, .088, 8); U.cylh(B, bas if not jupe else pe, g, p, .07, 8); B.barre(M.noir, P(pas * s - .08, s * .11, .05), P(pas * s + .17, s * .11, .05), .10)
        ep = P(0, s * .225, 1.40); av = rng.choice((0, 0, 1)) if not tab else 1; co = P(.04 + .10 * av, s * .27, 1.12); ma = P(.10 + .24 * av, s * .24, .90 + .20 * av); U.cylh(B, haut, ep, co, .062, 8); U.cylh(B, haut, co, ma, .052, 8); B.sphere(pe, *ma, .055 * k, 8)
        if sac and s == 1: B.cub(sac, ma.x - .15, ma.x + .15, ma.y - .10, ma.y + .10, ma.z - .42, ma.z - .08); B.barre(sac, ma - V((0, 0, .1)), ma, .05)
    if jupe: an(bas, [(.52, .20, .23, 0), (.95, .13, .17, 0)])
    an(haut, [(.84, .125, .175, 0), (1.05, .12, .165, 0), (1.32, .135, .215, 0), (1.44, .10, .19, 0), (1.50, .05, .07, 0)])
    if tab: an(tab, [(.50, .16, .20, .03), (.95, .15, .19, .02), (1.30, .145, .18, .02)])
    q = P(.0, 0, 1.50); U.cylh(B, pe, q, P(.01, 0, 1.58), .052, 8); h = P(.02, 0, 1.675); B.sphere(pe, *h, .115 * k, 12, .95, .9, 1.12); h2 = P(-.025, 0, 1.715); B.sphere(ch, *h2, .122 * k, 12, 1, .95, 1.0)


def bache(B, M, q, u0, u1, v0, v1, zb, zh, c1, c2, n=8):   # tente de forain : deux pentes de toile à rayures, lambrequin, montants d'aluminium
    vm = (v0 + v1) / 2
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; m = c1 if i % 2 == 0 else c2
        for w0, w1, o in ((v0, vm, -1), (v1, vm, 1)): B.plaque_haut(m, m, [q.p(a, w0, zb), q.p(b, w0, zb), q.p(b, w1, zh), q.p(a, w1, zh)], .03)
        for w0, o in ((v0, -1), (v1, 1)): B.qo(m, [q.p(a, w0, zb), q.p(b, w0, zb), q.p(b, w0, zb - .24), q.p((a + b) / 2, w0, zb - .31), q.p(a, w0, zb - .24)], V(q.p(0, o, 0)) - V(q.p(0, 0, 0)))
    for u in (u0, u1): B.qo(c1, [q.p(u, v0, zb), q.p(u, v1, zb), q.p(u, vm, zh)], V(q.p(1 if u == u1 else -1, 0, 0)) - V(q.p(0, 0, 0))); B.qo(c1, [q.p(u, v0, zb), q.p(u, v1, zb), q.p(u, v1, zb - .24), q.p(u, v0, zb - .24)], V(q.p(1 if u == u1 else -1, 0, 0)) - V(q.p(0, 0, 0)))
    for u in (u0 + .05, u1 - .05):
        for v in (v0 + .05, v1 - .05): B.barre(M.alu7, q.p(u, v, 0), q.p(u, v, zb), .07); B.cub(M.beton, q.p(u, v, 0)[0] - .13, q.p(u, v, 0)[0] + .13, q.p(u, v, 0)[1] - .13, q.p(u, v, 0)[1] + .13, 0, .10)


def cagette(B, M, q, u, v, z, l, p, quoi, rng, inc=.12):   # cagette remplie : légumes ronds, longs ou feuillus
    q.box(M.bois7, u - l / 2, u + l / 2, v - p / 2, v + p / 2, z, z + .15); kind, m = quoi; n = 3
    if kind == 'rond' or kind == 'gros':
        r = .078 if kind == 'rond' else .125; na, nb = max(2, int((l - .06) / (2 * r))), max(2, int((p - .04) / (2 * r)))
        for i in range(na):
            for j in range(nb): a = q.p(u - l / 2 + .03 + (i + .5) * (l - .06) / na + rng.uniform(-.01, .01), v - p / 2 + .02 + (j + .5) * (p - .04) / nb, z + .15 + r * .55 + rng.uniform(0, .05)); B.sphere(m, *a, r * rng.uniform(.92, 1.06), 8)
        for _ in range(na): a = q.p(u + rng.uniform(-.3, .3) * l, v + rng.uniform(-.25, .25) * p, z + .15 + r * 1.75); B.sphere(m, *a, r, 8)
    elif kind == 'long':
        for i in range(int(l / .06)): a = u - l / 2 + .04 + i * (l - .08) / int(l / .06 - 1 + 1e-6); U.cylh(B, m[0], q.p(a, v - p * .42, z + .20 + .05 * (i % 2)), q.p(a + rng.uniform(-.03, .03), v + p * .18, z + .22 + .05 * (i % 2)), .034, 6); U.cylh(B, m[1], q.p(a, v + p * .18, z + .22 + .05 * (i % 2)), q.p(a, v + p * .46, z + .25 + .05 * (i % 2)), .045, 6)
    else:
        for i in range(max(2, int(l / .24))):
            for j in range(2): a = q.p(u - l / 2 + (i + .5) * l / max(2, int(l / .24)), v - p / 4 + j * p / 2, z + .22); L._plaquettes(B, m, *a, .13, .13, .10, 16, .062, rng, .2, .6)


def etal(B, M, rng, x, y, r, l, prod, toile, prix=True):   # étal de primeur : trois gradins de cagettes sur tréteaux, bâche, ardoises de prix ; l'avant est côté v négatif
    q = Loc(B, x, y, r); pas = .56; n = int((l - .3) / pas); u0 = (l - n * pas) / 2
    for j, (v, z) in enumerate(((-.95, .52), (-.50, .72), (-.05, .92))):
        q.box(M.bois7, .1, l - .1, v - .22, v + .22, z - .05, z); [q.box(M.bois7, u, u + .06, v - .18, v + .18, 0, z - .05) for u in (.15, l / 2, l - .2)]
        for i in range(n): cagette(B, M, q, u0 + (i + .5) * pas, v, z, .52, .42, prod[(i + 2 * j) % len(prod)] if (i + j) % 5 else rng.choice(prod), rng)
    q.box(toile[0], .1, l - .1, -1.185, -1.17, .06, .48); [q.box(M.ardoise7, u0 + (i + .5) * pas - .09, u0 + (i + .5) * pas + .09, -1.2, -1.18, .55, .69) for i in range(n)] if prix else None
    bache(B, M, q, -.05, l + .05, -1.35, 1.05, 2.45, 3.15, *toile, 2 * round(l / .8)); return q


def camion_magasin(B, M, x, y, r, toile):   # camion-magasin de forain, flanc relevé en auvent, vitrine réfrigérée ; service côté v négatif
    q = Loc(B, x, y, r); l = 5.2; q.box(M.blanc, 0, l, -1.1, 1.1, .62, .95); q.box(M.blanc, 0, l, .95, 1.1, .95, 2.75); q.box(M.blanc, 0, .12, -1.1, .95, .95, 2.75); q.box(M.blanc, l - .12, l, -1.1, .95, .95, 2.75); q.box(M.blanc, 0, l, -1.1, 1.1, 2.72, 2.84); q.box(M.creme7, .12, l - .12, .9, .95, .95, 2.72)
    q.box(M.gris_f, .1, l + 1.6, -.8, .8, .4, .62); q.profil(M.blanc, [(l + .05, .5), (l + 1.75, .5), (l + 1.85, 1.05), (l + 1.35, 1.35), (l + .85, 2.2), (l + .05, 2.3)], -1.02, 1.02); q.profil(M.v_sombre, [(l + 1.40, 1.38), (l + .92, 2.12), (l + .86, 2.08), (l + 1.33, 1.36)], -.9, .9); q.box(M.v_sombre, l + .2, l + .85, -1.04, 1.04, 1.35, 1.95)
    [q.roue(M.noir, u, v, .37, .24, M.galva) for u in (1.2, l + .95) for v in (-.92, .92)]; q.box(toile[0], .02, l - .02, -1.115, -1.10, .64, .93)
    q.box(M.galva, .2, l - .2, -1.45, -.7, .95, 1.10); B.qo(M.verre_c7, [q.p(.2, -1.45, 1.10), q.p(l - .2, -1.45, 1.10), q.p(l - .2, -1.25, 1.52), q.p(.2, -1.25, 1.52)], V(q.p(0, -1, .3)) - V(q.p(0, 0, 0))); q.box(M.galva, .2, l - .2, -1.26, -.72, 1.50, 1.54)
    n = 8
    for i in range(n): a, b = l * i / n, l * (i + 1) / n; m = toile[i % 2]; B.plaque_haut(m, m, [q.p(a, -1.1, 2.80), q.p(b, -1.1, 2.80), q.p(b, -2.35, 2.62), q.p(a, -2.35, 2.62)], .04); B.qo(m, [q.p(a, -2.35, 2.62), q.p(b, -2.35, 2.62), q.p(b, -2.35, 2.40), q.p(a, -2.35, 2.40)], V(q.p(0, -1, 0)) - V(q.p(0, 0, 0)))
    q.box(M.galva, .9, 1.7, -.4, .4, 2.84, 3.02); q.box(M.noir, 1.05, 1.55, -.25, .25, 3.02, 3.04); q.box(M.gris_f, 2.6, 3.2, -.3, .3, 2.84, 2.90); [q.box(M.galva, u, u + .04, -1.1, 1.1, 2.84, 2.87) for u in (.05, 2.2, 3.8, l - .1)]
    [B.barre(M.alu7, q.p(u, -1.1, 1.9), q.p(u, -2.25, 2.62), .05) for u in (.1, l - .1)]; return q


def poissonnier(B, M, rng, x, y, r, l, toile):   # banc du poissonnier : glace en pente, poissons alignés, caisses de polystyrène
    q = Loc(B, x, y, r); q.box(M.inox, .1, l - .1, -1.05, .15, .05, .55)
    A = lambda u, t, dz=0: q.p(u, -1.05 + 1.2 * t, .62 + .46 * t + dz); B.plaque_haut(M.glace7, M.inox, [A(.1, 0), A(l - .1, 0), A(l - .1, 1), A(.1, 1)], .10); [B.sphere(M.glace7, *A(rng.uniform(.2, l - .2), rng.uniform(.04, .96), .0), rng.uniform(.03, .07), 5) for _ in range(120)]
    for j, t in enumerate((.17, .48, .80)):
        i, u = 0, .28
        while u < l - .28:
            g = int((u / l) * 4) + j; k = g % 4
            if k == 3: B.sphere(M.saumon7, *A(u, t, .06), .15, 8, .8, 1.15, .35) if r % 2 == 0 else B.sphere(M.saumon7, *A(u, t, .06), .15, 8, 1.15, .8, .35); u += .27
            elif k == 1 and j == 1: [B.sphere(M.crev7, *A(u + rng.uniform(-.09, .09), t + rng.uniform(-.10, .10), .05), .045, 6) for _ in range(12)]; u += .24
            else:
                m = M.pois7[1 if k == 2 and j == 2 else 0]; p0, p1 = V(A(u, t - .15, .06)), V(A(u + .05, t + .13, .06)); anneaux(B, m, p0, p1, [(.012, 0), (.045, .12), (.062, .38), (.045, .68), (.014, .90), (.012, 1)], 8); d = (p1 - p0); e = d.cross(V((0, 0, 1))).normalized() * .055; B.qo(m, [p1 - d * .08, p1 + d * .12 + e, p1 + d * .12 - e], (0, 0, 1)); u += .165
    [q.box(M.poly7, .25 + .75 * i, .85 + .75 * i, .35, .75, .30 * k, .28 + .30 * k) for i in range(int((l - .4) / .75)) for k in range(2 if i % 2 else 3)]
    bache(B, M, q, -.05, l + .05, -1.35, 1.05, 2.45, 3.15, *toile, 2 * round(l / .8)); return q


def fleuriste(B, M, rng, x, y, r, l, toile):   # fleuriste : seaux de fleurs sur gradins, plantes en pot devant
    q = Loc(B, x, y, r)
    for j, (v, z) in enumerate(((-1.0, .0), (-.55, .34), (-.10, .68))):
        if j: q.box(M.bois7, .1, l - .1, v - .22, v + .22, 0, z)
        n = int((l - .2) / .42)
        for i in range(n):
            a = q.p(.1 + (i + .5) * (l - .2) / n, v, z); B.frustum(rng.choice((M.gris_f, M.galva, M.terre7)), a[0], a[1], z, z + .26, .10, .14, 10); m = M.fleurs7[(i * 2 + j) % len(M.fleurs7)]; L._plaquettes(B, [M.feuille_c, M.feuille], a[0], a[1], z + .38, .15, .15, .13, 14, .06, rng, .2, .5)
            for _ in range(11): t = rng.uniform(0, 6.28); d = rng.uniform(0, .15); B.sphere(m, a[0] + d * math.cos(t), a[1] + d * math.sin(t), z + .50 + rng.uniform(-.04, .08), .045, 6)
    bache(B, M, q, -.05, l + .05, -1.35, 1.05, 2.45, 3.15, *toile, 2 * round(l / .8)); return q


def pile(B, M, x, y, n, rng, prod=None, pl=False):   # pile de cagettes vides ou pleines, au sol
    for k in range(n):
        dx, dy, z = rng.uniform(-.03, .03), rng.uniform(-.03, .03), .02 + .21 * k; m = M.caiss7 if pl else M.bois7; X0, X1, Y0, Y1 = x - .3 + dx, x + .3 + dx, y - .2 + dy, y + .2 + dy
        [B.cub(m, *b, z, z + .185) for b in ((X0, X1, Y0, Y0 + .025), (X0, X1, Y1 - .025, Y1), (X0, X0 + .025, Y0, Y1), (X1 - .025, X1, Y0, Y1))]; B.cub(M.noir if k < n - 1 or not prod else prod, X0 + .02, X1 - .02, Y0 + .02, Y1 - .02, z, z + (.03 if k == n - 1 and not prod else .12))
        if prod and k == n - 1: [B.sphere(prod, rng.uniform(X0 + .08, X1 - .08), rng.uniform(Y0 + .08, Y1 - .08), z + .17, .075, 7) for _ in range(16)]


def marche(B, M, rng):   # marché de quartier sur une place pavée : primeurs, poissonnier, fleuriste, camion-magasin, clients, camionnettes derrière
    U.sol_plat(B, M.sol_cour, -8, 8, -8, 8, 0); [U.sol_plat(B, M.trot, *k, .006) for k in ((-8, 8, -8, -7), (-8, 8, 7, 8), (-8, -7, -7, 7), (7, 8, -7, 7))]; [U.sol_plat(B, M.bordure, *k, .009) for k in ((-7, 7, -7.1, -6.95), (6.95, 7.1, -7.1, 7), (-7.1, -6.95, -7, 7))]
    O, T_ = ('rond', M.orange7), ('rond', M.tomate7); PR = [T_, ('feuille', M.salade7), O, ('long', (M.carotte7, M.fane7)), ('rond', M.pomme7), ('gros', M.chou7), ('rond', M.citron7), ('long', (M.blanc, M.fane7)), ('rond', M.auber7), ('rond', M.patate7)]
    ve, bl, ro, ja = (M.to_v, M.to_c), (M.to_b, M.to_c), (M.to_r, M.to_c), (M.to_j, M.to_c)
    # premier rang, face au soleil
    etal(B, M, rng, -7.2, -3.7, 0, 3.9, PR, ve); poissonnier(B, M, rng, -3.1, -3.7, 0, 3.4, bl); etal(B, M, rng, 1.2, -3.7, 0, 3.1, PR[4:] + PR[:4], ro); etal(B, M, rng, 4.5, -3.7, 0, 2.6, PR[7:] + PR[:7], ja)
    # second rang et côté droit
    camion_magasin(B, M, -6.6, 1.9, 0, ro); fleuriste(B, M, rng, 1.9, 1.4, 0, 2.9, ve); q = Loc(B, -6.6, 1.9, 0); [B.cyl(M.fro7[k % 2], *q.p(.5 + .42 * k, -1.02, 0)[:2], 1.54, 1.54 + .13 * (1 + k % 3), .17, 14) for k in range(11)]; passant(B, M, -4.6, 2.3, -90, M.vet7[2], M.bas7[0], rng, tab=M.tab7[1], z0=.85)
    # camionnettes des forains, rangées au fond
    fourgonnette(B, M, 3.0, 5.9, 0, M.caisses[6]); X = [(-6.6, 5.6, 5, T_), (-5.9, 5.6, 4, None), (-6.6, 6.1, 3, O), (-5.1, 5.7, 6, None), (-4.4, 5.6, 3, ('', M.pomme7)), (-4.4, 6.1, 5, None), (-3.0, 5.9, 4, ('', M.citron7)), (-2.3, 5.8, 2, None), (-.4, 5.6, 3, ('', M.auber7)), (-.4, 6.1, 5, None), (.25, 5.8, 2, ('', M.patate7)), (5.0, 1.0, 4, None), (5.0, 1.5, 3, O), (-7.3, -2.2, 3, None), (3.95, -1.9, 2, T_)]
    [pile(B, M, x, y, n, rng, p and p[1], k % 3 == 1) for k, (x, y, n, p) in enumerate(X)]
    [B.barre(M.gris_f, (-1.45 + d, 5.5, .12), (-1.45 + d, 5.95, 1.25), .05) for d in (-.17, .17)]; [B.barre(M.gris_f, (-1.62, 5.5 + .45 * t, .12 + 1.13 * t), (-1.28, 5.5 + .45 * t, .12 + 1.13 * t), .04) for t in (.3, .6, 1)]; B.cub(M.gris_f, -1.66, -1.24, 5.2, 5.5, .06, .09); [U.cylh(B, M.noir, (-1.45 + d - .03, 5.55, .13), (-1.45 + d + .03, 5.55, .13), .13, 12) for d in (-.24, .24)]; [B.cub(M.carton, -1.63, -1.27, 5.12, 5.48, .09 + .33 * k, .40 + .33 * k) for k in range(2)]   # diable chargé
    B.cub(M.terre7b, 5.55, 6.85, 3.15, 4.45, 0, .02); [B.cub(M.gris_f, *k, 0, .05) for k in ((5.5, 6.9, 3.1, 3.18), (5.5, 6.9, 4.42, 4.5), (5.5, 5.58, 3.1, 4.5), (6.82, 6.9, 3.1, 4.5))]; W6.arbre(B, M, 6.2, 3.8, 5.6, 1.8, rng)
    v, b, H = M.vet7, M.bas7, passant
    H(B, M, -5.9, -2.85, -90, v[0], b[0], rng, tab=M.tab7[0]); H(B, M, -1.5, -2.9, -90, v[5], b[1], rng, tab=M.tab7[1]); H(B, M, 2.7, -2.85, -90, v[2], b[0], rng, tab=M.tab7[0]); H(B, M, 5.8, -2.85, -90, v[3], b[3], rng, tab=M.tab7[0]); H(B, M, 3.3, 2.1, -90, v[7], b[1], rng, tab=M.tab7[0])
    H(B, M, -5.6, -5.55, 95, v[1], b[1], rng, M.sacs7[0]); H(B, M, -4.6, -5.6, 80, v[4], b[2], rng, jupe=True); H(B, M, -2.2, -5.6, 90, v[3], b[0], rng, M.sacs7[1]); H(B, M, -.8, -6.5, 15, v[6], b[1], rng); H(B, M, .55, -4.6, 95, v[2], b[2], rng, M.sacs7[2]); H(B, M, 2.2, -5.6, 100, v[7], b[3], rng, M.sacs7[2]); H(B, M, 3.05, -5.7, 70, v[1], b[0], rng, k=.68)
    H(B, M, -1.5, 6.45, -90, v[5], b[0], rng, tab=M.tab7[0]); H(B, M, 5.6, -5.6, 95, v[5], b[1], rng, M.sacs7[0]); H(B, M, 6.9, -6.3, 150, v[6], b[0], rng); H(B, M, 5.9, .4, -80, v[0], b[2], rng, M.sacs7[1]); H(B, M, 4.2, -.7, 100, v[1], b[0], rng); H(B, M, -4.3, -.45, 90, v[6], b[1], rng, M.sacs7[2]); H(B, M, -5.2, -.6, 85, v[4], b[0], rng); H(B, M, .5, -.6, 10, v[7], b[3], rng, M.sacs7[0]); H(B, M, 2.9, -.7, 95, v[2], b[2], rng, jupe=True)


# ------------------------------------------------------------------------------------------------ matières communes et rendu
def matieres7(base):
    def f():
        M = W6.plus(base()); s = lambda n, c, r=.6, **k: S(n + '7', c, r, bevel=0, **k); M.gravier = C.mat_gravier('gravier7', (.40, .39, .365), (.27, .265, .25)); M.pre7 = mat_pre(); M.herbes7 = [s('hb%d' % i, c, .95) for i, c in enumerate(((.10, .19, .04), (.15, .26, .06), (.21, .32, .085), (.30, .34, .12)))]
        M.galva7 = s('galva', (.36, .372, .375), .62, metal=.12); M.verre7 = s('verre', (.075, .135, .105), .3); M.porc7 = s('porc', (.21, .085, .045), .28); M.gris7 = S('gris7', (.46, .49, .48), .5, .1); M.gris7b = S('gris7b', (.37, .40, .395), .5, .1); M.alu7 = S('alu7', (.66, .67, .68), .35, .5); M.cuivre7 = s('cond', (.055, .055, .06), .5); M.vert7 = s('vert', (.04, .13, .085), .5)
        M.bois7 = s('bois', (.52, .37, .21), .85); M.tomate7 = s('tom', (.62, .055, .03), .35); M.orange7 = s('ora', (.80, .29, .03), .5); M.citron7 = s('cit', (.80, .60, .06), .5); M.pomme7 = s('pom', (.33, .50, .09), .4); M.auber7 = s('aub', (.085, .025, .085), .3); M.patate7 = s('pat', (.46, .33, .17), .9); M.carotte7 = s('car', (.78, .24, .035), .6); M.fane7 = s('fan', (.09, .24, .04), .9); M.chou7 = s('cho', (.36, .47, .24), .8); M.salade7 = [s('sa%d' % i, c, .9) for i, c in enumerate(((.10, .25, .04), (.20, .40, .07), (.33, .52, .13)))]
        M.to_v, M.to_b, M.to_r, M.to_j, M.to_c = s('tov', (.045, .145, .08), .9), s('tob', (.055, .125, .235), .9), s('tor', (.33, .055, .045), .9), s('toj', (.54, .33, .08), .9), s('toc', (.80, .77, .68), .85); M.ardoise7 = s('ard', (.03, .035, .04), .8); M.creme7 = s('cre', (.66, .60, .46), .7); M.verre_c7 = s('vcl', (.62, .72, .75), .08, alpha=.35)
        M.fro7 = [s('fr0', (.72, .52, .18), .6), s('fr1', (.70, .62, .45), .7)]; M.terre7b = s('trr', (.16, .11, .07), .95); M.caiss7 = s('cai', (.055, .17, .10), .6); M.glace7 = s('gla', (.74, .82, .87), .35); M.pois7 = [s('po0', (.15, .20, .25), .22), s('po1', (.52, .27, .22), .3)]; M.saumon7 = s('sau', (.80, .30, .17), .4); M.crev7 = s('crv', (.78, .36, .24), .4); M.poly7 = s('ply', (.80, .81, .80), .8); M.terre7 = s('ter', (.44, .20, .11), .8); M.fleurs7 = [s('fl%d' % i, c, .7) for i, c in enumerate(((.70, .07, .10), (.82, .66, .08), (.78, .78, .74), (.62, .22, .46), (.36, .16, .50), (.82, .34, .06)))]
        M.peau7 = [s('pe%d' % i, c, .6) for i, c in enumerate(((.62, .40, .29), (.55, .33, .23), (.25, .13, .08), (.66, .45, .34)))]; M.chev7 = [s('ch%d' % i, c, .8) for i, c in enumerate(((.055, .032, .02), (.02, .017, .015), (.24, .14, .06), (.42, .40, .37), (.15, .07, .03)))]
        M.vet7 = [s('ve%d' % i, c, .85) for i, c in enumerate(((.10, .17, .30), (.48, .09, .07), (.62, .60, .54), (.13, .26, .19), (.58, .36, .09), (.30, .37, .45), (.10, .10, .115), (.40, .26, .36)))]; M.bas7 = [s('ba%d' % i, c, .85) for i, c in enumerate(((.055, .08, .14), (.05, .05, .055), (.32, .26, .18), (.12, .16, .24)))]; M.tab7 = [s('ta0', (.05, .20, .10), .85), s('ta1', (.74, .75, .74), .8)]; M.sacs7 = [s('sc%d' % i, c, .85) for i, c in enumerate(((.55, .42, .24), (.60, .60, .55), (.14, .30, .16)))]; return M
    return f


CAT = {'pylone7': (1, 1, pylone(0.0), 560), 'pylone7_y': (1, 1, pylone(math.pi / 2), 560), 'pylone7_a': (1, 1, pylone(-math.pi / 4), 560), 'pylone7_b': (1, 1, pylone(math.pi / 4), 560), 'poste7': (1, 1, poste, 560), 'marche7': (1, 1, marche, 560)}
NOMS = ['bas_int_g', 'bas_ext_g', 'bas_int_d', 'bas_ext_d', 'haut_g', 'haut_d', 'garde']   # g : côté v négatif du bras, d : côté v positif


def finir_pylone(i, ppc, sm, out):
    """Herbe fondue dans le terrain, bande vide du haut coupée, accroches nommées ; deux repères presque invisibles aux coins gauche et droit du losange,
    pour que l'outil d'ancrage du jeu (rangée opaque la plus large) retrouve la case malgré le fond transparent."""
    import numpy as np
    from PIL import Image
    SOL[0] = False; t = os.path.join(out, '_sans_sol'); os.makedirs(t, exist_ok=True); U.rendre(i, ppc, max(8, sm // 2), t); SOL[0] = True; f, g = os.path.join(out, 'u5_' + i), os.path.join(t, 'u5_' + i)
    j = json.load(open(f + '.json')); W, H = j['res']; ppc = j['ppc']; mg = int(24 * ppc / 396); yc = H - mg - ppc / 4; k = ppc / (16 * 2 ** .5); a = np.array(Image.open(f + '.png').convert('RGBA')).astype(float); o = np.array(Image.open(g + '.png').convert('RGBA'))[..., 3] / 255.; os.remove(g + '.png'); os.remove(g + '.json'); os.rmdir(t)
    Y, X = np.mgrid[0:H, 0:W]; u, v = (X + .5 - W / 2) / k, -(Y + .5 - yc) / k * 2; x, y = (u - v) / 2 ** .5 * 1.0, (u + v) / 2 ** .5 * 1.0   # pixel -> sol (m)
    b = sum(np.sin(x * fx + y * fy + p) * q for fx, fy, p, q in ((1.3, .4, 1, .3), (-.7, 1.6, 2, .3), (2.9, 1.7, 4, .2), (-2.3, 3.1, .5, .2), (5.3, -4.1, 3, .13), (4.3, 6.1, 1.4, .13))); r = (abs(x) ** 2.6 + abs(y) ** 2.6) ** (1 / 2.6) + .55 * b
    e = np.clip((6.4 - r) / 3.0, 0, 1); e = e * e * (3 - 2 * e); a[..., 3] = np.maximum(o * 255, a[..., 3] * e); z0 = max(0, int(np.nonzero((a[..., 3] > 8).any(axis=1))[0][0]) - mg); a = a[z0:]; yc -= z0
    for q in (mg, W - mg - 3): a[int(yc), q:q + 3] = (104, 128, 66, 60)
    Image.fromarray(a.clip(0, 255).astype('uint8')).save(f + '.png'); j['res'] = [W, H - z0]; j['accroches'] = {n: [q[0], round(q[1] - z0, 1)] for n, q in zip(NOMS, j['fum'])}; j['fum'] = []; j['losange'] = [mg, W - mg, round(yc, 1)]; json.dump(j, open(f + '.json', 'w'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=30); ap.add_argument('--out', default='/dev/shm/g2'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(CAT); U.matieres = matieres7(U.matieres)
    for i in a.id.split(',') if a.id else CAT:
        U.rendre(i, a.ppc, a.samples, a.out)
        if i.startswith('pylone7'): finir_pylone(i, a.ppc, a.samples, a.out)
