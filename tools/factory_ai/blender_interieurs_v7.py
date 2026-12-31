#!/usr/bin/env python3
"""Vues intérieures v7, même caméra, lumière et personnages que la scène « centrale » de blender_aerogare_int : nucléaire, solaire, puits, affinerie, chantier naval, marina.
  python3 blender_interieurs_v7.py --id nucleaire --w 1680 --h 760 --spp 48 --out DOSSIER   -> int_nucleaire.png
Repère : fond de la salle y = 0, la caméra est en (0, -14.6, 3.1) et regarde vers +y. Pieds visibles pour y >= -8,3."""
import sys, os, math, argparse, types, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_aerogare_int as A
from blender_aerogare_int import MI, B, bpy, Vector, lin, mix, place, P, EM, R_MAT, R_MAT2, R_POLI, R_METAL
from blender_commerces_v7 import _texte
HT = 6.6; X0, X1 = -12.0, 12.0
INOX = (.30, .85, 0); LAQ = (.32, 0, 0); jaune, rouge, bleu, vert, alu, noir = lin('#e0a52c'), lin('#b3372a'), lin('#2f5f86'), lin('#4f8a68'), lin('#c4cace'), lin('#1b1e23')


# ------------------------------------------------------------------------------------------------ briques
def tube(s, p0, p1, r0, r1, c, m=LAQ, n=36, mb=None):   # cylindre ou cône d'axe quelconque, bouts plats
    a, b = Vector(p0), Vector(p1); ax = (b - a).normalized(); t = Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((1, 0, 0)); u = ax.cross(t).normalized(); w = ax.cross(u)
    (mb or s.env.H).loft([[tuple(q + (u * math.cos(6.2832 * i / n) + w * math.sin(6.2832 * i / n)) * r) for i in range(n)] for q, r in ((a, r0), (b, r1))], c, m)


def ligne(s, L_, r, c, m=(.35, .4, 0), n=18): [s.env.H.capsule(p, q, r, r, c, m, n=n) for p, q in zip(L_, L_[1:])]


def rev(s, x, y, prof, c, m=LAQ, n=40, mb=None): (mb or s.env.H).loft([[(x + r * math.cos(6.2832 * i / n), y + r * math.sin(6.2832 * i / n), z) for i in range(n)] for r, z in prof], c, m)


def coupe(q, z, bas):   # partie d'un polygone sous (ou sur) l'altitude z
    o, k = [], 1 if bas else -1
    for a, b in zip(q, q[1:] + q[:1]):
        da, db = k * (z - a[2]), k * (z - b[2])
        if da >= 0: o.append(a)
        if (da > 0) != (db > 0) and abs(da) > 1e-6 and abs(db) > 1e-6: t = da / (da - db); o.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
    return o


def flexible(s, L_, r, c, zmin=-9):   # tuyau souple : courbe lisse par les points donnés
    V_ = [Vector(p) for p in L_]; V_ = [V_[0] * 2 - V_[1]] + V_ + [V_[-1] * 2 - V_[-2]]; o = []
    for a, b, d, e in zip(V_, V_[1:], V_[2:], V_[3:]): o += [.5 * ((2 * b) + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3) for u in [i / 8 for i in range(8)]]
    ligne(s, [(q.x, q.y, max(q.z, zmin)) for q in o] + [tuple(L_[-1])], r, c, R_MAT, 10)


def volant(s, x, y, z, r, c, axe='y', e=.022):   # volant de vanne
    f = {'y': lambda a, k: (x + k * math.cos(a), y, z + k * math.sin(a)), 'z': lambda a, k: (x + k * math.cos(a), y + k * math.sin(a), z), 'x': lambda a, k: (x, y + k * math.cos(a), z + k * math.sin(a))}[axe]
    n = 18; [s.env.H.capsule(f(6.2832 * i / n, r), f(6.2832 * (i + 1) / n, r), e, e, c, R_MAT, n=7) for i in range(n)]; [s.env.H.capsule(f(1.5708 * i + .5, r), f(1.5708 * i + .5, 0), e * .7, e * .7, c, R_MAT, n=6) for i in range(4)]


def texte(s, t, x, y, z, h, c, m=R_MAT, mb=None):   # mot utile en relief, face à la caméra, centré en x
    vs, fs = _texte(t); hv, _ = _texte('H'); k = h / max(v[1] for v in hv); a, b = min(v[0] for v in vs), max(v[0] for v in vs); mb = mb or s.M
    [mb.poly([(x + (vs[i][0] - (a + b) / 2) * k, y - .02 - .02 * vs[i][2], z + vs[i][1] * k) for i in f], c, m) for f in fs]


def garde(s, pts, z=0, h=1.05, c=None):   # garde-corps le long d'une ligne brisée
    c = c or jaune
    for p, q in zip(pts, pts[1:]):
        [s.env.H.capsule((*p, z + k), (*q, z + k), .024, .024, c, R_MAT, n=8) for k in (h, h * .55)]; d = math.dist(p, q); n = max(1, round(d / 1.2)); [s.M.box(p[0] + (q[0] - p[0]) * i / n - .025, p[1] + (q[1] - p[1]) * i / n - .025, z, p[0] + (q[0] - p[0]) * i / n + .025, p[1] + (q[1] - p[1]) * i / n + .025, z + h, c, R_MAT) for i in range(n + 1)]


def sol(s, c, pas=3.0, rug=.22, var=.08, x0=X0, x1=X1, y0=-13.0, y1=0.0):
    S = s.S; S.box(x0, y0, -.12, x1, y1 + .1, -.012, mix(c, (0, 0, 0), .3), (.4, 0, 0)); y = y0
    while y < y1 - .01:
        x = x0
        while x < x1 - .01: S.box(x + .006, y + .006, -.012, min(x + pas, x1) - .006, min(y + pas, y1), 0, mix(c, (0, 0, 0), s.r.random() * var), (rug, 0, 0)); x += pas
        y += pas


def coffre(s, mur, fond=True, plafond='#c9c7c0', baie=()):   # murs latéraux, plafond, mur du fond percé des baies [(x0, x1, z0, z1)]
    S = s.S; S.box(X0 - .12, -13, 0, X0, .1, HT, mur, R_MAT2); S.box(X1, -13, 0, X1 + .12, .1, HT, mur, R_MAT2); S.box(X0, -13, HT, X1, .1, HT + .1, lin(plafond), R_MAT2)
    if not fond: return
    cx = sorted({X0, X1} | {q for b in baie for q in b[:2]})
    for a, b in zip(cx, cx[1:]):
        o = [q for q in baie if q[0] <= a + 1e-6 and q[1] >= b - 1e-6]
        if not o: S.box(a, 0, 0, b, .12, HT, mur, R_MAT2)
        else: S.box(a, 0, 0, b, .12, o[0][2], mur, R_MAT2); S.box(a, 0, o[0][3], b, .12, HT, mur, R_MAT2)


def charpente(s, c, pas=3.0, lum=9, sauf=()):   # poteaux, poutres et lignes lumineuses
    for k in range(int(24 / pas) + 1): q = X0 + pas * k; q in sauf or s.M.box(q - .16, -.42, 0, q + .16, -.02, HT, c, R_METAL); s.M.box(q - .20, -12.8, HT - .42, q + .20, 0, HT - .02, c, R_METAL)
    for k in range(int(24 / pas)): q = X0 + pas * k + pas / 2; s.L.box(q - .3, -7.6, HT - .5, q + .3, -3.4, HT - .44, lin('#fff4e2'), EM(lum))


def pont(s, x, ycro, zc, charge=None):   # pont roulant : rail, deux poutres, chariot, moufle et crochet
    M, H = s.M, s.env.H; M.box(X0, -1.0, 5.02, X1, -.75, 5.35, jaune, R_MAT); [M.box(x + a, -9.5, 5.36, x + a + .4, -.8, 5.75, jaune, R_MAT) for a in (0, .9)]; M.box(x + .1, ycro - .5, 5.75, x + 1.2, ycro + .5, 6.05, P.anthracite, R_MAT); xc = x + .65
    [H.capsule((xc + d, ycro, zc + .3), (xc + d, ycro, 5.75), .012, .012, P.noir, R_METAL, n=6) for d in (-.08, .08)]; M.box(xc - .17, ycro - .1, zc, xc + .17, ycro + .1, zc + .3, jaune, R_MAT); [H.capsule((xc + .13 * math.sin(a), ycro, zc - .14 + .13 * math.cos(a)), (xc + .13 * math.sin(a + .5), ycro, zc - .14 + .13 * math.cos(a + .5)), .03, .03, P.acier, R_METAL, n=8) for a in [.2 + .5 * i for i in range(8)]]; return xc


def ecran(s, x0, x1, z0, z1, y, c, kind=0, r=None):   # écran allumé : barres, courbe ou schéma
    s.M.box(x0 - .035, y, z0 - .035, x1 + .035, y + .05, z1 + .035, noir, R_MAT); L, w, h, r = s.L, x1 - x0, z1 - z0, s.r; L.box(x0, y - .006, z0, x1, y, z1, lin(c), EM(1.5)); cl = lin('#e8f3f9')
    if kind == 0: n = 9; [L.box(x0 + w * (.08 + .095 * i), y - .012, z0 + h * .12, x0 + w * (.08 + .095 * i + .06), y - .006, z0 + h * (.2 + .6 * r.random()), cl, EM(2)) for i in range(n)]
    elif kind == 1:
        Q = [(x0 + w * (.07 + .86 * i / 14), z0 + h * (.5 + .28 * math.sin(i * .9 + x0) * math.cos(i * .37))) for i in range(15)]; [L.poly([(a[0], y - .012, a[1] - .012), (b[0], y - .012, b[1] - .012), (b[0], y - .012, b[1] + .012), (a[0], y - .012, a[1] + .012)], cl, EM(2.2)) for a, b in zip(Q, Q[1:])]
    else: [L.box(x0 + w * .08, y - .012, z0 + h * (.16 + .17 * i), x0 + w * (.08 + .8 * r.uniform(.4, 1)), y - .006, z0 + h * (.23 + .17 * i), cl, EM(1.8)) for i in range(5)]


def ciel(s, y=75, haut=20, c0='#d7e6f0', c1='#5f9bd0', nuages=((-46, 17, 8), (-20, 24, 6), (14, 19, 7), (40, 25, 7), (66, 16, 8)), e=1.25):
    C0, C1 = lin(c0), lin(c1); [s.L.box(-125, y, -1 + 2.4 * k, 125, y + .1, -1 + 2.4 * (k + 1), mix(C0, C1, min(1, k / (haut - 1) * 1.15)), EM(e)) for k in range(haut)]
    if nuages: [nuage(s, a, y - .8, h, w) for a, h, w in nuages]


def nuage(s, x, y, z, w):   # cumulus : base plate un peu grise, bourgeons blancs
    r = random.Random(int(x * 7 + 900)); L = s.L
    for k in range(16): u = r.uniform(-1, 1); q = w * (.34 - .20 * abs(u)) * r.uniform(.8, 1.1); L.ellipsoid((x + u * w, y + .3 * k / 16, z + q * .55), q * 1.25, .6, q * .8, mix(lin('#e9f0f5'), lin('#ffffff'), r.random()), EM(1.30 + .22 * r.random()), n=20, m=10)
    for k in range(7): u = -1 + 2 * k / 6; L.ellipsoid((x + u * w * .9, y - .2, z - .02 * w), w * .30, .5, w * .075 * (1.3 - abs(u)), lin('#d6e2ea'), EM(1.25), n=18, m=8)


def arbre(s, x, y, z=0, h=5.0, r=1.7):   # feuillu à boules
    s.env.H.capsule((x, y, z), (x, y, z + h * .55), .16, .11, P.bois_f, R_MAT2, n=8); [s.env.F.ellipsoid((x + a * r, y + b * r, z + h * (.68 + c)), r * q, r * q, r * q * .85, [P.vert1, P.vert2, P.vert3][k % 3], (.8, 0, 0), n=12, m=8, jit=.22, rnd=s.r) for k, (a, b, c, q) in enumerate(((0, 0, .10, .85), (-.5, .1, -.04, .62), (.5, -.1, 0, .66), (.1, -.4, -.08, .6)))]


def etincelles(s, x, y, z, n=90, e=60):   # point de soudage et gerbe
    s.L.ellipsoid((x, y, z), .055, .055, .055, lin('#ffffff'), EM(e), n=10, m=6); r = s.r
    for _ in range(n):
        a = r.uniform(-2.9, .1); d = r.uniform(.12, .95) ** 1.3; q = (x + d * math.cos(a) * .8, y - .1 - .25 * r.random(), z + d * math.sin(a) * .75 + .1 * r.random()); u = Vector((math.cos(a), 0, math.sin(a))) * r.uniform(.03, .08); s.env.H.capsule(q, tuple(Vector(q) + u), .006, .003, lin(r.choice(('#ffb648', '#ffd98a', '#ff8a2a'))), EM(14), n=5)
    s.points.append((x, y - .35, z + .05, 90, (.75, .86, 1), .05))


# ------------------------------------------------------------------------------------------------ personnages
def souder(s, arc, cap, z0=0, n=90):   # soudeur placé pour que ses mains portent la torche jusqu'au point d'arc ; rend le personnage et l'arrière de la torche
    f = Vector((math.sin(math.radians(cap)), -math.cos(math.radians(cap)), 0)); A_ = Vector(arc); m = A_ - f * .24 - Vector((0, 0, .02)); q = A_ - f * .74; ligne(s, [tuple(m - f * .10), tuple(m + f * .06)], .024, noir, R_MAT, 12); ligne(s, [tuple(m + f * .06), tuple(A_ - f * .05)], .013, alu, INOX, 10); etincelles(s, *arc, n); return (q.x, q.y, cap, 'soudeur', 'souder', dict(z=z0)), tuple(m - f * .10)


def poser(s, L): s.foule7 = L   # construits après la salle (la purge des personnages effacerait les matières encore libres)


def construire(s, L):
    """L : (x, y, cap, rôle, pose, options). cap 0 = face à la caméra, 180 = de dos, 90 = vers la droite. Mêmes personnages articulés que les autres vues, avec tenue de métier."""
    import blender_humains_v3 as V; r = s.r; peaux = ['#f0cfb0', '#e2b690', '#d8a276', '#b87a52', '#7a4a30', '#f1c9a5']; chev = ['#2a1a10', '#5a3a1e', '#8a5a2c', '#1a1410', '#6a5a48', '#7a3b22']
    R = {'ouvrier': dict(top='#d9702a', bas='#28415c', extras=['vest_hv', 'casque'], hat='#f2efe6', vest='#e8641a'), 'chef': dict(top='#2f5f86', bas='#28415c', extras=['vest_hv', 'casque'], hat='#e8c21a', vest='#d9c21a'), 'op': dict(top='#2f5f86', bas='#28384c', extras=[]), 'blouse': dict(top='#d8e2ec', bas='#4a5260', extras=['blouse', 'casque'], hat='#f4f4f0'), 'labo': dict(top='#d8e2ec', bas='#4a5260', extras=['blouse', 'lunettes']),
         'fondeur': dict(top='#c9ced2', bas='#b9bfc4', extras=['blouse'], coat='#c3c9cd', gloves='#c98a3a'), 'soudeur': dict(top='#5a4636', bas='#33405a', extras=['tablier'], gloves='#a8763a'), 'garde': dict(top='#1f2c40', bas='#1a2230', extras=['casquette'], hat='#16202e'), 'accueil': dict(top='#1f4468', bas='#d8cfbd', extras=[]), 'civil': dict(top=None, bas=None, extras=[]), 'marin': dict(top='#e0b02c', bas='#28384c', extras=[])}
    for n, (x, y, cap, role, pose, *o) in enumerate(L):
        o = dict(o[0]) if o else {}; q = R[role]; fem = o.get('fem', False); sp = dict(V.PERSOS['vendeuse' if fem else 'client']); sp['id'] = 'p%d' % n; sp['body'] = dict(sp['body'], k=1.03 if pose == 'souder' else (.955 if fem else 1.03) + r.uniform(-.03, .03), w=(.93 if fem else 1.0) + r.uniform(-.05, .06), belly=0.0, head=1.02)
        top = o.get('haut') or q['top'] or ['#46607e', '#8a4a3c', '#5f7f5a', '#c9b48a', '#94a3ad'][n % 5]; sp['top'] = dict(col=top, sleeve=o.get('manches', 'long'), cuff=top); sp['pants'] = o.get('bas') or q['bas'] or ['#33405a', '#6a5a48', '#4a5568'][n % 3]; sp['skin'] = peaux[(n * 2 + 1) % 6]; sp['extras'] = list(o.get('extras', q['extras']))
        sp['hair'] = dict(style=o.get('coiffure', ['queue', 'chignon'][n % 2] if fem else ['court', 'ras', 'court'][n % 3]), col=chev[(n * 5 + 1) % 6])
        if not fem and n % 4 == 1 and role != 'soudeur': sp['hair'].update(barbe=True, barbe_col=sp['hair']['col'])
        for k, g in (('hat', 'hat_col'), ('vest', 'vest_col'), ('coat', 'coat_col'), ('gloves', 'gloves')):
            if o.get(k) or q.get(k): sp[g] = o.get(k) or q[k]
        if role in ('ouvrier', 'chef', 'soudeur', 'fondeur'): sp['shoes'] = '#2f2c2a'
        sp['ctx'] = {}; a = V.Actor(sp); b = a.body; z, X = b.shZ, b.shX; ctx = {}
        av = lambda c, dx, dy, dz: dict(pos=(c * dx, dy, z - dz), f=(0, .95, .1), n=(-.2 * c, 0, -1), grip=.6, pole=(.5 * c, -.4, -1)); lo = lambda c: dict(pos=(c * (X + .05), .045, z - .505 * b.armk), grip=.3, n=(-c, .2, 0), pole=(.25 * c, -1, -.1)); D = {'R': lo(1), 'L': lo(-1)}; kind = {'marche': 'marche', 'assis': 'assis', 'tablette': 'tablette', 'machine': 'machine'}.get(pose, 'debout')
        if pose == 'pupitre': D = {'R': av(1, .16, .34, .40), 'L': av(-1, .16, .32, .41)}
        if pose == 'outil': D = {'R': av(1, .10, .40, .28), 'L': av(-1, .06, .46, .24)}
        if pose == 'souder': D = {c: dict(pos=((.05 if c == 'R' else -.05) , .44 if c == 'R' else .40, z + (.05 if c == 'R' else -.03)), f=(-.1 if c == 'R' else .2, .95, .1), n=(-.2 if c == 'R' else .2, 0, -1), grip=.85, pole=((.6 if c == 'R' else -.6), -.3, -1)) for c in 'RL'}
        if pose == 'montre': D['R'] = dict(pos=(.34, .42, z + .02), f=(.4, .85, .15), n=(-.2, 0, -1), grip=.15, pole=(.6, -.4, -1))
        if pose == 'discute': D['R'] = av(1, .17, .30, .24)
        if pose == 'haut': D = {'R': dict(pos=(.16, .36, z + .16), f=(0, .5, .8), n=(-.5, .2, 0), grip=.8, pole=(.7, -.3, -.8)), 'L': dict(pos=(-.12, .40, z + .02), f=(0, .6, .7), n=(.5, .2, 0), grip=.8, pole=(-.7, -.3, -.8))}
        if kind == 'debout': ctx = dict(main_R=D['R'], main_L=D['L'])
        if kind == 'tablette': ctx = dict(support='tablette')
        if kind == 'assis' and o.get('poste'): ctx = dict(mains='poste')
        i = o.get('image', 0 if kind != 'marche' else r.randrange(4)); Q, props = V.POSES[kind][1](b, i, V.POSES[kind][0], ctx)
        if o.get('tete'): Q['head'] = o['tete']
        a.clear_props(); J = V.apply_pose(a.rig, b, Q); [V.build_prop(a, k_, J, Q, **kw) for k_, kw in props if k_ != 'chaise']
        if role in ('soudeur', 'fondeur') and o.get('masque', True): _masque(V, a, role)
        a.root.location = (x, y, o.get('z', 0.0)); a.root.rotation_euler = (0, 0, math.radians(180 + cap))


def _masque(V, a, role):   # masque de soudeur, ou cagoule de fondeur à visière dorée
    hk = a.hk; hp = a.hp; par = a.rig['head']; m = V.M('#23272c' if role == 'soudeur' else '#c3c9cd', .45); v = V.M('#0c1a14' if role == 'soudeur' else '#b9862c', .15)
    a.reg(V.ellipsoid('masque', hp(0, -.002, .018), (.108 * hk, .124 * hk, .150 * hk), m, par, n=12, sides=20)); a.reg(V.box('visiere', (.125 * hk, .03 * hk, (.05 if role == 'soudeur' else .085) * hk), hp(0, .118, .026), v, par, bevel=.008))


def siege(s, x, y, r, c, h=.46):   # fauteuil de poste
    with place(s.env, x, y, r): M = s.M; M.box(-.25, -.24, h - .08, .25, .24, h, c, (.7, 0, 0)); M.box(-.23, .20, h + .10, .23, .27, h + .62, c, (.7, 0, 0)); M.cyl(0, 0, .08, h - .08, .035, P.acier, R_METAL, n=10); [s.env.H.capsule((0, 0, .09), (.28 * math.cos(a), .28 * math.sin(a), .05), .025, .02, noir, R_MAT, n=6) for a in [1.2566 * i for i in range(5)]]; M.box(-.03, .18, h - .05, .03, .24, h + .3, noir, R_MAT)


# ------------------------------------------------------------------------------------------------ centrale nucléaire
def nucleaire(s):
    """à gauche la vitre sur la piscine et le cœur bleu, au centre le groupe turbo-alternateur, à droite la salle de commande et son synoptique."""
    S, M, L, H = s.S, s.M, s.L, s.env.H; bl = lin('#e6eaec'); mur = lin('#e3e5e4'); sol(s, lin('#c3c6c4')); coffre(s, mur, baie=((-11.5, -5.3, .9, 5.3),)); charpente(s, lin('#a9b4bb'), sauf=(-9.0, -6.0, 6.0, 9.0)); M.box(-5.2, -.05, 0, X1, 0, 1.1, lin('#7fa3b8'), R_MAT)
    # piscine derrière la vitre : eau éclairée, cœur, râteliers, pont de manutention au-dessus de la surface
    C0, C1 = lin('#0a3f86'), lin('#1f8fd6'); zs = 4.35
    for k in range(24): t = k / 23; L.box(-13.5, 4.6, .2 + (zs - .2) * k / 24, -3.5, 4.7, .2 + (zs - .2) * (k + 1) / 24, mix(C0, C1, max(0, 1 - abs(t - .42) * 1.5)), EM(2.0))
    S.box(-13.5, .12, zs, -3.5, 4.8, zs + .02, lin('#7fd0f2'), (.05, 0, 0)); L.box(-13.5, 4.5, zs, -3.5, 4.6, zs + .05, lin('#c9f0ff'), EM(2.2)); S.box(-13.5, 4.6, zs, -3.5, 4.8, 7, lin('#dfe6ea'), R_MAT2); S.box(-13.5, .12, .0, -3.5, 4.8, .22, lin('#1c5f9a'), R_MAT); [S.box(a, .12, 0, a + .1, 4.8, 7, lin('#2a74b0'), R_MAT) for a in (-13.5, -3.6)]
    cx, cy = -9.35, 2.3; rev(s, cx, cy, [(1.62, .22), (1.62, .7), (1.5, .8), (1.5, 1.0)], lin('#9fc3da'), INOX); n = 0
    for i in range(-6, 7):
        for j in range(-6, 7):
            if i * i + j * j <= 38: q = 1.0 - (i * i + j * j) / 60; L.box(cx + i * .21 - .075, cy + j * .21 - .075, 1.0, cx + i * .21 + .075, cy + j * .21 + .075, 2.35, mix(lin('#2aa4ff'), lin('#b9f1ff'), q * .8), EM(3.0 + 4.5 * q)); (M.box(cx + i * .21 - .06, cy + j * .21 - .06, 2.35, cx + i * .21 + .06, cy + j * .21 + .06, 2.5, lin('#c9dbe6'), R_METAL))
    [H.capsule((cx + 1.62 * math.cos(a), cy + 1.62 * math.sin(a), .8), (cx + 1.62 * math.cos(a), cy + 1.62 * math.sin(a), 2.75), .05, .05, lin('#8fb6cf'), INOX, n=10) for a in [6.2832 * i / 10 for i in range(10)]]; [H.capsule((cx + 1.62 * math.cos(a), cy + 1.62 * math.sin(a), 2.75), (cx + 1.62 * math.cos(a + .35), cy + 1.62 * math.sin(a + .35), 2.75), .05, .05, lin('#8fb6cf'), INOX, n=8) for a in [.35 * i for i in range(18)]]
    for a in (-6.6,): [M.box(a + .3 * i - .12, 3.2, .22, a + .3 * i + .12, 3.44, 1.9, lin('#5f9fc8'), INOX) for i in range(4)]
    M.box(-13.4, 1.9, 4.75, -3.6, 3.0, 4.9, jaune, R_MAT); [H.capsule((-13.4, 1.9, z), (-3.6, 1.9, z), .025, .025, jaune, R_MAT, n=8) for z in (5.4, 5.85)]; tube(s, (cx + .9, 2.4, 2.6), (cx + .9, 2.4, 4.8), .06, .09, lin('#dfe6ea'), INOX, 14); M.box(cx + .55, 2.1, 4.9, cx + 1.25, 2.7, 5.5, lin('#c9ced2'), R_MAT)
    M.box(-11.6, -.12, .8, -5.2, .14, .92, alu, INOX); M.box(-11.6, -.12, 5.28, -5.2, .14, 5.4, alu, INOX); [M.box(q - .06, -.12, .9, q + .06, .14, 5.3, alu, INOX) for q in (-11.54, -9.45, -7.35, -5.26)]; s.G.box(-11.5, .03, .9, -5.3, .05, 5.3, (1, 1, 1), R_POLI); s.points.append((-8.4, -.6, 2.6, 160, (.25, .62, 1), .9)); s.points.append((cx + .6, .8, 3.6, 260, (.35, .75, 1), .4))
    garde(s, ((-11.6, -1.5), (-5.4, -1.5)))
    # groupe turbo-alternateur : corps haute pression, deux corps basse pression capotés, alternateur, excitatrice
    y, z = -3.9, 1.55; M.box(-4.9, -5.4, 0, 4.7, -2.4, .5, lin('#b4b3ac'), R_MAT); M.box(-5.0, -5.5, .46, 4.8, -2.3, .54, lin('#6f7a80'), R_METAL); gc = lin('#d9dfe2'); vc = lin('#4f8f9a')
    tube(s, (-4.75, y, z), (-4.35, y, z), .4, .4, P.anthracite); tube(s, (-4.35, y, z), (-3.75, y, z), .52, .78, vc); tube(s, (-3.75, y, z), (-3.05, y, z), .78, .78, vc); tube(s, (-3.05, y, z), (-2.95, y, z), .90, .90, alu, INOX)
    for a in (-2.85, -.85):   # corps basse pression : berceau et capot demi-cylindrique, brides boulonnées
        M.box(a, y - 1.2, .54, a + 1.75, y + 1.2, z, mix(gc, (0, 0, 0), .12), LAQ); tube(s, (a, y, z), (a + 1.75, y, z), 1.2, 1.2, gc); [tube(s, (a + q, y, z), (a + q + .08, y, z), 1.27, 1.27, vc) for q in (.02, .83, 1.65)]; M.box(a - .02, y - 1.3, z - .05, a + 1.77, y - 1.1, z + .05, vc, R_MAT); [H.ellipsoid((a + .15 + .24 * i, y - 1.31, z), .035, .03, .035, P.acier, R_METAL, n=8, m=5) for i in range(7)]
    tube(s, (.9, y, z), (1.25, y, z), .3, .3, jaune); tube(s, (1.25, y, z), (1.36, y, z), 1.12, 1.12, alu, INOX); tube(s, (1.36, y, z), (3.9, y, z), 1.03, 1.03, lin('#3f6f9a')); M.box(1.4, y - 1.0, .54, 3.85, y + 1.0, z, lin('#345c80'), R_MAT); tube(s, (3.9, y, z), (4.0, y, z), 1.12, 1.12, alu, INOX); tube(s, (4.0, y, z), (4.55, y, z), .5, .42, P.anthracite); [M.box(1.6 + .36 * k, y - 1.08, 1.1, 1.8 + .36 * k, y - .98, 2.0, lin('#2a4a68'), R_MAT) for k in range(6)]
    ligne(s, [(-5.2, -.7, 4.3), (-3.4, -.7, 4.3), (-3.4, y, 4.3), (-3.4, y, 2.3)], .19, alu); [ligne(s, [(-3.4, y, 3.75), (q, y, 3.75), (q, y, 2.7)], .24, alu) for q in (-2.0, 0.0)]; ligne(s, [(2.6, -2.6, 2.2), (2.6, -.6, 3.6), (5.0, -.6, 3.6)], .10, jaune); ligne(s, [(-5.0, -.35, 1.7), (5.0, -.35, 1.7)], .13, vert); ligne(s, [(-5.0, -.35, 2.15), (5.0, -.35, 2.15)], .10, lin('#3f7fb0')); volant(s, -1.0, -.62, 1.7, .22, rouge); volant(s, 1.6, -.58, 2.15, .18, rouge); [M.box(q, -.5, 0, q + .08, -.2, 2.3, P.acier, R_METAL) for q in (-3.6, -.2, 3.2)]
    pont(s, .4, -4.0, 4.15)
    # salle de commande : cloison vitrée, sol bleu nuit, synoptique, pupitre courbe
    M.box(5.0, -5.6, 0, 5.12, 0, .95, bl, R_MAT); M.box(5.0, -5.6, 2.45, 5.12, 0, 2.55, alu, INOX); [M.box(5.0, q - .05, .95, 5.12, q + .05, 2.5, alu, INOX) for q in (-5.55, -3.7, -1.85, -.05)]; s.G.box(5.05, -5.6, .95, 5.07, 0, 2.45, (1, 1, 1), R_POLI); S.box(5.12, -7.4, 0, X1, 0, .02, lin('#33475c'), (.5, 0, 0))
    M.box(5.35, -.35, 1.35, 11.85, -.05, 5.0, lin('#dfe3e4'), R_MAT); M.box(5.45, -.40, 1.45, 11.75, -.34, 4.9, lin('#10202f'), R_MAT); yy = -.405
    def tr(a, b, c, e=.035, em=2.4): L.box(min(a[0], b[0]) - e / 2, yy - .008, min(a[1], b[1]) - e / 2, max(a[0], b[0]) + e / 2, yy, max(a[1], b[1]) + e / 2, lin(c), EM(em))
    def rond(x, z_, r, c, em=2.2): L.poly([(x + r * math.cos(-6.2832 * i / 28), yy - .012, z_ + r * math.sin(-6.2832 * i / 28)) for i in range(28)][::-1], lin(c), EM(em)); L.poly([(x + (r - .05) * math.cos(6.2832 * i / 28), yy - .016, z_ + (r - .05) * math.sin(6.2832 * i / 28)) for i in range(28)], lin('#10202f'), R_MAT)
    tr((5.9, 2.2), (5.9, 4.0), '#5fc8ff'); tr((6.8, 2.2), (6.8, 4.0), '#5fc8ff'); tr((5.9, 4.0), (6.8, 4.0), '#5fc8ff'); tr((5.9, 2.2), (6.8, 2.2), '#5fc8ff'); [L.box(6.06 + .16 * i, yy - .01, 2.45, 6.14 + .16 * i, yy, 3.3, lin('#ffb060'), EM(2.4)) for i in range(4)]
    tr((6.8, 3.7), (7.7, 3.7), '#ff6a5a'); tr((6.8, 2.5), (7.7, 2.5), '#5fa8ff'); rond(7.95, 3.1, .42, '#7fd39a'); tr((7.7, 3.4), (7.7, 3.7), '#ff6a5a'); tr((7.7, 2.5), (7.7, 2.8), '#5fa8ff'); tr((7.95, 3.5), (7.95, 4.3), '#e8eef2'); tr((7.95, 4.3), (9.2, 4.3), '#e8eef2'); tr((9.2, 3.85), (9.2, 4.3), '#e8eef2'); rond(9.2, 3.5, .36, '#e8eef2'); rond(10.2, 3.5, .36, '#ffd36b'); tr((9.56, 3.5), (9.84, 3.5), '#e8eef2'); tr((10.56, 3.5), (11.4, 3.5), '#ffd36b'); tr((11.4, 2.9), (11.4, 4.2), '#ffd36b'); tr((9.2, 2.3), (9.2, 3.14), '#5fa8ff'); tr((7.95, 2.3), (9.2, 2.3), '#5fa8ff'); tr((7.95, 2.3), (7.95, 2.68), '#5fa8ff')
    [L.box(q, yy - .01, z_, q + .14, yy, z_ + .08, lin(['#7fd39a', '#7fd39a', '#ffb060', '#7fd39a', '#ff6a5a'][(i + j) % 5]), EM(3)) for i, q in enumerate([9.6 + .24 * k for k in range(8)]) for j, z_ in enumerate((1.7, 1.9, 2.1, 2.3, 2.5))]; [L.box(5.8 + .3 * i, yy - .01, 1.65, 6.0 + .3 * i, yy, 1.7 + .28 * s.r.random(), lin('#8fd0f0'), EM(2.2)) for i in range(9)]; [L.box(9.8 + .2 * i, yy - .01, 4.3, 9.92 + .2 * i, yy, 4.42, lin('#7fd39a'), EM(3)) for i in range(7)]
    for k, (x, y_, r) in enumerate(((6.35, -3.0, 14), (8.1, -3.25, 0), (9.85, -3.0, -14))):
        with place(s.env, x, y_, r):
            M.box(-.86, -.35, 0, .86, .45, .74, bl, R_MAT); M.box(-.9, -.48, .74, .9, .5, .80, P.anthracite, R_MAT); [ecran(s, a, a + .72, 1.0, 1.42, .22, c, kd) for a, c, kd in ((-.8, ('#2f6f9a', '#2f7f5a', '#2f6f9a')[k], k), (.08, ('#2f7f5a', '#2f6f9a', '#8a6a2a')[k], (k + 1) % 3))]; [M.box(a + .3, .2, .8, a + .42, .3, 1.0, noir, R_MAT) for a in (-.8, .08)]; M.box(-.35, -.35, .80, .35, -.17, .825, lin('#d5d8d6'), R_MAT); [M.cyl(-.75 + .1 * i, -.3, .80, .83, .03, (rouge, vert, jaune)[i % 3], R_MAT, n=10) for i in range(3)]
    siege(s, 6.15, -4.05, 194, lin('#2b3a4c')); siege(s, 8.1, -4.3, 180, lin('#2b3a4c'))
    poser(s, [(6.15, -4.05, 194, 'op', 'assis', dict(poste=1)), (8.1, -4.3, 180, 'op', 'assis', dict(fem=1, poste=1)), (9.4, -4.6, 160, 'op', 'montre', dict(haut='#d8dde0', bas='#33405a')), (-2.6, -6.7, 165, 'blouse', 'tablette'), (1.7, -6.4, 190, 'chef', 'discute', dict(haut='#2f5f86')), (2.7, -6.7, 120, 'blouse', 'debout', dict(fem=1)), (-6.6, -2.4, 175, 'blouse', 'montre', dict(fem=1)), (-6.0, -7.1, 80, 'ouvrier', 'marche', dict(haut='#e9ece9', bas='#e1e5e3', vest='#d9c21a'))])


# ------------------------------------------------------------------------------------------------ centrale solaire
def solaire(s):
    """en plein soleil : rangées de panneaux sur une pente douce, poste onduleurs, techniciens."""
    S, M, L, H, F = s.S, s.M, s.L, s.env.H, s.env.F; r = s.r; pz = lambda y: .125 * max(0, y); herbe = [lin(c) for c in ('#7f9a4f', '#87a255', '#778f49', '#8fa85e')]
    ys = [-14, -9, -7, -5, -3, -1, 1, 3, 5, 7.5, 10, 13, 17, 22, 28, 36, 46, 60, 75]
    for a, b in zip(ys, ys[1:]):
        x = -110.0
        while x < 110: w = 3 if abs(x) < 40 else 14; S.poly([(x, a, pz(a)), (x + w, a, pz(a)), (x + w, b, pz(b)), (x, b, pz(b))], herbe[r.randrange(4)], R_MAT2); x += w
    S.box(-14, -8.9, .0, 14, -6.2, .012, lin('#c2b496'), R_MAT2); S.box(5.0, -6.3, 0, 13, -1.0, .014, lin('#b9b4a8'), R_MAT2); ciel(s, 80, 24, '#dcebf4', '#4f93d2', e=1.35)
    [F.ellipsoid((-100 + 9.5 * k + r.random() * 4, 70 + 4 * r.random(), 8.6), 8, 4, 2.2 + 2.6 * r.random(), [P.vert1, P.vert2, P.vert3][k % 3], (.9, 0, 0), n=14, m=7, jit=.15, rnd=r) for k in range(22)]
    # rangées : tables inclinées vers la caméra, deux modules en hauteur
    ca, sa = math.cos(.56), math.sin(.56); cel, cel2, fil = lin('#12305e'), lin('#163a70'), lin('#7d93ad')
    for k, y0 in enumerate((-2.4, 3.4, 9.6, 16.4, 24.5, 34.5, 47.0)):
        zb = pz(y0 + .8) + .62; a0, a1 = (-12.9, 4.0) if k == 0 else (-20 - 6 * k, 22 + 6 * k); T = lambda u, v, h=0: (u, y0 + v * ca - h * sa, zb + v * sa + h * ca); n = int((a1 - a0) / 1.06)
        for i in range(n):
            u = a0 + 1.06 * i
            for j in range(2):
                v = 1.5 * j; S.poly([T(u, v), T(u + 1.03, v), T(u + 1.03, v + 1.47), T(u, v + 1.47)], lin('#c9d0d6'), INOX); c = cel if (i + j) % 2 else cel2; M.poly([T(u + .025, v + .025, .006), T(u + 1.005, v + .025, .006), T(u + 1.005, v + 1.445, .006), T(u + .025, v + 1.445, .006)], c, (.10, 0, 0))
                if k < 2: [M.poly([T(u + .025 + .163 * q - .003, v + .03, .009), T(u + .025 + .163 * q + .003, v + .03, .009), T(u + .025 + .163 * q + .003, v + 1.44, .009), T(u + .025 + .163 * q - .003, v + 1.44, .009)], fil, R_MAT) for q in range(1, 6)]; [M.poly([T(u + .03, v + .025 + .158 * q - .003, .009), T(u + 1.0, v + .025 + .158 * q - .003, .009), T(u + 1.0, v + .025 + .158 * q + .003, .009), T(u + .03, v + .025 + .158 * q + .003, .009)], fil, R_MAT) for q in range(1, 9)]
        e = a0 + n * 1.06 - .03; M.poly([T(a0, 0, -.045), T(e, 0, -.045), T(e, 0, .01), T(a0, 0, .01)], alu, INOX); M.poly([T(e, 0, -.045), T(e, 2.97, -.045), T(e, 2.97, .01), T(e, 0, .01)], alu, INOX)
        if k < 4:
            for i in range(0, n + 1, 4): u = min(a0 + 1.06 * i + .1, e - .1); [H.capsule((u, T(0, v)[1], pz(y0) - .1), (u, T(0, v)[1], T(0, v, -.06)[2]), .045, .045, alu, INOX, n=8) for v in (.45, 2.5)]; H.capsule(T(u, .1, -.08), T(u, 2.9, -.08), .035, .035, alu, INOX, n=8)
    # poste onduleurs : trois armoires, transformateur, clôture basse, chemin de câbles
    for i in range(3):
        a = 5.9 + 1.5 * i; M.box(a, -4.1, 0, a + 1.4, -2.9, .16, lin('#9a9890'), R_MAT); M.box(a + .05, -4.0, .16, a + 1.35, -3.0, 2.2, lin('#eceeec'), LAQ); M.box(a, -4.08, 2.2, a + 1.4, -2.95, 2.28, lin('#b9c0c4'), R_MAT); M.box(a + .69, -4.012, .2, a + .71, -4.0, 2.15, lin('#8d979c'), R_MAT); [M.box(a + .12, -4.016, .36 + .07 * j, a + .60, -4.0, .39 + .07 * j, lin('#6b757b'), R_MAT) for j in range(9)]; M.box(a + .82, -4.015, 1.35, a + 1.24, -4.0, 1.72, lin('#1a2630'), R_MAT); L.box(a + .86, -4.02, 1.39, a + 1.20, -4.014, 1.68, lin('#2f7f5a'), EM(1.5)); [L.box(a + .89 + .055 * j, -4.026, 1.42, a + .925 + .055 * j, -4.02, 1.45 + .18 * r.random(), lin('#e6f7ec'), EM(2)) for j in range(5)]
        [L.cyl(a + .88 + .12 * j, -4.02, 1.86, 1.90, .02, lin(('#7fd39a', '#7fd39a', '#ffb060')[j]), EM(5), n=8) for j in range(3)]; M.poly([(a + .22, -4.02, 1.55), (a + .50, -4.02, 1.55), (a + .36, -4.02, 1.80)], jaune, R_MAT); M.poly([(a + .345, -4.024, 1.58), (a + .385, -4.024, 1.58), (a + .37, -4.024, 1.74)], noir, R_MAT)
    M.box(10.7, -4.2, 0, 12.6, -2.6, .3, lin('#9a9890'), R_MAT); M.box(10.9, -4.0, .3, 12.4, -2.8, 1.75, lin('#5f7f72'), LAQ); [M.box(11.0 + .16 * i, -4.12, .5, 11.06 + .16 * i, -4.0, 1.6, lin('#50705f'), R_MAT) for i in range(9)]; [rev(s, 11.2 + .45 * i, -3.4, [(.07, 1.75), (.12, 1.85), (.07, 1.95), (.12, 2.05), (.07, 2.15), (.04, 2.35)], lin('#7a4634'), R_POLI, 14) for i in range(3)]
    [M.box(a, -4.62, 0, a + .9, -4.32, .04, lin('#8d8a83'), R_MAT) for a in [4.2 + .95 * i for i in range(7)]]
    [arbre(s, x, y, pz(y), h, 1.9) for x, y, h in ((-27, 21, 6.5), (27, 13, 6.0), (31, 20, 7), (19.5, 6, 5.0))]; [[M.poly([(x + a - .012, y + b, .0), (x + a + .012, y + b, .0), (x + a + r.uniform(-.10, .10), y + b + r.uniform(-.05, .05), h)], c, R_MAT2) for a, b, h, c in [(r.uniform(-.16, .16), r.uniform(-.1, .1), r.uniform(.08, .26), herbe[r.randrange(4)]) for _ in range(16)]] for x, y in [(r.uniform(-12, 4.6), r.uniform(-6.1, -2.6)) for _ in range(150)]]
    # mallette et rouleau de câble
    M.box(-1.5, -6.0, 0, -.95, -5.7, .34, rouge, LAQ); H.capsule((-1.35, -5.85, .40), (-1.1, -5.85, .40), .02, .02, noir, R_MAT, n=6); [H.capsule((-.3 + .24 * math.cos(a), -5.8 + .24 * math.sin(a), .05 + .05 * q), (-.3 + .24 * math.cos(a + .4), -5.8 + .24 * math.sin(a + .4), .05 + .05 * q), .028, .028, lin('#d9702a'), R_MAT, n=6) for q in range(3) for a in [.4 * i for i in range(16)]]
    poser(s, [(-2.5, -4.35, 165, 'ouvrier', 'outil', dict(vest='#e8641a')), (-3.7, -5.3, 110, 'chef', 'tablette', dict(fem=1, vest='#e8641a')), (7.7, -5.1, 170, 'ouvrier', 'pupitre', dict(haut='#2f5f86', vest='#d9c21a')), (3.6, -6.8, 80, 'ouvrier', 'marche', dict(haut='#2f5f86', vest='#d9c21a')), (-8.4, -5.6, 200, 'chef', 'montre', dict(haut='#94a3ad')), (-7.4, -5.9, 140, 'civil', 'debout', dict(fem=1, extras=['casque'], hat='#f2efe6', haut='#d6d0c4'))])


# ------------------------------------------------------------------------------------------------ puits
def puits(s):
    """plancher de forage au pied du mât, clé hydraulique et tige ; à droite tête de puits et chevalet de pompage dans la plaine."""
    S, M, L, H, F = s.S, s.M, s.L, s.env.H, s.env.F; r = s.r; ciel(s, 80, 22, '#e3e6e2', '#6fa3cc'); terre = lin('#b7a07a')
    for a, b in zip((-14, -6, 0, 6, 14, 26, 46), (-6, 0, 6, 14, 26, 46, 80)):
        x = -110.0
        while x < 110: w = 5; S.box(x, a, -.1, x + w, b, 0, [mix(terre, (0, 0, 0), .06 * r.random()), mix(lin('#8c9a58'), (0, 0, 0), .10 * r.random())][b > 14], R_MAT2); x += w
    [F.ellipsoid((-105 + 7.5 * k + r.random() * 4, 68 + 4 * r.random(), 0), 7, 3, 2.4 + 2.4 * r.random(), [P.vert1, P.vert2, P.vert3][k % 3], (.9, 0, 0), n=14, m=7, jit=.15, rnd=r) for k in range(29)]
    # plancher : caillebotis et tôle larmée, bord jaune
    x0, x1, y0, y1, zp = -11.4, 2.4, -6.6, -.6, .32; S.box(x0, y0, 0, x1, y1, zp - .02, lin('#4a5258'), R_MAT); x = x0
    while x < x1 - .05:
        y = y0
        while y < y1 - .05: S.box(x + .01, y + .01, zp - .02, min(x + 1.15, x1) - .01, min(y + 1.2, y1) - .01, zp, mix(lin('#7c868b'), (0, 0, 0), .10 * r.random()), (.38, .6, 0)); y += 1.2
        x += 1.15
    M.box(x0, y0 - .06, .02, x1, y0, zp, jaune, R_MAT); [M.box(x0 + .6 * i, y0 - .066, .02, x0 + .6 * i + .28, y0 - .06, zp, noir, R_MAT) for i in range(23)]; M.box(1.0, y0 - .8, 0, 2.0, y0 - .06, .16, lin('#6f797e'), INOX)
    # mât : quatre montants, treillis, table de rotation, entraînement supérieur, tige
    cx, cy = -3.0, -3.2; ro = lin('#c23f2c'); bn = lin('#e9ecec'); w0, w1, zt = 2.7, 1.35, 13.0; pt = lambda sx, sy, z: (cx + sx * (w0 + (w1 - w0) * (z - zp) / zt), cy + sy * (2.2 + (1.2 - 2.2) * (z - zp) / zt), z)
    zz = [zp, 2.9, 5.3, 7.6, 9.8, 13]
    for i in range(5):
        c = ro if i % 2 == 0 else bn; [H.capsule(pt(a, b, zz[i]), pt(a, b, zz[i + 1]), .13, .13, c, LAQ, n=12) for a in (-1, 1) for b in (-1, 1)]; [H.capsule(pt(-1, 1, zz[i]), pt(1, 1, zz[i + 1]), .05, .05, c, LAQ, n=8), H.capsule(pt(1, 1, zz[i]), pt(-1, 1, zz[i + 1]), .05, .05, c, LAQ, n=8)] if i else None; [H.capsule(pt(a, -1, zz[i]), pt(a, 1, zz[i + 1]), .05, .05, c, LAQ, n=8) for a in (-1, 1)]; [H.capsule(pt(a, 1, zz[i + 1]), pt(-a, 1, zz[i + 1]), .07, .07, c, LAQ, n=8) for a in (1,)]; [H.capsule(pt(a, -1, zz[i + 1]), pt(a, 1, zz[i + 1]), .07, .07, c, LAQ, n=8) for a in (-1, 1)]
    [M.box(pt(a, b, zp)[0] - .3, pt(a, b, zp)[1] - .3, zp, pt(a, b, zp)[0] + .3, pt(a, b, zp)[1] + .3, zp + .1, P.anthracite, R_MAT) for a in (-1, 1) for b in (-1, 1)]
    rev(s, cx, cy, [(.85, zp), (.85, zp + .12), (.62, zp + .14), (.62, zp + .22), (.25, zp + .22), (.2, zp + .3)], lin('#d9a02c'), LAQ); tube(s, (cx, cy, zp), (cx, cy, 4.35), .075, .075, lin('#8a8f92'), INOX, 18); [tube(s, (cx, cy, z), (cx, cy, z + .28), .115, .115, lin('#a3a8aa'), INOX, 18) for z in (1.45, 4.05)]
    M.box(cx - .42, cy - .35, 4.35, cx + .42, cy + .35, 5.2, lin('#2f6f9a'), LAQ); M.box(cx - .62, cy - .25, 4.55, cx - .42, cy + .25, 5.05, P.anthracite, R_MAT); M.box(cx + .42, cy - .25, 4.55, cx + .62, cy + .25, 5.05, P.anthracite, R_MAT); [H.capsule((cx + a, cy, 5.2), (cx + a, cy, 6.0), .045, .045, P.acier, R_METAL, n=8) for a in (-.25, .25)]; M.box(cx - .4, cy - .22, 6.0, cx + .4, cy + .22, 6.7, jaune, LAQ); [H.capsule((cx + a, cy, 6.7), (cx + a, cy, 13), .02, .02, noir, R_METAL, n=6) for a in (-.3, -.1, .1, .3)]
    # flexible de boue : de l'entraînement à la colonne montante fixée au montant arrière droit
    a, b = pt(1, 1, zp), pt(1, 1, 6.0); tube(s, (a[0] - .30, a[1] - .1, zp), (b[0] - .30, b[1] - .1, 6.0), .06, .06, alu, INOX, 14); [M.box(pt(1, 1, z)[0] - .38, pt(1, 1, z)[1] - .18, z, pt(1, 1, z)[0] + .05, pt(1, 1, z)[1] + .02, z + .09, P.anthracite, R_MAT) for z in (1.6, 3.4, 5.6)]
    flexible(s, [(cx + .60, cy, 4.8), (cx + .95, cy + .1, 4.35), (cx + 1.15, cy + .5, 3.9), (cx + 1.35, cy + 1.0, 4.4), (b[0] - .42, b[1] - .15, 5.7), (b[0] - .30, b[1] - .1, 6.0)], .07, noir)
    # clé hydraulique sur potence, mâchoires autour de la tige
    M.box(cx + .95, cy - .22, zp, cx + 1.35, cy + .22, 1.7, lin('#2f6f9a'), LAQ); M.box(cx + .22, cy - .30, 1.12, cx + 1.1, cy + .30, 1.42, jaune, LAQ); M.box(cx - .28, cy - .34, 1.05, cx + .30, cy - .12, 1.48, rouge, LAQ); M.box(cx - .28, cy + .12, 1.05, cx + .30, cy + .34, 1.48, rouge, LAQ); flexible(s, [(cx + 1.15, cy, 1.68), (cx + 1.22, cy + .15, 1.95), (cx + 1.42, cy + .4, 1.5), (cx + 1.5, cy + .7, zp + .04), (cx + 1.5, cy + 2.4, zp + .04)], .03, noir, zp + .03)
    # tiges gerbées, cabine du foreur
    [tube(s, (-9.2 + .26 * i + .05 * (j % 2), -1.4 + .3 * j, zp), (-8.9 + .24 * i, -1.1 + .24 * j, 9), .075, .075, lin('#7e858a'), INOX, 12) for i in range(8) for j in range(3)]; M.box(-9.6, -1.75, zp, -6.9, -.55, zp + .12, P.bois, R_MAT); H.capsule((-9.6, -1.75, 4.9), (-6.9, -1.75, 4.9), .06, .06, jaune, R_MAT, n=8); [H.capsule((q, -1.75, zp), (q, -1.75, 4.9), .06, .06, jaune, R_MAT, n=8) for q in (-9.6, -6.9)]
    kx, ky = -10.4, -4.9; M.box(kx - .9, ky - .7, zp, kx + 1.2, ky + 1.5, zp + .75, lin('#e3e6e4'), LAQ); [M.box(kx + a, ky + b, zp + .75, kx + a + .08, ky + b + .08, 2.75, lin('#e3e6e4'), LAQ) for a in (-.9, 1.12) for b in (-.7, 1.42)]; M.box(kx - 1.0, ky - .85, 2.75, kx + 1.35, ky + 1.6, 2.92, lin('#e3e6e4'), LAQ); M.box(kx + .75, ky - .5, zp, kx + 1.1, ky + 1.35, zp + .92, P.anthracite, R_MAT); M.box(kx + .41, ky + 1.06, zp, kx + .49, ky + 1.12, 1.5, P.anthracite, R_MAT); ecran(s, kx + .1, kx + .8, 1.35, 1.8, ky + 1.0, '#2f6f9a', 1); s.points.append((kx + .2, ky - .3, 2.6, 60, (1, .95, .88), .2))
    garde(s, ((-7.6, y1), (x1, y1), (x1, -3.8)), zp); garde(s, ((x1, y0), (x1, -5.4)), zp)
    # tête de puits : arbre de Noël à vannes, sur sa dalle
    a, b = 5.6, -4.3; M.box(a - 1.5, b - 1.2, 0, a + 1.5, b + 1.2, .14, lin('#b4b3ac'), R_MAT); g = lin('#3f7f5a'); rev(s, a, b, [(.34, .14), (.34, .5), (.46, .5), (.46, .62), (.26, .64), (.26, 1.0), (.42, 1.0), (.42, 1.1), (.22, 1.12), (.22, 1.55), (.36, 1.55), (.36, 1.64), (.2, 1.66), (.2, 2.1), (.33, 2.1), (.33, 2.2), (.16, 2.22), (.16, 2.55), (.24, 2.55), (.24, 2.66)], g, LAQ, 28)
    M.box(a - .3, b - .3, 1.18, a + .3, b + .3, 1.5, g, LAQ); M.box(a - .28, b - .28, 1.72, a + .28, b + .28, 2.02, g, LAQ); [volant(s, a, b - .52, z, .26, rouge) for z in (1.34, 1.87)]; [H.capsule((a, b - .52, z), (a, b - .28, z), .035, .035, P.acier, R_METAL, n=8) for z in (1.34, 1.87)]
    for q in (-1, 1): tube(s, (a, b, 1.87), (a + q * .95, b, 1.87), .11, .11, g, LAQ, 18); tube(s, (a + q * .42, b, 1.87), (a + q * .50, b, 1.87), .2, .2, g, LAQ, 20); M.box(a + q * .72 - .16, b - .17, 1.70, a + q * .72 + .16, b + .17, 2.04, g, LAQ); volant(s, a + q * .72, b - .42, 1.87, .2, rouge); H.capsule((a + q * .72, b - .42, 1.87), (a + q * .72, b - .15, 1.87), .03, .03, P.acier, R_METAL, n=8)
    ligne(s, [(a + .95, b, 1.87), (a + 1.7, b, 1.87), (a + 1.7, b, .45), (a + 1.7, 2.4, .45), (12.5, 2.4, .45)], .10, alu); ligne(s, [(a - .95, b, 1.87), (a - 1.25, b, 1.87), (a - 1.25, b, .3)], .10, alu); rev(s, a, b, [(.02, 2.66), (.02, 2.8)], P.acier, R_METAL, 10); H.ellipsoid((a, b - .02, 2.86), .13, .05, .13, bn, R_MAT, n=20, m=8)
    # chevalet de pompage
    px, py = 9.4, 5.2; vt = lin('#2f6f5a'); M.box(px - 4.2, py - .9, 0, px + 3.4, py + .9, .3, lin('#b4b3ac'), R_MAT); [H.capsule((px + q, py + d, .3), (px, py + d * .35, 4.4), .11, .09, vt, LAQ, n=10) for q in (-1.0, 1.1) for d in (-.75, .75)]; [H.capsule((px - .72, py + d * .62, 1.6), (px + .78, py + d * .62, 1.6), .06, .06, vt, LAQ, n=8) for d in (-1, 1)]
    t = .16; ca, sa = math.cos(t), math.sin(t); R = lambda u, w: (px + u * ca - w * sa, 4.55 + u * sa + w * ca); 
    def lame(poly, d, c): M.poly([(x_, py - d, z_) for x_, z_ in poly], c, LAQ); M.poly([(x_, py + d, z_) for x_, z_ in poly][::-1], c, LAQ); [M.poly([(p[0], py - d, p[1]), (p[0], py + d, p[1]), (q[0], py + d, q[1]), (q[0], py - d, q[1])], c, LAQ) for p, q in zip(poly, poly[1:] + poly[:1])]
    lame([R(-3.4, -.2), R(3.0, -.2), R(3.0, .22), R(-3.4, .22)], .16, vt); lame([R(-3.4, -1.15)] + [R(-3.4 - .62 * math.sin(math.pi * i / 10), -1.15 + 2.1 * i / 10) for i in range(11)] + [R(-3.2, .95), R(-3.1, -1.0)], .2, jaune); hx = R(-4.0, 0)[0]
    [H.capsule((hx, py + d, R(-4.0, -.2)[1]), (hx, py + d, 1.75), .018, .018, noir, R_METAL, n=6) for d in (-.08, .08)]; M.box(hx - .12, py - .2, 1.65, hx + .12, py + .2, 1.78, alu, INOX); H.capsule((hx, py, .9), (hx, py, 1.7), .035, .035, alu, INOX, n=8); rev(s, hx, py, [(.24, 0), (.24, .45), (.3, .45), (.3, .55), (.14, .6), (.14, .95), (.2, .95), (.2, 1.02)], g, LAQ, 20)
    M.box(px + 1.6, py - .5, .3, px + 3.0, py + .5, 1.5, vt, LAQ); kc = (px + 2.3, 1.35); [lame([(kc[0] + 1.35 * math.cos(q + .5), kc[1] + 1.35 * math.sin(q + .5)), (kc[0] + 1.35 * math.cos(q - .5), kc[1] + 1.35 * math.sin(q - .5)), (kc[0] + .3 * math.cos(q - 1.2), kc[1] + .3 * math.sin(q - 1.2)), (kc[0] + .3 * math.cos(q + 1.2), kc[1] + .3 * math.sin(q + 1.2))], .62, rouge) for q in (-.6,)]; e = R(2.9, -.1); [H.capsule((e[0], py + d, e[1]), (kc[0] - .5, py + d, kc[1] + .35), .06, .06, vt, LAQ, n=8) for d in (-.66, .66)]; H.capsule((e[0], py - .66, e[1]), (e[0], py + .66, e[1]), .07, .07, vt, LAQ, n=8)
    [(tube(s, (q, 12, 0), (q, 12, 3.4), 1.6, 1.6, lin('#dfe3e2')), tube(s, (q, 12, 3.4), (q, 12, 3.8), 1.6, .3, lin('#c9cfd0'))) for q in (18.5, 22.3)]; garde(s, ((3.6, -1.6), (7.9, -1.6)), 0, 1.0)
    [tube(s, (3.2 + .22 * i, -7.4, .14 + .19 * j), (3.2 + .22 * i, -4.6, .14 + .19 * j), .085, .085, lin('#8a8f92'), INOX, 14) for j in range(1) for i in ()]
    poser(s, [(-4.05, -3.9, 110, 'ouvrier', 'outil', dict(z=zp, haut='#c0392b', vest='#e8641a')), (-1.4, -4.9, 215, 'ouvrier', 'outil', dict(z=zp, haut='#c0392b', vest='#e8641a')), (-6.4, -5.7, 110, 'chef', 'tablette', dict(z=zp)), (-9.98, -4.55, 90, 'chef', 'pupitre', dict(z=zp, haut='#d8dde0')), (5.0, -5.75, 170, 'ouvrier', 'pupitre', dict(haut='#2f5f86', vest='#d9c21a')), (6.7, -6.3, 215, 'chef', 'discute', dict(fem=1)), (1.7, -7.8, 280, 'ouvrier', 'marche', dict(haut='#c0392b'))])


# ------------------------------------------------------------------------------------------------ affinerie d'or
OR = lin('#e8ae3a'); R_OR = (.24, 1.0, 0)


def lingot(s, x, y, z, l=.30, w=.13, h=.085, r=0, c=OR, m=R_OR, mb=None):
    with place(s.env, x, y, r, z): f = lambda k, zz: [(-l / 2 * k, -w / 2 * k, zz), (l / 2 * k, -w / 2 * k, zz), (l / 2 * k, w / 2 * k, zz), (-l / 2 * k, w / 2 * k, zz)]; (mb or s.M).loft([f(1, 0), f(.84, h)], c, m)


def pile_or(s, x, y, z, nx, ny, nz):
    for k in range(nz):
        for i in range(nx):
            for j in range(ny - (k % 2 and ny > 1)): lingot(s, x + i * .33, y + (j + .5 * (k % 2 and ny > 1)) * .15, z + k * .088, r=s.r.uniform(-1.5, 1.5))


def affinerie(s):
    """four basculant et coulée d'or dans les lingotières, banc de pesée, chambre forte ouverte."""
    S, M, L, H = s.S, s.M, s.L, s.env.H; mur = lin('#cfccc3'); sol(s, lin('#8f9698'), 2.4, .16); coffre(s, mur, plafond='#b9b7b0', baie=((6.4, 10.2, .25, 3.75),)); charpente(s, lin('#6d7880'), 4.0, 8, sauf=(8.0,)); M.box(X0, -.05, 0, 5.2, 0, 1.5, lin('#4a5a66'), R_MAT); M.box(X0, -.06, 1.5, 5.2, 0, 1.58, OR, R_OR); M.box(X0, -7.4, 0, X1, -7.31, .004, jaune, R_MAT)
    for k in range(4): q = X0 + .6 + 4.0 * k; L.box(q + .3, -.07, 4.6, q + 2.5, -.05, 5.8, lin('#dcebf6'), EM(2.2)); [M.box(q + .3 + .275 * j - .03, -.14, 4.55, q + .3 + .275 * j + .03, -.06, 5.85, P.anthracite, R_METAL) for j in range(9)]; M.box(q + .2, -.12, 4.5, q + 2.6, -.05, 4.58, P.anthracite, R_METAL)
    # four à induction basculant sous sa hotte
    fx, fy, fz = -6.0, -3.6, 1.75; M.box(fx - 1.7, fy - 1.1, 0, fx + 1.5, fy + 1.1, .22, lin('#5c666c'), R_MAT); [M.box(fx - .25, fy + d - .14, .22, fx + .45, fy + d + .14, 1.75, lin('#2f5f86'), LAQ) for d in (-1.0, 1.0)]; ax = Vector((.80, 0, .60)); c0 = Vector((fx, fy, fz)); [tube(s, (fx + .1, fy + d * .86, fz - .05), (fx + .1, fy + d * 1.22, fz - .05), .2, .2, P.acier, R_METAL, 20) for d in (-1, 1)]
    tube(s, c0 - ax * .85, c0 + ax * .62, .80, .80, lin('#7a4634')); [tube(s, c0 + ax * k, c0 + ax * (k + .13), .86, .86, lin('#8d979c'), INOX) for k in (-.85, -.35, .15, .55)]; tube(s, c0 + ax * .60, c0 + ax * .70, .80, .72, lin('#d8d2c4'), R_MAT); tube(s, c0 + ax * .70, c0 + ax * .712, .56, .56, lin('#ffb13a'), EM(10), 30, L)
    bec = c0 + ax * .70 + Vector((.60, 0, -.80)) * .62; tube(s, bec - Vector((.3, 0, -.05)), bec + Vector((.22, 0, -.03)), .17, .12, lin('#d8d2c4'), R_MAT, 16); tube(s, bec - Vector((.32, 0, -.12)), bec + Vector((.23, 0, .05)), .10, .07, lin('#ffc04a'), EM(12), 14, L); jx = bec.x + .27
    zt = .86; Q = [(jx - .06, fy, bec.z + .06), (jx + .05, fy, bec.z - .05), (jx + .09, fy, bec.z - .28), (jx + .10, fy, zt + .10)]; [L.capsule(p, q, .05, .042, lin('#ffb93f'), EM(13), n=12) for p, q in zip(Q, Q[1:])]; s.points += [(jx + .3, fy - .6, 1.5, 130, (1, .58, .2), .25), (fx + .9, fy - .3, 2.9, 90, (1, .6, .22), .3)]
    for _ in range(26): a = s.r.uniform(.2, 2.9); d = s.r.uniform(.1, .5); H.ellipsoid((jx + .1 + d * math.cos(a), fy - .15 * s.r.random(), zt + .16 + d * math.sin(a) * .7), .009, .009, .009, lin('#ffc860'), EM(16), n=6, m=4)
    M.loft([[(fx - 1.6, fy - 1.3, 4.0), (fx + 2.3, fy - 1.3, 4.0), (fx + 2.3, fy + 1.3, 4.0), (fx - 1.6, fy + 1.3, 4.0)], [(fx - .2, fy - .4, 5.0), (fx + .7, fy - .4, 5.0), (fx + .7, fy + .4, 5.0), (fx - .2, fy + .4, 5.0)]], alu, INOX); M.box(fx - 1.65, fy - 1.35, 3.85, fx + 2.35, fy + 1.35, 4.02, alu, INOX); tube(s, (fx + .25, fy, 5.0), (fx + .25, fy, HT), .36, .36, alu, INOX, 28); [H.capsule((q, fy - 1.25, 4.0), (q, fy - 1.25, HT), .015, .015, P.acier, R_METAL, n=6) for q in (fx - 1.5, fx + 2.2)]
    # ligne de lingotières : de l'or liquide à l'or froid
    tx0, tx1 = jx - .35, 1.35; M.box(tx0, fy - .42, zt - .16, tx1, fy + .42, zt - .06, P.anthracite, R_MAT); [M.box(tx0, fy + d - .03, zt - .24, tx1, fy + d + .03, zt - .02, jaune, R_MAT) for d in (-.45, .45)]; [M.box(q, fy + d - .05, 0, q + .1, fy + d + .05, zt - .2, P.acier, R_METAL) for q in (tx0 + .1, (tx0 + tx1) / 2, tx1 - .2) for d in (-.38, .38)]; nl = 9
    for i in range(nl):
        x = jx + .1 + i * (tx1 - .35 - jx - .1) / (nl - 1); M.box(x - .20, fy - .36, zt - .06, x + .20, fy + .36, zt + .06, lin('#3a3f44'), (.6, .3, 0)); t = i / 4
        if t < 1: L.box(x - .145, fy - .30, zt + .055, x + .145, fy + .30, zt + .066, mix(lin('#ffc64a'), lin('#c8401a'), t), EM(9 * (1 - t) + .6))
        else: lingot(s, x, fy, zt + .02, .56, .27, .10, 90)
    # chariot de lingots, au premier plan
    with place(s.env, .2, -5.9, 6): M.box(-.8, -.4, .38, .8, .4, .44, P.acier, R_METAL); [M.cyl(a, b, 0, .16, .08, noir, R_MAT, n=14) for a in (-.65, .65) for b in (-.3, .3)]; [M.box(a - .03, b - .03, .14, a + .03, b + .03, .38, P.acier, R_METAL) for a in (-.7, .7) for b in (-.33, .33)]; H.capsule((.8, -.33, .44), (.98, -.33, 1.0), .02, .02, P.acier, R_METAL, n=8); H.capsule((.8, .33, .44), (.98, .33, 1.0), .02, .02, P.acier, R_METAL, n=8); H.capsule((.98, -.33, 1.0), (.98, .33, 1.0), .02, .02, P.acier, R_METAL, n=8); pile_or(s, -.5, -.22, .44, 4, 4, 3)
    # banc de pesée : balance sous cage de verre, écran, poinçon
    bx, by = 4.0, -4.4; M.box(bx - 1.5, by - .42, .86, bx + 1.5, by + .42, .94, lin('#e9e9e4'), LAQ); [M.box(bx + a, by + b, 0, bx + a + .08, by + b + .08, .86, P.acier, R_METAL) for a in (-1.42, 1.34) for b in (-.36, .28)]; M.box(bx - 1.3, by - .3, .25, bx + 1.3, by + .3, .30, P.acier, R_METAL)
    M.box(bx - .5, by - .26, .94, bx + .3, by + .26, 1.06, lin('#d5d8d6'), LAQ); L.box(bx - .42, by - .268, .97, bx - .12, by - .26, 1.04, lin('#8fe0b0'), EM(2.4)); M.cyl(bx - .1, by, 1.06, 1.10, .2, alu, INOX, n=28); lingot(s, bx - .1, by, 1.10); s.G.box(bx - .5, by - .26, 1.06, bx + .3, by - .25, 1.6, (1, 1, 1), R_POLI); [M.box(bx + a, by + b, 1.06, bx + a + .02, by + b + .02, 1.6, alu, INOX) for a in (-.5, .28) for b in (-.26, .24)]; M.box(bx - .5, by - .26, 1.6, bx + .3, by + .26, 1.62, alu, INOX)
    ecran(s, bx + .55, bx + 1.15, 1.12, 1.5, by + .15, '#2f6f9a', 0); M.box(bx + .8, by + .12, .94, bx + .9, by + .2, 1.1, noir, R_MAT); [lingot(s, bx - 1.2 + .34 * i, by - .12 + .16 * j, .94) for i in range(2) for j in range(2)]
    # bacs d'électrolyse contre le mur du fond
    for i in range(4): a = -3.6 + 1.9 * i; M.box(a, -1.35, .3, a + 1.6, -.45, 1.15, lin('#dfe3e2'), LAQ); S.box(a + .08, -1.27, 1.06, a + 1.52, -.53, 1.10, lin('#3f9a8a'), (.05, 0, 0)); [M.box(a + .2 + .2 * j, -1.33, 1.0, a + .24 + .2 * j, -.47, 1.24, [OR, lin('#9aa1a4')][j % 2], R_OR if j % 2 == 0 else R_METAL) for j in range(7)]; [M.box(a + q, -1.2, 0, a + q + .1, -.6, .3, P.acier, R_METAL) for q in (.15, 1.35)]; H.capsule((a + .1, -.95, 1.27), (a + 1.5, -.95, 1.27), .025, .025, lin('#b06a3a'), R_METAL, n=8)
    ligne(s, [(-3.9, -.3, 2.4), (4.4, -.3, 2.4)], .07, lin('#3f9a8a')); [ligne(s, [(-2.8 + 1.9 * i, -.3, 2.4), (-2.8 + 1.9 * i, -.6, 1.25)], .04, lin('#3f9a8a'), n=10) for i in range(4)]
    # chambre forte : paroi d'acier, ouverture ronde, rayonnages de lingots, porte ronde ouverte
    vx, vz, vr = 8.3, 1.95, 1.55; ac = lin('#9aa4aa'); n = 48; ex = [(vx + vr * math.cos(6.2832 * i / n), vz + vr * math.sin(6.2832 * i / n)) for i in range(n)]
    def bord(x_, z_): dx, dz = x_ - vx, z_ - vz; k = min(((3.0 if dx > 0 else 2.95) / abs(dx)) if abs(dx) > 1e-6 else 99, ((2.35 if dz > 0 else 1.95) / abs(dz)) if abs(dz) > 1e-6 else 99); return vx + dx * k, vz + dz * k
    for i in range(n): p, q = ex[i], ex[(i + 1) % n]; P_, Q_ = bord(*p), bord(*q); M.poly([(P_[0], -.55, P_[1]), (p[0], -.55, p[1]), (q[0], -.55, q[1]), (Q_[0], -.55, Q_[1])][::-1], ac, (.36, .7, 0)); M.poly([(p[0], -.55, p[1]), (p[0], .0, p[1]), (q[0], 0, q[1]), (q[0], -.55, q[1])], alu, INOX)
    M.box(vx - 2.95, -.55, 4.3, vx + 3.0, 0, 4.42, lin('#5c666c'), R_MAT); [H.ellipsoid((vx + 1.75 * math.cos(6.2832 * i / 24), -.56, vz + 1.75 * math.sin(6.2832 * i / 24)), .05, .03, .05, P.acier, R_METAL, n=10, m=6) for i in range(24)]
    s.trou = (vx, vz, vr); S.box(vx - 2.2, 2.6, 0, vx + 2.2, 2.7, 4.2, lin('#7d868b'), R_MAT); [S.box(vx + a, .1, 0, vx + a + .1, 2.7, 4.2, lin('#7d868b'), R_MAT) for a in (-2.2, 2.1)]; S.box(vx - 2.2, .1, .25, vx + 2.2, 2.7, .32, lin('#6d7478'), R_MAT); L.box(vx - 1.6, .6, 3.75, vx + 1.6, 1.0, 3.8, lin('#fff0d0'), EM(14)); s.points.append((vx, 1.0, 3.2, 120, (1, .88, .66), .3))
    for k in range(5): z = .55 + .56 * k; M.box(vx - 2.0, 1.9, z, vx + 2.0, 2.55, z + .04, P.acier, R_METAL); pile_or(s, vx - 1.8, 1.99, z + .04, 12, 3, 3 if k % 2 == 0 else 2)
    dr = 1.0; dx, dy = vx + vr + .1 + .55, -1.75; nrm = Vector((-math.cos(.42), -math.sin(.42), 0)); cd = Vector((dx + .35, dy, vz)); tube(s, cd - nrm * .22, cd + nrm * .10, vr * .98, vr * .98, ac, (.3, .8, 0), 48); tube(s, cd + nrm * .10, cd + nrm * .24, vr * .86, vr * .86, alu, INOX, 48); tube(s, cd + nrm * .24, cd + nrm * .30, .45, .45, lin('#5c666c'), INOX, 30); tg = Vector((-nrm.y, nrm.x, 0))
    [tube(s, cd + (tg * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * vr * .8, cd + (tg * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * vr * 1.10, .06, .06, alu, INOX, 14) for a in [6.2832 * i / 12 for i in range(12)]]; f = lambda a, k: tuple(cd + nrm * .42 + (tg * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * k); [H.capsule(f(.3927 * i, .42), f(.3927 * (i + 1), .42), .035, .035, OR, R_OR, n=8) for i in range(16)]; [H.capsule(f(1.0472 * i, .42), f(1.0472 * i, 0), .025, .025, OR, R_OR, n=8) for i in range(6)]
    M.box(vx - 1.35, -.10, 4.62, vx + 1.35, -.02, 5.32, lin('#f1efe8'), R_MAT); texte(s, 'COFFRE', vx, -.11, 4.79, .36, lin('#2f3d48')); [(M.cyl(q, -1.2, HT - .75, HT - .42, .05, P.blanc, R_MAT, n=10), H.ellipsoid((q, -1.2, HT - .8), .16, .16, .14, P.blanc, R_MAT, n=16, m=8), H.ellipsoid((q, -1.3, HT - .84), .08, .08, .08, noir, R_POLI, n=12, m=8)) for q in (2.0, -10.0)]
    # armoire d'outils à gauche
    M.box(-11.7, -1.0, 0, -9.4, -.4, 2.1, lin('#2f5f86'), LAQ); [M.box(-11.7 + 1.15 * i + .03, -1.02, .1, -11.7 + 1.15 * (i + 1) - .03, -1.0, 2.05, lin('#376c97'), LAQ) for i in range(2)]; [rev(s, -9.6 + .6 * i, -5.0 + .5 * i, [(.20, 0), (.27, .1), (.30, .62), (.32, .64), (.32, .68), (.25, .68), (.22, .6)], lin('#8a5a44'), R_MAT, 24) for i in range(2)]
    # perche du fondeur
    H.capsule((-3.35, -5.25, 1.18), (-4.45, -3.95, 1.05), .02, .02, P.acier, R_METAL, n=8)
    poser(s, [(-3.2, -5.45, 215, 'fondeur', 'outil'), (-8.3, -4.4, 115, 'fondeur', 'pupitre', dict(masque=False, extras=['blouse', 'casque'], hat='#e8c21a', coat='#c3c9cd')), (-1.0, -5.1, 180, 'ouvrier', 'pupitre', dict(haut='#4a5a66', extras=['tablier', 'casque'], hat='#e8c21a')), (3.6, -5.15, 180, 'labo', 'pupitre', dict(fem=1)), (5.0, -5.3, 160, 'labo', 'tablette'), (7.0, -1.9, 10, 'garde', 'debout'), (2.0, -6.0, 275, 'ouvrier', 'pupitre', dict(haut='#4a5a66', extras=['casque'], hat='#e8c21a'))])


# ------------------------------------------------------------------------------------------------ chantier naval
def naval(s):
    """coque d'acier en cale, étrave à gauche ; arrière encore en membrures ; soudeurs, échafaudage, pont roulant qui apporte une tôle."""
    S, M, L, H = s.S, s.M, s.L, s.env.H; r = s.r; mur = lin('#c9d2d6'); sol(s, lin('#9d9b94'), 3, .4, .14); coffre(s, mur, plafond='#b7bec2'); charpente(s, lin('#4f6f88')); [M.box(X0, a, 0, X1, a + .09, .004, jaune, R_MAT) for a in (-6.55, -1.0)]
    [M.box(X0, -.03 - .014 * (k % 2), .9 + .3 * k, X1, 0, .9 + .3 * k + .27, mix(mur, (0, 0, 0), .06 * (k % 2)), R_MAT) for k in range(19)]; M.box(X0, -.06, 0, X1, 0, .9, lin('#8d8a83'), R_MAT); [(L.box(q + .4, -.09, 4.5, q + 2.6, -.07, 6.0, lin('#dcebf6'), EM(2.3)), [M.box(q + .4 + .55 * j - .02, -.12, 4.5, q + .4 + .55 * j + .02, -.07, 6.0, P.anthracite, R_METAL) for j in range(5)]) for q in [X0 + 3 * k for k in range(8)]]
    # coque : sections du bord d'étrave (gauche) au tableau arrière (droite)
    yc, xa, xb = -3.3, -9.6, 6.9; Lg = xb - xa; gris, ap, ap2 = lin('#6f8796'), lin('#8f3a2c'), lin('#7d3226')
    def sec(x):   # demi-largeur, quille, pont
        t = (x - xa) / Lg; w = 2.05 * min(1, max(0, t) ** .55 * 1.35) * (1 - .10 * max(0, t - .75) / .25); zk = .95 + 1.9 * max(0, 1 - t / .20) ** 2.2; zd = 4.05 + .85 * max(0, 1 - t / .55) ** 1.8; return w, zk, zd
    def pt(x, v, c=1): w, zk, zd = sec(x); t = (x - xa) / Lg; f = .55 + .9 * max(0, 1 - t / .4); return (x - .55 * max(0, 1 - t / .18) * v, yc - c * max(.02, w * math.sin(v * math.pi / 2) ** (.5 * f * 1.25)), zk + (zd - zk) * (1 - math.cos(v * math.pi / 2)) ** (.9 / f if f > 1 else .9))
    nx, nv, xf = 44, 16, 2.4
    for c in (1, -1):
        for i in range(nx):
            a, b = xa + (xf - xa) * i / nx, xa + (xf - xa) * (i + 1) / nx
            for j in range(nv):
                q = [pt(a, j / nv, c), pt(b, j / nv, c), pt(b, (j + 1) / nv, c), pt(a, (j + 1) / nv, c)]; pl = random.Random((i // 6) * 31 + (j // 4) * 7).random()
                for bas in (True, False):   # maille coupée exactement à la ligne de flottaison
                    f = coupe(q, 2.35, bas)
                    if len(f) > 2: H.poly(f if c > 0 else f[::-1], mix(ap if pl < .5 else ap2, (0, 0, 0), .08 * pl) if bas else mix(gris, (0, 0, 0), .16 * pl), (.42, .1, 0))
    for i in range(nx): a, b = xa + (xf - xa) * i / nx, xa + (xf - xa) * (i + 1) / nx; S.poly([pt(a, 1), pt(b, 1), pt(b, 1, -1), pt(a, 1, -1)], lin('#7d8d96'), R_MAT)
    for i in range(6, nx, 6): x = xa + (xf - xa) * i / nx; P_ = [pt(x, j / 14) for j in range(15)]; [H.capsule((p[0], p[1] - .008, p[2]), (q[0], q[1] - .008, q[2]), .014, .014, lin('#59666d'), R_METAL, n=6) for p, q in zip(P_, P_[1:])]
    for v in (.55, .80): P_ = [pt(xa + .1 + (xf - xa - .1) * i / 40, v) for i in range(41)]; [H.capsule((p[0], p[1] - .008, p[2]), (q[0], q[1] - .008, q[2]), .012, .012, lin('#59666d'), R_METAL, n=6) for p, q in zip(P_, P_[1:])]
    P_ = [pt(xa + (xf - xa) * i / 40, 1) for i in range(41)]; [H.capsule(p, q, .05, .05, lin('#e6e9ea'), LAQ, n=8) for p, q in zip(P_, P_[1:])]
    # arrière en membrures : couples, serres, barrots, quille ; quelques tôles déjà posées en bas
    ac = lin('#a8683f'); xs = [xf + .02 + .56 * i for i in range(9)]
    for x in xs:
        for c in (1, -1): P_ = [pt(x, j / 12, c) for j in range(13)]; [H.capsule(p, q, .055, .055, ac, (.55, .5, 0), n=8) for p, q in zip(P_, P_[1:])]
        p, q = pt(x, 1), pt(x, 1, -1); M.box(x - .04, p[1], p[2] - .12, x + .04, q[1], p[2], ac, (.55, .5, 0))
    for v in (.35, .6, .8, 1): [[H.capsule(pt(a, v, c), pt(b, v, c), .035, .035, ac, (.55, .5, 0), n=7) for a, b in zip(xs, xs[1:])] for c in (1, -1)]
    M.box(xf, yc - .1, .82, xs[-1], yc + .1, 1.02, ac, (.55, .5, 0)); [H.poly([pt(a, j / 16, 1), pt(b, j / 16, 1), pt(b, (j + 1) / 16, 1), pt(a, (j + 1) / 16, 1)], mix(lin('#8a9298'), (0, 0, 0), .06 * i), (.42, .5, 0)) for i, (a, b) in enumerate(zip(xs[:5], xs[1:6])) for j in range(8 if i < 3 else 5)]; M.box(xs[0], yc - 1.5, 1.6, xs[-1], yc + 1.5, 1.66, lin('#7d8d96'), R_MAT)
    # tins et épontilles
    for x in (-6.4, -4.2, -2.0, .2, 2.4, 4.6, 6.4): M.box(x - .22, yc - .55, 0, x + .22, yc + .55, .5, P.bois, R_MAT); M.box(x - .2, yc - .35, .5, x + .2, yc + .35, .95 if x > -6 else 1.05, P.chene, R_MAT)
    for x in (-5.2, -2.4, .6, 3.8): p = pt(x, .50); H.capsule((x, p[1] - .35, .08), (x, p[1] + .06, p[2]), .07, .06, jaune, R_MAT, n=10); M.box(x - .25, p[1] - .6, 0, x + .25, p[1] - .1, .08, P.bois, R_MAT)
    # échafaudage devant les membrures, échelle
    e0, e1, ey0, ey1, ez = 2.7, 6.3, -6.35, -5.55, 1.75; [H.capsule((x, y, 0), (x, y, 2.85 if y == ey0 else 1.75), .03, .03, lin('#c9ced2'), INOX, n=8) for x in (e0, (e0 + e1) / 2, e1) for y in (ey0, ey1)]; M.box(e0 - .1, ey0 - .05, ez - .06, e1 + .1, ey1 + .05, ez, P.chene, R_MAT); [H.capsule((e0, ey0, ez + h), (e1, ey0, ez + h), .024, .024, jaune, R_MAT, n=8) for h in (.55, 1.05)]; [H.capsule((e0, y, .15), ((e0 + e1) / 2, y, ez - .1), .02, .02, lin('#c9ced2'), INOX, n=6) for y in (ey0,)]; [H.capsule((e1 + .25, y, 0), (e1 + .1, y, ez + .9), .025, .025, alu, INOX, n=8) for y in (-6.2, -5.8)]; [H.capsule((e1 + .25 - .15 * k / 9, -6.2, .28 * k + .2), (e1 + .25 - .15 * k / 9, -5.8, .28 * k + .2), .018, .018, alu, INOX, n=6) for k in range(9)]
    # pont roulant et tôle suspendue
    xc = pont(s, 7.6, -3.2, 4.35); M.box(xc - 1.15, -3.24, 2.55, xc + 1.15, -3.16, 3.55, lin('#7f8a90'), (.4, .6, 0)); [H.capsule((xc + d, -3.2, 3.55), (xc, -3.2, 4.12), .015, .015, P.acier, R_METAL, n=6) for d in (-.9, .9)]; [M.box(xc + d - .08, -3.28, 3.45, xc + d + .08, -3.12, 3.65, rouge, R_MAT) for d in (-.9, .9)]
    # tôles, profilés, bouteilles, poste à souder
    [M.box(8.2 + .05 * (i % 2), -2.4 + .04 * (i % 3), .12 + .07 * i, 11.4, -.7, .17 + .07 * i, mix(lin('#8a9298'), ac, .25 * (i % 3)), (.45, .5, 0)) for i in range(8)]; [M.box(q, -2.4, 0, q + .15, -.7, .12, P.bois, R_MAT) for q in (8.6, 10.8)]; [H.capsule((-11.6, -1.7 + .18 * i, .15 + .001 * i), (-8.6, -1.7 + .18 * i, .15), .07, .07, ac, (.5, .6, 0), n=10) for i in range(5)]
    for x, c in ((-9.1, lin('#2f5f86')), (-8.8, rouge)): tube(s, (x, -6.0, .1), (x, -6.0, 1.35), .12, .12, c, LAQ, 20); H.ellipsoid((x, -6.0, 1.35), .12, .12, .12, c, LAQ, n=18, m=8); tube(s, (x, -6.0, 1.45), (x, -6.0, 1.58), .035, .035, P.laiton, R_METAL, 12)
    M.box(-9.3, -6.15, .02, -8.6, -5.85, .10, P.anthracite, R_MAT); M.box(-1.6, -6.3, .15, -.9, -5.8, .85, rouge, LAQ); M.box(-1.55, -6.32, .5, -.95, -6.3, .78, P.anthracite, R_MAT); L.box(-1.45, -6.33, .62, -1.2, -6.32, .72, lin('#8fe0b0'), EM(2)); [M.cyl(q, -6.05, 0, .15, .07, noir, R_MAT, n=12) for q in (-1.5, -1.0)]
    # soudage : un poste au sol, un sur l'échafaudage
    s1, h1 = souder(s, (-3.35, -4.62, 1.53), 135); s2, h2 = souder(s, (4.65, -5.24, 1.75 + 1.53), 215, 1.75, 110)
    flexible(s, [(-1.55, -6.0, .3), (-1.9, -6.05, .05), (-2.6, -6.0, .03), (-3.2, -5.6, .03), (-3.45, -5.2, .30), (h1[0] + .03, h1[1] - .12, 1.1), h1], .02, noir, .025); flexible(s, [h2, (h2[0] + .1, h2[1] - .1, 2.7), (5.2, -5.62, 1.80), (5.8, -5.62, 1.78), (6.25, -5.5, 1.72), (6.45, -5.4, .9), (6.7, -5.2, .03), (7.6, -4.6, .03), (8.3, -2.6, .03)], .02, noir, .025)
    poser(s, [s1, s2, (-.1, -7.2, 200, 'chef', 'tablette'), (1.0, -7.3, 160, 'ouvrier', 'montre', dict(fem=1, haut='#2f5f86')), (-6.6, -6.9, 85, 'ouvrier', 'marche'), (8.3, -4.6, 175, 'ouvrier', 'haut'), (-9.9, -3.4, 120, 'ouvrier', 'debout', dict(haut='#2f5f86'))])


# ------------------------------------------------------------------------------------------------ marina
def eau(x0, x1, y0, y1, z):   # plan d'eau à rides
    me = bpy.data.meshes.new('mer'); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('mer'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.045, .19, .27, 1); b.inputs['Roughness'].default_value = .13
    no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .9; no.inputs['Detail'].default_value = 5; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.7, 2.6, 1); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], no.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .12; nt.links.new(no.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); me.materials.append(m); o = bpy.data.objects.new('mer', me); bpy.context.scene.collection.objects.link(o)


def voilier(s, x, y, z, cap, l=9.0, bande='#1f4468', mat=11.0):   # voilier de croisière amarré, étrave vers u > 0
    M, H = s.M, s.env.H; bl = lin('#f1f3f3')
    with place(s.env, x, y, cap, z):
        n, k = 22, 7; f = lambda t: 1.45 * l / 9 * math.sin(math.pi * min(1, (t * .82 + .18))) ** .62 if t < 1 else .02; Q = lambda t, v, c: ((-.5 + t + (.06 if t > .8 else 0) * v * (t - .8) * 5) * l, c * f(t) * (.35 + .65 * v ** .5), -.35 + (1.05 + .25 * t) * v)
        for c in (1, -1):
            for i in range(n):
                for j in range(k): q = [Q(i / n, j / k, c), Q((i + 1) / n, j / k, c), Q((i + 1) / n, (j + 1) / k, c), Q(i / n, (j + 1) / k, c)]; H.poly(q if c < 0 else q[::-1], lin(bande) if j in (2, 5) else bl, (.18, 0, 0))
        [S_.poly([Q(i / n, 1, -1), Q((i + 1) / n, 1, -1), Q((i + 1) / n, 1, 1), Q(i / n, 1, 1)], lin('#d9c39c'), R_MAT) for S_ in (M,) for i in range(n)]; H.poly([Q(0, j / k, 1) for j in range(k + 1)] + [Q(0, j / k, -1) for j in range(k, -1, -1)], bl, LAQ)
        zz = .95; H.loft([[(-.12 * l, -.62, zz), (.24 * l, -.42, zz + .06), (.24 * l, .42, zz + .06), (-.12 * l, .62, zz)], [(-.10 * l, -.52, zz + .48), (.16 * l, -.34, zz + .40), (.16 * l, .34, zz + .40), (-.10 * l, .52, zz + .48)]], bl, LAQ); [M.box(-.06 * l, c * .56 - .03, zz + .16, .13 * l, c * .56 + .03, zz + .32, lin('#22303c'), R_POLI) for c in (1, -1)]
        mx = .08 * l; H.capsule((mx, 0, 1.0), (mx, 0, mat), .065, .045, lin('#dfe3e6'), INOX, n=10); H.capsule((mx, 0, 2.25), (-.34 * l, 0, 2.2), .05, .05, lin('#dfe3e6'), INOX, n=8); H.capsule((mx - .1, 0, 2.42), (-.32 * l, 0, 2.36), .17, .12, lin(bande), R_MAT2, n=12); H.capsule((mx, -.65, mat * .55), (mx, .65, mat * .55), .025, .025, alu, INOX, n=6)
        for p, q in (((mx, 0, mat), (.49 * l, 0, 1.0)), ((mx, 0, mat), (-.49 * l, 0, .8)), ((mx, .65, mat * .55), (mx, 1.2, .95)), ((mx, -.65, mat * .55), (mx, -1.2, .95)), ((mx, 0, mat), (mx, .65, mat * .55)), ((mx, 0, mat), (mx, -.65, mat * .55))): H.capsule(p, q, .012, .012, P.acier, R_METAL, n=5)
        [H.capsule((.02 * l * i, c * 1.35 * l / 9, .92), (.02 * l * i, c * 1.35 * l / 9, .35), .11, .11, lin('#e9e4d6'), R_MAT, n=10) for i in (-9, 2) for c in (1, -1)]


def marina(s):
    """accueil de la capitainerie : comptoir de bois clair, carte du bassin, grande baie sur les pontons et les voiliers."""
    S, M, L, H, F = s.S, s.M, s.L, s.env.H, s.env.F; r = s.r; bois = lin('#d3b083'); bl = lin('#eef0ec'); mb = lin('#1f4468'); sb = lin('#c9a77c'); S.box(X0, -13, -.12, X1, .1, -.012, mix(sb, (0, 0, 0), .4), (.4, 0, 0)); y = -13.0
    while y < 0:   # plancher
        x = X0 - r.random() * 2
        while x < X1: S.box(max(x, X0) + .004, y + .004, -.012, min(x + 2.2, X1) - .004, y + .196, 0, mix(sb, (0, 0, 0), r.random() * .16), (.28, 0, 0)); x += 2.2
        y += .2
    bx = -5.6; coffre(s, bl, plafond='#f0eee6', baie=((bx, X1, .35, 5.9),)); [M.box(q - .12, -12.8, HT - .45, q + .12, 0, HT, bois, R_MAT) for q in [X0 + 1.5 + 3 * k for k in range(8)]]; [M.box(X0, -.03 - .01 * (k % 2), .27 * k, bx - .06, 0, .27 * k + .25, mix(bois, (0, 0, 0), .05 * (k % 3)), R_MAT) for k in range(24)]
    [L.box(X0 + 3.0 + 3 * k - .12, -8.5, HT - .10, X0 + 3.0 + 3 * k + .12, -2.2, HT - .06, lin('#fff4e2'), EM(8)) for k in range(7)]
    # baie : montants fins, traverse, verre
    cadre = lin('#e9ecec'); [M.box(q - .05, -.12, .35, q + .05, .12, 5.9, cadre, LAQ) for q in [bx + 2.2 * k for k in range(9)]]; [M.box(bx, -.12, z, X1, .12, z + .09, cadre, LAQ) for z in (.32, 5.84)]; M.box(bx, -.35, .28, X1, .0, .36, bois, R_MAT); s.G.box(bx, .0, .4, X1, .015, 5.86, (1, 1, 1), R_POLI)
    # bassin : eau, pontons, voiliers, digue, collines
    ciel(s, 95, 24, '#dbe9f2', '#5a9ad2', e=1.25); zw = -1.5; eau(-125, 125, .5, 95, zw); S.box(-60, .12, -1.7, 60, 3.0, -.35, lin('#b9b4a8'), R_MAT2); S.box(-60, 2.75, -.35, 60, 3.0, -.22, lin('#d8d2c4'), R_MAT)
    [F.ellipsoid((-110 + 13 * k, 90, zw), 13, 3, 4 + 5 * abs(math.sin(k * 1.3)), mix([P.vert1, P.vert2, P.vert3][k % 3], lin('#9fc0cf'), .35), (.9, 0, 0), n=20, m=8) for k in range(18)]; [S.box(-28 + 5.5 * i, 84, zw + 1.0, -25 + 5.5 * i, 87, zw + 3.0 + 1.6 * r.random(), lin(r.choice(('#efe6d4', '#e8d8c0', '#f1ece0'))), R_MAT) for i in range(9)]; [S.poly([(-28.3 + 5.5 * i, 83.9, zw + 4.2), (-24.7 + 5.5 * i, 83.9, zw + 4.2), (-26.5 + 5.5 * i, 85, zw + 5.5)], lin('#b5654a'), R_MAT) for i in range(9)]
    pb = lin('#a88b66')
    def ponton(x0, x1, y0, y1): S.box(x0, y0, zw, x1, y1, zw + .32, lin('#8d8a83'), R_MAT); lg = x1 - x0 > y1 - y0; n = int((x1 - x0 if lg else y1 - y0) / .35); [S.box(*((x0 + .35 * i, y0 - .03, zw + .32, x0 + .35 * i + .32, y1 + .03, zw + .38) if lg else (x0 - .03, y0 + .35 * i, zw + .32, x1 + .03, y0 + .35 * i + .32, zw + .38)), mix(pb, (0, 0, 0), .12 * r.random()), R_MAT) for i in range(n)]
    ponton(2.4, 4.4, 3.0, 46); [ponton(a, b, yy, yy + .7) for yy in (9.0, 17.0, 26.0, 36.0) for a, b in ((-6.4, 2.4), (4.4, 13.2))]; [tube(s, (q, yy + .35, zw - .5), (q, yy + .35, 1.3), .13, .13, lin('#dfe3e2'), LAQ, 14) for yy in (9.0, 17.0, 26.0, 36.0) for q in (-6.6, 13.4)]; [(M.box(q - .11, yy, zw + .38, q + .11, yy + .22, zw + 1.35, lin('#e9ecec'), LAQ), L.box(q - .09, yy - .01, zw + 1.22, q + .09, yy, zw + 1.32, lin('#ffe9c4'), EM(3))) for yy in (7.4, 15.4, 24.4) for q in (2.6, 4.2)]
    [voilier(s, *q) for q in ((-2.4, 11.6, zw, 180, 8.6, '#1f4468', 9.6), (9.2, 11.8, zw, 0, 9.0, '#b3372a', 10.2), (-2.4, 19.8, zw, 180, 9.4, '#3f7f6a', 11.2), (9.4, 19.8, zw, 0, 9.2, '#1f4468', 10.8), (-2.6, 29.0, zw, 180, 10, '#d8a13a', 12.5), (9.6, 29.0, zw, 0, 9.6, '#46607e', 12), (-2.6, 39.0, zw, 180, 10, '#b3372a', 12.5), (9.8, 39.0, zw, 0, 10, '#1f4468', 13), (-17, 24.0, zw, 172, 9, '#1f4468', 11), (24, 33.0, zw, 5, 10, '#3f7f6a', 12.5))]
    with place(s.env, -19, 58, 10, zw): F.loft([[(-3.4, -.05, 2.0), (.5, -.05, 1.9), (.5, .05, 1.9), (-3.4, .05, 2.0)], [(.2, -.05, 12), (.5, -.05, 12), (.5, .05, 12), (.2, .05, 12)]], lin('#ffffff'), R_MAT); F.loft([[(.8, -.05, 1.6), (4.4, -.05, 1.4), (4.4, .05, 1.4), (.8, .05, 1.6)], [(.7, -.05, 10.5), (.8, -.05, 10.5), (.8, .05, 10.5), (.7, .05, 10.5)]], lin('#f1f3f3'), R_MAT); H.capsule((-4.5, 0, .5), (4.5, 0, .7), .8, .4, lin('#1f4468'), LAQ, n=16)
    # comptoir d'accueil, écrans, panneau de bois, mot utile
    M.box(-9.9, -4.6, 0, -5.0, -3.8, 1.02, bl, LAQ); [M.box(-9.9 + .20 * i, -4.64, .08, -9.9 + .20 * i + .14, -4.6, .94, mix(bois, (0, 0, 0), .06 * (i % 3)), R_MAT) for i in range(25)]; M.box(-10.0, -4.75, 1.02, -4.9, -3.7, 1.10, bois, (.35, 0, 0)); L.box(-9.8, -4.66, .03, -5.1, -4.64, .06, P.chaud2, EM(6)); texte(s, 'ACCUEIL', -8.7, -.03, 5.05, .55, mb)
    for x in (-8.7, -6.0): M.box(x - .32, -4.15, 1.24, x + .32, -4.10, 1.62, noir, R_MAT); M.box(x - .05, -4.12, 1.10, x + .05, -4.02, 1.26, noir, R_MAT); M.box(x - .12, -4.2, 1.10, x + .12, -3.98, 1.115, noir, R_MAT)
    M.box(-7.5, -4.4, 1.10, -7.1, -4.15, 1.13, lin('#efe9dd'), R_MAT); M.cyl(-9.55, -4.3, 1.10, 1.32, .08, mb, R_POLI, n=16); [F.ellipsoid((-9.55 + .1 * math.cos(a), -4.3 + .1 * math.sin(a), 1.45 + .05 * (k % 2)), .09, .09, .11, [P.vert2, P.vert4][k % 2], R_MAT, n=8, m=5) for k, a in enumerate([1.05 * i for i in range(6)])]
    # carte marine du bassin, météo, clés, bouée
    M.box(-11.7, -.12, 2.15, -8.6, -.04, 4.5, bois, R_MAT); S.box(-11.6, -.13, 2.25, -8.7, -.12, 4.4, lin('#a9d3e6'), R_MAT); S.poly([(-11.6, -.135, 2.25), (-10.1, -.135, 2.25), (-10.35, -.135, 2.7), (-10.9, -.135, 3.05), (-11.0, -.135, 3.6), (-11.6, -.135, 3.9)], lin('#ead9ac'), R_MAT); S.poly([(-9.6, -.135, 4.4), (-9.2, -.135, 3.9), (-8.7, -.135, 3.75), (-8.7, -.135, 4.4)], lin('#ead9ac'), R_MAT); [H.capsule((-10.2 + .28 * i, -.135, 2.6 + .22 * i + .05 * math.sin(i * 2)), (-9.92 + .28 * i, -.135, 2.82 + .22 * i + .05 * math.sin(i * 2 + 2)), .008, .008, rouge, R_MAT, n=5) for i in range(5)]; [H.ellipsoid((x, -.14, z), .045, .02, .045, c, R_MAT, n=10, m=6) for x, z, c in ((-10.3, 3.5, vert), (-9.5, 3.0, rouge), (-9.0, 3.4, jaune))]; volant(s, -9.05, -.14, 2.62, .16, mb, e=.012)
    ecran(s, -8.25, -6.15, 2.95, 4.2, -.14, '#1f4f7c', 1); [H.capsule((-7.2 + .42 * math.cos(a), -.16, 1.95 + .42 * math.sin(a)), (-7.2 + .42 * math.cos(a + .3), -.16, 1.95 + .42 * math.sin(a + .3)), .11, .11, [lin('#f4f4f0'), rouge][int((a + .2) / .785) % 2], R_MAT, n=12) for a in [.262 * i for i in range(24)]]
    # coin attente : canapé, table basse, maquette de voilier, longue-vue, plante
    with place(s.env, 1.4, -3.1): M.box(-1.6, -.45, .12, 1.6, .45, .46, mb, (.8, 0, 0)); M.box(-1.6, .28, .4, 1.6, .5, .92, mb, (.8, 0, 0)); [M.box(a, -.45, .12, a + .18, .5, .66, mb, (.8, 0, 0)) for a in (-1.62, 1.44)]; [M.box(-1.4 + .93 * i, -.42, .46, -.5 + .93 * i, .26, .56, mix(mb, (1, 1, 1), .12), (.8, 0, 0)) for i in range(3)]; [M.box(a, b, 0, a + .08, b + .08, .12, bois, R_MAT) for a in (-1.5, 1.4) for b in (-.4, .35)]
    M.cyl(1.4, -4.7, .36, .41, .55, bois, (.35, 0, 0), n=36); [H.capsule((1.4, -4.7, .36), (1.4 + .38 * math.cos(a), -4.7 + .38 * math.sin(a), .02), .02, .02, bois, R_MAT, n=8) for a in (.5, 2.6, 4.7)]; M.box(1.15, -4.85, .41, 1.5, -4.6, .425, lin('#efe9dd'), R_MAT); M.box(1.2, -4.82, .425, 1.52, -4.58, .437, rouge, R_MAT)
    M.box(5.6, -1.15, 0, 6.6, -.65, .85, bl, LAQ); M.box(5.55, -1.2, .85, 6.65, -.6, .90, bois, R_MAT)
    with place(s.env, 6.1, -.9, 0, 1.06): H.loft([[(-.42 + .84 * t, c * .13 * math.sin(math.pi * min(1, t * .85 + .15)), zz) for t, c in [(i / 8, 1) for i in range(9)] + [(1 - i / 8, -1) for i in range(9)]] for zz in (-.09, .03)], lin('#7a3b22'), R_POLI); M.box(-.05, -.02, -.16, .05, .02, -.08, bois, R_MAT); H.capsule((.05, 0, 0), (.05, 0, 1.05), .012, .008, bois, R_MAT, n=8); M.poly([(.03, 0, .1), (-.40, 0, .1), (.03, 0, 1.0)][::-1], lin('#f4f1ea'), R_MAT); M.poly([(.07, 0, .1), (.40, 0, .06), (.06, 0, .9)], lin('#f4f1ea'), R_MAT)
    tx, ty = 8.7, -1.6; [H.capsule((tx, ty, 1.3), (tx + .42 * math.cos(a), ty + .42 * math.sin(a), .02), .025, .02, bois, R_MAT, n=8) for a in (.4, 2.5, 4.6)]; tube(s, (tx - .1, ty - .42, 1.36), (tx + .06, ty + .28, 1.52), .045, .065, P.laiton, R_OR, 20); tube(s, (tx + .06, ty + .28, 1.52), (tx + .13, ty + .60, 1.595), .072, .078, P.laiton, R_OR, 20)
    A.dracaena(s, -4.75, -1.0, 1.6); A.palmier(s, 11.0, -1.2, 1.75); M.box(-11.7, -7.2, 0, -11.2, -5.4, .0, bois, R_MAT); H.capsule((-3.98, -5.5, .19), (-3.42, -5.4, .19), .185, .185, lin('#c23f2c'), (.8, 0, 0), n=22); [tube(s, (-3.7 + d - .03, -5.45 + d * .18 - .005, .19), (-3.7 + d + .03, -5.45 + d * .18 + .005, .19), .192, .192, lin('#efe9dd'), R_MAT, 22) for d in (-.16, .16)]; flexible(s, [(-3.86, -5.62, .30), (-3.82, -5.56, .47), (-3.70, -5.50, .52), (-3.58, -5.50, .47), (-3.54, -5.56, .30)], .016, lin('#efe9dd'))
    with place(s.env, 4.9, -4.3, -10): siege_bois(s, bois, mb)
    poser(s, [(-8.4, -3.15, 5, 'accueil', 'pupitre', dict(fem=1)), (-6.2, -3.2, -5, 'accueil', 'discute'), (-5.9, -5.55, 180, 'marin', 'discute'), (-4.7, -5.6, 200, 'civil', 'debout', dict(fem=1, coiffure='long', haut='#d6d0c4')), (.8, -3.22, 0, 'civil', 'assis', dict(fem=1, haut='#8a4a3c')), (2.1, -3.22, 0, 'civil', 'assis', dict(haut='#94a3ad')), (8.45, -2.35, 180, 'civil', 'haut', dict(haut='#5f7f5a')), (5.6, -6.2, 285, 'marin', 'marche', dict(haut='#b3372a')), (3.6, -1.1, 170, 'accueil', 'debout', dict(haut='#1f4468'))])


def siege_bois(s, bois, c): M = s.M; M.box(-.36, -.34, .36, .36, .34, .46, c, (.8, 0, 0)); M.box(-.36, .26, .46, .36, .36, .92, c, (.8, 0, 0)); [M.box(a, b, 0, a + .05, b + .05, .62 if b < 0 else .9, bois, R_MAT) for a in (-.42, .37) for b in (-.32, .30)]; [M.box(a, -.34, .60, a + .06, .34, .64, bois, R_MAT) for a in (-.425, .365)]


SCENES = {'nucleaire': nucleaire, 'solaire': solaire, 'puits': puits, 'affinerie': affinerie, 'naval': naval, 'marina': marina}; DEHORS = ('solaire', 'puits')


def rendre(a):
    import blender_humains_v3 as HV; B.effacer(); HV._MATS.clear(); dh = a.id in DEHORS; q = types.SimpleNamespace(spp=a.spp, threads=a.fils, rs=1, expo=0.0, soleil=3.6 if dh else 0.0, ciel=.95 if dh else .35, rapide=False); sc = B.regler_rendu(q); sc.render.resolution_x, sc.render.resolution_y = a.w, a.h; sc.render.resolution_percentage = 100
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
    except Exception: pass
    B.lumiere_et_monde(sc, q); s = MI.Sc(a.id); s.points = []; SCENES[a.id](s); s.env.sortir(); construire(s, s.foule7)
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co; cd.lens_unit = 'FOV'; cd.angle = math.radians(92); cd.clip_start = .05; cd.clip_end = 400
    co.location = (0, -14.6, 3.1); co.rotation_euler = (Vector((0, 0, 2.15)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    def aire(x, y, z, l, h, e, col, rx=0): ld = bpy.data.lights.new('douce', 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y, ld.energy, ld.color = l, h, e, col; lo = bpy.data.objects.new('douce', ld); lo.location = (x, y, z); lo.rotation_euler = (rx, 0, 0); sc.collection.objects.link(lo); lo.visible_camera = False
    for x, y, z, e, col, ray in s.points: ld = bpy.data.lights.new('point', 'POINT'); ld.energy, ld.color, ld.shadow_soft_size = e, col, ray; lo = bpy.data.objects.new('point', ld); lo.location = (x, y, z); sc.collection.objects.link(lo); lo.visible_camera = False
    if not dh:
        for x in (-8, 0, 8): aire(x, -7.5, HT - .2, 5, 7, 260, (1, .94, .85))
        aire(0, -.4, 3.4, 22, 6, 420 if a.id != 'affinerie' else 260, (.86, .93, 1), math.radians(-90))
        if a.id == 'marina': aire(0, 16, 26, 90, 50, 52000, (1, .96, .9))
    sc.view_settings.exposure = a.expo; sc.render.filepath = os.path.join(a.out, 'int_%s.png' % a.id); bpy.ops.render.render(write_still=True); print('OK', a.id, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--w', type=int, default=1680); ap.add_argument('--h', type=int, default=760); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--fils', type=int, default=3); ap.add_argument('--expo', type=float, default=0.0); ap.add_argument('--out', default='/dev/shm/g1/int'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); L_ = a.id.split(',') if a.id else list(SCENES)
    for i in L_:
        a.id = i
        try: rendre(a)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
