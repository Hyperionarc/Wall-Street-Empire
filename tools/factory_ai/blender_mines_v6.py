"""Mines, carrières, puits et exploitation forestière (une case = 16 m) : Europe de l'Ouest, matériel réaliste, sol à la couleur du minerai.
Usage : python3 blender_mines_v6.py [--id a,b] [--samples 40] --out DIR   ->  u5_<id>.png / .json"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_vegetation_v6 as VG
import blender_iso_commun as C
import blender_bat_lib as L
from mathutils import Vector as V, noise
S = U.S; Loc = U.Loc


def bruit(x, y, e=1.0, g=0.0): return noise.noise(V((x * e + g, y * e - g, g * .37)))


def contour(t, g, a=7.9):   # rayon du site dans la direction t : carré arrondi au bord irrégulier, le terrain naturel reprend autour
    c, s_ = abs(math.cos(t)), abs(math.sin(t)); r = a / (c ** 7 + s_ ** 7) ** (1 / 7); return r * (.965 - .045 * (noise.noise(V((math.cos(t) * 2.2 + g, math.sin(t) * 2.2 - g, 0))) + .4) - .022 * abs(noise.noise(V((math.cos(t) * 11 + g, math.sin(t) * 11, 3)))))


def site(B, M, sol, g, front=None, amp=.10, n=84, piq=True):   # sol du site, maillage qui épouse le contour ; front(x, y) : hauteur ajoutée (gradins)
    P, F = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n; q = max(abs(u), abs(v)); t = math.atan2(v, u) if q else 0; k = q * contour(t, g) / math.hypot(u, v) if q else 0; x, y = u * k, v * k
            z = .03 + amp * max(0, bruit(x, y, .8, g) + .35) + (front(x, y) if front else 0); P.append((x, y, z if q < 1 else z if z > .5 else 0.004))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; B.add(sol, P, F, False)
    if front:   # flancs du massif jusqu'au sol
        E = [i for i in range(n + 1)] + [j * (n + 1) + n for j in range(1, n + 1)] + [n * (n + 1) + i for i in range(n - 1, -1, -1)] + [j * (n + 1) for j in range(n - 1, 0, -1)]
        for a, b in zip(E, E[1:] + E[:1]):
            if max(P[a][2], P[b][2]) > .5: B.qo(sol, [P[a], P[b], (P[b][0], P[b][1], 0), (P[a][0], P[a][1], 0)], (P[a][0], P[a][1], 0))
    [B.cub(M.bois5, sx * 7.86 - .06, sx * 7.86 + .06, sy * 7.86 - .06, sy * 7.86 + .06, 0, .7) for sx in (-1, 1) for sy in (-1, 1) if piq]   # piquets de bornage aux quatre coins


def gradins(g, hs=(1.5, 3.2, 5.0), pas=2.1, coin=(-8, 8), recul=6.6):   # front de taille en gradins, dans le coin du fond
    def f(x, y):
        d = max((x - coin[0]), (coin[1] - y)) if False else min((x - coin[0]), (coin[1] - y)); d += .5 * bruit(x, y, .6, g + 3); h = 0
        for k, z in enumerate(hs):
            r = recul - pas * (k + 1) - .1
            t = max(0, min(1, (r + .28 - d) / .5)); h = h + (z - h) * t if t > 0 else h
        h *= max(0, min(1, (y + 3.4 + bruit(x, y, .5, g)) / 3.6)); return h + (.22 * bruit(x, y, 1.6, g) if h > .3 else 0)
    return f


def tas(B, m, x, y, r, h, g=0, n=30, k=9):   # tas de minerai : cône d'éboulis bosselé
    P = [(x, y, h)]; F = []
    for j in range(1, k + 1):
        t = j / k
        for i in range(n):
            a = 6.2832 * i / n; q = r * t * (1 + .13 * bruit(math.cos(a) * 2 + x, math.sin(a) * 2 + y, .9, g)); z = h * (1 - t) ** 1.06 + .16 * h ** .5 * bruit(x + q * math.cos(a), y + q * math.sin(a), 2.1, g) * (1 - t) ** .4
            P.append((x + q * math.cos(a), y + q * math.sin(a), max(.0, z) if j < k else 0))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)]
    B.add(m, P, F, False)
    rr = random.Random(int(x * 97 + y * 31 + g)); [B.sphere(m, x + (r * rr.uniform(.85, 1.2)) * math.cos(a), y + (r * rr.uniform(.85, 1.2)) * math.sin(a), .05, rr.uniform(.10, .24), 5) for a in [rr.uniform(0, 6.28) for _ in range(12)]]


def tapis(B, M, p0, p1, larg=.7, pieds=(.35, .75), m=None, capot=False):   # convoyeur à bande sur treillis
    p0, p1 = V(p0), V(p1); d = p1 - p0; n = V((-d.y, d.x, 0)).normalized() * larg / 2; h = V((0, 0, .42)); m = m or M.acier
    for s in (-1, 1): B.barre(m, p0 + n * s, p1 + n * s, .13); B.barre(m, p0 + n * s - h, p1 + n * s - h, .09)
    k = max(2, round(d.length / 1.1)); [B.barre(m, p0 + d * (i / k) + n * s, p0 + d * ((i + .5) / k) + n * s - h, .06) for i in range(k) for s in (-1, 1)]; [B.barre(m, p0 + d * ((i + .5) / k) + n * s - h, p0 + d * ((i + 1) / k) + n * s, .06) for i in range(k) for s in (-1, 1)]
    B.plaque_haut(M.t_gris if capot else M.noir, M.gris_f, [tuple(p0 - n * .8 + V((0, 0, .1))), tuple(p1 - n * .8 + V((0, 0, .1))), tuple(p1 + n * .8 + V((0, 0, .1))), tuple(p0 + n * .8 + V((0, 0, .1)))], .08)
    for t in pieds:
        c = p0 + d * t; [B.barre(m, c + n * s - h, V((c.x, c.y, 0)) + n * s * 1.9, .13) for s in (-1, 1)]; B.barre(m, c + n - h * 2.2, c - n - h * 2.2, .08)
    B.cylh = None


def pelle(B, M, x, y, r, k=1.0, z=0, m=None):   # pelle hydraulique sur chenilles
    m = m or M.jaune; q = Loc(B, x, y, r); bx = lambda mt, a, b, c, d, e, f: q.box(mt, a * k, b * k, c * k, d * k, z + e * k, z + f * k); p = lambda a, b, c: q.p(a * k, b * k, z + c * k)
    [bx(M.noir, -1.7, 1.7, s * 1.05 - .28, s * 1.05 + .28, .05, .85) for s in (-1, 1)]; bx(m, -1.7, 1.1, -1.15, 1.15, .95, 2.0); bx(M.gris_f, -1.9, -1.5, -1.1, 1.1, 1.0, 2.1); bx(M.v_sombre, .1, 1.15, .2, 1.12, 1.95, 3.0); bx(m, .05, 1.2, .15, 1.17, 3.0, 3.12)
    P = [p(1.0, -.3, 1.7), p(3.2, -.3, 4.0), p(5.0, -.3, 2.9), p(5.2, -.3, 1.0)]; [B.barre(m, P[i], P[i + 1], w * k) for i, w in enumerate((.5, .42, .34))]; B.barre(M.galva, p(1.3, -.3, 1.5), p(2.6, -.3, 3.2), .16 * k); bx(M.gris_f, 4.6, 5.5, -.85, .25, .2, 1.0)


def chargeuse(B, M, x, y, r, m=None, charge=None):   # chargeuse sur pneus, godet à l'avant
    m = m or M.jaune; q = Loc(B, x, y, r); q.box(m, -2.4, -.2, -.85, .85, .8, 1.9); q.box(M.gris_f, -2.5, -2.3, -.8, .8, .8, 1.7); q.box(M.v_sombre, -.3, .7, -.7, .7, 1.3, 2.7); q.box(m, -.4, .8, -.78, .78, 2.7, 2.84); q.box(m, .5, 1.7, -.6, .6, .7, 1.4)
    [q.roue(M.noir, u, v, .68, .5, M.jaune) for u in (-1.5, 1.2) for v in (-1.0, 1.0)]; [B.barre(m, q.p(1.0, s, 1.4), q.p(2.6, s, .7), .2) for s in (-.5, .5)]; q.box(M.gris_f, 2.5, 3.4, -1.25, 1.25, .15, .95)
    if charge: q.box(charge, 2.6, 3.3, -1.1, 1.1, .9, 1.12)


def tombereau(B, M, x, y, r, charge, m=None):   # tombereau articulé, benne chargée
    m = m or M.jaune; q = Loc(B, x, y, r); q.box(m, 1.4, 3.2, -1.05, 1.05, .9, 1.9); q.box(M.v_sombre, .9, 1.9, -.95, .95, 1.9, 2.8); q.box(m, .8, 2.0, -1.02, 1.02, 2.8, 2.93); q.box(M.gris_f, -3.2, 1.0, -.7, .7, .75, 1.05)
    q.profil(m, [(-3.6, 1.7), (-2.6, 1.1), (.4, 1.1), (.75, 2.5), (-3.4, 2.5)], -1.25, 1.25); q.box(charge, -3.0, .4, -1.05, 1.05, 2.5, 2.72); [q.roue(M.noir, u, v, .62, .48, M.jaune) for u in (-2.5, -1.1, 2.3) for v in (-1.0, 1.0)]


def chevalement(B, M, x, y, h, m, r=1, larg=1.7):   # tour d'extraction : quatre montants, deux jambes de force vers la machine, deux molettes
    q = Loc(B, x, y, r); w = larg; C4 = [(-w, -w), (w, -w), (w, w), (-w, w)]; pt = lambda k, z: V(q.p(C4[k][0] * (1 - .35 * z / h), C4[k][1] * (1 - .35 * z / h), z)); nv = max(3, round(h / 2.7))
    for k in range(4):
        B.barre(m, pt(k, 0), pt(k, h), .26); B.cub(M.beton, pt(k, 0).x - .35, pt(k, 0).x + .35, pt(k, 0).y - .35, pt(k, 0).y + .35, 0, .35)
        for i in range(nv): z0, z1 = h * i / nv, h * (i + 1) / nv; B.barre(m, pt(k, z1), pt((k + 1) % 4, z1), .15); B.barre(m, pt(k, z0), pt((k + 1) % 4, z1), .10); B.barre(m, pt((k + 1) % 4, z0), pt(k, z1), .10)
    for s in (-1, 1): B.barre(m, q.p(w * .65, s * w * .62, h), q.p(w * .65 + h * .52, s * w * 1.0, 0), .32); B.barre(m, q.p(w * .65 + h * .26, -w * .78, h * .5), q.p(w * .65 + h * .26 + .02, w * .78, h * .5 + .03), .17)
    a, b = q.p(-w * .8, -w * .8, 0), q.p(w * .8, w * .8, 0); B.cub(m, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), h, h + .16); [B.barre(m, q.p(u, v, h), q.p(u, v, h + 1.0), .06) for u in (-w * .8, w * .8) for v in (-w * .8, 0, w * .8)]; [B.barre(m, q.p(-w * .8, v, h + 1), q.p(w * .8, v, h + 1), .06) for v in (-w * .8, w * .8)]; [B.barre(m, q.p(u, -w * .8, h + 1), q.p(u, w * .8, h + 1), .06) for u in (-w * .8, w * .8)]
    for v in (-.45, .45):
        c, R = (0, v, h + 1.05), 1.05; ring = [V(q.p(R * math.cos(6.2832 * i / 22), v, h + 1.05 + R * math.sin(6.2832 * i / 22))) for i in range(22)]; [B.barre(M.gris_f, ring[i], ring[(i + 1) % 22], .13) for i in range(22)]; [B.barre(M.gris_f, V(q.p(*c)), ring[i], .06) for i in range(0, 22, 3)]
        B.barre(M.noir, q.p(R * .7, v, h + 1.8), q.p(w * .65 + h * .74, v, 2.2), .05); B.barre(M.noir, q.p(-R, v, h + 1), q.p(-R * .6, v, 0), .05)
    a, b = q.p(-w * .8, -w * .8, 0), q.p(w * .8, w * .8, 0); B.cub(M.t_gris, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), 0, 2.7)


def bati(B, M, rng, x0, x1, y0, y1, h, mur, toit=None, rise=1.0, axe='x', portes=1, sock=True, fen=True):   # petit bâtiment industriel à deux pans
    U.murs(B, M, mur, x0, x1, y0, y1, h, M.beton if sock else None, .6); U.pignon(B, M, mur, x0, x1, y0, y1, h, rise, axe, toit); F, G = U.FY(y0, x0), U.FX(x1, y0); w = x1 - x0; l = min(2.6, w * .5)
    if portes: U.rideau(B, M, F, .5, .5 + l, min(h - .7, 3.0), M.t_anth, .02)
    if fen: U.vitrage_atelier(B, M, F, .5 + (l + .4 if portes else 0), w - .5, h * .5, h - .6, rng, -.03) if w - 1 - (l + .4 if portes else 0) > .8 else None; U.vitrage_atelier(B, M, G, .5, y1 - y0 - .5, h * .5, h - .6, rng, -.03)


def concasseur(B, M, x, y, r, sortie, m=None):   # groupe de concassage : trémie, caisson, crible incliné, deux tapis de sortie
    m = m or M.t_vert6; q = Loc(B, x, y, r); [B.barre(M.acier, q.p(u, v, 0), q.p(u, v, 2.3), .2) for u in (-2.2, 0, 2.2) for v in (-.9, .9)]; q.box(m, -.9, 1.0, -.95, .95, 1.3, 3.3); q.box(M.gris_f, -1.0, 1.1, -1.0, 1.0, 2.1, 2.3)
    q.profil(M.jaune, [(-2.9, 4.1), (-1.0, 4.1), (-1.3, 2.7), (-2.4, 2.7)], -1.15, 1.15); q.box(M.noir, -2.7, -1.2, -.95, .95, 4.1, 4.12); q.profil(m, [(1.0, 3.6), (3.4, 2.6), (3.4, 1.8), (1.0, 2.8)], -.85, .85); [q.roue(M.noir, u, v, .5, .3, M.gris_f) for u in (-.6, .5) for v in (-1.1, 1.1)]
    q.box(M.galva, -1.0, 1.0, -1.7, -1.0, 2.3, 2.4); [B.barre(M.jaune, q.p(u, -1.65, 2.4), q.p(u, -1.65, 3.4), .06) for u in (-.95, 0, .95)]; B.barre(M.jaune, q.p(-.95, -1.65, 3.4), q.p(.95, -1.65, 3.4), .06)
    for p0, p1 in sortie: tapis(B, M, p0, p1, .7, (.55,))


def arbres(B, M, rng, L_): [VG.feuillu(B, M, VG.teintes(), x, y, h, r, rng, 'chene') if h > 0 else U.buisson(B, M, x, y, r, rng) for x, y, h, r in L_]


def m_(M, n, c, t=.35, g=1.0):   # sol ou minerai : couleur c, taches t
    return U.mat_sol('mi_' + n, c, t, g)


def bassin(B, M, x0, x1, y0, y1, eau, z=.32, e=.34, bord=None):
    b = bord or M.beton_c; B.cub(eau, x0 + e, x1 - e, y0 + e, y1 - e, .05, z, 'z'); [B.cub(b, *k, 0, z + .16) for k in ((x0, x1, y0, y0 + e), (x0, x1, y1 - e, y1), (x0, x0 + e, y0 + e, y1 - e), (x1 - e, x1, y0 + e, y1 - e))]


# ------------------------------------------------------------------------------------------------ mines souterraines
def _fond(B, M, rng, g, sol, mine, mur, acier, h, toit=None, brique=False):   # carreau de mine : chevalement, machine d'extraction, tapis vers le tas, bâtiment
    site(B, M, sol, g); chevalement(B, M, -3.6, 3.4, h, acier, 0, 1.5); x = -3.6 + 1.5 * .65 + h * .74
    bati(B, M, rng, x - .4, 7.2, 1.5, 6.8, 4.2, mur, toit, 1.3, 'y'); tapis(B, M, (-4.4, 1.2, 1.0), (-2.6, -3.6, 4.4), .7, (.45, .85)); tas(B, mine, -2.3, -4.4, 2.75, 3.1, g)


def miron(B, M, rng): m = m_(M, 'fer', (.215, .072, .042)); _fond(B, M, rng, 11, m_(M, 'fers', (.215, .115, .072)), m, M.t_rouge, M.rouille6, 10.0); tombereau(B, M, 3.6, -4.6, 0, m); tas(B, m, 5.9, -.9, 1.3, 1.3, 4); arbres(B, M, rng, [(-6.9, -6.4, 0, .5)])


def mcoal(B, M, rng):
    m = m_(M, 'charbon', (.022, .022, .025), .5); _fond(B, M, rng, 23, m_(M, 'charbons', (.13, .118, .105)), m, M.br_r, M.acier_v, 11.0, M.tuile6); tas(B, m, 2.2, -5.2, 1.9, 1.9, 7); U.chem_brique(B, M, 6.4, 7.1, 11.0, .55, M.br_o); chargeuse(B, M, 5.4, -2.6, 2, None, m); arbres(B, M, rng, [(-7.0, -6.6, 0, .5)])


def mzinc(B, M, rng): m = m_(M, 'zinc', (.25, .28, .32)); _fond(B, M, rng, 37, m_(M, 'zincs', (.27, .25, .22)), m, M.t_bleu, M.acier_b, 9.0); tombereau(B, M, 3.4, -5.0, 2, m); U.cuve(B, M, 6.2, -1.2, 2.8, 1.1, M.galva, False)


def mgold(B, M, rng):   # mine d'or : chevalement, broyeur à boulets sous hangar, épaississeur circulaire
    m = m_(M, 'or', (.40, .325, .215)); site(B, M, m_(M, 'ors', (.265, .205, .135)), 41); chevalement(B, M, -4.6, 4.2, 8.0, M.acier_v, 0, 1.3); bati(B, M, rng, 1.8, 7.2, 2.0, 6.9, 4.8, M.t_sable, None, 1.2)
    B.cyl(M.beton_c, 4.6, -3.6, 0, 1.3, 2.7, 40); B.cyl(M.boue, 4.6, -3.6, 1.3, 1.32, 2.45, 40); B.barre(M.jaune, (1.9, -3.6, 1.75), (7.3, -3.6, 1.75), .24); B.cyl(M.jaune, 4.6, -3.6, 1.3, 2.4, .35, 12); [B.barre(M.jaune, (x, -3.95, 1.75), (x, -3.95, 2.7), .05) for x in (2.0, 3.3, 5.9, 7.2)]; B.barre(M.jaune, (2.0, -3.95, 2.7), (7.2, -3.95, 2.7), .05)
    tapis(B, M, (-4.4, 2.2, 1.2), (-3.6, -2.6, 3.6), .7, (.5,)); tas(B, m, -3.5, -3.6, 2.4, 2.6, 3); U.conduite(B, M.galva, [(2.4, 2.0, .9), (2.4, -1.2, .9), (3.4, -1.9, 1.4)], .14); chargeuse(B, M, -4.0, -6.2, 0, None, m)


def mcopper(B, M, rng):   # mine de cuivre : carreau à ciel ouvert, concasseur, cellules de flottation
    m = m_(M, 'cuivre', (.115, .185, .155)); site(B, M, m_(M, 'cuivres', (.235, .175, .12)), 53, gradins(53)); concasseur(B, M, .6, 1.8, 0, [((3.8, 1.8, 2.0), (6.2, -1.6, 3.2))]); tas(B, m, 6.0, -2.4, 1.75, 2.1, 5); pelle(B, M, -3.6, -.4, 1, .8); tombereau(B, M, -3.4, -5.2, 0, m)
    [(B.cub(M.t_bleu, 1.0 + 1.7 * i, 2.5 + 1.7 * i, -6.4, -4.9, .3, 1.7), B.cub(m, 1.1 + 1.7 * i, 2.4 + 1.7 * i, -6.3, -5.0, 1.7, 1.72), B.cyl(M.jaune, 1.75 + 1.7 * i, -5.65, 1.72, 2.4, .22, 10)) for i in range(3)]; None


def mgraphite(B, M, rng):
    m = m_(M, 'graphite', (.045, .046, .052), .4); site(B, M, m_(M, 'graphites', (.20, .185, .165)), 61); bati(B, M, rng, -7.2, .2, 1.6, 7.0, 5.4, M.t_anth, None, 1.4); U.silo(B, M, 2.5, 5.2, 7.4, 1.35); U.silo(B, M, 5.6, 5.2, 7.4, 1.35, ech=False); U.conduite(B, M.galva, [(-.6, 5.2, 7.4), (2.5, 5.2, 8.5), (5.6, 5.2, 8.5)], .16)
    tas(B, m, -4.3, -3.6, 2.5, 2.7, 2); tapis(B, M, (-4.0, -2.4, 3.2), (-2.2, 1.6, 3.9), .7, (.4,)); tas(B, m, .2, -5.4, 1.5, 1.4, 9); chargeuse(B, M, 3.8, -4.6, 2, None, m); [B.cub(M.blanc, 4.0 + 1.1 * i, 4.9 + 1.1 * i, .2, 1.1, .12 + 1.0 * j, 1.05 + 1.0 * j) for i in range(3) for j in range(2 - (i == 2))]


def mpotash(B, M, rng):   # potasse : tour de puits en béton, halle de stockage en ogive, tapis couvert
    m = m_(M, 'potasse', (.54, .38, .32)); site(B, M, m_(M, 'potasses', (.30, .255, .205)), 71); B.cub(M.beton_c, -6.8, -3.4, 3.2, 6.8, 0, 12.0); B.cub(M.t_gris, -7.0, -3.2, 3.0, 7.0, 9.4, 12.6); U.bandeau_fen(B, M, U.FY(3.0, -7.0), .5, 3.3, 10.4, 11.6, rng, 1.3); U.bandeau_fen(B, M, U.FX(-3.2, 3.0), .5, 3.5, 10.4, 11.6, rng, 1.3); U.rideau(B, M, U.FY(3.2, -6.8), .6, 2.8, 2.8, M.t_anth, .02)
    x0, x1, yc, R = -1.6, 7.2, 3.6, 3.5; n = 16; P = [(yc + R * math.cos(math.pi * i / n), 5.0 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]; [B.qo(M.t_clair, [(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])], (0, (a[0] + b[0]) / 2 - yc, (a[1] + b[1]) / 2 + .1)) for a, b in zip(P, P[1:])]; [B.ngon(M.beton_c, [(x, a, z) for a, z in P]) for x in (x0, x1)]; B.cub(M.t_anth, x1, x1 + .06, yc - 1.2, yc + 1.2, 0, 2.9)
    [B.barre(M.gris_f, (x, a[0], a[1] + .02), (x, b[0], b[1] + .02), .10) for x in (-1.5, .6, 2.8, 5.0, 7.1) for a, b in zip(P, P[1:])]; tapis(B, M, (-3.4, 4.6, 7.6), (1.8, 3.9, 5.5), .8, (), None, True); tas(B, m, -3.0, -4.2, 2.6, 2.6, 8); chargeuse(B, M, 1.4, -3.6, 2, None, m); U.camion(B, M, 5.4, -4.8, 1, M.t_gris, M.caisses[3], 5.6, 'benne')


def mphos(B, M, rng):   # phosphate : tambour sécheur rotatif, silo, tas couverts
    m = m_(M, 'phos', (.45, .385, .275)); site(B, M, m_(M, 'phoss', (.275, .225, .16)), 83); [B.cub(M.beton, x - .4, x + .4, 3.6, 5.6, 0, 1.6 + (x + 5) * .05) for x in (-5.4, -1.2)]; U.cylh(B, M.rouille6, (-6.6, 4.6, 2.7), (.6, 4.6, 3.1), 1.05, 28); [U.cylh(B, M.gris_f, (x, 4.6, 2.76 + (x + 5) * .055), (x + .35, 4.6, 2.78 + (x + 5) * .055), 1.25, 28) for x in (-5.6, -1.4)]; B.cub(M.t_sable, .6, 2.6, 3.4, 5.8, 0, 5.2); U.chem_acier(B, M, 1.6, 5.2, 9.0, .34, 5.2)
    U.silo(B, M, 5.6, 4.6, 8.0, 1.5); tapis(B, M, (1.6, 3.4, 1.0), (4.6, 4.4, 6.6), .6, (.5,)); concasseur(B, M, -4.4, -.8, 0, [((-1.0, -.8, 1.9), (1.6, -2.6, 3.0))]); tas(B, m, 1.9, -3.4, 2.1, 2.3, 4); tas(B, m, -4.6, -5.4, 1.8, 1.7, 5); tombereau(B, M, 5.9, -3.6, 1, m)


# ------------------------------------------------------------------------------------------------ carrières
def gravier_c(B, M, rng, niv=1, sable=True):   # carrière équipée : le concasseur, puis (2) la tour de criblage et (3) les trémies de chargement
    m = m_(M, 'gravier', (.33, .335, .34), .3); site(B, M, m_(M, 'graviers', (.345, .325, .30)), 91, gradins(91)); concasseur(B, M, .4, 1.9, 0, [((3.6, 1.9, 2.0), (6.0, -.6, 3.4)), ((.4, .8, 1.6), (-.2, -2.6, 3.0))] if niv < 2 else [((.4, .8, 1.6), (-.2, -2.6, 3.0)), ((3.5, 2.3, 2.0), (4.7, 4.0, 5.3))], M.t_vert)
    tas(B, m, 5.9, -1.6, 1.8, 2.3, 1); tas(B, m, -.3, -3.6, 1.9, 2.1, 2); pelle(B, M, -4.0, -.6, 1, .8); chargeuse(B, M, -4.4, -5.4, 0, None, m)
    if niv < 3 and sable: tas(B, m_(M, 'sable', (.52, .44, .31), .2), 3.6, -5.4, 1.7, 1.7, 3)
    if niv > 1:   # tour de criblage bardée sur poteaux, tapis de sortie vers le tas
        [B.barre(M.acier, (u, v, 0), (u, v, 3.0), .26) for u in (3.7, 6.7) for v in (3.7, 6.5)]; B.barre(M.acier, (3.7, 3.7, .2), (6.7, 3.7, 2.8), .12); B.barre(M.acier, (6.7, 3.7, .2), (6.7, 6.5, 2.8), .12); bx = lambda mt, *k: B.cub(mt, *k)
        bx(M.t_vert, 3.5, 6.9, 3.5, 6.7, 3.0, 6.4); U.pignon(B, M, M.t_vert, 3.5, 6.9, 3.5, 6.7, 6.4, .8, 'x', None); bx(M.v_sombre, 4.1, 6.3, 3.44, 3.49, 4.9, 5.7); bx(M.v_sombre, 6.91, 6.96, 4.1, 6.1, 4.9, 5.7); tapis(B, M, (6.1, 3.4, 2.8), (6.0, -.5, 3.4), .7, (.5,), None, True)
    if niv > 2:   # trois trémies de chargement sur portique, camion dessous
        for k in range(3):
            x = 1.7 + 2.1 * k; [B.barre(M.acier, (u, v, 0), (u, v, 4.62), .22) for u in (x, x + 2.0) for v in (-6.4, -3.6)]; [B.barre(M.acier, (x, v, 4.6), (x + 2.0, v, 4.6), .24) for v in (-6.4, -3.6)]; q = Loc(B, x + 1.0, -5.0, 0); q.box(M.jaune, -.98, .98, -1.4, 1.4, 4.5, 6.0); q.profil(M.jaune, [(-.98, 4.5), (.98, 4.5), (.4, 3.5), (-.4, 3.5)], -.6, .6); tas(B, m if k < 2 else m_(M, 'sable', (.52, .44, .31), .2), x + 1.0, -5.0, .01, .01, k); q.box(m if k < 2 else m_(M, 'sable', (.52, .44, .31), .2), -.85, .85, -1.25, 1.25, 5.9, 6.12)
        tombereau(B, M, 4.6, -5.0, 0, m)


def grue(B, M, x, y, r, tete, croc):   # grue mobile sur pneus, flèche télescopique vers `tete`, câble jusqu'au crochet
    g = Loc(B, x, y, r); g.box(M.jaune, -2.9, 2.6, -1.1, 1.1, .8, 1.5); [g.roue(M.noir, u, v, .6, .45, M.gris_f) for u in (-2.0, -.5, 1.7) for v in (-1.15, 1.15)]; g.box(M.jaune, 1.5, 2.6, -1.0, .1, 1.5, 2.6); g.box(M.v_sombre, 2.0, 2.63, -.9, .0, 1.8, 2.5); g.box(M.jaune, -1.7, .5, -.8, .8, 1.6, 2.6); [B.barre(M.gris_f, g.p(u, v * 1.2, .6), g.p(u, v * 2.3, .1), .2) for u in (-2.6, 2.2) for v in (-1, 1)]
    a, b = V(g.p(-.4, 0, 2.5)), V(tete); B.barre(M.jaune, tuple(a), tuple(a + (b - a) * .55), .5); B.barre(M.jaune, tuple(a + (b - a) * .5), tuple(b), .32); B.barre(M.noir, tuple(b), tuple(croc), .12)


def gravier_x1(B, M, rng):   # niveau 1 -> 2 : la tour de criblage se monte derrière le concasseur
    gravier_c(B, M, rng, 1); [B.barre(M.acier, (u, v, 0), (u, v, 6.2), .26) for u in (3.7, 6.7) for v in (3.7, 6.5)]; [B.barre(M.acier, (3.7, v, z), (6.7, v, z), .2) for v in (3.7, 6.5) for z in (3.0, 6.2)]; [B.barre(M.acier, (u, 3.7, z), (u, 6.5, z), .2) for u in (3.7, 6.7) for z in (3.0, 6.2)]; B.cub(M.t_vert, 3.5, 6.9, 3.44, 3.6, 3.0, 4.6)
    B.cub(M.t_vert, 3.8, 6.6, 4.9, 5.05, 7.6, 9.0); c = (5.2, 5.0, 10.4); [B.barre(M.noir, (x, 5.0, 9.0), c, .05) for x in (3.9, 6.5)]; grue(B, M, 3.2, -1.2, 0, (5.2, 5.0, 11.6), c)


def gravier_x2(B, M, rng):   # niveau 2 -> 3 : les trémies de chargement arrivent une à une
    gravier_c(B, M, rng, 2, False); q = Loc(B, 2.7, -5.0, 0); [B.barre(M.acier, (u, v, 0), (u, v, 4.62), .22) for k in range(3) for u in (1.7 + 2.1 * k, 3.7 + 2.1 * k) for v in (-6.4, -3.6)]; [B.barre(M.acier, (1.7, v, 4.6), (7.8, v, 4.6), .24) for v in (-6.4, -3.6)]
    q.box(M.jaune, -.98, .98, -1.4, 1.4, 4.5, 6.0); q.profil(M.jaune, [(-.98, 4.5), (.98, 4.5), (.4, 3.5), (-.4, 3.5)], -.6, .6); w = Loc(B, 4.8, -5.0, 0); w.box(M.jaune, -.98, .98, -1.4, 1.4, 6.4, 7.9); w.profil(M.jaune, [(-.98, 6.4), (.98, 6.4), (.4, 5.4), (-.4, 5.4)], -.6, .6)
    c = (4.8, -5.0, 9.4); [B.barre(M.noir, (x, -5.0, 7.9), c, .05) for x in (3.9, 5.7)]; grue(B, M, .2, -.9 - 1.6, 0, (4.8, -5.0, 10.6), c)


def baraque(B, M, x, y, r):   # bungalow de chantier
    q = Loc(B, x, y, r); q.box(M.t_gris, -2.2, 2.2, -1.1, 1.1, .25, 2.7); q.box(M.t_bleu, -2.25, 2.25, -1.15, 1.15, 2.7, 2.85); q.box(M.v_sombre, -1.7, -.4, -1.14, -1.11, 1.3, 2.2); q.box(M.t_anth, .5, 1.4, -1.14, -1.11, .3, 2.3); [q.box(M.beton, u - .2, u + .2, -.9, .9, 0, .25) for u in (-1.8, 1.8)]


def piquetage(B, M, x0, x1, y0, y1):   # piquets et cordeau
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; [B.cub(M.bois5, x - .07, x + .07, y - .07, y + .07, 0, 1.1) for x, y in P]; [B.barre(M.jaune, (*a, .85), (*b, .85), .04) for a, b in zip(P, P[1:] + P[:1])]


def mine_w1(B, M, rng):   # chantier, étape 1 : décapage, fouille creusée, pelle, tombereau, déblais
    sol = m_(M, 'chs', (.27, .205, .145)); m = m_(M, 'cht', (.215, .15, .10)); f = lambda x, y: -.0; site(B, M, sol, 61, None, .16); piquetage(B, M, -2.6, 5.2, -.6, 5.4)
    [B.qo(m, [(a, .3 + b, .1), (a + .9, .3 + b, .1), (a + .9, 4.4 + b, .1), (a, 4.4 + b, .1)], (a, 0, -9)) for a, b in ((-1.9, 0), (-.7, .3), (.5, -.1), (1.7, .2), (2.9, .1))]
    pelle(B, M, 1.6, 2.2, 1, .95); tombereau(B, M, -.4, -3.4, 0, m); tas(B, m, -5.0, 3.6, 2.3, 2.2, 4); tas(B, m, 5.6, -4.4, 1.9, 1.7, 5); tas(B, sol, -5.6, -.6, 1.4, 1.2, 6); baraque(B, M, 5.0, -.2 - 1.4, 0) if False else baraque(B, M, -4.6, -5.6, 0)


def mine_w2(B, M, rng):   # étape 2 : dalle coulée, charpente d'acier debout, grue mobile qui pose une poutre, matériel livré
    sol = m_(M, 'chs', (.27, .205, .145)); m = m_(M, 'cht', (.215, .15, .10)); site(B, M, sol, 61, None, .12); B.cub(M.beton_c, -2.6, 5.2, -.4, 5.4, 0, .34); X, Y = (-2.1, 1.3, 4.7), (.1, 4.9)
    [B.barre(M.acier, (x, y, .3), (x, y, 5.0), .26) for x in X for y in Y]; [B.barre(M.acier, (X[0], y, 5.0), (X[2], y, 5.0), .24) for y in Y]; [B.barre(M.acier, (x, Y[0], 5.0), (x, Y[1], 5.0), .24) for x in X[:2]]; [B.barre(M.acier, (x, Y[0], 5.0), (x, (Y[0] + Y[1]) / 2, 6.1), .2) or B.barre(M.acier, (x, Y[1], 5.0), (x, (Y[0] + Y[1]) / 2, 6.1), .2) for x in X[:2]]
    B.barre(M.acier, (X[0], Y[1], .4), (X[1], Y[1], 4.8), .12); B.barre(M.acier, (X[0], Y[0], 4.8), (X[1], Y[0], .4), .12); c = (4.7, 2.5, 10.2); B.barre(M.acier, (4.7, .1, 8.6), (4.7, 4.9, 8.6), .28); [B.barre(M.noir, (4.7, v, 8.7), c, .05) for v in (1.0, 4.0)]
    grue(B, M, 2.6, -3.4, 0, (4.7, 2.5, 11.4), c); tas(B, m, -5.2, 4.6, 1.9, 1.7, 4); baraque(B, M, -4.6, -5.6, 0)
    [B.barre(M.acier, (-6.6, -2.2 + .45 * k, .25), (-3.0, -2.2 + .45 * k, .25), .26) for k in range(4)]; [B.cub(M.t_bleu if k else M.t_gris, 4.4, 6.8, -6.6 + 0 * k, -5.0, .1 + .9 * k, .95 + .9 * k) for k in range(2)]


def gravier_c2(B, M, rng): gravier_c(B, M, rng, 2)
def gravier_c3(B, M, rng): gravier_c(B, M, rng, 3)


def gravier_w(B, M, rng):   # concasseur en montage : dalle coulée, charpente debout, grue mobile qui pose la trémie, pièces au sol
    m = m_(M, 'gravier', (.33, .335, .34), .3); site(B, M, m_(M, 'graviers', (.345, .325, .30)), 91, gradins(91)); pelle(B, M, -4.0, -.6, 1, .8); tas(B, m, -4.6, -5.0, 1.9, 2.0, 2); tas(B, m, 6.0, 5.2, 1.6, 1.7, 1)
    B.cub(M.beton, -2.4, 3.4, .2, 3.6, 0, .34); q = Loc(B, .4, 1.9, 0); [B.barre(M.acier, q.p(u, v, .3), q.p(u, v, 2.3), .2) for u in (-2.2, 0, 2.2) for v in (-.9, .9)]; [B.barre(M.acier, q.p(-2.2, v, 2.3), q.p(2.2, v, 2.3), .2) for v in (-.9, .9)]; q.box(M.t_vert, -.9, 1.0, -.95, .95, 2.4, 3.6)
    zc = 6.2; q.profil(M.jaune, [(-2.9, zc), (-1.0, zc), (-1.3, zc - 1.4), (-2.4, zc - 1.4)], -1.15, 1.15); top = V((-1.55, 1.9, 10.6)); [B.barre(M.noir, (x, y, zc), tuple(top), .05) for x in (-2.4, -.7) for y in (.9, 2.9)]
    grue(B, M, 3.6, -2.4, 0, (-1.55, 1.9, 11.0), top)
    [B.cub(M.t_vert if k % 2 else M.acier, -.6 + .9 * k, .1 + .9 * k, -6.4, -3.9, .12, .55 + .2 * (k % 2)) for k in range(4)]; tapis(B, M, (3.6, -6.4, .75), (6.9, -4.6, .75), .7, (), None)


def qgravel(B, M, rng):   # carrière simple : front de taille, pelle, tombereau, tas ; le concasseur vient avec l'amélioration (gravier_c)
    m = m_(M, 'gravier', (.33, .335, .34), .3); site(B, M, m_(M, 'graviers', (.345, .325, .30)), 91, gradins(91)); pelle(B, M, -.6, .9, 0, .95); tombereau(B, M, 1.4, -1.9, 0, m); tas(B, m, -4.2, -.6, 2.2, 2.3, 1); tas(B, m, -3.6, -5.2, 2.0, 2.0, 2); tas(B, m_(M, 'sable', (.52, .44, .31), .2), 5.6, -5.0, 1.8, 1.8, 3); chargeuse(B, M, .6, -5.6, 2, None, m)


def qlime(B, M, rng):   # calcaire : front clair, four à chaux vertical, silo
    m = m_(M, 'calcaire', (.68, .645, .56), .25); site(B, M, m_(M, 'calcaires', (.55, .505, .42)), 97, gradins(97)); B.lathe(M.beton_c, 4.6, 4.6, [(1.75, 0), (1.55, 5.0), (1.25, 8.2)], 28, closed=False); B.cyl(M.t_gris, 4.6, 4.6, 8.2, 9.4, 1.5, 24); [U.garde(B, M.jaune, 2.9, 6.3, 2.9, 6.3, z, .9) for z in (5.0,)]; tapis(B, M, (1.0, 1.6, 1.0), (4.0, 3.8, 9.0), .7, (.35, .7)); U.silo(B, M, 6.4, 1.0, 5.6, 1.0, ech=False)
    tas(B, m, .4, .4, 1.6, 1.4, 1); concasseur(B, M, -.6, -3.4, 0, [((2.6, -3.4, 2.0), (5.0, -4.6, 3.0))]); tas(B, m, 5.2, -5.2, 1.9, 2.1, 2); pelle(B, M, -4.2, -1.0, 1, .8); tombereau(B, M, -3.6, -6.4, 0, m)


def qsilica(B, M, rng):   # sable de silice : pelle au pied du front, crible, trois cônes, camion
    m = m_(M, 'silice', (.80, .745, .61), .15, .6); site(B, M, m_(M, 'silices', (.72, .64, .48), .2, .6), 103, gradins(103, (1.2, 2.4, 3.6))); concasseur(B, M, .6, 1.6, 0, [((3.8, 1.6, 2.0), (6.0, -.8, 3.4)), ((.6, .5, 1.6), (.4, -2.8, 3.1))], M.t_bleu); tas(B, m, 6.0, -1.7, 1.75, 2.2, 1); tas(B, m, .4, -3.8, 2.1, 2.2, 2); pelle(B, M, -4.0, -.8, 1, .8); U.camion(B, M, .4, -6.1, 0, M.t_gris, M.caisses[0], 5.0, 'benne'); chargeuse(B, M, -4.4, -4.6, 0, None, m)


def qclay(B, M, rng):   # argile : front ocre, séchoir ouvert où l'argile mûrit, pelle, briques empilées
    m = m_(M, 'argile', (.345, .165, .078), .3, .6); site(B, M, m_(M, 'argiles', (.315, .175, .095), .3, .6), 109, gradins(109, (1.1, 2.3, 3.4))); x0, x1, y0, y1, h = 0.6, 7.2, 2.4, 6.9, 3.8; U.murs(B, M, M.bardage6, x0, x1, y1 - .2, y1, h); [B.barre(M.bois5, (x, y0 + .15, 0), (x, y0 + .15, h), .24) for x in (.8, 2.9, 5.0, 7.0)]; [B.barre(M.bois5, (7.0, y, 0), (7.0, y, h), .22) for y in (4.6,)]; U.pignon(B, M, M.bardage6, x0, x1, y0, y1, h, 1.4, 'x', M.tuile6); tas(B, m, 3.6, 4.6, 1.9, 1.7, 2)
    pelle(B, M, -3.4, -.6, 1, .82); tombereau(B, M, 1.6, -1.6, 0, m); tas(B, m, -4.6, -5.2, 2.0, 1.8, 4); [B.cub(M.br_o, 2.2 + 1.5 * i, 3.4 + 1.5 * i, -5.9, -4.8, .08, 1.15 - .3 * (i == 2)) for i in range(3)]; arbres(B, M, rng, [(6.9, -.6, 0, .55)])


def mnicr(B, M, rng):   # nickel et chrome : deux minerais, concasseur, pelle
    a, b = m_(M, 'nickel', (.155, .195, .115)), m_(M, 'chrome', (.085, .085, .095)); site(B, M, m_(M, 'nickels', (.245, .155, .10)), 113, gradins(113)); concasseur(B, M, .6, 2.0, 0, [((3.8, 2.0, 2.0), (6.0, -.4, 3.2)), ((.6, .9, 1.6), (.2, -2.4, 3.0))]); tas(B, a, 5.9, -1.4, 1.8, 2.2, 1); tas(B, b, .1, -3.4, 2.0, 2.2, 2); pelle(B, M, -4.0, -.8, 1, .8); tombereau(B, M, 4.2, -5.5, 0, a); tas(B, a, -4.6, -4.8, 1.7, 1.5, 3)


def mbauxite(B, M, rng):   # bauxite : latérite rouge, trommel laveur, bassin de boues
    m = m_(M, 'bauxite', (.30, .092, .042)); site(B, M, m_(M, 'bauxites', (.30, .125, .066)), 127, gradins(127, (1.2, 2.5, 3.8))); U.cylh(B, M.t_bleu, (-.6, 2.4, 2.6), (3.6, 2.4, 2.2), .95, 24); [B.barre(M.acier, (x, y, 0), (x, y, 1.8), .18) for x in (-.4, 1.5, 3.4) for y in (1.5, 3.3)]; tapis(B, M, (-3.6, 1.8, .8), (-.6, 2.4, 3.3), .7, (.5,)); tapis(B, M, (3.6, 2.4, 1.8), (6.0, .2, 3.0), .7, (.55,)); tas(B, m, 6.0, -.8, 1.75, 2.0, 1)
    bassin(B, M, .4, 6.6, -6.8, -3.6, M.boue_r); pelle(B, M, -4.0, -1.0, 1, .8); tombereau(B, M, -3.4, -5.0, 0, m)


# ------------------------------------------------------------------------------------------------ bassins, puits, forêt
def mlithium(B, M, rng):   # saumure de lithium : bassins d'évaporation du bleu au jaune, station de pompage, sel blanc
    site(B, M, m_(M, 'lithiums', (.56, .51, .42), .2, .6), 131, None, .05); E = [S('lit%d' % i, c, .08, bevel=0) for i, c in enumerate(((.045, .23, .29), (.07, .32, .32), (.20, .42, .30), (.50, .50, .17)))]; P = ((-7.0, -.4, 1.8, 7.0), (-7.0, -.4, -3.0, 1.4), (.0, 5.2, -3.0, 1.4), (-7.0, -.4, -7.0, -3.4)); [bassin(B, M, *p, E[i], .3, .3, m_(M, 'digue', (.66, .62, .54), .2, .6)) for i, p in enumerate(P)]
    bati(B, M, rng, 1.0, 5.6, 3.4, 6.9, 3.2, M.t_clair, None, .8); U.cuve(B, M, 6.7, 2.4, 2.8, .85, M.galva, False); U.conduite(B, M.galva, [(.2, 4.4, .55), (1.0, 4.4, .55)], .13); U.conduite(B, M.galva, [(5.8, 1.6, .5), (5.8, -4.0, .5), (.2, -4.0, .5)], .11); w = m_(M, 'sel', (.84, .83, .80), .1, .4); tas(B, w, 2.6, -5.6, 1.6, 1.6, 1); tas(B, w, 5.4, -5.8, 1.3, 1.2, 2)


def qsalt(B, M, rng):   # salins : tables salantes, montagne de sel et tapis, chargeuse
    w = m_(M, 'sel', (.84, .83, .80), .1, .4); site(B, M, m_(M, 'sels', (.62, .57, .49), .25, .6), 137, None, .05); E = [S('sal%d' % i, c, .07, bevel=0) for i, c in enumerate(((.42, .30, .28), (.30, .34, .36), (.50, .40, .37)))]; [bassin(B, M, x, x + 4.6, -7.0, -2.6, E[i], .24, .22, m_(M, 'digue', (.66, .62, .54), .2, .6)) for i, x in enumerate((-7.2, -2.4, 2.4))]
    tas(B, w, -3.0, 3.2, 4.0, 4.3, 1, 40, 12); tapis(B, M, (3.0, 1.0, .9), (-2.4, 2.9, 5.2), .8, (.3, .62)); chargeuse(B, M, 5.6, .8, 2, None, w); bati(B, M, rng, 3.2, 7.2, 3.6, 6.9, 3.2, M.bardage6, M.tuile6, 1.2)


def well(B, M, rng):   # puits de pétrole : pompe à balancier, deux bacs dans leur cuvette, réchauffeur
    site(B, M, m_(M, 'petroles', (.33, .295, .24), .35, .8), 139, None, .04); g = M.vert_p; B.cub(M.beton, -6.6, 2.6, 1.6, 4.4, 0, .4); y = 3.0
    for s in (-.7, .7): B.barre(g, (-2.6, y + s, .4), (-1.7, y + s * .4, 5.2), .24); B.barre(g, (-.6, y + s, .4), (-1.5, y + s * .4, 5.2), .24); B.barre(g, (-2.2, y + s * .75, 2.4), (-1.05, y + s * .75, 2.4), .14)
    a, b = V((-5.6, y, 6.0)), V((1.0, y, 5.0)); d = (b - a).normalized(); n = V((0, 0, 1)); B.cub(g, -1.9, -1.3, y - .35, y + .35, 5.1, 5.5); [B.barre(g, a + n * k, b + n * k, .30) for k in (-.12, .22)]
    c = V((-5.7, y, 6.0)); arc = [c + V((-1.0 * math.cos(t), 0, 1.55 * math.sin(t))) for t in [(-1.0 + 2.0 * i / 8) for i in range(9)]]; [B.barre(g, p, q, .44) for p, q in zip(arc, arc[1:])]; [B.barre(g, a, p, .15) for p in (arc[0], arc[4], arc[8])]; B.barre(M.noir, (-6.6, y, 5.9), (-6.6, y, 1.5), .07); B.cyl(M.rouge, -6.6, y, 0, 1.3, .26, 14); B.barre(M.rouge, (-7.1, y, .9), (-6.1, y, .9), .2)
    B.cub(M.gris_f, .4, 2.3, y - .75, y + .75, .4, 1.9); [(B.barre(M.jaune, (1.3, y + s * .95, 1.6), (.4, y + s * .95, 2.6), .38), B.barre(g, (.6, y + s * .8, 2.3), (.95, y + s * .4, 4.95), .15), B.cub(M.jaune, -.35, .5, y + s * .95 - .12, y + s * .95 + .12, 2.2, 3.4)) for s in (-1, 1)]; B.cub(M.t_bleu, 2.7, 4.2, y - .6, y + .6, .1, 1.5)
    bassin(B, M, -.6, 7.2, -6.8, -1.8, M.beton, .06, .22); [U.cuve(B, M, x, -4.3, 3.8, 1.55, M.blanc, i == 0) for i, x in enumerate((1.5, 5.1))]; U.conduite(B, M.galva, [(-6.6, 2.4, .4), (-6.6, -.6, .4), (1.4, -.6, .4), (1.4, -2.8, .4)], .13); U.cylh(B, M.galva, (-6.0, -3.6, 1.2), (-2.6, -3.6, 1.2), .72, 24); [B.cub(M.beton, x - .2, x + .2, -4.2, -3.0, 0, .7) for x in (-5.2, -3.4)]; U.chem_acier(B, M, -5.4, -3.6, 4.2, .16, 1.8, True, None, False); U.fourgon(B, M, -3.9, -6.3, 0)


def gwell(B, M, rng):   # puits de gaz : tête de puits, séparateurs, tour de déshydratation, armoires, clôture
    site(B, M, m_(M, 'gazs', (.44, .415, .37), .3, .9), 149, None, .04); B.cub(M.beton, -6.6, -3.0, 2.2, 5.8, 0, .3); x, y = -4.8, 4.0; B.cyl(M.rouge, x, y, .3, 3.4, .22, 16); [B.cyl(M.galva, x, y, z, z + .16, .42, 16) for z in (.6, 1.3, 2.1, 2.9)]; [(B.barre(M.rouge, (x - 1.1, y, z), (x + 1.1, y, z), .24), [(B.cyl(M.galva, x + s, y, z - .24, z + .24, .2, 12), U.cylh(B, M.jaune, (x + s, y - .5, z), (x + s, y - .42, z), .32, 16), B.barre(M.jaune, (x + s, y - .45, z), (x + s, y, z), .07)) for s in (-.9, .9)]) for z in (1.75, 2.6)]; B.cyl(M.jaune, x, y, 3.4, 3.5, .36, 16)
    for i, yy in enumerate((5.4, 3.4)): U.cylh(B, M.blanc, (.2, yy, 1.7), (5.6, yy, 1.7), .78, 28, .4); [B.cub(M.beton, xx - .22, xx + .22, yy - .7, yy + .7, 0, 1.05) for xx in (1.3, 4.5)]; B.cyl(M.galva, 2.9, yy, 2.4, 3.2, .18, 12)
    U.conduite(B, M.galva, [(-3.7, 4.0, 1.75), (-1.4, 4.0, 1.75), (-1.4, 5.4, 1.75), (-.2, 5.4, 1.75)], .15); U.conduite(B, M.jaune, [(6.0, 3.4, 1.7), (6.9, 3.4, 1.7), (6.9, -1.4, .6), (4.6, -1.4, .6)], .15)
    B.cyl(M.blanc, 3.6, -1.6, .4, 6.8, .62, 24); B.lathe(M.blanc, 3.6, -1.6, [(.62, 6.8), (.42, 7.15), (.05, 7.3)], 24, closed=False); B.cyl(M.beton, 3.6, -1.6, 0, .4, .95, 24); U.echelle(B, M.jaune, 4.3, -1.9, .4, 6.6); [B.cyl(M.galva, 3.6, -1.6, z, z + .1, .8, 20) for z in (2.4, 4.6)]; U.cuve(B, M, -.6, -1.6, 3.0, 1.15, M.blanc, False)
    B.cub(M.t_vert6, -6.8, -3.0, -3.2, -1.0, .15, 2.7); F = U.FY(-3.2, -6.8); U.porte(B, M, F, 1.0, .9, 2.0, M.t_anth, False); U.boite_f(B, M.grille, F, 2.1, 3.4, 1.0, 2.0, -.03, .02); U.fourgon(B, M, 1.6, -5.2, 0); [U.cloture(B, M, p, q, 2.0) for p, q in (((-7.5, -7.2), (-1.4, -7.2)), ((4.6, -7.2), (7.5, -7.2)), ((7.5, -7.2), (7.5, 7.4)))]


def logging(B, M, rng):   # scierie forestière : hangar ouvert, piles de grumes, planches, chargeur à grumes, sciure
    site(B, M, m_(M, 'scierie', (.30, .22, .135), .4), 151, None, .06); bt = S('bout_g', (.62, .43, .235), .85, bevel=0); ec = L.mat_bois('ecorce6', (.20, .125, .075), (.13, .08, .05), 1.0); ec2 = L.mat_bois('ecorce6b', (.28, .18, .105), (.19, .12, .075), 1.0)
    def grumes(x, y, l, n, ax=0):
        for j in range(n):
            for i in range(n - j):
                r = .36 * rng.uniform(.86, 1.08); o = (i + j / 2 - (n - 1) / 2) * .78; z = .38 + j * .66; q0, q1 = ((x - l / 2 + rng.uniform(-.2, .2), y + o, z), (x + l / 2 + rng.uniform(-.2, .2), y + o, z)) if not ax else ((x + o, y - l / 2 + rng.uniform(-.2, .2), z), (x + o, y + l / 2 + rng.uniform(-.2, .2), z)); U.cylh(B, rng.choice((ec, ec2)), q0, q1, r, 12); d = (V(q1) - V(q0)).normalized() * .012; U.cylh(B, bt, V(q0) - d, V(q0), r * .93, 12); U.cylh(B, bt, V(q1), V(q1) + d, r * .93, 12)
    x0, x1, y0, y1, h = -7.0, 1.4, 1.8, 6.9, 4.0; U.murs(B, M, M.bardage6, x0, x1, y1 - .2, y1, h); B.cub(M.bardage6, x0 + .01, x0 + .2, y0, y1 - .21, 0, h - .02); [B.barre(M.bois5, (x, y0 + .15, 0), (x, y0 + .15, h), .26) for x in (-6.8, -4.1, -1.4, 1.2)]; B.barre(M.bois5, (x0, y0 + .15, h - .12), (x1, y0 + .15, h - .12), .24); B.barre(M.bois5, (1.2, 4.4, 0), (1.2, 4.4, h), .24); U.pignon(B, M, M.bardage6, x0, x1, y0, y1, h, 1.6, 'x')
    B.cub(M.acier, -5.6, .2, 3.4, 4.3, .5, .8); U.cylh(B, ec2, (-4.6, 3.85, 1.18), (-1.0, 3.85, 1.18), .36, 14); B.cub(M.jaune, -2.6, -1.9, 3.0, 4.7, .8, 2.7); [B.cub(M.bois5, 3.2 + 2.2 * i, 5.0 + 2.2 * i, 3.4, 6.8, .2 + .42 * j, .54 + .42 * j) for i in range(2) for j in range(4 - i)]; [B.cub(M.gris_f, 3.2 + 2.2 * i, 5.0 + 2.2 * i, y, y + .2, 0, .2) for i in range(2) for y in (3.8, 6.0)]
    grumes(-4.2, -2.0, 5.4, 4); grumes(-3.6, -5.6, 5.0, 4); grumes(5.8, -.6, 4.2, 3, 1); q = Loc(B, 1.6, -4.0, 1); chargeuse(B, M, 1.7, -3.8, 1, M.orange5); tas(B, m_(M, 'sciure', (.66, .49, .29), .15, .5), 5.2, -5.2, 1.7, 1.5, 3); None


def treillis(B, m, x, y, w, h, n, haut=.35, e=.2):   # tour en treillis à quatre faces, qui s'affine vers le haut
    pt = lambda k, z: V((x + (-w, w, w, -w)[k] * (1 - (1 - haut) * z / h), y + (-w, -w, w, w)[k] * (1 - (1 - haut) * z / h), z))
    for k in range(4):
        B.barre(m, pt(k, 0), pt(k, h), e)
        for i in range(n): a, b = h * i / n, h * (i + 1) / n; B.barre(m, pt(k, b), pt((k + 1) % 4, b), e * .6); B.barre(m, pt(k, a), pt((k + 1) % 4, b), e * .45); B.barre(m, pt((k + 1) % 4, a), pt(k, b), e * .45)


def mine_wp(B, M, rng):   # chantier d'un puits : appareil de forage, tiges sur râtelier, bacs à boue, groupe électrogène
    sol = m_(M, 'chs', (.27, .205, .145)); site(B, M, sol, 63, None, .10); x, y = -1.6, 2.2; B.cub(M.beton_c, -4.6, 1.4, -.6, 5.0, 0, .25)
    [B.barre(M.acier, (x + u, y + v, .2), (x + u, y + v, 2.2), .28) for u in (-2, 0, 2) for v in (-1.9, 1.9)]; B.cub(M.jaune, x - 2.3, x + 2.3, y - 2.2, y + 2.2, 2.2, 2.45); U.garde(B, M.jaune, x - 2.2, x + 2.2, y - 2.1, y + 2.1, 2.45, 1.0, False)
    class T:   # la tour part du plancher de forage
        def barre(s, m, a, b, e): B.barre(m, V(a) + V((0, 0, 2.45)), V(b) + V((0, 0, 2.45)), e)
    treillis(T(), M.rouge, x, y, 1.5, 12.5, 6); B.cub(M.jaune, x - .7, x + .7, y - .7, y + .7, 14.9, 15.4); B.cub(M.gris_f, x - .35, x + .35, y - .35, y + .35, 9.2, 10.2); [B.barre(M.noir, (x + d, y, 10.2), (x + d, y, 14.9), .05) for d in (-.2, .2)]; B.barre(M.galva, (x, y, .3), (x, y, 9.2), .18)
    B.cub(M.t_bleu, x + 2.5, x + 4.3, y - 1.4, y + .2, .25, 2.0); U.escal(B) if False else None; [B.barre(M.galva, (x + 2.3 + .0, y - 2.4 + d, 2.4), (x + 4.8, y - 2.4 + d, .1), .09) for d in (0, .9)]; [B.cub(M.galva, x + 2.4 + .4 * i, x + 2.75 + .4 * i, y - 2.4, y - 1.5, 2.2 - .37 * i, 2.26 - .37 * i) for i in range(6)]
    [B.cub(M.bois5, q, q + .3, -5.0, -2.2, .05, .45) for q in (-2.6, 1.6)]; [U.cylh(B, M.galva if (i + j) % 3 else M.rouille6, (-3.6, -4.7 + .42 * i + .2 * j, .62 + .34 * j), (2.8, -4.7 + .42 * i + .2 * j, .62 + .34 * j), .17, 10) for j in range(3) for i in range(6 - j)]
    [(B.cub(M.t_vert6, 4.6, 7.2, 1.0 + 2.6 * i, 3.2 + 2.6 * i, .1, 1.7), B.cub(M.boue, 4.75, 7.05, 1.15 + 2.6 * i, 3.05 + 2.6 * i, 1.5, 1.72)) for i in range(2)]; U.conduite(B, M.galva, [(x + 1.4, y + 1.0, .7), (4.6, y + 1.0, .7)], .13)
    baraque(B, M, -4.8, -6.5, 0); U.camion(B, M, 3.4, -6.5, 0, None, None, 6.4, 'plateau') if False else U.fourgon(B, M, 1.6, -6.7, 0); [U.cuve(B, M, 6.2, yy, 2.2, .8, M.blanc, False) for yy in (-1.0, -3.0)]


def mine_wc(B, M, rng):   # ouverture d'une carrière : terre décapée, premier gradin, pelle et tombereau, machine livrée en pièces
    sol = m_(M, 'chs', (.27, .205, .145)); m = m_(M, 'cht', (.215, .15, .10)); site(B, M, m_(M, 'chc', (.36, .315, .245)), 65, gradins(65, (1.0, 2.3), 2.6, (-8, 8), 6.2)); pelle(B, M, -2.4, 1.9, 0, 1.0); tombereau(B, M, 4.6, -.2, 0, m); tas(B, m, 5.4, 4.8, 2.2, 2.3, 4); tas(B, m, -5.4, -2.6, 1.7, 1.5, 2); tas(B, sol, .6, 1.0, 1.3, 1.1, 6)
    baraque(B, M, -4.6, -5.8, 0); [B.cub(M.t_vert6 if k % 2 else M.jaune, 1.0 + 1.2 * k, 1.9 + 1.2 * k, -6.6, -4.2, .15, .8 + .25 * (k % 2)) for k in range(3)]; tapis(B, M, (5.2, -6.6, .8), (6.9, -3.4, .8), .7, (), None); [B.cyl(M.orange5, xx, yy, .05, .75, .13, 8) for xx, yy in ((-1.6, -4.6), (-1.6, -6.4), (.2, -3.4))]


def mine_wb(B, M, rng):   # chantier du camp de bûcherons : clairière ouverte, souches, charpente de bois levée, premières planches
    site(B, M, m_(M, 'scierie', (.30, .22, .135), .4), 67, None, .06); bo = M.bois5; x0, x1, y0, y1, h = -6.8, 1.4, 1.8, 6.8, 4.0; ym = (y0 + y1) / 2; X = [x0 + (x1 - x0) * i / 3 for i in range(4)]
    [(B.barre(bo, (x, y, 0), (x, y, h), .28), B.cub(M.beton, x - .28, x + .28, y - .28, y + .28, 0, .2)) for x in X for y in (y0, y1)]; [B.barre(bo, (x0, y, h), (x1, y, h), .26) for y in (y0, y1)]
    for i, x in enumerate(X[:3]): B.barre(bo, (x, y0, h), (x, y1, h), .24); B.barre(bo, (x, y0 - .3, h - .1), (x, ym, h + 1.7), .2); B.barre(bo, (x, y1 + .3, h - .1), (x, ym, h + 1.7), .2); B.barre(bo, (x, ym, h), (x, ym, h + 1.7), .2)
    B.barre(bo, (X[0], ym, h + 1.7), (X[2], ym, h + 1.7), .22); [B.barre(bo, (X[0], y0 + (ym - y0) * t, h + 1.7 * t + .12), (X[1], y0 + (ym - y0) * t, h + 1.7 * t + .12), .1) for t in (.15, .4, .65, .9)]; B.barre(bo, (X[0], y1, .3), (X[1], y1, h - .2), .14); B.barre(bo, (X[0], y0, h - .2), (X[1], y0, .3), .14)
    c = (X[3], ym, 8.6); [B.barre(bo, (X[3], a, 6.4), (X[3], b, 7.9 if b == ym else 6.4), .2) for a, b in ((y0 - .2, ym), (y1 + .2, ym), (y0 - .2, y1 + .2))]; grue(B, M, 3.6, -1.2, 0, (X[3], ym, 10.0), c)
    [B.cub(M.bois_c6, 4.0, 6.9, 3.6, 6.4, .2 + .4 * j, .52 + .4 * j) for j in range(3)]; ec = L.mat_bois('ecorce6', (.20, .125, .075), (.13, .08, .05), 1.0); bt = S('bout_g', (.62, .43, .235), .85, bevel=0)
    [(B.cyl(ec, a, b, 0, .5, .36, 12), B.cyl(bt, a, b, .5, .52, .33, 12)) for a, b in ((-6.4, -1.6), (-3.4, -2.6), (-5.4, -4.4), (6.7, 1.0))]; [(U.cylh(B, ec, (-1.4, -4.4 - .8 * i, .4), (3.2, -4.4 - .8 * i, .4), .36, 12), U.cylh(B, bt, (3.2, -4.4 - .8 * i, .4), (3.22, -4.4 - .8 * i, .4), .33, 12)) for i in range(3)]; baraque(B, M, -4.8, -6.4, 0)


def epu_scierie(B, M, rng):   # camp de bûcherons fermé : hangar vide, souches, jeunes plants en rangs
    dormant(logging, ((6.4, -1.2, 2.8, .85),), ((-6.8, .6), (2.6, 1.0), (6.8, -6.2)), None, False, False)(B, M, rng); ec, bt = L.mat_bois('ecorce6', (.20, .125, .075), (.13, .08, .05), 1.0), S('bout_g', (.62, .43, .235), .85, bevel=0)
    [(B.cyl(ec, a, b, 0, .55, .36, 12), B.cyl(bt, a, b, .55, .57, .33, 12)) for a, b in ((-6.2, -1.4), (-1.0, -1.0), (2.8, -1.8), (5.0, 1.6))]
    for i in range(6):
        for j in range(3): x, y, h = -5.8 + 1.9 * i + rng.uniform(-.15, .15), -5.9 + 1.6 * j + rng.uniform(-.15, .15), rng.uniform(.9, 1.5); [B.lathe(M.gazon, x, y, [(h * .34 * (1 - .28 * k), .12 + h * .28 * k), (.02, .12 + h * (.45 + .28 * k))], 10, closed=False) for k in range(3)]; B.cyl(ec, x, y, 0, .2, .05, 6)


def _friche(B, M, rng, L_, n=26, libre=None):   # végétation qui a repris : arbustes et jeunes arbres
    arbres(B, M, rng, L_)
    for _ in range(n):
        x, y = rng.uniform(-7, 7), rng.uniform(-7, 7)
        if not libre or libre(x, y): U.buisson(B, M, x, y, rng.uniform(.25, .5), rng)


def epu_c(B, M, rng, roche=('graviers', (.345, .325, .30))):   # carrière épuisée et remise en eau : plan d'eau au pied des gradins enherbés, roseaux, jeunes arbres, clôture
    R = lambda x, y: math.hypot((x - .6) / 5.0, (y + .9) / 4.1) + .10 * bruit(x, y, .5, 5); gr = gradins(91); rive = lambda x, y: gr(x, y) + .55 * max(0, min(1, (R(x, y) - .92) / .16))
    site(B, M, m_(M, *roche), 91, gr, .02, 84, False); site(B, M, m_(M, 'friche', (.088, .112, .031), .9), 91, lambda x, y: rive(x, y) - gr(x, y) + (.10 if R(x, y) > 1 else -.05) + max(0, .55 * bruit(x, y, .7, 31)) * (y > 1), .08); P = [(.6 + 5.4 * math.cos(6.2832 * i / 40), -.9 + 4.45 * math.sin(6.2832 * i / 40), .36) for i in range(40)]; B.add(M.eau6, P, [tuple(range(40))], False)
    ro = S('roseau6', (.26, .28, .08), .9, bevel=0)
    for _ in range(90):
        t = rng.uniform(0, 6.28); k = rng.uniform(.93, 1.03); x, y = .6 + 5.0 * k * math.cos(t), -.9 + 4.1 * k * math.sin(t)
        if math.sin(t * 2.3 + 1) > .1: B.barre(ro, (x, y, .3), (x + rng.uniform(-.12, .12), y + rng.uniform(-.12, .12), rng.uniform(.9, 1.5)), .05)
    _friche(B, M, rng, [(-6.4, 6.2, 3.4, 1.0), (-3.6, 6.6, 2.8, .85), (6.6, 6.0, 3.6, 1.05), (-6.6, 1.0, 2.6, .8), (6.9, -5.6, 2.8, .85)], 34, lambda x, y: R(x, y) > 1.2)
    B.cub(M.bois5, -5.6, -3.9, -6.2, -5.7, .95, 1.05); [B.cub(M.bois5, x, x + .14, -6.1, -5.8, .4, .95) for x in (-5.5, -4.15)]; [U.cloture(B, M, a, b, 1.3) for a, b in (((-7.4, -7.3), (-1.2, -7.3)), ((1.2, -7.3), (7.4, -7.3)))]


def epu_p(B, M, rng):   # puits rebouché : dalle de béton, tête scellée et sa clôture, prairie revenue, ancien chemin
    site(B, M, m_(M, 'friche', (.088, .112, .031), .9), 139, None, .09); ch = m_(M, 'chemin6', (.33, .295, .24), .4); B.cub(ch, -5.2, -3.4, -7.2, 1.0, .0, .13); B.cub(M.beton, -6.4, -2.2, 1.0, 5.0, 0, .22); x, y = -4.3, 3.0
    B.cub(M.beton_c, x - .7, x + .7, y - .7, y + .7, .2, .5); B.cyl(M.rouille6, x, y, .5, 1.3, .24, 16); B.cyl(M.galva, x, y, 1.3, 1.45, .42, 16); [U.cloture(B, M, a, b, 1.6) for a, b in (((-6.6, .9), (-2.0, .9)), ((-2.0, 1.0), (-2.0, 5.1)), ((-2.0, 5.2), (-6.6, 5.2)), ((-6.6, 5.1), (-6.6, 1.0)))]
    B.cub(M.beton, .4, 6.0, -5.0, -1.4, 0, .16); _friche(B, M, rng, [(3.6, 4.6, 3.4, 1.0), (6.4, 2.4, 2.8, .85), (.6, 6.2, 2.6, .8), (-6.8, -3.6, 3.0, .9), (6.6, -6.4, 2.6, .8)], 30, lambda a, b: not (-6.9 < a < -1.7 and b > .6) and not (0 < a < 6.3 and -5.3 < b < -1.1) and not (-5.6 < a < -3 and b < 1.2)); [U.buisson(B, M, a, b, .3, rng) for a, b in ((1.6, -3.2), (4.4, -2.2), (3.2, -4.4))]


def dormant(fn, arb=(), buis=(), eau=None, sel=False, grumes=True):   # le même site, arrêté : ses bâtiments restent, engins partis, tas enherbés, bassins stagnants ou à sec, clôture devant
    def f(B, M, rng):
        G = globals(); K = {k: G[k] for k in ('site', 'tas', 'pelle', 'tombereau', 'chargeuse', 'S', 'tapis')}; fg = U.fourgon; cm = U.camion; cy = U.cylh; M.v_allumee = M.v_shed; v = m_(M, 'friche', (.088, .112, .031), .9); rien = lambda *a, **k: None
        def sol(B, M, so, g, front=None, amp=.1, n=84, piq=True):
            K['site'](B, M, so, g, front, .02, n, False); fr = front or (lambda x, y: 0); K['site'](B, M, v, g, lambda x, y: fr(x, y) + (.05 if fr(x, y) < .4 else -.05) + .34 * bruit(x, y, .55, g + 7) - (0 if fr(x, y) < .4 else .05), .06, n)
        def mat(nom, c, *a, **k): return K['S'](nom + '_d', eau, .92, bevel=0) if nom[:3] in ('lit', 'sal') else K['S'](nom + '_d', c, *a, **k)
        try:
            G.update(site=sol, tas=(rien if sel else lambda B, m, x, y, r, h, *a: K['tas'](B, v, x, y, r, h * .62, *a)), pelle=rien, tombereau=rien, chargeuse=rien, S=mat); U.fourgon = U.camion = rien; U.cylh = cy if grumes else rien; G.update(tapis=rien if sel else K['tapis']); fn(B, M, rng)
        finally: G.update(K); U.fourgon = fg; U.camion = cm; U.cylh = cy
        arbres(B, M, rng, list(arb) + [(x, y, 0, rng.uniform(.28, .5)) for x, y in buis]); [U.cloture(B, M, a, b, 1.7) for a, b in (((-7.4, -7.3), (2.0, -7.3)), ((5.0, -7.3), (7.4, -7.3)))]; B.cub(M.beton, 2.4, 4.6, -7.5, -7.0, 0, .8)
    return f


BUIS = ((-6.6, -1.6), (-5.2, -6.2), (-.6, -6.4), (1.6, -2.2), (3.2, -3.4), (6.6, -3.2), (6.2, -6.0), (.6, -4.0), (4.6, -1.2), (-6.9, .8)); ARB = ((-6.6, -5.0, 2.6, .8), (5.6, -4.8, 3.2, .95), (2.4, -5.0, 2.4, .75)); BAS = ((7.2, -3.0), (7.2, 5.6), (-7.3, 7.2), (6.4, -6.2))
EPU = {'fer': dormant(miron, ARB, BUIS), 'charbon': dormant(mcoal, ARB, BUIS), 'or': dormant(mgold, ((-6.6, -6.0, 2.8, .85), (.2, -5.6, 3.0, .9)), BUIS[:5]), 'zinc': dormant(mzinc, ARB, BUIS), 'graphite': dormant(mgraphite, ARB, BUIS), 'potasse': dormant(mpotash, ARB, BUIS), 'phosphate': dormant(mphos, ((-6.6, -6.0, 2.6, .8), (6.0, -5.6, 3.2, .95)), BUIS), 'argile': dormant(qclay, ((-6.4, -5.6, 2.8, .85), (.2, -4.6, 2.4, .75)), BUIS), 'calcaire': dormant(qlime, ((-6.4, -4.0, 2.8, .85), (2.2, -6.0, 2.4, .75)), BUIS),
    'sel': dormant(qsalt, ((-6.4, 5.6, 3.0, .9), (-2.0, 2.2, 2.6, .8)), BAS + ((-4.6, 1.2), (-.2, 5.0), (-3.6, 4.6), (1.8, .2)), (.30, .27, .20), True), 'lithium': dormant(mlithium, ((6.6, -6.0, 2.8, .85),), BAS + ((1.6, -5.4), (3.4, -4.8), (4.6, -6.0)), (.36, .31, .20), True),
    'cuivre': lambda B, M, g: epu_c(B, M, g, ('cuivres', (.235, .175, .12))), 'silice': lambda B, M, g: epu_c(B, M, g, ('silices', (.72, .64, .48), .2, .6)), 'nickel': lambda B, M, g: epu_c(B, M, g, ('nickels', (.245, .155, .10))), 'bauxite': lambda B, M, g: epu_c(B, M, g, ('bauxites', (.30, .125, .066))), 'gravier': epu_c, 'petrole': epu_p, 'scierie': epu_scierie}


LOTS = {k: (1, 1, f, 560) for k, f in (('fer', miron), ('charbon', mcoal), ('cuivre', mcopper), ('or', mgold), ('zinc', mzinc), ('graphite', mgraphite), ('potasse', mpotash), ('phosphate', mphos), ('gravier', qgravel), ('gravier_c', gravier_c), ('gravier_c2', gravier_c2), ('gravier_c3', gravier_c3), ('gravier_w', gravier_w), ('gravier_x1', gravier_x1), ('gravier_x2', gravier_x2), ('mine_w1', mine_w1), ('mine_w2', mine_w2), ('mine_wp', mine_wp), ('mine_wc', mine_wc), ('mine_wb', mine_wb), ('calcaire', qlime), ('silice', qsilica), ('argile', qclay), ('nickel', mnicr), ('bauxite', mbauxite), ('lithium', mlithium), ('sel', qsalt), ('petrole', well), ('gaz', gwell), ('scierie', logging))}
LOTS.update({'epu_' + k: (1, 1, f, 560) for k, f in EPU.items()})

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=40); ap.add_argument('--out', default='/tmp/mines'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat6():
        M = W6.plus(base()); M.t_vert6 = U.mat_tole('t_vert6', (.13, .25, .19), salete=.45); M.rouille6 = C.mat_metal('rouil6', (.19, .085, .05), .8, bruit=.5); M.acier_v = C.mat_metal('aciv6', (.065, .11, .095), .55, bruit=.3); M.acier_b = C.mat_metal('acib6', (.095, .14, .19), .5, bruit=.3); M.vert_p = S('vertp6', (.06, .17, .13), .5)
        M.bardage6 = L.mat_lames('bard6m', (.30, .20, .125), (.22, .145, .09), .2); M.tuile6 = L.mat_tuiles('tuile6m', (.46, .20, .11), (.34, .14, .08), (.12, .06, .04), .34, .24); M.eau6 = S('eau6l', (.03, .085, .085), .12, bevel=0); M.bois_c6 = S('boisc6m', (.52, .37, .22), .6); M.boue = S('boue6', (.33, .29, .22), .2, bevel=0); M.boue_r = S('boue6r', (.36, .125, .065), .15, bevel=0); return M
    U.matieres = mat6
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
