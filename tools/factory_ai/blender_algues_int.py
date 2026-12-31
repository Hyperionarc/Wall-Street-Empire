#!/usr/bin/env python3
"""Ferme d'algues, vue intérieure panoramique (même style que int_centrale) : serre au bord de la mer, bassin en circuit à roue à aubes, mur de tubes de culture, cuves de récolte, paillasse de contrôle. Aucun texte, aucune marque.
  python3 blender_algues_int.py --w 1680 --h 760 --spp 48 --out DOSSIER   -> int_algues.png"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_aerogare_int as AI
from blender_magasins_int import lin, mix, place, P, EM, R_MAT, R_MAT2, R_POLI, R_METAL
import blender_magasins_int as MI
HT = AI.HT
AI.math = type('M', (), {**{k: getattr(math, k) for k in dir(math) if not k.startswith('_')}, 'radians': staticmethod(lambda d: math.radians(88 if d == 72 else d))})   # même grand angle que la centrale, sans toucher au script partagé
VERT = [lin(q) for q in ('#2f8f3a', '#3aa343', '#267a34', '#48b04a')]


def stade(cx, cy, l, w, z, n=20):   # contour allongé à bouts ronds
    r = w / 2; a = l / 2 - r
    return [(cx + a + r * math.cos(t), cy + r * math.sin(t), z) for t in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]] + [(cx - a + r * math.cos(t), cy + r * math.sin(t), z) for t in [math.pi / 2 + math.pi * i / n for i in range(n + 1)]]


def bassin(s, cx, cy, l, w, h=.62, sens=1):
    """bassin en circuit : muret de béton clair, eau verte, cloison centrale, roue à aubes et son moteur, passerelle de prélèvement."""
    M, H, r = s.M, s.env.H, s.r; bet = lin('#d9d6cc'); eau = lin('#2c8a34'); ze = h - .10
    M.loft([stade(cx, cy, l, w, 0), stade(cx, cy, l, w, h), stade(cx, cy, l - .30, w - .30, h), stade(cx, cy, l - .30, w - .30, ze - .05)], bet, R_MAT); M.poly(stade(cx, cy, l - .29, w - .29, ze), eau, (.38, 0, 0)); [M.box(cx - l / 2 + w / 2 + .9 * k, cy - w / 2 - .012, 0, cx - l / 2 + w / 2 + .9 * k + .03, cy - w / 2 + .01, h, mix(bet, (0, 0, 0), .25), R_MAT) for k in range(int((l - w) / .9) + 1)]
    a = l / 2 - w / 2; M.box(cx - a, cy - .07, 0, cx + a, cy + .07, h + .02, bet, R_MAT)
    for lane, d in ((-1, 1), (1, -1)):   # filets clairs du courant
        for _ in range(46):
            x = cx + r.uniform(-a, a - .6); y = cy + lane * r.uniform(.16, w / 2 - .26); q = r.uniform(.3, 1.1); e = r.uniform(.008, .022); M.poly([(x, y - e, ze + .004), (x + q, y - e * .4, ze + .004), (x + q, y + e * .4, ze + .004), (x, y + e, ze + .004)], VERT[r.randrange(4)], (.4, 0, 0))
    xr = cx + sens * a * .55; y0, y1 = cy - w / 2 + .18, cy - .10; zc = h + .22; R = .56; acier = lin('#cfd5d8')   # roue à aubes, voie de devant
    H.capsule((xr, y0 - .30, zc), (xr, y1 + .22, zc), .045, .045, acier, R_METAL, n=14)
    for k in range(10):
        t = 6.2832 * k / 10; c, q = math.cos(t), math.sin(t); p = lambda u, y, e: (xr + u * c - e * q, y, zc + u * q + e * c); [M.poly([p(.10, y0, e), p(R, y0, e), p(R, y1, e), p(.10, y1, e)][::o], lin('#eef2f2'), R_MAT) for e, o in ((.012, 1), (-.012, -1))]
    for y in (y0, (y0 + y1) / 2, y1): [H.capsule((xr + .48 * math.cos(6.2832 * k / 20), y, zc + .48 * math.sin(6.2832 * k / 20)), (xr + .48 * math.cos(6.2832 * (k + 1) / 20), y, zc + .48 * math.sin(6.2832 * (k + 1) / 20)), .016, .016, acier, R_METAL, n=6) for k in range(20)]
    M.box(xr - .22, cy - w / 2 - .42, 0, xr + .22, cy - w / 2 - .06, h + .06, lin('#2f5f86'), R_MAT); H.capsule((xr - .20, cy - w / 2 - .24, zc), (xr + .20, cy - w / 2 - .24, zc), .13, .13, lin('#2f5f86'), (.35, 0, 0), n=18)
    for _ in range(34): t = r.uniform(.2, 1.6); M.cyl(xr + sens * t, r.uniform(y0 + .05, y1 - .05), ze + .002, ze + .008, r.uniform(.02, .06), lin('#a9d7a0'), R_MAT, n=8)   # écume derrière la roue


def tubes(s, x0, x1, y, z0, n, pas=.30, r_=.105):
    """photobioréacteur : tubes de verre horizontaux pleins de culture verte, en serpentin, sur portiques inox."""
    M, H = s.M, s.env.H; acier = lin('#d3d9dc')
    for k in range(n):
        z = z0 + pas * k; c = VERT[k % 4]; H.capsule((x0, y, z), (x1, y, z), r_, r_, mix(c, lin('#8fe07a'), .28), (.06, 0, 0), n=24); H.capsule((x0, y - r_ * .80, z + r_ * .52), (x1, y - r_ * .80, z + r_ * .52), .012, .012, lin('#e4f7da'), (.05, 0, 0), n=6)
        [H.capsule((q - .035, y, z), (q + .035, y, z), r_ + .022, r_ + .022, acier, R_METAL, n=20) for q in (x0 + .12, x1 - .12, (x0 * 2 + x1) / 3, (x0 + 2 * x1) / 3)]
        if k < n - 1:
            xe, sg = (x1, 1) if k % 2 == 0 else (x0, -1); A = [(xe + sg * pas / 2 * math.sin(math.pi * i / 10), y, z + pas / 2 - pas / 2 * math.cos(math.pi * i / 10)) for i in range(11)]; [H.capsule(a, b, r_ * .96, r_ * .96, lin('#e9eef0'), (.2, 0, 0), n=16) for a, b in zip(A, A[1:])]
    for q in ((x0 + .5), (x0 * 2 + x1) / 3 + .22, (x0 + 2 * x1) / 3 + .22, x1 - .5): M.box(q - .045, y + .13, 0, q + .045, y + .22, z0 + pas * n, acier, R_METAL); M.box(q - .16, y - .10, 0, q + .16, y + .32, .03, acier, R_METAL)


def cuve(s, x, y, r_, h, niveau):
    M, H = s.M, s.env.H; n = 40; inox = lin('#d5dade'); an = lambda q, z: [(x + q * math.cos(6.2832 * i / n), y + q * math.sin(6.2832 * i / n), z) for i in range(n)]
    H.loft([an(.10, .45), an(r_, .95), an(r_, h), an(r_ * .82, h + .16), an(r_ * .35, h + .26), an(.02, h + .28)], inox, (.24, .85, 0)); [H.loft([an(r_ + .018, z), an(r_ + .018, z + .05)], lin('#aeb6bb'), (.3, .9, 0)) for z in (.98, 1.75, h - .12)]
    [H.capsule((x + r_ * .86 * math.cos(t), y + r_ * .86 * math.sin(t), 0), (x + r_ * .86 * math.cos(t), y + r_ * .86 * math.sin(t), 1.1), .05, .05, lin('#aeb6bb'), R_METAL, n=12) for t in (.785, 2.356, 3.927, 5.498)]
    M.box(x - .07, y - r_ - .035, 1.15, x + .07, y - r_ + .02, h - .3, lin('#20303a'), R_POLI); M.box(x - .05, y - r_ - .042, 1.18, x + .05, y - r_ - .03, 1.18 + (h - 1.55) * niveau, VERT[3], (.1, 0, 0)); H.capsule((x, y, .5), (x, y, .24), .06, .06, inox, R_METAL, n=12); H.ellipsoid((x, y - .10, .36), .07, .07, .07, lin('#b3452f'), R_MAT, n=10, m=8)


def algues(s):
    S, M, L, H = s.S, s.M, s.L, s.env.H; x0, x1 = -MI.LARG / 2, MI.LARG / 2; s.r.seed(17); r = s.r; blanc = lin('#eef1f0'); alu = lin('#dfe4e6'); bet = lin('#c6c3ba'); acier = lin('#c9d0d4')
    S.box(x0, -13, -.12, x1, .1, -.012, lin('#a5a29a'), (.4, 0, 0)); y = -13.0
    while y < 0:
        x = x0
        while x < x1: S.box(x + .005, y + .005, -.012, x + 2.395, min(y + 2.395, 0), 0, mix(bet, (0, 0, 0), r.random() * .06), (.20, 0, 0)); x += 2.4
        y += 2.4
    M.box(x0, -6.86, .0, x1, -6.64, .006, P.anthracite, R_METAL); [M.box(x0 + .06 * k, -6.84, .004, x0 + .06 * k + .025, -6.66, .010, lin('#8d959a'), R_METAL) for k in range(400)]   # caniveau à grille
    # serre : ciel derrière le vitrage du toit, chevrons et pannes blancs ; mur du fond vitré sur la mer
    for k in range(13): t = k / 12; L.box(x0, -13 + 1.09 * k, HT + .55, x1, -13 + 1.09 * (k + 1), HT + .60, mix(lin('#a8d0ec'), lin('#4a94d2'), t), EM(1.0))
    [M.box(x0 + 1.5 * k - .035, -13, HT + .20, x0 + 1.5 * k + .035, .1, HT + .36, blanc, R_MAT) for k in range(17)]; [M.box(x0 + 6 * k - .10, -13, HT - .16, x0 + 6 * k + .10, .1, HT + .22, blanc, R_MAT) for k in range(5)]; [M.box(x0, -12 + 2.0 * k, HT + .12, x1, -11.92 + 2.0 * k, HT + .24, blanc, R_MAT) for k in range(7)]
    S.box(x0 - .12, -13, 0, x0, .1, HT + .5, blanc, R_MAT2); S.box(x1, -13, 0, x1 + .12, .1, HT + .5, blanc, R_MAT2); M.box(x0, -.12, 0, x1, .10, .85, lin('#d9d6cc'), R_MAT)
    [M.box(x0 + 1.5 * k - .035, -.08, .85, x0 + 1.5 * k + .035, .08, HT + .5, blanc, R_MAT) for k in range(17)]; [M.box(x0, -.06, z, x1, .06, z + .07, blanc, R_MAT) for z in (.85, 2.6, 4.6, HT + .1)]
    C0, C1 = lin('#b4d6ec'), lin('#2f80c8')
    for k in range(20): L.box(-110, 88, -1 + 2.6 * k, 110, 88.1, -1 + 2.6 * (k + 1), mix(C0, C1, min(1, k / 13)), EM(.85))
    M.box(-110, 9, -.62, 110, 88, -.60, lin('#0f4f74'), (.45, 0, 0)); M.box(-110, 3.4, -.60, 110, 9.4, -.56, lin('#d9c79a'), R_MAT2); M.box(-70, .3, -.58, 70, 3.6, -.50, lin('#6f9a4e'), R_MAT2)
    for k in range(90): a = r.uniform(-60, 60); b = r.uniform(12, 80); M.box(a, b, -.598, a + r.uniform(1, 5), b + .10, -.594, lin('#cfe6ee'), R_MAT)
    # grand bassin à gauche, tubes au centre droit, cuves à droite
    bassin(s, -5.9, -3.75, 9.8, 4.3, .50, 1)
    tubes(s, .75, 7.05, -1.05, .62, 11, .315); tubes(s, 1.35, 7.05, -2.55, .62, 7, .315)
    [H.capsule(a, b, .07, .07, lin('#e9eef0'), (.2, 0, 0), n=14) for a, b in (((.75, -1.05, .62), (.25, -1.05, .62)), ((.25, -1.05, .62), (.25, -1.05, .30)), ((.25, -1.05, .30), (.25, -3.75, .30)), ((.25, -3.75, .30), (-1.10, -3.75, .30)))]
    cuve(s, 8.35, -1.35, .72, 3.5, .75); cuve(s, 10.05, -1.35, .72, 3.5, .5); [H.capsule(a, b, .05, .05, acier, R_METAL, n=12) for a, b in (((7.05, -1.05, 3.77), (7.05, -1.05, 4.55)), ((7.05, -1.05, 4.55), (10.05, -1.05, 4.55)), ((8.35, -1.05, 4.55), (8.35, -1.2, 3.75)), ((10.05, -1.05, 4.55), (10.05, -1.2, 3.75)))]
    # CO2 : deux bouteilles et leur détendeur, près des tubes
    for q in (-.55, -.20): M.cyl(q, -.55, 0, 1.35, .13, lin('#7f8b93'), R_MAT, n=20); H.ellipsoid((q, -.55, 1.35), .13, .13, .12, lin('#aeb6bb'), R_MAT, n=16, m=8); M.cyl(q, -.55, 1.44, 1.60, .035, acier, R_METAL, n=10)
    # décanteuse centrifuge, sacs de biomasse sèche sur palette
    with place(s.env, 8.7, -4.0, -8):
        M.box(-1.15, -.42, 0, 1.15, .42, .55, lin('#2f5f86'), R_MAT); H.capsule((-.95, 0, .92), (.35, 0, .92), .36, .36, lin('#d5dade'), (.24, .85, 0), n=30); H.capsule((.55, 0, .92), (1.02, 0, .92), .24, .20, lin('#2f5f86'), (.35, 0, 0), n=22); [H.capsule((q, 0, .92), (q + .05, 0, .92), .385, .385, lin('#aeb6bb'), R_METAL, n=30) for q in (-.72, -.25, .22)]; M.box(-1.55, -.22, .30, -1.12, .22, .62, lin('#d5dade'), R_METAL); M.box(-1.80, -.32, .0, -1.18, .32, .28, lin('#3f6f4a'), R_MAT)
    M.box(5.35, -6.1, 0, 6.75, -5.1, .13, lin('#b08a58'), R_MAT)
    for k in range(3):
        for i in range(2): H.ellipsoid((5.72 + .68 * i, -5.6, .28 + .23 * k), .36, .46, .135, [lin('#e8e6dc'), lin('#dedbcf')][(i + k) % 2], (.7, 0, 0), n=18, m=8); M.box(5.60 + .68 * i, -6.02, .22 + .23 * k, 5.84 + .68 * i, -5.98, .34 + .23 * k, VERT[1], R_MAT)
    # paillasse de contrôle : fioles de culture, microscope, écrans
    with place(s.env, 2.9, -5.05, 4):
        M.box(-1.7, -.40, 0, 1.7, .36, .86, blanc, R_MAT); [M.box(-1.7 + .85 * k + .03, -.415, .10, -1.7 + .85 * k + .82, -.40, .80, lin('#d5dcda'), R_MAT) for k in range(4)]; M.box(-1.78, -.46, .86, 1.78, .42, .91, lin('#4a5560'), (.25, 0, 0))
        for k in range(7): q = -1.55 + .19 * k; c = mix(lin('#d9efb0'), lin('#1f6b2c'), k / 6); M.cyl(q, .12, .91, 1.06, .072, c, (.06, 0, 0), n=18, r1=.045); M.cyl(q, .12, 1.06, 1.16, .028, lin('#e6eef0'), (.06, 0, 0), n=12)
        M.box(-.02, -.14, .91, .24, .18, .95, P.anthracite, R_MAT); M.box(.09, .06, .95, .15, .14, 1.26, blanc, R_MAT); H.capsule((.12, .02, 1.02), (.12, -.10, 1.30), .035, .035, blanc, R_MAT, n=12); H.capsule((.12, -.10, 1.30), (.12, -.15, 1.38), .028, .028, P.noir, R_MAT, n=10)
        for k in range(2): q = .50 + .62 * k; M.box(q, .10, 1.00, q + .55, .14, 1.36, P.noir, R_MAT); L.box(q + .025, .092, 1.025, q + .525, .10, 1.335, lin(['#1f5f4a', '#24506f'][k]), EM(1.7)); [L.box(q + .07 + .06 * j, .086, 1.06, q + .105 + .06 * j, .092, 1.06 + .06 + .18 * r.random(), lin('#c9f2cf'), EM(2)) for j in range(7)]; M.box(q + .24, .11, .91, q + .31, .15, 1.0, P.anthracite, R_MAT)
    # armoire de commande au mur et chemin de lampes horticoles au-dessus du bassin
    for k in range(3): q = -10.6 + 3.1 * k; M.box(q, -4.05, 4.55, q + 2.2, -3.45, 4.66, alu, R_MAT); L.box(q + .06, -3.99, 4.53, q + 2.14, -3.51, 4.55, lin('#fff1d6'), EM(8)); [H.capsule((q + a, -3.75, 4.66), (q + a, -3.75, HT + .2), .010, .010, acier, R_METAL, n=6) for a in (.3, 1.9)]
    bl = {'haut': lin('#f2f3ef'), 'bas': lin('#33506b')}; ve = {'haut': lin('#3f8f5f'), 'bas': lin('#2b3b46')}; k_ = lambda d, c=None, **q: dict(d, tenue=dict(extras=['casque'], hat_col=c) if c else dict(extras=[]), **q)
    s.gens([(2.3, -5.95, 180, 'regarde_bas', k_(bl, coiffure='chignon')), (4.15, -5.85, 165, 'debout', k_(bl, coiffure='court')), (-.35, -5.6, 150, 'telephone', k_(ve, '#f2efe6')), (-6.7, -6.55, 170, 'regarde_bas', k_(ve, '#f2efe6', coiffure='queue')), (5.9, -3.5, 185, 'regarde_bas', k_(bl, coiffure='queue')), (7.75, -5.7, 95, 'marche', k_(ve, '#f2efe6'))])


AI.SCENES['algues'] = algues

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--w', type=int, default=1680); ap.add_argument('--h', type=int, default=760); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--fils', type=int, default=3); ap.add_argument('--expo', type=float, default=0.0); ap.add_argument('--out', default='.'); a = ap.parse_args(); a.id = 'algues'; a.expo -= .15; os.makedirs(a.out, exist_ok=True); AI.rendre(a)
