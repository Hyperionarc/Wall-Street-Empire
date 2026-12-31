#!/usr/bin/env python3
"""Hall des départs de l'aéroport, vue intérieure panoramique (même style que blender_magasins_int) : baie vitrée sur la piste, comptoirs, sièges, voyageurs. Aucun texte, aucune marque.
  python3 blender_aerogare_int.py --w 1680 --h 760 --spp 48 --out DOSSIER   -> int_aerogare.png ; --id centrale -> int_centrale.png (salle des machines)"""
import sys, os, math, argparse, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_magasins_int as MI
from blender_magasins_int import B, bpy, Vector, lin, mix, place, P, EM, R_MAT, R_MAT2, R_POLI, R_METAL
MI.LARG, MI.HT = 24.0, 6.6; HT = MI.HT


def avion(s, x, y, cap, k, teinte, sol=-.55):
    """long-courrier biréacteur : nez en (x, y), fuselage vers la droite, tourné de `cap` degrés ; cotes réelles en mètres multipliées par k, roues posées sur `sol`."""
    H, L = s.env.H, s.L; bl = lin('#eef1f3'); gr = lin('#c3cad0'); nac = lin('#e9edf0'); N = 44; LG = 64.0; R = 2.98
    def ray(u): return R * math.sqrt(max(0, 1 - max(0, 1 - u / 8.2) ** 2.1)) if u < 8.2 else R if u < 41 else R - (R - .32) * ((u - 41) / (LG - 41)) ** 1.35
    def axe(u): return -.62 * max(0, 1 - u / 8.2) ** 1.7 if u < 41 else (R - ray(u)) * .84
    def surf(u, a, d=0): q = ray(u) + d; return (k * u, -k * q * math.cos(a), k * (axe(u) + q * math.sin(a)))
    with place(s.env, x, y, cap, sol + 5.15 * k):
        U = [8.2 * (i / 16) ** 1.9 + .004 for i in range(17)] + [8.2 + 2.05 * i for i in range(1, 17)]; bord = lambda a: 50.5 - 3.2 * math.sin(a)   # limite de la livrée : les mailles de la queue suivent exactement cette ligne
        def st(j, a): return U[j] if j < 33 else 41 + (bord(a) - 41) * (j - 32) / 12 if j <= 44 else bord(a) + (LG - bord(a)) * (j - 44) / 14
        for j in range(58):
            for i in range(N):
                t0, t1 = 6.2832 * i / N, 6.2832 * (i + 1) / N; zz = math.sin((t0 + t1) / 2); c = teinte if j >= 44 else gr if zz < -.80 and j > 12 else bl; H.poly([surf(st(j, t0), t0), surf(st(j, t1), t1), surf(st(j + 1, t1), t1), surf(st(j + 1, t0), t0)], c, (.32, 0, 0))
        H.poly([surf(U[0], 6.2832 * i / N) for i in range(N)], bl, (.32, 0, 0)); H.poly([surf(LG, -6.2832 * i / N) for i in range(N)], P.anthracite, R_MAT)
        # pare-brise, hublots, portes
        vit = lin('#1a222c'); quad = lambda u0, u1, a0, a1, c, m, d=.02, e=None: s.M.poly([surf(u0, a0, d), surf(u1, a0, d), surf(u1 + (e or 0), a1, d), surf(u0 + (e or 0), a1, d)], c, m)
        [quad(u0, u1, a0, a1, vit, R_POLI, .03, e) for u0, u1, a0, a1, e in ((2.05, 2.95, .50, .92, .55), (3.05, 3.85, .46, .84, .35))]; [quad(u0, u1, math.pi - a0, math.pi - a1, vit, R_POLI, .03, e) for u0, u1, a0, a1, e in ((2.05, 2.95, .50, .92, .55),)]; s.M.poly([surf(2.02, .54, .03), surf(2.62, .96, .03), surf(2.62, math.pi - .96, .03), surf(2.02, math.pi - .54, .03)], vit, R_POLI)
        por = (6.6, 18.2, 34.5, 47.0); [quad(u, u + .30, .10, .24, vit, R_POLI) for u in [8.6 + .60 * i for i in range(63)] if all(not q - .45 < u < q + 1.35 for q in por)]
        for u in por: [quad(u + a, u + b, c, d, lin('#8f9aa3'), R_MAT) for a, b, c, d in ((0, .06, -.26, .42), (1.0, 1.06, -.26, .42), (0, 1.06, .40, .42), (0, 1.06, -.26, -.24))]; quad(u + .40, u + .66, .12, .24, vit, R_POLI)
        # ailes en flèche avec ailerettes, empennage : profils lofés
        prof = [(math.cos(math.pi * i / 9) * .5 + .5, (1 - (math.cos(math.pi * i / 9)) ** 2) ** .75 * (.62 if i else 0)) for i in range(10)]; pts = [(c, e) for c, e in prof] + [(c, -.38 * e / .62) for c, e in prof[-2:0:-1]]
        def aile(st, sg, c, haut=False): H.loft([[(k * (le + ch * u), k * (sg * v if not haut else e * ep), k * (z + (e * ep if not haut else 0))) if not haut else (k * (le + ch * u), k * e * ep, k * z) for u, e in pts] for v, le, ch, ep, z in st], c, (.34, .15, 0))
        for g in (-1, 1): aile([(1.6, 19.5, 13.6, 1.9, -1.95), (4.0, 21.2, 11.6, 1.5, -1.80), (10.0, 25.6, 7.6, .95, -1.30), (20.0, 32.4, 4.7, .52, -.45), (27.5, 37.6, 2.9, .30, .30), (29.2, 39.0, 2.3, .24, .70), (30.2, 40.6, 1.5, .18, 1.70), (30.6, 41.8, .8, .10, 2.70)], g, gr); aile([(.4, 54.2, 5.8, .75, 1.35), (9.2, 60.6, 2.4, .28, 2.05)], g, gr)
        aile([(0, 46.8, 12.0, .8, 2.35), (0, 50.0, 9.6, 1.0, 3.3), (0, 58.2, 4.3, .5, 11.6)], 1, teinte, True)
        # réacteurs : capot, lèvre, soufflante, tuyère et cône, pylône accroché au bord d'attaque
        for g in (-1, 1):
            v, z, u0 = g * 9.8, -2.75, 20.0; an = lambda u, q: [(k * u, k * (v + q * math.cos(6.2832 * i / 36)), k * (z + q * math.sin(6.2832 * i / 36))) for i in range(36)]
            H.loft([an(u0 + a, q) for a, q in ((.10, 1.42), (0, 1.55), (.12, 1.68), (.45, 1.80))], lin('#d5dade'), (.22, .9, 0)); H.loft([an(u0 + a, q) for a, q in ((.45, 1.80), (1.6, 1.94), (3.0, 1.92), (4.6, 1.72), (5.7, 1.46))], nac, (.30, 0, 0)); H.loft([an(u0 + a, q) for a, q in ((5.6, 1.05), (6.8, .84), (6.9, .5), (8.0, .10))], lin('#6d737a'), (.35, .9, 0))
            H.poly(an(u0 + .75, 1.46)[::-1], lin('#20252b'), (.4, .5, 0)); H.loft([an(u0 + .10, 1.42), an(u0 + .75, 1.46)], lin('#8c949b'), (.4, .5, 0)); [s.M.poly([(k * (u0 + .70), k * (v + q * math.cos(a + d)), k * (z + q * math.sin(a + d))) for q, d in ((.35, 0), (1.42, .10), (1.42, .20), (.35, .16))], lin('#5a636b'), (.35, .7, 0)) for a in [6.2832 * i / 18 for i in range(18)]]; H.ellipsoid((k * (u0 + .72), k * v, k * z), k * .42, k * .36, k * .36, P.anthracite, (.3, .4, 0), n=16, m=8)
            [s.M.poly([(k * u, k * (v + e), k * w) for u, w in (((22.0, -.90), (25.6, -1.0), (29.6, -1.55), (28.6, -2.0), (24.6, -2.0), (22.6, -1.2))[::e_])], nac, (.3, 0, 0)) for e, e_ in ((-.22, 1), (.22, -1))]; s.M.poly([(k * 22.0, k * (v - .22), k * -.90), (k * 22.0, k * (v + .22), k * -.90), (k * 25.6, k * (v + .22), k * -1.0), (k * 25.6, k * (v - .22), k * -1.0)][::-1], nac, (.3, 0, 0))
        # trains : roulette de nez double, bogies principaux
        roue = lambda u, v, q: (H.loft([[(k * (u + a * math.cos(6.2832 * i / 24)), k * (v + b), k * (q - 5.15 + a * math.sin(6.2832 * i / 24))) for i in range(24)] for a, b in ((q * .5, -.22), (q * .92, -.22), (q, -.12), (q, .12), (q * .92, .22), (q * .5, .22))], P.noir, R_MAT), H.ellipsoid((k * u, k * v, k * (q - 5.15)), k * q * .46, k * .25, k * q * .46, gr, R_METAL, n=14, m=6))
        [roue(6.4, v, .52) for v in (-.35, .35)]; H.capsule((k * 6.4, 0, k * -4.6), (k * 6.2, 0, k * -2.5), k * .13, k * .15, gr, R_METAL, n=12); s.M.box(k * 5.6, -k * .55, -k * 3.5, k * 7.6, -k * .50, -k * 2.75, bl, R_MAT)
        for g in (-1, 1): [roue(32.0 + a, g * 5.2 + b, .68) for a in (-.85, .85) for b in (-.55, .55)]; H.capsule((k * 31.0, k * g * 5.2, k * -4.45), (k * 33.0, k * g * 5.2, k * -4.45), k * .16, k * .16, gr, R_METAL, n=10); H.capsule((k * 32.0, k * g * 5.2, k * -4.4), (k * 32.2, k * g * 5.0, k * -1.7), k * .24, k * .26, gr, R_METAL, n=12)


def pot(s, x, y, t, c='#cfc4ad'): s.M.cyl(x, y, 0, .46 * t, .21 * t, lin(c), R_MAT, n=28, r1=.27 * t); s.M.cyl(x, y, .455 * t, .465 * t, .245 * t, lin('#3a2c20'), R_MAT2, n=28)


def feuille(s, p, d, l, w, c, ret=.5, n=5, haut=(0, 0, 1)):   # lame arquée et pliée, partant de p dans la direction d
    p, d = Vector(p), Vector(d).normalized(); side = d.cross(Vector(haut)); side = (side if side.length > .05 else Vector((1, 0, 0))).normalized(); Q = []
    for i in range(n + 1): u = i / n; Q.append((p.copy(), w * math.sin(math.pi * min(.985, .10 + .89 * u)) ** .8)); d = (d + Vector((0, 0, -1)) * ret / n).normalized(); p = p + d * (l / n)
    for (a, wa), (b, wb) in zip(Q, Q[1:]): up = Vector((0, 0, .25)); s.M.poly([tuple(a), tuple(b), tuple(b + side * wb + up * wb), tuple(a + side * wa + up * wa)], c, (.45, 0, 0)); s.M.poly([tuple(a - side * wa + up * wa), tuple(b - side * wb + up * wb), tuple(b), tuple(a)], mix(c, (0, 0, 0), .12), (.45, 0, 0))


def palmier(s, x, y, t=1.5):   # kentia : stipes fins, palmes arquées à folioles
    pot(s, x, y, t); r = s.r; V_ = [lin(q) for q in ('#3f7a3a', '#356b33', '#4b8844')]
    for k in range(9):
        a = 2.4 * k + r.uniform(-.2, .2); el = 1.42 - .065 * k; p = Vector((x + .05 * math.cos(a), y + .05 * math.sin(a), .46 * t)); d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); m = 13; pas = t * (1.12 - .03 * k) / m; Q = [(p, d)]
        for i in range(m): d = (d + Vector((math.cos(a) * .05, math.sin(a) * .05, -.055 - .012 * i))).normalized(); p = p + d * pas; Q.append((p, d))
        for i, ((p, d), (q, _)) in enumerate(zip(Q, Q[1:])):
            s.env.H.capsule(tuple(p), tuple(q), .011 * t * (1 - .05 * i), .010 * t * (1 - .05 * i), lin('#6f8f4a'), R_MAT, n=6)
            if i >= 4: sd = d.cross(Vector((0, 0, 1))).normalized(); f = 1 - abs(i - 8) / 7; [feuille(s, tuple(p), tuple(d * .75 + sd * g + Vector((0, 0, .18))), t * (.14 + .20 * f), .024 * t, V_[(i + k) % 3], .9, 4) for g in (-1, 1)]
        feuille(s, tuple(Q[-1][0]), tuple(Q[-1][1]), .20 * t, .017 * t, V_[k % 3], .6, 4)


def dracaena(s, x, y, t=1.5):   # troncs nus et bouquets de longues feuilles
    pot(s, x, y, t, '#e3e0d8'); r = s.r; V_ = [lin(q) for q in ('#3a7440', '#4a8a45', '#2f6438')]
    for dx, dy, h in ((-.07, .03, .92), (.08, .05, .70), (.01, -.08, .56)):
        p = (x + dx * t, y + dy * t, .45 * t); q = (x + dx * 2.1 * t, y + dy * 1.8 * t, (.45 + h * .55) * t); s.env.H.capsule(p, q, .030 * t, .024 * t, lin('#9a7d58'), R_MAT2, n=10)
        for k in range(24): a = 2.4 * k; el = 1.35 - 1.35 * k / 24; feuille(s, (q[0], q[1], q[2] + .02 * t - .003 * k), (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)), t * r.uniform(.40, .50), .022 * t, V_[k % 3], .9 + .5 * (k / 24), 6)


def poser(s):
    """Personnages de poser_gens avec, au besoin, une tenue imposée : option `tenue` = {extras, hat_col, ...} passée à l'acteur."""
    import blender_humains_v3 as V; brut, prop = V.Actor, V.build_prop; tire = []
    def acteur(sp):
        o = s.foule[int(sp['id'][1:])]; o = o[4] if len(o) > 4 else {}; sp.update(o.get('tenue', {})); a = brut(sp)
        if o.get('valise'): tire.append((a, o['valise']))
        return a
    V.Actor = acteur; V.build_prop = lambda a, k, *q, **kw: None if any(a is b for b, _ in tire) and k == 'sac_main' else prop(a, k, *q, **kw)
    try: s.poser_gens(s.foule)
    finally: V.Actor, V.build_prop = brut, prop
    for a, cap in tire: a.root.rotation_euler = (0, 0, math.radians(180 + cap))


def valise(s, x, y, c, r=0, h=0.62):
    with place(s.env, x, y, r):
        M = s.M; M.box(-0.21, -0.13, 0.05, 0.21, 0.13, 0.05 + h, c, (0.35, 0, 0)); [M.box(-0.21 + 0.09 * k, -0.137, 0.09, -0.19 + 0.09 * k, 0.137, h, mix(c, (0, 0, 0), .3), R_MAT) for k in range(1, 5)]; [M.box(a, -0.02, h, a + 0.02, 0.02, h + 0.42, P.acier, R_METAL) for a in (-0.11, 0.09)]; M.box(-0.12, -0.025, h + 0.40, 0.12, 0.025, h + 0.44, P.noir, R_MAT); [M.cyl(a, b, 0, 0.06, 0.035, P.noir, R_MAT, n=8) for a in (-0.16, 0.16) for b in (-0.09, 0.09)]


CORPS = dict(k=1.03, w=1.0, belly=0.0, head=1.02)


def main_basse(x, y, cap):   # place de la main droite d'un marcheur qui tient quelque chose (blender_humains_v3.carry_bag)
    import blender_humains_v3 as V; b = V.Body(**dict(V.PERSOS['client']['body'], **CORPS)); t = math.radians(180 + cap); u, v, z = (b.shX + .065) * b.k, .015 * b.k, (b.shZ - .55 * b.armk - .06) * b.k; return x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t), z, (-math.sin(t), math.cos(t)), (math.cos(t), math.sin(t))


def valise_tiree(s, x, y, cap, c):   # valise inclinée sur ses roulettes, poignée dans la main du marcheur
    hx, hy, hz, av, dr = main_basse(x, y, cap); M = s.M; L_ = 1.02; dz = hz - .05; re = math.sqrt(L_ ** 2 - dz ** 2); D = Vector((*dr, 0)); W = Vector((hx - av[0] * re, hy - av[1] * re, .05)); A = (Vector((hx, hy, hz)) - W).normalized(); N = D.cross(A).normalized(); P_ = lambda a, d, n: tuple(W + A * a + D * d + N * n)
    boite = lambda a0, a1, d, n, k, m: M.loft([[P_(a, -d, -n), P_(a, d, -n), P_(a, d, n), P_(a, -d, n)] for a in (a0, a1)], k, m)
    boite(.02, .56, .18, .115, c, (.35, 0, 0)); [M.loft([[P_(a, q - .012, -.122), P_(a, q + .012, -.122), P_(a, q + .012, .122), P_(a, q - .012, .122)] for a in (.05, .53)], mix(c, (0, 0, 0), .3), R_MAT) for q in (-.10, -.03, .04, .11)]
    [s.env.H.capsule(P_(.56, d, -.06), P_(L_, d, -.0), .011, .011, P.acier, R_METAL, n=8) for d in (-.085, .085)]; s.env.H.capsule(P_(L_, -.10, 0), P_(L_, .10, 0), .018, .018, P.noir, R_MAT, n=8); [s.env.H.ellipsoid(P_(0, d, -.09), .045, .045, .045, P.noir, R_MAT, n=12, m=8) for d in (-.13, .13)]


def sieges(s, x, y, n, c):
    M = s.M; M.box(x, y - 0.05, 0.32, x + 0.62 * n, y + 0.05, 0.38, P.acier, R_METAL); [M.box(q, y - 0.28, 0, q + 0.06, y + 0.28, 0.34, P.acier, R_METAL) for q in (x + 0.25, x + 0.62 * n - 0.31)]
    for k in range(n): u = x + 0.62 * k; M.box(u + 0.04, y - 0.27, 0.38, u + 0.58, y + 0.24, 0.47, c, (0.5, 0, 0)); M.box(u + 0.04, y + 0.20, 0.44, u + 0.58, y + 0.28, 0.98, c, (0.5, 0, 0)); M.box(u + 0.0, y - 0.24, 0.56, u + 0.035, y + 0.22, 0.60, P.anthracite, R_MAT)
    M.box(x + 0.62 * n, y - 0.24, 0.56, x + 0.62 * n + 0.035, y + 0.22, 0.60, P.anthracite, R_MAT)


def hall(s):
    S, M, L = s.S, s.M, s.L; x0, x1 = -MI.LARG / 2, MI.LARG / 2; bl = lin('#1f4468'); jaune = lin('#e0a52c'); sol = lin('#cfccc4'); s.r.seed(5)
    # sol en grandes dalles, plafond à lames de bois et lignes lumineuses
    S.box(x0, -13, -0.12, x1, 0.1, -0.012, lin('#a9a69f'), (0.4, 0, 0)); y = -13.0
    while y < 0:
        x = x0
        while x < x1: S.box(x + .004, y + .004, -0.012, x + 1.496, min(y + 1.496, 0), 0, mix(sol, (0, 0, 0), s.r.random() * .05), (0.12, 0, 0)); x += 1.5
        y += 1.5
    S.box(x0, -13, HT + .25, x1, 0.1, HT + .35, lin('#d9d4c8'), R_MAT2); [M.box(x0, -12.8 + .42 * k, HT - .02, x1, -12.8 + .42 * k + .20, HT + .10, lin('#b98d5c'), R_MAT) for k in range(31)]
    for k in range(5): q = x0 + 2.4 + 4.8 * k; L.box(q - .12, -12.6, HT - .06, q + .12, -0.3, HT - .03, lin('#fff4e2'), EM(9))
    S.box(x0 - .12, -13, 0, x0, .1, HT, lin('#e9e5dc'), R_MAT2); S.box(x1, -13, 0, x1 + .12, .1, HT, lin('#e9e5dc'), R_MAT2)
    # baie vitrée : montants fins, piste, avion et ciel
    for k in range(13): q = x0 + 2.0 * k; M.box(q - .05, -.10, 0, q + .05, .10, HT, lin('#e7eaec'), R_METAL)
    [M.box(x0, -.07, z, x1, .07, z + .08, lin('#e7eaec'), R_METAL) for z in (0, 2.9, HT - .1)]
    M.box(-70, 1.0, -.6, 70, 75, -.55, lin('#8f9394'), R_MAT2); [M.box(-60, a, -.548, 60, a + .22, -.545, jaune, R_MAT) for a in (9.0,)]; M.box(-70, 48, -.55, 70, 75, -.5, lin('#7d9a5c'), R_MAT2)
    C0, C1 = lin('#d7e6f0'), lin('#5f9bd0')
    for k in range(20): t = k / 19; L.box(-95, 75, -1 + 2.4 * k, 95, 75.1, -1 + 2.4 * (k + 1), mix(C0, C1, min(1, t * 1.15)), EM(1.25))
    [s.env.F.ellipsoid((-66 + 3.1 * k + s.r.random(), 60 + 4 * s.r.random(), .6), 2.4, 2, 2.2 + s.r.random(), [P.vert1, P.vert2, P.vert3][k % 3], (0.7, 0, 0), n=9, m=6) for k in range(43)]
    avion(s, -10.0, 22.0, 19, .53, lin('#2c6a8f'))
    # comptoirs d'enregistrement à gauche, îlot d'information, tableau des départs (lignes lumineuses, sans texte)
    for k in range(3):
        a = x0 + .8 + 2.35 * k; M.box(a, -3.0, 0, a + 1.75, -2.3, 1.05, lin('#eef0ef'), R_MAT); M.box(a, -3.03, .25, a + 1.75, -3.0, .85, bl, R_MAT); M.box(a - .04, -3.06, 1.05, a + 1.79, -2.26, 1.10, P.chene, (0.35, 0, 0)); M.box(a + 1.80, -3.1, .0, a + 2.28, -1.2, .30, P.acier, R_METAL); M.box(a + 1.83, -3.08, .30, a + 2.25, -1.2, .33, P.noir, R_MAT)
        M.box(a + .3, -2.55, 1.10, a + .9, -2.50, 1.50, P.noir, R_MAT); M.box(a + .1, -1.0, 2.35, a + 1.65, -.92, 2.9, P.noir, R_MAT); L.box(a + .16, -1.012, 2.41, a + 1.59, -1.0, 2.84, bl, EM(1.6)); [L.box(a + .24, -1.018, z, a + w, -1.012, z + .05, lin('#f4f7fa'), EM(2.2)) for z, w in ((2.70, 1.1), (2.60, .85), (2.50, 1.3))]
    M.box(x0 + .5, -1.05, 2.9, x0 + 8.0, -.90, 3.12, bl, R_MAT); [M.box(q, -1.0, 0, q + .08, -.92, 3.0, P.acier, R_METAL) for q in (x0 + .55, x0 + 7.85)]
    M.box(-2.9, -4.05, 3.65, 3.1, -3.85, 5.35, lin('#14181f'), R_MAT); [M.box(q, -3.96, 5.35, q + .05, -3.92, HT, P.acier, R_METAL) for q in (-2.2, 2.4)]; L.box(-2.8, -4.062, 5.08, 3.0, -4.05, 5.28, jaune, EM(1.6))
    for k in range(7):
        z = 4.86 - .175 * k; [L.box(a, -4.062, z, a + w * s.r.uniform(.72, 1), -4.05, z + .075, c, EM(1.9)) for a, w, c in ((-2.7, .55, lin('#ffd36b')), (-1.9, 2.0, lin('#eef3f7')), (.5, .6, lin('#eef3f7')), (1.5, 1.2, [lin('#7fd39a'), lin('#7fd39a'), lin('#ffb060')][k % 3]))]
    # sièges, bagages, plantes, files, boutiques à droite
    gris = lin('#2f4f6d'); sieges(s, -2.2, -2.0, 6, gris); sieges(s, 2.6, -2.0, 4, gris); sieges(s, -1.0, -5.2, 5, gris); palmier(s, 1.95, -1.35, 1.55); dracaena(s, 6.1, -1.0, 1.6)
    for k in range(3): q = -8.5 + 1.55 * k; M.cyl(q, -4.6, 0, .03, .17, P.anthracite, R_METAL, n=16); M.cyl(q, -4.6, .03, .95, .03, P.acier, R_METAL, n=10); (M.box(q, -4.615, .86, q + 1.55, -4.605, .91, bl, R_MAT) if k < 2 else None)
    M.box(7.2, -.95, 0, x1, -.75, HT, lin('#3b2f28'), R_MAT); M.box(7.2, -1.05, 2.75, x1, -.95, 3.35, lin('#a8763a'), R_MAT); L.box(7.25, -1.06, 2.72, x1, -1.02, 2.76, P.chaud2, EM(8))
    with place(s.env, 7.35, -1.0): MI.rayon(s.env, .03, 2.2, .3, 2.2, .42, 5, MI.PAL['luxe'], 'flacons'); MI.rayon(s.env, 2.3, 4.5, .3, 2.2, .42, 5, MI.PAL['epicerie'], 'boites'); M.box(0, -.45, 0, 4.6, 0, .3, lin('#2b221d'), R_MAT); L.box(.05, -.44, 2.52, 4.55, -.40, 2.55, P.chaud2, EM(7))
    s.caisse(8.6, -3.0, 1.9, lin('#5a3a28'), P.marbre_b); s.gondole(10.7, -4.4, 1.1, MI.PAL['luxe'], 'flacons', 1.1, 3, lin('#a8763a'))
    c = [lin(q) for q in ('#b3452f', '#2b4f7c', '#d8b13c', '#3f6f5a', '#6d2f3a', '#8d939c', '#1f2126')]
    for i, q in enumerate(((-7.45, -3.85, 10), (-10.05, -3.8, -8), None, (-1.75, -2.6, 0), (.55, -5.85, 10), (3.9, -2.7, -10), None, (6.9, -3.6, 20))):
        if q: valise(s, *q[:2], c[i % 7], q[2], .62 if i % 2 else .5)
    valise_tiree(s, -4.55, -6.2, 80, c[2]); valise_tiree(s, 4.95, -5.3, 95, c[6])
    ag = {'haut': lin('#1f4468'), 'bas': lin('#1c2430')}
    s.gens([(-10.3, -1.95, 0, 'debout', dict(ag, coiffure='chignon')), (-7.9, -1.95, 0, 'discute', ag), (-6.95, -3.75, 175, 'debout', {'coiffure': 'long'}), (-5.6, -1.95, 0, 'debout', dict(ag, coiffure='queue')), (-4.55, -6.2, 80, 'marche', {'coiffure': 'court', 'sac': 'main', 'valise': 80, 'tenue': {'extras': [], 'body': CORPS, 'top': dict(col='#3a4358', sleeve='long', cuff='#3a4358'), 'pants': '#343d50'}}),
            (-1.27, -2.12, 0, 'assis', {}), (.60, -2.12, 0, 'assis', {'coiffure': 'long'}), (3.53, -2.12, 0, 'assis', {'coiffure': 'chignon'}), (.2, -5.32, 0, 'assis', {}), (1.45, -5.32, 0, 'assis', {'coiffure': 'queue'}), (4.95, -5.3, 95, 'marche', {'coiffure': 'court', 'sac': 'main', 'valise': 95, 'tenue': {'extras': [], 'body': CORPS, 'top': dict(col='#46607e', sleeve='long', cuff='#46607e'), 'pants': '#6a5a48'}}), (6.5, -3.5, 150, 'telephone', {'coiffure': 'long'}), (2.9, -4.2, 200, 'debout'), (3.6, -4.1, 160, 'discute', {'coiffure': 'chignon'}), (9.6, -2.5, 0, 'debout', dict(haut=lin('#2a1f1b'), bas=lin('#2a1f1b'), coiffure='chignon')), (9.4, -4.3, 180, 'achete'), (8.0, -1.9, 180, 'vitrine', {'coiffure': 'long'})])


def centrale(s):
    """salle des machines d'une centrale à charbon : groupe turbo-alternateur, chaudière et trémie à charbon, tuyauteries, pont roulant, pupitre de conduite."""
    S, M, L, H = s.S, s.M, s.L, s.env.H; x0, x1 = -MI.LARG / 2, MI.LARG / 2; s.r.seed(9); jaune = lin('#e0a52c'); bleu = lin('#2f5f86'); vert = lin('#5f7f72'); alu = lin('#c4cace'); beton = lin('#b9b6ae'); mur = lin('#dcdad2')
    S.box(x0, -13, -.12, x1, .1, -.012, lin('#8d8a83'), (.4, 0, 0)); y = -13.0
    while y < 0:
        x = x0
        while x < x1: S.box(x + .006, y + .006, -.012, x + 2.994, min(y + 2.994, 0), 0, mix(beton, (0, 0, 0), s.r.random() * .08), (.22, 0, 0)); x += 3.0
        y += 3.0
    [M.box(x0, a, 0, x1, a + .09, .004, jaune, R_MAT) for a in (-7.2, -2.3)]
    S.box(x0, 0, 0, x1, .12, HT, mur, R_MAT2); S.box(x0 - .12, -13, 0, x0, .1, HT, mur, R_MAT2); S.box(x1, -13, 0, x1 + .12, .1, HT, mur, R_MAT2); S.box(x0, -13, HT, x1, .1, HT + .1, lin('#c9c7c0'), R_MAT2)
    [M.box(x0, -.03 - .012 * (k % 2), 1.2 + .3 * k, x1, 0, 1.2 + .3 * k + .27, mix(mur, (0, 0, 0), .05 * (k % 2)), R_MAT) for k in range(18)]; M.box(x0, -.06, 0, x1, 0, 1.2, bleu, R_MAT)
    for k in range(9): q = x0 + 3.0 * k; M.box(q - .16, -.42, 0, q + .16, -.02, HT, lin('#8c979f'), R_METAL); M.box(q - .20, -12.8, HT - .42, q + .20, 0, HT - .02, lin('#8c979f'), R_METAL)
    for k in range(8): q = x0 + 3.0 * k; L.box(q + .35, -.07, 4.75, q + 2.65, -.05, 6.0, lin('#dcebf6'), EM(2.4)); [M.box(q + .35 + .575 * j - .02, -.10, 4.75, q + .35 + .575 * j + .02, -.05, 6.0, P.anthracite, R_METAL) for j in range(5)]; M.box(q + .35, -.10, 5.35, q + 2.65, -.05, 5.39, P.anthracite, R_METAL); L.box(q + 1.2, -7.6, HT - .5, q + 1.8, -3.4, HT - .44, lin('#fff4e2'), EM(9))
    # pont roulant
    [M.box(x0, a, 5.0 + .02, x1, a + .25, 5.35, jaune, R_MAT) for a in (-1.0,)]; M.box(3.6, -9.5, 5.36, 4.0, -.8, 5.75, jaune, R_MAT); M.box(4.5, -9.5, 5.36, 4.9, -.8, 5.75, jaune, R_MAT); M.box(3.7, -5.4, 5.75, 4.8, -4.4, 6.05, P.anthracite, R_MAT); [H.capsule((q, -4.9, 3.75), (q, -4.9, 5.7), .012, .012, P.noir, R_METAL, n=6) for q in (4.17, 4.33)]; M.box(4.08, -5.0, 3.5, 4.42, -4.8, 3.78, jaune, R_MAT); [H.capsule((4.25 + .13 * math.sin(a), -4.9, 3.36 + .13 * math.cos(a)), (4.25 + .13 * math.sin(a + .5), -4.9, 3.36 + .13 * math.cos(a + .5)), .03, .03, P.acier, R_METAL, n=8) for a in [.2 + .5 * i for i in range(8)]]
    # groupe turbo-alternateur sur son massif (axe des x)
    M.box(-5.2, -5.6, 0, 6.6, -2.9, .55, lin('#a5a29a'), R_MAT); M.box(-5.3, -5.7, .5, 6.7, -2.8, .58, lin('#7d8488'), R_METAL); yc = -4.2; zc = 1.75
    def cyl(a, b, r0, r1, c, rr=(.35, 0, 0)):
        n = 40; bx = max(1, int((b - a) / .06))
        with place(s.env, a, yc): M.cyl(0, 0, 0, .001, .001, c, R_MAT, n=4)
        P0 = [(a, yc + r0 * math.cos(6.2832 * i / n), zc + r0 * math.sin(6.2832 * i / n)) for i in range(n)]; P1 = [(b, yc + r1 * math.cos(6.2832 * i / n), zc + r1 * math.sin(6.2832 * i / n)) for i in range(n)]
        me = bpy.data.meshes.new('cyl'); me.from_pydata(P0 + P1, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]); m = bpy.data.materials.new('c'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*c[:3], 1); bs.inputs['Roughness'].default_value = rr[0]; bs.inputs['Metallic'].default_value = rr[1] if len(rr) > 1 else 0; me.materials.append(m); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); o = bpy.data.objects.new('cyl', me); bpy.context.scene.collection.objects.link(o)
    cyl(-4.9, -4.35, .55, .55, P.anthracite); cyl(-4.35, -2.6, .72, 1.02, bleu); cyl(-2.6, -2.45, 1.14, 1.14, alu, (.3, .8)); cyl(-2.45, -.1, 1.02, 1.42, bleu); cyl(-.1, .08, 1.52, 1.52, alu, (.3, .8)); cyl(.08, 1.1, 1.42, 1.42, bleu); cyl(1.1, 1.9, .42, .42, jaune); cyl(1.9, 2.06, 1.30, 1.30, alu, (.3, .8)); cyl(2.06, 5.3, 1.2, 1.2, vert); cyl(5.3, 5.46, 1.30, 1.30, alu, (.3, .8)); cyl(5.46, 6.3, .62, .5, P.anthracite)
    [M.box(a, yc - 1.15, .55, b, yc + 1.15, 1.5, c, R_MAT) for a, b, c in ((-4.2, .9, mix(bleu, (0, 0, 0), .25)), (2.1, 5.3, mix(vert, (0, 0, 0), .25)))]; [M.box(2.35 + .42 * k, yc - 1.235, 1.1, 2.55 + .42 * k, yc - 1.12, 2.3, mix(vert, (0, 0, 0), .35), R_MAT) for k in range(7)]
    [H.ellipsoid((q, yc + 1.14 * math.cos(a), zc + 1.14 * math.sin(a)), .05, .05, .05, P.acier, R_METAL, n=8, m=6) for q in (-2.4, ) for a in [i * .3491 for i in range(18)]]
    # conduites de vapeur : de la chaudière à la turbine
    def tuyau(L_, r, c):
        [H.capsule(L_[i], L_[i + 1], r, r, c, (.3, .5, 0), n=22) for i in range(len(L_) - 1)]
    tuyau([(-8.2, -1.3, 4.2), (-3.5, -1.3, 4.2), (-3.5, -4.2, 4.2), (-3.5, -4.2, 2.6)], .20, alu); tuyau([(-8.2, -1.75, 3.6), (-1.2, -1.75, 3.6), (-1.2, -4.2, 3.6), (-1.2, -4.2, 2.9)], .26, alu); tuyau([(.6, -4.2, 3.0), (.6, -4.2, 4.6), (.6, -.6, 4.6), (x1, -.6, 4.6)], .16, lin('#3f7f5f')); tuyau([(7.6, -.7, .3), (7.6, -.7, 4.0), (x1, -.7, 4.0)], .13, lin('#b3452f'))
    [(H.ellipsoid((q, y_, z_), .24, .24, .24, lin('#b3452f'), R_MAT, n=16, m=10), M.box(q - .22, y_ - .32, z_ - .03, q + .22, y_ - .27, z_ + .03, P.noir, R_MAT)) for q, y_, z_ in ((-5.6, -1.75, 3.6), (7.6, -.7, 2.0))]
    # chaudière à gauche, foyer rougeoyant, trémie et tapis à charbon
    M.box(x0 + .2, -4.4, 0, -8.1, -.5, 5.6, lin('#7a4634'), R_MAT); [M.box(x0 + .15, -4.45, z, -8.05, -.45, z + .14, P.anthracite, R_METAL) for z in (0, 1.9, 3.7, 5.5)]; [M.box(q, -4.47, 0, q + .12, -4.4, 5.6, P.anthracite, R_METAL) for q in (x0 + .2, x0 + 1.4, x0 + 2.6, -8.25)]
    for q in (x0 + .55, x0 + 1.75, x0 + 2.95 - .2): M.box(q, -4.56, .55, q + .72, -4.44, 1.5, P.noir, R_METAL); L.box(q + .09, -4.575, .66, q + .63, -4.56, 1.36, lin('#ff7a2a'), EM(7)); [M.box(q + .09 + .135 * j - .008, -4.60, .64, q + .09 + .135 * j + .008, -4.575, 1.38, P.noir, R_METAL) for j in range(1, 4)]
    # alimentation en charbon : trémie basse, bande inclinée, caisson d'alimentation accolé à la chaudière au-dessus des foyers
    noir = (.008, .008, .009); yb = -5.15; xa, za, xb, zb = -5.95, .95, -8.45, 2.62; tole = lin('#59626a'); M.box(-10.9, -5.75, 2.05, -8.3, -4.35, 3.45, tole, R_MAT); [M.box(q, -5.80, 2.0, q + .09, -4.35, 3.5, P.anthracite, R_METAL) for q in (-10.9, -9.65, -8.39)]; [M.box(-10.95, -5.81, z, -8.25, -4.35, z + .08, P.anthracite, R_METAL) for z in (2.0, 3.42)]; M.box(-8.30, -5.55, 2.42, -8.27, -4.75, 3.20, P.noir, R_MAT)
    [M.box(q - .05, -5.72, 0, q + .05, -5.62, 2.0, P.anthracite, R_METAL) for q in (-10.8, -8.42)]
    pt = lambda t, d=0: (xa + (xb - xa) * t, za + (zb - za) * t + d); [M.poly([(*q[:1], y_, q[1]) for q in (pt(.09, a), pt(1, a), pt(1, b), pt(.09, b))][::e], c, R_MAT) for y_, e in ((yb - .44, -1), (yb + .44, 1), (yb - .36, 1), (yb + .36, -1)) for a, b, c in ((-.10, .14, jaune),)]
    [M.poly([(pt(0, .14)[0], y0_, pt(0, .14)[1]), (pt(0, .14)[0], y1_, pt(0, .14)[1]), (pt(1, .14)[0], y1_, pt(1, .14)[1]), (pt(1, .14)[0], y0_, pt(1, .14)[1])], jaune, R_MAT) for y0_, y1_ in ((yb - .44, yb - .36), (yb + .36, yb + .44))]; M.poly([(pt(0, .04)[0], yb - .36, pt(0, .04)[1]), (pt(0, .04)[0], yb + .36, pt(0, .04)[1]), (pt(1, .04)[0], yb + .36, pt(1, .04)[1]), (pt(1, .04)[0], yb - .36, pt(1, .04)[1])], P.noir, R_MAT)
    [H.capsule((pt(t)[0], yb - .40, pt(t)[1] - .09), (pt(t)[0], yb + .40, pt(t)[1] - .09), .055, .055, P.acier, R_METAL, n=10) for t in [.08 + .14 * i for i in range(7)]]; [(M.box(pt(t)[0] - .05, yb + d - .05, 0, pt(t)[0] + .05, yb + d + .05, pt(t)[1] - .05, P.anthracite, R_METAL), M.box(pt(t)[0] - .12, yb + d - .12, 0, pt(t)[0] + .12, yb + d + .12, .03, P.anthracite, R_METAL)) for t in (.38, .74) for d in (-.40, .40)]
    for _ in range(260): t = s.r.random(); g = s.r.gauss(0, .12); q = pt(t, .08 + max(0, .14 - abs(g) * .5) * s.r.random()); H.ellipsoid((q[0], yb + max(-.28, min(.28, g)), q[1]), .06 + .05 * s.r.random(), .07, .06, noir, (.35, 0, 0), n=6, m=4)
    ring = lambda w, d, z: [(xa + .12 - w, yb - d, z), (xa + .12 + w, yb - d, z), (xa + .12 + w, yb + d, z), (xa + .12 - w, yb + d, z)]; M.loft([ring(.30, .36, .80), ring(.52, .58, 1.55), ring(.52, .58, 1.66)], tole, R_MAT); [M.box(xa + .12 + a - .05, yb + b - .05, 0, xa + .12 + a + .05, yb + b + .05, 1.50, P.anthracite, R_METAL) for a in (-.46, .46) for b in (-.52, .52)]; [M.box(xa + .12 - .57, yb + b - .04, 1.60, xa + .12 + .57, yb + b + .04, 1.70, jaune, R_MAT) for b in (-.58, .58)]; [M.box(xa + .12 + a - .04, yb - .62, 1.60, xa + .12 + a + .04, yb + .62, 1.70, jaune, R_MAT) for a in (-.53, .53)]
    [H.ellipsoid((xa + .12 + s.r.uniform(-.44, .44), yb + s.r.uniform(-.50, .50), 1.66 + .10 * s.r.random()), .10, .09, .08, noir, (.35, 0, 0), n=6, m=4) for _ in range(120)]
    # passerelle, garde-corps, armoires électriques, pupitre de conduite
    M.box(-8.0, -2.0, 2.55, -5.0, -.3, 2.63, lin('#7d8488'), R_METAL); [H.capsule((-8.0, -2.0, z), (-5.0, -2.0, z), .022, .022, jaune, R_MAT, n=8) for z in (3.1, 3.55)]; [M.box(q, -2.03, 0 if q in (-7.98, -5.02) else 2.6, q + .05, -1.98, 3.55, jaune, R_MAT) for q in (-7.98, -7.0, -6.0, -5.02)]
    for k in range(5): q = 7.9 + .8 * k; M.box(q + .01, -.75, .08, q + .79, -.08, 2.25, lin('#d5d8d6'), R_MAT); M.box(q + .08, -.765, 1.35, q + .72, -.75, 2.05, lin('#26313c'), R_MAT); [L.cyl(q + .18 + .15 * j, -.77, 1.86, 1.90, .018, [lin('#7fd39a'), lin('#ffb060'), lin('#ff6a5a')][(j + k) % 3], EM(6), n=8) for j in range(4)]; [M.box(q + .16, -.772, 1.42 + .1 * j, q + .16 + .4 * s.r.uniform(.5, 1), -.765, 1.46 + .1 * j, lin('#6fb0d8'), EM(1.2)) for j in range(3)]
    with place(s.env, 8.6, -5.0, -18): M.box(-1.6, -.45, 0, 1.6, .35, .80, lin('#d5d8d6'), R_MAT); M.box(-1.7, -.55, .80, 1.7, .42, .86, P.anthracite, R_MAT); [(M.box(-1.45 + .75 * k, .12, .95, -.80 + .75 * k, .17, 1.38, P.noir, R_MAT), L.box(-1.42 + .75 * k, .112, .98, -.83 + .75 * k, .12, 1.35, lin(['#2f6f9a', '#2f7f5a', '#2f6f9a', '#8a6a2a'][k]), EM(1.8)), [L.box(-1.38 + .75 * k + .06 * j, .106, 1.02, -1.345 + .75 * k + .06 * j, .112, 1.02 + .26 * s.r.random(), lin('#e6f2f8'), EM(2)) for j in range(8)]) for k in range(4)]; [M.cyl(-1.4 + .28 * k, -.30, .86, .90, .035, [lin('#b3452f'), lin('#3f8f5f'), jaune][k % 3], R_MAT, n=12) for k in range(11)]
    orange = {'haut': lin('#d9702a'), 'bas': lin('#28415c')}; bl_ = {'haut': lin('#2f5f86'), 'bas': lin('#28415c')}
    k_ = lambda d, c, **q: dict(d, tenue=dict(extras=['casque'], hat_col=c), **q)
    s.gens([(8.3, -5.75, 165, 'regarde_bas', k_(bl_, '#f2efe6')), (6.6, -6.6, 150, 'debout', k_(bl_, '#f2efe6', coiffure='queue')), (-2.1, -6.5, 160, 'telephone', k_(orange, '#e8c21a')), (3.2, -6.4, 185, 'regarde_bas', k_(orange, '#e8c21a', coiffure='queue')), (-3.9, -7.4, 100, 'marche', k_(orange, '#e8c21a')), (-6.35, -6.55, 150, 'debout', k_(orange, '#e8c21a')), (6.9, -2.2, 90, 'marche', k_(bl_, '#f2efe6'))])


SCENES = {'aerogare': hall, 'centrale': centrale}


def rendre(a):
    import blender_humains_v3 as V; B.effacer(); V._MATS.clear(); q = types.SimpleNamespace(spp=a.spp, threads=a.fils, rs=1, expo=0.0, soleil=0.0, ciel=0.35, rapide=False); sc = B.regler_rendu(q); sc.render.resolution_x, sc.render.resolution_y = a.w, a.h; sc.render.resolution_percentage = 100
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
    except Exception: pass
    B.lumiere_et_monde(sc, q); s = MI.Sc(a.id); SCENES[a.id](s); s.env.sortir(); poser(s)
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co; cd.lens_unit = 'FOV'; cd.angle = math.radians(92 if a.id == 'centrale' else 72); cd.clip_start = .05; cd.clip_end = 400
    co.location = (0, -14.6, 3.1); co.rotation_euler = (Vector((0, 0, 2.15)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    def aire(x, y, z, l, h, e, col, rx=0): ld = bpy.data.lights.new('douce', 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y, ld.energy, ld.color = l, h, e, col; lo = bpy.data.objects.new('douce', ld); lo.location = (x, y, z); lo.rotation_euler = (rx, 0, 0); sc.collection.objects.link(lo); lo.visible_camera = False
    for x in (-8, 0, 8): aire(x, -7.5, HT - .2, 5, 7, 260, (1, .94, .85))
    aire(0, -.4, 3.4, 22, 6, 420, (.86, .93, 1), math.radians(-90)); aire(0, 10, 26, 60, 40, 26000, (1, .96, .9))
    sc.view_settings.exposure = a.expo; sc.render.filepath = os.path.join(a.out, 'int_%s.png' % a.id); bpy.ops.render.render(write_still=True); print('OK', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default='aerogare', choices=list(SCENES)); ap.add_argument('--w', type=int, default=1680); ap.add_argument('--h', type=int, default=760); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--fils', type=int, default=3); ap.add_argument('--expo', type=float, default=0.0); ap.add_argument('--out', default='.'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); rendre(a)
