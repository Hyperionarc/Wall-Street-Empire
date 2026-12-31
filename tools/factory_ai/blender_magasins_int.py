#!/usr/bin/env python3
"""Intérieurs de magasins, vue panoramique en perspective (2:1 à 3:1), clients et vendeurs compris : bandeau de la fenêtre des magasins (les tiens et ceux de la ville).
  python3 blender_magasins_int.py --id pharmacie --w 1680 --h 620 --spp 48 --out DOSSIER   (--liste)
Mobilier, produits et personnages : briques du Mall 3D (blender_mall_int). Aucun texte, aucune marque. Repère : fond de la salle y = 0, la caméra regarde vers +y depuis l'entrée."""
import sys, os, math, random, argparse, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_mall_int as B
from blender_mall_int import lin, mix, place, tablette, pile, portant, mannequin, fleur, table_ronde, chaise_bistro, P, EM, R_MAT, R_MAT2, R_POLI, R_METAL, E
import bpy
from mathutils import Vector
LARG, PROF, HT = 15.0, 6.4, 3.5


def rayon(env, x0, x1, z0, h, prof, rangs, p, kind='boites'):
    """étagère de magasin : chaque produit est répété côte à côte (3 à 7 fois) avec étiquette et bouchon, réglette de prix claire sur la tranche."""
    if kind not in ('boites', 'flacons'): return B.rayon(env, x0, x1, z0, h, prof, rangs, p, kind)
    M, r = env.M, env.rnd; fond = lin('#d9d2c5'); M.box(x0, 0.0, z0, x1, 0.035, z0 + h, fond, R_MAT); M.box(x0 - 0.03, -prof, z0, x0, 0.035, z0 + h, fond, R_MAT); M.box(x1, -prof, z0, x1 + 0.03, 0.035, z0 + h, fond, R_MAT); cr = lin('#f4f0e6')
    for k in range(rangs + 1): z = z0 + h * k / rangs; M.box(x0, -prof, z, x1, 0.0, z + 0.022, lin('#eee8dc'), R_MAT); M.box(x0, -prof - 0.008, z - 0.012, x1, -prof, z + 0.026, lin('#f7f5ef'), R_MAT)
    for k in range(rangs):
        z = z0 + h * k / rangs + 0.024; hh = h / rangs - 0.07; u = x0 + 0.02
        while u < x1 - 0.06:
            c = p[r.randrange(len(p))]; e = cr if sum(c) < 1.4 else p[r.randrange(len(p))]; c2 = mix(c, (0, 0, 0), 0.35); n = r.randint(3, 7); hI = hh * r.uniform(0.55, 0.96); fl = kind == 'flacons' or r.random() < 0.22
            if fl: q = r.uniform(0.026, 0.042); w = 2 * q + 0.008
            else: w = r.choice((0.075, 0.09, 0.11, 0.14, 0.17)); hI = min(hI, w * 2.1)
            for i in range(n):
                if u + w > x1 - 0.015: break
                y = -prof * 0.93
                if fl:
                    yc = y + q; M.cyl(u + q, yc, z, z + hI * 0.76, q, c, (0.2, 0, 0), n=12); M.cyl(u + q, yc, z + hI * 0.2, z + hI * 0.55, q * 1.03, e, R_MAT, n=12); M.cyl(u + q, yc, z + hI * 0.76, z + hI * 0.84, q, c, (0.2, 0, 0), n=12, r1=q * 0.45); M.cyl(u + q, yc, z + hI * 0.84, z + hI, q * 0.45, c2, R_MAT, n=10)
                else:
                    M.box(u, y, z, u + w - 0.005, -0.03, z + hI, c, (0.45, 0, 0)); M.box(u + w * 0.12, y - 0.0015, z + hI * 0.30, u + w * 0.84, y, z + hI * 0.62, e, (0.45, 0, 0)); M.box(u, y - 0.0012, z + hI * 0.86, u + w - 0.005, y, z + hI, c2, (0.45, 0, 0))
                u += w
            u += 0.012

C = lambda *k: [lin(q) for q in k]
PAL = {'pharma': C('#f2f4f2', '#dfe9e6', '#7fb7a6', '#3c8f78', '#e8c9a8', '#c96f5b', '#8fb0c9', '#f6f1e6', '#d9dde0', '#5f86a3'), 'epicerie': C('#a8462f', '#d79a3b', '#5f7f3d', '#e9dcc0', '#7a4a2b', '#c9b37a', '#345c4a', '#b8713a', '#efe6d2', '#8a2f2a'),
       'legumes': C('#b3261e', '#e08a2f', '#5f9a3a', '#e3c23f', '#7d2b45', '#8fae4a', '#d9582f'), 'mode': C('#d9d2c4', '#26334a', '#8c5a3c', '#b7a88f', '#4a5a48', '#efe9dd', '#6d2f3a', '#1f2126', '#9aa7b3'), 'luxe': C('#2a1f1b', '#7a1f2a', '#c79a4c', '#e9e2d3', '#16181d', '#5a3a28'),
       'brico': C('#c4602a', '#33475e', '#d8b13c', '#8d939c', '#e3ddd0', '#4d6b4b', '#a43a2b', '#2b2f36'), 'tech': C('#e8eaec', '#2b2f36', '#8d939c', '#46607e', '#d5d8db', '#15171b'), 'maison': C('#c9a27a', '#8a9a83', '#d9cbb3', '#5f7480', '#b5654a', '#efe8da', '#a98f6c'),
       'sport': C('#23538a', '#d6502f', '#e8e8e4', '#1f2126', '#3b8f6b', '#e3a92f', '#8d939c'), 'pain': C('#c98d47', '#b0702f', '#d9a862', '#a55f28', '#e2bd83')}


class Sc:
    def __init__(s, id_):
        a = types.SimpleNamespace(spp=8, threads=2, rs=1, expo=0, soleil=0, ciel=0.5, rapide=False); s.env = B.Env(a); s.env.ecran = None; s.r = random.Random(sum(map(ord, id_))); s.env.rnd = random.Random(sum(map(ord, id_)) + 7); s.M, s.L, s.S, s.G = s.env.M, s.env.L, s.env.S, s.env.G

    def piece(s, sol, mur, plinthe=None, bandeau=None, carre=0.6, joint=None, bois=False, plafond='#f3f0e8', lum=3.6, spots=False):
        S, L, x0, x1 = s.S, s.L, -LARG / 2, LARG / 2; j = joint or mix(sol, (0, 0, 0), 0.28); S.box(x0, -PROF - 6, -0.12, x1, 0.1, -0.012, j, (0.5, 0, 0)); y = -PROF - 5; k = 0
        dx, dy = (1.7, 0.17) if bois else (carre, carre)
        while y < 0:
            x = x0 - (s.r.random() * dx if bois else 0)
            while x < x1: S.box(max(x, x0) + 0.004, y + 0.003, -0.012, min(x + dx, x1) - 0.004, min(y + dy, 0) - 0.003, 0.0, mix(sol, (0, 0, 0), s.r.random() * (0.26 if bois else 0.07)), (0.32 if bois else 0.16, 0, 0)); x += dx
            y += dy
        S.box(x0 - 0.1, 0, 0, x1 + 0.1, 0.12, HT, mur, R_MAT2); S.box(x0 - 0.12, -PROF - 6, 0, x0, 0.1, HT, mur, R_MAT2); S.box(x1, -PROF - 6, 0, x1 + 0.12, 0.1, HT, mur, R_MAT2); S.box(x0, -PROF - 6, HT, x1, 0.1, HT + 0.1, lin(plafond), R_MAT2)
        S.box(x0, -0.02, 0, x1, 0, 0.12, plinthe or mix(mur, (0, 0, 0), 0.4), R_MAT)
        if bandeau: S.box(x0, -0.03, 2.62, x1, 0, HT, bandeau, R_MAT)
        for yy in (-1.3, -3.2, -5.1, -7.2):
            for i in range(5):
                xx = x0 + LARG * (i + 0.5) / 5
                if spots: s.M.box(xx - 1.2, yy - 0.02, HT - 0.10, xx + 1.2, yy + 0.02, HT - 0.06, P.noir, R_METAL); [(s.M.cyl(xx + q, yy, HT - 0.32, HT - 0.1, 0.055, P.noir, R_METAL, n=10), L.cyl(xx + q, yy, HT - 0.335, HT - 0.32, 0.05, P.chaud2, EM(lum * 9), n=10)) for q in (-0.9, 0, 0.9)]
                else: L.box(xx - 0.95, yy - 0.16, HT - 0.02, xx + 0.95, yy + 0.16, HT - 0.005, lin('#fff4e2'), EM(lum)); s.M.box(xx - 1.0, yy - 0.21, HT - 0.015, xx + 1.0, yy + 0.21, HT, P.blanc, R_MAT)

    def mural(s, x0, x1, pal, kind='boites', h=2.05, rangs=5, z=0.25, prof=0.42, mod=1.25, socle=None, lumiere=True, fronton=None):
        """linéaire mural en travées de `mod` m, bandeau lumineux et fronton de couleur (jamais de texte)."""
        n = max(1, round((x1 - x0) / mod)); w = (x1 - x0) / n
        for i in range(n):
            with place(s.env, x0 + i * w, -0.03): rayon(s.env, 0.03, w - 0.03, z, h, prof, rangs, pal, kind if isinstance(kind, str) else kind[i % len(kind)])
        s.M.box(x0, -prof - 0.03, 0, x1, 0, z, socle or lin('#d8d2c6'), R_MAT)
        if lumiere: s.L.box(x0 + 0.05, -prof - 0.02, z + h + 0.03, x1 - 0.05, -prof + 0.03, z + h + 0.06, P.chaud2, EM(5))
        if fronton: s.M.box(x0, -prof - 0.05, z + h + 0.07, x1, 0, z + h + 0.36, fronton, R_MAT)

    def flanc(s, cote, y0, y1, pal, kind='boites', h=2.05, rangs=5, z=0.25, prof=0.42, fronton=None):
        """linéaire sur le mur de gauche (-1) ou de droite (1)."""
        x = cote * (LARG / 2 - 0.02)
        with place(s.env, x, y0 if cote < 0 else y1, 90 if cote < 0 else -90):
            L_ = y1 - y0; n = max(1, round(L_ / 1.25)); w = L_ / n
            for i in range(n): rayon(s.env, i * w + 0.03, (i + 1) * w - 0.03, z, h, prof, rangs, pal, kind)
            s.M.box(0, -prof - 0.03, 0, L_, 0, z, lin('#d8d2c6'), R_MAT); s.L.box(0.05, -prof - 0.02, z + h + 0.03, L_ - 0.05, -prof + 0.03, z + h + 0.06, P.chaud2, EM(4))
            if fronton: s.M.box(0, -prof - 0.05, z + h + 0.07, L_, 0, z + h + 0.36, fronton, R_MAT)

    def gondole(s, x, y, l, pal, kind='boites', h=1.35, rangs=4, fronton=None):
        with place(s.env, x, y): rayon(s.env, 0.03, l - 0.03, 0.12, h, 0.42, rangs, pal, kind); s.M.box(0, -0.46, 0, l, 0.45, 0.12, lin('#c9c2b4'), R_MAT); s.M.box(-0.04, -0.46, 0, 0, 0.45, h + 0.16, fronton or lin('#e5dfd2'), R_MAT); s.M.box(l, -0.46, 0, l + 0.04, 0.45, h + 0.16, fronton or lin('#e5dfd2'), R_MAT); s.M.box(-0.04, -0.46, h + 0.16, l + 0.04, 0.45, h + 0.20, fronton or lin('#e5dfd2'), R_MAT)

    def caisse(s, x, y, l=1.9, corps=None, plateau=None, ecran=True, prof=0.65, h=1.02):
        M = s.M; M.box(x, y - prof, 0.08, x + l, y, h - 0.05, corps or lin('#e9e4d8'), R_MAT); M.box(x + 0.04, y - prof + 0.05, 0, x + l - 0.04, y - 0.04, 0.08, P.anthracite, R_MAT); M.box(x - 0.03, y - prof - 0.04, h - 0.05, x + l + 0.03, y + 0.02, h, plateau or P.chene, (0.35, 0, 0))
        if ecran: u = x + l * 0.62; M.box(u - 0.03, y - 0.32, h, u + 0.03, y - 0.26, h + 0.16, P.anthracite, R_METAL); M.box(u - 0.19, y - 0.31, h + 0.14, u + 0.19, y - 0.27, h + 0.42, P.noir, R_MAT); s.L.box(u - 0.17, y - 0.265, h + 0.16, u + 0.17, y - 0.262, h + 0.40, lin('#a9c6dd'), EM(1.2)); M.box(x + 0.16, y - prof + 0.12, h, x + 0.42, y - prof + 0.30, h + 0.12, P.anthracite, R_MAT)

    def plante(s, x, y, t=1.0):
        s.M.cyl(x, y, 0, 0.42 * t, 0.20 * t, lin('#cfc4ad'), R_MAT, n=18, r1=0.25 * t); r = s.r
        for k in range(26): a, h = r.random() * 6.28, 0.5 + r.random() * 0.85; d = 0.30 * math.sin(min(1, (h - 0.4) * 1.4) * 2.2); s.env.F.ellipsoid((x + d * t * math.cos(a), y + d * t * math.sin(a), h * t + 0.1), 0.13 * t, 0.13 * t, 0.09 * t, [P.vert1, P.vert2, P.vert3][k % 3], (0.6, 0, 0), n=7, m=5)

    def gens(s, L): s.foule = L   # créés après le décor (rendre) : la purge des accessoires efface les matières pas encore posées

    def poser_gens(s, L):
        """L : (x, y, cap, pose, options) ; cap 0 = vers la caméra, 180 = de dos, 90 = vers la droite. Personnages articulés à visage (blender_humains_v3), tenue tirée au sort."""
        import blender_humains_v3 as V; r = s.r
        F = [k for k in ('cliente', 'cadre_femme', 'vendeuse', 'cliente2', 'cliente3')]; H = ['client', 'cadre_costume', 'client2', 'client3']
        hexa = lambda c: '#' + ''.join('%02x' % int(max(0, min(1, (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) * 255) for v in c)
        tops = ['#46607e', '#8a4a3c', '#5f7f5a', '#c9b48a', '#7a6a8a', '#d6d0c4', '#39424e', '#a8703a', '#94a3ad', '#6d2f3a']; bas = ['#33405a', '#2b2f36', '#6a5a48', '#4a5568', '#8a7c66']; peaux = ['#f0cfb0', '#e2b690', '#d8a276', '#b87a52', '#7a4a30', '#f1c9a5']; chev = ['#2a1a10', '#5a3a1e', '#8a5a2c', '#1a1410', '#6a5a48', '#7a3b22', '#b0a090']
        n = 0
        for (x, y, cap, pose, *o) in L:
            o = dict(o[0]) if o else {}; fem = o.get('coiffure') in ('long', 'chignon', 'queue') or o.get('robe') or ('coiffure' not in o and n % 2 == 1 and 'haut' not in o); vend = 'haut' in o and not o.get('robe')
            sp = dict(V.PERSOS['vendeuse' if fem else 'client']); sp['body'] = dict(sp['body'], k=(0.955 if fem else 1.03) + r.uniform(-0.03, 0.03), w=(0.93 if fem else 1.0) + r.uniform(-0.06, 0.06), belly=0.0, head=1.02); sp['id'] = 'p%d' % n
            c = hexa(o['haut']) if 'haut' in o else tops[(n * 3 + r.randrange(3)) % len(tops)]; sp['top'] = dict(col=c, sleeve='long' if n % 3 else 'short', cuff=c); sp['pants'] = hexa(o['bas']) if 'bas' in o else bas[(n + r.randrange(2)) % 5]; sp['skin'] = peaux[(n * 2 + r.randrange(2)) % 6]
            sp['hair'] = dict(style=o.get('coiffure', ['long', 'queue', 'chignon'][n % 3] if fem else ['court', 'court', 'ras'][n % 3]), col=chev[(n * 3 + r.randrange(2)) % 7]); sp['extras'] = []
            if not fem and n % 4 == 1: sp['hair'].update(barbe=True, barbe_col=sp['hair']['col'])
            if o.get('blouse'): sp['extras'] = ['blouse']; sp['coat_col'] = '#f1f2ef'
            elif o.get('blazer'): sp['extras'] = ['blazer']; sp['jacket_col'] = '#1c1e24'; sp['tie_col'] = '#1c1e24'
            elif o.get('tablier'): sp['extras'] = ['tablier']
            elif fem and not vend and r.random() < 0.45: sp['extras'] = ['manteau']; sp['coat_col'] = r.choice(['#9b6a54', '#3f4c5e', '#b7a88f', '#5f6f5a', '#7d3f45', '#cbbfa9', '#50586a'])
            P_ = {'marche': 'marche', 'assis': 'assis', 'regarde_bas': 'machine' if o.get('mains') else 'debout', 'telephone': 'tablette'}.get(pose, 'debout'); ctx = {}
            if o.get('sac') and P_ in ('debout', 'marche'): ctx = dict(sac='main' if o['sac'] == 'main' else 'courses', sac_col='#7a3b2a' if o['sac'] == 'main' else '#d9b46a')
            if P_ == 'tablette': ctx = dict(support='tablette')
            sp['ctx'] = {}; a = V.Actor(sp); b = a.body; z, X = b.shZ, b.shX
            if P_ == 'debout':   # bras le long du corps, coudes en arrière ; gestes au comptoir
                D = {'R': dict(pos=(X + 0.03, 0.05, z - 0.51 * b.armk), grip=0.3, n=(-1, 0.2, 0), pole=(0.25, -1, -0.1)), 'L': dict(pos=(-X - 0.03, 0.04, z - 0.51 * b.armk), grip=0.3, n=(1, 0.2, 0), pole=(-0.25, -1, -0.1))}
                av = lambda c, dx, dy, dz: dict(pos=(c * dx, dy, z - dz), f=(0, 0.95, 0.1), n=(-0.2 * c, 0, -1), grip=0.25, pole=(0.5 * c, -0.4, -1))
                if pose in ('achete', 'discute'): D['R'] = av(1, 0.15, 0.30, 0.30)
                if pose == 'regarde_bas': D['R'] = av(1, 0.12, 0.30, 0.36); D['L'] = av(-1, 0.12, 0.28, 0.37)
                ctx.setdefault('main_R', D['R']); ctx.setdefault('main_L', D['L'])
            i = n % 2 if P_ == 'assis' and n % 3 == 0 else r.randrange(V.POSES[P_][0]) if P_ == 'marche' else 0
            Q, props = V.POSES[P_][1](b, i, V.POSES[P_][0], ctx); a.clear_props(); J = V.apply_pose(a.rig, b, Q)
            for kind, kw in props:
                if kind != 'chaise': V.build_prop(a, kind, J, Q, **kw)
            a.root.location = (x, y, 0.0); a.root.rotation_euler = (0, 0, math.radians(180 + cap + r.uniform(-8, 8))); n += 1

    def suspension(s, x, y, z=2.3, r=0.17, col=None):
        s.M.cyl(x, y, z + 0.2, HT, 0.008, P.noir, R_MAT, n=5); s.M.cyl(x, y, z, z + 0.2, r, col or P.noir, R_MAT, n=20, r1=r * 0.35); s.L.cyl(x, y, z - 0.006, z + 0.004, r * 0.8, P.chaud2, EM(12), n=18)

    def croix(s, x, z, t=0.34):
        v = lin('#39b27a'); [s.L.box(x - a, -0.09, z - b, x + a, -0.05, z + b, v, EM(2.2)) for a, b in ((t, t / 3), (t / 3, t))]

    def tapis(s, x0, x1, y0, y1, col): s.M.box(x0, y0, 0.0, x1, y1, 0.012, col, R_MAT2)
    def cageots(s, x, y, n, rangs=2):
        r = s.r
        for k in range(rangs):
            z, yy = 0.55 + 0.27 * k, y + 0.5 * k; s.M.box(x - 0.03, yy - 0.26, 0, x + n * 0.56, yy + 0.26, z, P.bois_f, R_MAT)
            for i in range(n):
                c = PAL['legumes'][r.randrange(7)]; u = x + i * 0.56; s.M.box(u, yy - 0.25, z, u + 0.52, yy + 0.25, z + 0.05, P.chene, R_MAT); [s.M.box(*q, z + 0.14, P.chene, R_MAT) for q in ((u, yy - 0.25, z, u + 0.52, yy - 0.235), (u, yy + 0.235, z, u + 0.52, yy + 0.25), (u, yy - 0.25, z, u + 0.015, yy + 0.25), (u + 0.505, yy - 0.25, z, u + 0.52, yy + 0.25))]
                for a in range(5):
                    for b in range(5): s.env.F.ellipsoid((u + 0.07 + a * 0.095 + r.uniform(-.01, .01), yy - 0.19 + b * 0.095, z + 0.115 + r.uniform(0, 0.035)), 0.05, 0.05, 0.047, mix(c, (1, 1, 1), r.random() * 0.12), (0.35, 0, 0), n=8, m=6)


SER = {'coiffure': 'chignon'}
def pharmacie(s):
    p = PAL['pharma']; s.piece(lin('#dcd8cf'), lin('#f1efe9'), bandeau=lin('#e4efe9')); s.mural(-7.0, -2.5, p, ['boites', 'flacons', 'boites'], fronton=lin('#3c8f78')); s.mural(2.5, 7.0, p, ['flacons', 'boites', 'boites'], fronton=lin('#3c8f78')); s.mural(-2.3, 2.3, p, 'boites', h=1.35, rangs=5, z=0.95, prof=0.3, mod=0.92, lumiere=False); s.croix(0, 2.95)
    s.flanc(-1, -5.2, -0.8, p, 'flacons', fronton=lin('#3c8f78')); s.flanc(1, -5.2, -0.8, p, 'boites', fronton=lin('#3c8f78')); bl = lin('#eef1ef')
    for x in (-2.35, 0.35): s.caisse(x, -1.55, 2.0, bl, P.chene); s.M.box(x + 0.3, -2.23, 0.3, x + 1.7, -2.2, 0.72, lin('#3c8f78'), R_MAT)
    s.gondole(-5.2, -3.3, 2.1, p, 'flacons', 1.25, 4); s.gondole(3.1, -3.3, 2.1, p, 'boites', 1.25, 4); s.M.cyl(5.9, -4.6, 0, 1.3, 0.03, P.acier, R_METAL, n=8); [s.M.box(5.62, -4.88, z, 6.18, -4.32, z + 0.03, P.blanc, R_MAT) for z in (0.3, 0.7, 1.1)]; [s.M.cyl(5.7 + 0.12 * k, -4.6, z, z + 0.16, 0.035, p[k % 9], (0.25, 0, 0), n=10) for k in range(5) for z in (0.33, 0.73, 1.13)]
    bs = {'haut': lin('#7fb7a6'), 'bas': lin('#e8ebe9'), 'blouse': 1}; s.gens([(-1.3, -1.15, 0, 'discute', dict(bs, **SER)), (1.5, -1.15, 10, 'debout', dict(bs, coiffure='court')), (-1.45, -2.95, 180, 'achete'), (1.2, -3.0, 175, 'discute'), (-6.0, -2.4, 230, 'regarde_bas'), (5.6, -1.4, 170, 'vitrine'), (-3.0, -4.6, 60, 'marche', {'sac': 'main'}), (0.4, -4.4, 200, 'debout')]); s.plante(-6.7, -5.6, 1.1)

def epicerie(s):
    p = PAL['epicerie']; ch = lin('#7a5230'); s.piece(lin('#a9835a'), lin('#e9dfc8'), bois=True, bandeau=lin('#2f4a3c'), spots=True, lum=3.2); s.mural(-7.0, 0.6, p, ['boites', 'flacons'], socle=ch, fronton=None); s.mural(4.2, 7.0, p, 'flacons', socle=ch)
    s.caisse(1.0, -1.35, 2.9, ch, P.marbre_b, prof=0.8); s.G.box(1.05, -2.1, 1.02, 2.5, -1.45, 1.38, (1, 1, 1)); [s.M.cyl(1.25 + 0.25 * i, -1.8, 1.03, 1.03 + 0.12, 0.1, [lin('#e3b75a'), lin('#d9903f'), lin('#efe2b8')][i % 3], R_MAT, n=16) for i in range(5)]
    s.cageots(-6.6, -3.5, 5); s.cageots(-3.0, -3.5, 4); s.cageots(3.2, -3.6, 5); s.flanc(-1, -5.2, -0.8, p, 'boites'); s.flanc(1, -5.2, -0.8, p, 'flacons'); [s.suspension(x, -1.8, 2.25, 0.17, lin('#24493a')) for x in (1.4, 2.4, 3.4)]
    s.gens([(2.0, -0.95, 0, 'discute', {'haut': lin('#2f4a3c'), 'bas': lin('#2b2f36')}), (2.3, -2.75, 180, 'achete'), (-4.9, -4.5, 180, 'regarde_bas'), (-1.4, -4.6, 190, 'regarde_bas', {'coiffure': 'long'}), (0.3, -2.4, 215, 'vitrine'), (5.0, -4.8, 170, 'debout', {'sac': 'cabas'}), (-6.0, -1.5, 180, 'vitrine')])

def supermarche(s, hyper=False):
    p = PAL['epicerie'] + PAL['maison'][:3] + PAL['sport'][:2]; v = lin('#33473f') if not hyper else lin('#26364a'); s.piece(lin('#d5d2ca'), lin('#ece8df'), bandeau=v, lum=4.4); s.mural(-7.4, 7.4, p, ['boites', 'flacons', 'boites'], h=2.1, fronton=v)
    for r, y in enumerate((-2.1, -3.7)): [s.gondole(x, y, 2.6, p, k, 1.5, 4, v) for x, k in ((-7.0 + 0.2 * r, 'boites'), (-3.6 + 0.2 * r, 'flacons'), (1.0, 'boites'), (4.3, 'flacons'))]
    s.cageots(-6.9, -5.3, 4); s.cageots(-4.3, -5.3, 4)
    for x in (2.4, 5.0): s.caisse(x, -5.0, 1.7, lin('#d9d4c8'), P.anthracite, h=0.92)
    s.gens([(3.2, -4.75, 0, 'debout', {'haut': v}), (5.8, -4.75, 0, 'discute', {'haut': v, 'coiffure': 'queue'}), (0.2, -4.4, 200, 'marche', {'sac': 'cabas'}), (-0.4, -2.9, 90, 'vitrine'), (-5.6, -2.9, 0, 'marche'), (2.6, -2.9, 180, 'debout', {'coiffure': 'long'}), (-1.5, -4.9, 280, 'regarde_bas'), (-0.3, -1.3, 180, 'vitrine'), (6.7, -2.8, 200, 'achete')])
    if hyper: [(s.M.box(x, -1.9, 2.45, x + 1.8, -1.86, 2.95, c, R_MAT), [s.M.cyl(x + q, -1.88, 2.95, HT, 0.006, P.acier, R_METAL, n=4) for q in (0.2, 1.6)]) for x, c in ((-6.4, lin('#5f7f3d')), (-3.0, lin('#a8462f')), (1.6, lin('#46607e')), (4.7, lin('#b8713a')))]

def mode(s):
    p = PAL['mode']; s.piece(lin('#b08d64'), lin('#ebe6dc'), bois=True, spots=True, lum=3.6); ch = P.chene
    for x in (-7.0, -4.4, 2.8, 5.2): portant(s.env, x, -0.45, 1.9, p, 1.6); s.M.box(x, -0.4, 1.95, x + 1.9, -0.03, 1.99, ch, R_MAT); [pile(s.env, x + 0.08 + 0.36 * i, -0.36, 1.99, 2 + i % 3, 0.3, 0.3, 0.05, p) for i in range(5)]; s.L.box(x, -0.10, 1.93, x + 1.9, -0.06, 1.95, P.chaud2, EM(5))
    s.mural(-2.2, 2.2, p, 'plis', h=1.9, rangs=5, mod=1.1); [(tablette(s.env, x, -3.4, 1.8, 0.9, 0.78, ch), [pile(s.env, x + 0.12 + 0.42 * i, -3.3 + 0.4 * j, 0.78, 3 + (i + j) % 3, 0.34, 0.32, 0.045, p) for i in range(4) for j in range(2)]) for x in (-4.6, -0.9)]
    [mannequin(s.env, x, y, 0, a, b) for x, y, a, b in ((-6.3, -3.2, p[1], p[2]), (-5.6, -2.8, p[6], p[7]), (2.3, -3.1, p[4], p[3]))]; portant(s.env, 3.4, -3.0, 1.7, p, 1.4); s.caisse(5.4, -2.7, 1.7, p[7], ch); s.M.box(7.2, -4.6, 0.1, 7.44, -3.4, 2.2, P.acier, R_POLI)
    s.gens([(6.1, -2.3, 0, 'debout', {'haut': lin('#1f2126'), 'coiffure': 'chignon'}), (6.0, -4.0, 180, 'achete', {'coiffure': 'long'}), (-3.4, -4.2, 180, 'regarde_bas'), (-3.4, -1.3, 180, 'vitrine', {'coiffure': 'long'}), (0.9, -1.6, 170, 'debout'), (1.4, -4.6, 250, 'marche', {'sac': 'main', 'robe': True, 'coiffure': 'long'}), (3.6, -1.4, 180, 'vitrine')]); s.plante(-6.9, -5.0, 1.1)

def luxe(s):
    p = PAL['luxe']; s.piece(lin('#c9bfae'), lin('#6b5646'), carre=1.2, spots=True, lum=4.2, plafond='#d9d0c0'); M, L, G = s.M, s.L, s.G
    for i in range(7): x = -7.0 + i * 2.02; M.box(x, -0.04, 0.5, x + 1.8, 0, 2.6, lin('#8a6a4c'), R_MAT); [M.box(q, -0.34, 0.5, q + 0.05, 0, 2.62, lin('#2a1f1b'), R_MAT) for q in (x, x + 1.75)]; M.box(x, -0.34, 0.45, x + 1.8, 0, 0.62, lin('#2a1f1b'), R_MAT); M.box(x, -0.34, 2.58, x + 1.8, 0, 2.66, lin('#2a1f1b'), R_MAT); [(M.box(x + 0.06, -0.33, z, x + 1.74, -0.02, z + 0.025, P.laiton, R_METAL), L.box(x + 0.08, -0.05, z + 0.60, x + 1.72, -0.03, z + 0.62, P.chaud, EM(7)), [(M.box(x + 0.2 + 0.55 * k, -0.26, z + 0.025, x + 0.5 + 0.55 * k, -0.12, z + 0.25, p[(i + k) % 6], (0.35, 0, 0)), M.cyl(x + 0.35 + 0.55 * k, -0.19, z + 0.25, z + 0.28, 0.07, P.laiton, R_METAL, n=10)) for k in range(3)]) for z in (0.62, 1.28, 1.94)]
    for x in (-5.6, -2.6, 0.6, 3.6): M.box(x, -3.1, 0.1, x + 1.9, -2.4, 0.82, lin('#33241d'), (0.25, 0, 0)); M.box(x - 0.01, -3.11, 0.80, x + 1.91, -2.39, 0.84, P.laiton, R_METAL); G.box(x + 0.01, -3.09, 0.84, x + 1.89, -2.41, 1.14, (1, 1, 1)); M.box(x + 0.08, -3.0, 0.84, x + 1.82, -2.5, 0.87, lin('#e9e2d3'), R_MAT2); [(M.cyl(x + 0.3 + 0.32 * k, -2.75, 0.87, 0.93, 0.05, lin('#e9e2d3'), R_MAT2, n=14), M.cyl(x + 0.3 + 0.32 * k, -2.75, 0.93, 0.965, 0.045, [P.laiton, P.acier][k % 2], R_METAL, n=16)) for k in range(5)]
    s.tapis(-3.4, 3.4, -5.6, -3.7, lin('#5a1f28')); [s.suspension(x, -2.75, 2.35, 0.13, P.laiton) for x in (-4.65, -1.65, 1.55, 4.55)]
    noir = {'haut': lin('#eef0f2'), 'bas': lin('#17181c'), 'blazer': 1}; s.gens([(-4.6, -1.9, 0, 'discute', dict(noir, coiffure='chignon')), (1.6, -1.9, 0, 'debout', noir), (-4.4, -3.9, 180, 'regarde_bas', {'robe': True, 'coiffure': 'long', 'haut': lin('#d9cbb3')}), (1.2, -4.0, 180, 'regarde_bas'), (2.1, -4.05, 190, 'debout', {'coiffure': 'chignon', 'sac': 'main'}), (6.0, -1.6, 180, 'vitrine')]); s.plante(6.7, -4.6, 1.15); s.plante(-6.8, -4.6, 1.15)

def brico(s):
    p = PAL['brico']; o = lin('#a34f22'); s.piece(lin('#a5a29a'), lin('#d9d6ce'), carre=3.0, lum=4.4, bandeau=lin('#33475e')); s.mural(-7.4, 0.2, p, 'boites', h=2.3, rangs=4, socle=P.anthracite, fronton=o); M = s.M
    for i in range(10): x = 0.7 + i * 0.32; [M.box(x, -0.5 + 0.03 * k, 0.02, x + 0.26, -0.47 + 0.03 * k, 2.5 - 0.12 * (i % 3), mix(P.chene, P.bois, s.r.random()), R_MAT2) for k in range(9)]
    s.mural(4.2, 7.4, p, 'flacons', h=2.3, rangs=5, socle=P.anthracite, fronton=o)
    for x, k in ((-6.6, 'boites'), (-3.2, 'flacons')): s.gondole(x, -2.6, 2.7, p, k, 1.5, 4, o)
    for j in range(3):
        for i in range(3): M.cyl(1.2 + 0.42 * i, -2.9 + 0.0 * j, 0.36 * j, 0.36 * j + 0.33, 0.18, [lin('#e3ddd0'), lin('#33475e'), lin('#d8b13c')][(i + j) % 3], (0.35, 0, 0), n=18)
    M.box(2.9, -3.2, 0, 4.4, -2.4, 0.14, P.bois, R_MAT); [M.box(2.95 + 0.48 * (i % 3), -3.15, 0.14 + 0.14 * (i // 3), 3.38 + 0.48 * (i % 3), -2.45, 0.27 + 0.14 * (i // 3), lin('#cfc8b8'), R_MAT2) for i in range(12)]; s.caisse(5.2, -3.0, 1.9, o, P.anthracite)
    s.gens([(6.1, -2.6, 0, 'debout', {'haut': o}), (-0.1, -3.4, 200, 'marche'), (-5.2, -3.7, 180, 'vitrine'), (-2.0, -3.8, 170, 'regarde_bas'), (2.3, -1.4, 180, 'vitrine'), (5.7, -4.3, 180, 'achete'), (-2.9, -1.3, 180, 'debout')])

def tech(s):
    p = PAL['tech']; s.piece(lin('#cfcac0'), lin('#e9e7e2'), carre=1.2, lum=4.4, bandeau=lin('#2b2f36')); M, L = s.M, s.L
    for i, c in enumerate(('#7fa6c9', '#d59a5b', '#6fae93', '#8b84b5', '#c97f6b')): x = -7.0 + i * 1.9; M.box(x, -0.09, 1.0, x + 1.7, -0.02, 1.98, P.noir, R_MAT); [L.box(x + 0.03, -0.095, 1.03 + 0.092 * q, x + 1.67, -0.09, 1.03 + 0.092 * (q + 1), mix(lin(c), (0.02, 0.05, 0.12) if q < 4 else (1.0, 0.92, 0.8), [.75, .6, .5, .35, .75, .55, .4, .25, .12, 0][q]), EM(1.5)) for q in range(10)]; L.cyl(x + 1.1, -0.097, 1.35, 1.36, 0.01, P.blanc, EM(1), n=5); M.box(x - 0.05, -0.5, 0.35, x + 1.75, 0, 0.75, lin('#d9d4c9'), R_MAT)
    s.mural(3.0, 7.2, p, 'boites', h=1.95, rangs=5)
    for x, y in ((-5.6, -2.9), (-2.0, -2.9), (1.6, -2.9)):
        tablette(s.env, x, y - 0.5, 2.5, 1.0, 0.86, P.chene)
        for k in range(4): u = x + 0.15 + 0.6 * k; M.box(u, y - 0.38, 0.86, u + 0.36, y - 0.14, 0.876, P.acier, R_METAL); M.box(u, y - 0.14, 0.876, u + 0.36, y - 0.125, 1.11, P.acier, R_METAL); L.box(u + 0.01, y - 0.143, 0.89, u + 0.35, y - 0.14, 1.10, lin(('#9cc3e0', '#e5c79a', '#a9d3bf', '#c6bfe0')[k]), EM(1.6)); [M.box(u + 0.04 + 0.12 * q, y + 0.12, 0.86, u + 0.11 + 0.12 * q, y + 0.27, 0.87, P.noir, R_POLI) for q in range(3)]
    s.caisse(5.3, -2.7, 1.8, lin('#efece4'), P.chene); s.gens([(6.2, -2.3, 0, 'debout', {'haut': lin('#26364a')}), (-4.6, -4.0, 180, 'regarde_bas'), (-0.9, -2.0, 0, 'discute', {'haut': lin('#26364a'), 'coiffure': 'queue'}), (-0.7, -4.05, 185, 'regarde_bas', {'coiffure': 'long'}), (2.9, -4.0, 170, 'telephone'), (4.5, -1.4, 180, 'vitrine'), (-5.4, -1.5, 180, 'debout')]); s.plante(-6.9, -4.9)

def maison(s):
    p = PAL['maison']; s.piece(lin('#b9966a'), lin('#e6dfd0'), bois=True, spots=True, lum=3.6); M = s.M
    def canape(x, y, c, w=1.0, r=0):
        with place(s.env, x, y, r): M.box(-w, -0.42, 0.12, w, 0.45, 0.42, c, R_MAT2); M.box(-w, 0.26, 0.42, w, 0.46, 0.86, c, R_MAT2); [M.box(a, -0.42, 0.12, b, 0.46, 0.62, c, R_MAT2) for a, b in ((-w - 0.16, -w), (w, w + 0.16))]; [M.box(-w + w * k + 0.02, -0.41, 0.42, w * k - 0.02, 0.26, 0.55, mix(c, (1, 1, 1), 0.14), R_MAT2) for k in (1, 2)]; [M.box(q - 0.17, 0.10, 0.55, q + 0.17, 0.24, 0.86, d, R_MAT2) for q, d in ((-w * 0.6, p[4]), (w * 0.6, p[0]))]
    s.tapis(-5.9, -2.3, -4.2, -1.7, lin('#cfc2a6')); canape(-4.1, -1.6, p[3]); canape(-5.9, -3.0, p[1], 0.5, 90); M.box(-4.7, -3.2, 0.32, -3.5, -2.6, 0.37, P.chene, R_MAT); [M.cyl(a, b, 0, 0.32, 0.02, P.anthracite, R_METAL, n=6) for a in (-4.6, -3.6) for b in (-3.1, -2.7)]; M.cyl(-4.1, -2.9, 0.37, 0.55, 0.05, p[4], R_MAT, n=14)
    [(M.box(x, -0.05, 1.45, x + w, -0.01, 1.45 + h, P.bois_f, R_MAT), M.box(x + 0.05, -0.055, 1.5, x + w - 0.05, -0.05, 1.4 + h, c, R_MAT2)) for x, w, h, c in ((-5.3, 0.9, 1.1, p[0]), (-4.2, 0.7, 0.8, p[1]), (-3.3, 0.7, 0.8, p[4]))]; s.mural(-1.6, 1.9, p, ['plis', 'boites', 'flacons'], h=1.95, rangs=4, mod=1.16)
    M.box(2.6, -2.5, 0.72, 4.8, -1.5, 0.77, P.chene, R_MAT); [M.box(a, b, 0, a + 0.07, b + 0.07, 0.72, P.bois_f, R_MAT) for a in (2.7, 4.63) for b in (-2.4, -1.67)]; [chaise_bistro(s.env, x, y, r, P.bois_f) for x, y, r in ((3.1, -2.75, 180), (4.1, -2.75, 180), (3.1, -1.2, 0), (4.1, -1.2, 0))]; [s.suspension(x, -2.0, 2.0, 0.24, c) for x, c in ((3.2, p[4]), (4.2, p[4]))]; [M.cyl(3.1 + 0.55 * k, -2.0, 0.77, 0.79, 0.13, P.blanc, R_POLI, n=20) for k in range(3)]
    s.caisse(5.5, -2.9, 1.7, lin('#8a9a83'), P.chene); s.plante(-6.8, -0.8, 1.3); s.plante(2.2, -0.6, 1.1); s.mural(5.2, 7.2, p, 'plis', h=1.95, rangs=4, mod=1.0)
    s.gens([(6.3, -2.5, 0, 'debout', {'haut': lin('#5f7480')}), (-1.9, -3.4, 250, 'debout'), (-1.2, -3.55, 235, 'discute', {'coiffure': 'long'}), (0.4, -1.5, 180, 'vitrine'), (2.0, -3.6, 210, 'regarde_bas', {'coiffure': 'chignon'}), (6.2, -4.3, 180, 'achete')])

def sport(s):
    p = PAL['sport']; b = lin('#23456e'); s.piece(lin('#b7b4ad'), lin('#e6e4de'), carre=1.5, lum=4.2, bandeau=b); s.mural(-7.2, -1.2, p, 'boites', h=2.0, rangs=6, prof=0.36, fronton=b); M = s.M
    for x in (-0.6, 1.7): portant(s.env, x, -0.45, 2.0, p, 1.7); s.M.box(x, -0.4, 2.0, x + 2.0, -0.03, 2.04, P.acier, R_METAL)
    for k in range(3):   # vélos au mur
        with place(s.env, 4.9 + 0.9 * k, -0.5 - 0.5 * k): [M.cyl(0, 0, 0, 0.001, 0.001, P.noir, R_MAT, n=4)]; c = p[(k * 2) % 6]; H = s.env.H; yy = -0.6 - 0.55 * k; xx = 4.6 + 0.55 * k
        for dx in (0, 1.05): [H.capsule((xx + dx + 0.34 * math.cos(a), yy, 0.35 + 0.34 * math.sin(a)), (xx + dx + 0.34 * math.cos(a + 0.42), yy, 0.35 + 0.34 * math.sin(a + 0.42)), 0.022, 0.022, P.noir, R_MAT, n=5) for a in [i * 0.4189 for i in range(15)]]
        [H.capsule((xx + a, yy, z), (xx + e, yy, f), 0.02, 0.02, c, (0.3, 0, 0), n=7) for a, z, e, f in ((0, .35, .42, .38), (.42, .38, .28, .86), (.28, .86, .92, .84), (.42, .38, .92, .84), (0, .35, .28, .8), (1.05, .35, .9, .98))]; H.capsule((xx + .18, yy, .94), (xx + .4, yy, .95), 0.035, 0.03, P.noir, R_MAT, n=7); H.capsule((xx + .9, yy - .2, 1.0), (xx + .9, yy + .2, 1.0), 0.016, 0.016, P.noir, R_MAT, n=6)
    [mannequin(s.env, x, -2.9, 0.12, a, d) for x, a, d in ((-1.2, p[1], p[3]), (-0.4, p[0], p[2]))]; M.box(-1.7, -3.3, 0, 0.1, -2.5, 0.12, P.blanc, R_MAT); s.gondole(-6.4, -2.9, 2.6, p, 'boites', 1.2, 3, b); M.box(1.4, -3.3, 0.05, 2.9, -2.5, 0.35, P.acier, R_MAT)
    [s.env.F.ellipsoid((1.55 + 0.24 * (i % 6), -3.15 + 0.24 * (i // 6), 0.44 + 0.08 * s.r.random()), 0.12, 0.12, 0.12, p[s.r.randrange(6)], (0.45, 0, 0), n=14, m=9) for i in range(18)]; s.caisse(5.2, -3.4, 1.8, b, P.anthracite)
    s.gens([(6.1, -3.0, 0, 'debout', {'haut': b}), (-5.1, -4.0, 180, 'regarde_bas'), (-3.2, -1.3, 180, 'vitrine'), (0.9, -1.4, 180, 'vitrine', {'coiffure': 'queue'}), (3.6, -1.7, 150, 'debout'), (4.2, -4.4, 160, 'marche', {'sac': 'dos'}), (-2.6, -4.6, 90, 'marche', {'coiffure': 'queue'})])

def _comptoir_vitre(s, x0, x1, y, corps, quoi):
    M, G, L = s.M, s.G, s.L; M.box(x0, y - 0.75, 0.05, x1, y, 0.55, corps, R_MAT); M.box(x0, y - 0.72, 0.55, x1, y, 0.58, P.marbre_b, R_POLI); M.box(x0, y - 0.45, 0.86, x1, y, 0.88, P.blanc, R_POLI); M.box(x0 - 0.02, y - 0.55, 1.2, x1 + 0.02, y + 0.02, 1.24, P.marbre_b, R_POLI); G.box(x0, y - 0.76, 0.56, x1, y - 0.745, 1.2, (1, 1, 1)); L.box(x0 + 0.03, y - 0.5, 1.18, x1 - 0.03, y - 0.46, 1.198, P.chaud2, EM(8)); u = x0 + 0.14
    while u < x1 - 0.12: quoi(u, y - 0.58, 0.58); quoi(u, y - 0.32, 0.58); quoi(u, y - 0.3, 0.88); u += 0.22

def boulangerie(s):
    p = PAL['pain']; s.piece(lin('#d6c6aa'), lin('#efe4cd'), carre=0.4, spots=True, lum=3.6, plinthe=P.bois_f); H, M = s.env.H, s.M; bois = P.bois_f
    for i in range(6):   # échelles à baguettes
        x = -4.6 + 1.55 * i; M.box(x, -0.45, 0.9, x + 1.42, 0, 1.0, bois, R_MAT); [M.box(q, -0.45, 0.9, q + 0.04, 0, 2.75, bois, R_MAT) for q in (x, x + 1.38)]; M.box(x, -0.04, 0.9, x + 1.42, 0, 2.75, lin('#a77c4f'), R_MAT); s.L.box(x + 0.05, -0.44, 2.7, x + 1.37, -0.40, 2.73, P.chaud2, EM(6))
        if i % 2 == 0: [H.capsule((x + 0.13 + 0.095 * k, -0.30 + 0.03 * (k % 2), 1.05), (x + 0.15 + 0.095 * k, -0.10, 1.78 + 0.05 * (k % 3)), 0.036, 0.03, p[k % 5], R_MAT2, n=9) for k in range(13)]; [H.ellipsoid((x + 0.22 + 0.24 * k, -0.22, 2.12), 0.11, 0.15, 0.075, p[k % 5], R_MAT2, n=12, m=7) for k in range(5)]; M.box(x, -0.42, 2.0, x + 1.42, 0, 2.04, bois, R_MAT)
        else: [(M.box(x, -0.42, z, x + 1.42, 0, z + 0.03, bois, R_MAT), [H.ellipsoid((x + 0.2 + 0.25 * k, -0.22, z + 0.10), 0.12, 0.14, 0.08, p[(k + i) % 5], R_MAT2, n=12, m=7) for k in range(5)]) for z in (1.0, 1.42, 1.84, 2.26)]
    cr = C('#8c3b32', '#e9d3a0', '#5a3422', '#d98f8f', '#c98d47', '#f3ead6')
    def gat(u, y, z): c = cr[s.r.randrange(6)]; k = s.r.random(); (M.cyl(u, y, z, z + 0.05, 0.07, lin('#c08848'), R_MAT2, n=14), M.cyl(u, y, z + 0.05, z + 0.075, 0.06, c, (0.25, 0, 0), n=14)) if k < 0.5 else H.ellipsoid((u, y, z + 0.045), 0.09, 0.06, 0.05, p[s.r.randrange(5)], R_MAT2, n=10, m=6) if k < 0.8 else M.box(u - 0.08, y - 0.045, z, u + 0.08, y + 0.045, z + 0.06, c, (0.3, 0, 0))
    _comptoir_vitre(s, -4.4, 1.6, -1.7, lin('#7d5a3a'), gat); s.caisse(1.8, -1.7, 1.6, lin('#7d5a3a'), P.marbre_b); [s.suspension(x, -2.0, 2.3, 0.18, P.laiton) for x in (-3.8, -2.0, -0.2, 1.6)]
    for x, y in ((5.2, -2.2), (6.3, -3.9)): table_ronde(s.env, x, y, 0.38, 0.74, P.bois, P.marbre_b); chaise_bistro(s.env, x - 0.6, y, 90, P.bois_f); chaise_bistro(s.env, x + 0.6, y, -90, P.bois_f); M.cyl(x + 0.1, y, 0.74, 0.82, 0.04, P.blanc, R_POLI, n=14); M.cyl(x - 0.15, y + 0.05, 0.74, 0.755, 0.1, P.blanc, R_POLI, n=16)
    t = {'haut': lin('#f1ede4'), 'bas': lin('#33363c'), 'tablier': 1}; s.gens([(-2.2, -1.2, 0, 'discute', dict(t, coiffure='chignon')), (2.6, -1.25, 0, 'debout', t), (-2.0, -3.1, 180, 'vitrine'), (2.4, -3.2, 180, 'achete', {'coiffure': 'long'}), (3.2, -4.0, 185, 'debout'), (4.6, -2.2, 90, 'assis', {'assis': 1}), (-5.6, -3.0, 130, 'marche', {'sac': 'cabas'})]); s.plante(-6.7, -1.0, 1.2)

def _salle(s, tables, nappe=None):
    M = s.M
    for x, y in tables:
        table_ronde(s.env, x, y, 0.45, 0.75, P.bois, nappe or P.chene); [chaise_bistro(s.env, x + a, y + b, r, P.bois_f) for a, b, r in ((-0.68, 0, 90), (0.68, 0, -90))]; M.cyl(x, y, 0.75, 0.9, 0.03, lin('#cfd8d2'), R_POLI, n=10); s.env.F.ellipsoid((x, y, 0.95), 0.06, 0.06, 0.05, P.vert2, R_MAT, n=7, m=5); [(M.cyl(x + a, y, 0.75, 0.765, 0.12, P.blanc, R_POLI, n=20), M.cyl(x + a * 1.0, y + 0.2, 0.75, 0.87, 0.03, lin('#e4e8e8'), R_POLI, n=10)) for a in (-0.24, 0.24)]

def cafe(s):
    s.piece(lin('#8f6a45'), lin('#d8c6a5'), bois=True, spots=True, lum=3.4, bandeau=lin('#3a2c22')); M = s.M; p = PAL['pain']; bois = P.bois_f; [(M.box(-4.8, -0.32, z, 2.2, 0, z + 0.04, bois, R_MAT), s.L.box(-4.7, -0.05, z - 0.03, 2.1, -0.03, z - 0.01, P.chaud, EM(6)), [M.cyl(-4.6 + 0.2 * k, -0.17, z + 0.04, z + 0.20 + 0.08 * (k % 3), 0.05, [P.blanc, lin('#6b8f7a'), lin('#c79a4c'), lin('#7a4a2b')][k % 4], (0.2, 0, 0), n=12) for k in range(34)]) for z in (1.55, 2.05)]
    M.box(-4.8, -0.5, 0, 2.2, 0, 0.95, bois, R_MAT); M.box(-3.2, -0.48, 0.95, -2.2, -0.1, 1.4, P.acier, R_METAL); M.box(-3.1, -0.52, 1.02, -2.3, -0.48, 1.2, P.noir, R_MAT)
    _comptoir_vitre(s, -2.0, 0.6, -1.75, lin('#33473f'), lambda u, y, z: s.env.H.ellipsoid((u, y, z + 0.045), 0.09, 0.06, 0.05, p[s.r.randrange(5)], R_MAT2, n=10, m=6)); s.caisse(0.7, -1.75, 1.5, lin('#33473f'), P.marbre_b, prof=0.75, h=1.2); s.caisse(-4.6, -1.75, 2.5, lin('#33473f'), P.marbre_b, prof=0.75, h=1.2, ecran=False); [s.suspension(x, -2.1, 2.3, 0.16, lin('#24493a')) for x in (-4, -2.4, -0.8, 0.8)]
    _salle(s, ((4.0, -1.6), (6.0, -1.4), (4.9, -3.5), (-5.6, -3.9), (-2.6, -4.3))); t = {'haut': lin('#2b2f36'), 'bas': lin('#2b2f36')}; s.gens([(-1.0, -1.25, 0, 'discute', t), (1.5, -1.25, 0, 'debout', dict(t, coiffure='queue')), (1.4, -3.2, 180, 'achete'), (0.5, -3.1, 175, 'debout', {'coiffure': 'long'}), (3.32, -1.6, 90, 'assis', {}), (4.68, -1.6, -90, 'assis', {'coiffure': 'long'}), (5.58, -3.5, -90, 'assis', {}), (-6.28, -3.9, 90, 'assis', {'coiffure': 'chignon'}), (6.68, -1.4, -90, 'assis', {})]); s.plante(-6.7, -0.8, 1.3)

def restaurant(s):
    s.piece(lin('#7d5a3a'), lin('#4a3a30'), bois=True, spots=True, lum=3.4, plafond='#cfc4b0'); M = s.M; bois = P.bois_f
    [(M.box(-7.0, -0.32, z, -1.6, 0, z + 0.04, bois, R_MAT), s.L.box(-6.9, -0.05, z - 0.03, -1.7, -0.03, z - 0.01, P.chaud, EM(6)), [(M.cyl(-6.85 + 0.135 * k, -0.17, z + 0.04, z + 0.26, 0.036, [lin('#26382c'), lin('#4a1f24'), lin('#b98a3a')][k % 3], (0.12, 0, 0), n=12), M.cyl(-6.85 + 0.135 * k, -0.17, z + 0.26, z + 0.36, 0.014, lin('#1f2a22'), (0.12, 0, 0), n=8)) for k in range(39)]) for z in (1.25, 1.75, 2.25)]; s.caisse(-6.6, -1.5, 4.6, lin('#5a3a28'), P.marbre_n, prof=0.7, h=1.1); [s.suspension(x, -1.8, 2.2, 0.15, P.laiton) for x in (-6, -4.6, -3.2)]
    M.box(-0.8, -0.06, 1.0, 6.6, 0, 2.3, lin('#2a211c'), R_MAT); s.G.box(-0.7, -0.08, 1.05, 6.5, -0.07, 2.25, (1, 1, 1)); M.box(-0.8, -0.35, 0.95, 6.6, 0, 1.0, P.acier, R_METAL); s.L.box(-0.6, -0.05, 2.15, 6.4, -0.03, 2.2, P.chaud2, EM(7)); [M.cyl(-0.3 + 0.5 * k, -0.06, 1.7, 1.76, 0.12, [P.acier, lin('#a8622f')][k % 2], R_METAL, n=18) for k in range(14)]; M.box(-0.8, -0.55, 0, 6.6, -0.05, 0.45, lin('#7a2f2a'), R_MAT2); M.box(-0.8, -0.18, 0.45, 6.6, -0.05, 0.95, lin('#7a2f2a'), R_MAT2)
    T = ((0.6, -1.4), (3.0, -1.4), (5.4, -1.4), (-4.4, -3.8), (-1.2, -3.7), (2.0, -3.8), (5.2, -3.8)); _salle(s, T, P.blanc); [s.suspension(x, y, 2.1, 0.2, lin('#7a2f2a')) for x, y in T[:3]]
    t = {'haut': lin('#f1ede4'), 'bas': lin('#1f2126')}; s.gens([(-4.6, -1.0, 0, 'debout', t), (-2.7, -2.5, 60, 'marche', dict(t, coiffure='queue')), (-0.08, -1.4, 90, 'assis', {}), (1.28, -1.4, -90, 'assis', {'coiffure': 'long'}), (2.32, -1.4, 90, 'assis', {}), (6.08, -1.4, -90, 'assis', {'coiffure': 'chignon'}), (-1.88, -3.7, 90, 'assis', {'coiffure': 'long'}), (-0.52, -3.7, -90, 'assis', {}), (5.88, -3.8, -90, 'assis', {}), (4.52, -3.8, 90, 'assis', {'coiffure': 'long'}), (1.32, -3.8, 90, 'assis', {})]); s.plante(7.0, -0.7, 1.2)


def voiture3d(x, y, cap, teinte, suv=False):
    """Voiture générique (aucun modèle réel) : carrosserie lissée par sections, vitrages, roues à rayons, phares ; x, y au sol, cap en degrés, longueur 4,4 m."""
    def mat(n, c, r, me=0.0, coat=0.0, em=None):
        m = bpy.data.materials.new('auto_' + n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me
        if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = coat
        if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
        return m
    k = 0.16 if suv else 0.0
    S = [(2.27, .40, .60, .64, .66, .50), (2.14, .26, .70, .76, .84, .62), (1.35, .22, .82, .89, .91, .66), (0.86, .21, .88, .95, .92, .68), (0.12, .21, .92, 1.36 + k, .92, .61), (-0.65, .21, .94, 1.43 + k, .92, .62), (-1.38, .21, .96, 1.36 + k, .92, .59), (-2.0 - k * .6, .23, .97, 1.06 + k * .7, .90, .62), (-2.2 - k * .4, .32, .88, .94, .84, .60), (-2.28 - k * .4, .42, .74, .78, .74, .52)]
    V_, F_, I_ = [], [], []
    for (u, zb, be, zt, w, wt) in S:
        h = [(0, zb), (w * .84, zb), (w, zb + .13), (w * 1.0, (zb + be) / 2 + .04), (w * .955, be), (wt, zt - .045), (wt * .62, zt), (0, zt + .012)]; V_ += [(u, a, z) for a, z in h] + [(u, -a, z) for a, z in h[1:-1][::-1]]
    n = 14
    for i in range(len(S) - 1):
        for j in range(n):
            q = j if j < 7 else 13 - j; vit = (i in (4, 5) and q == 4) or (i in (3, 6) and q in (5, 6)) or (i in (3, 6) and q == 4); F_.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)); I_.append(1 if vit else 0)
    F_ += [tuple(range(n)), tuple((len(S) - 1) * n + j for j in range(n))]; I_ += [0, 0]
    root = bpy.data.objects.new('auto', None); bpy.context.scene.collection.objects.link(root)
    def objet(nom, v, f, mats, idx=None, sub=0):
        me = bpy.data.meshes.new(nom); me.from_pydata(v, [], f); [me.materials.append(m) for m in mats]
        for i, pl in enumerate(me.polygons): pl.use_smooth = True; pl.material_index = idx[i] if idx else 0
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.parent = root
        if nom == 'caisse':   # arêtes de caisse : ceinture, bas de caisse et pavillon tenus par un pli partiel
            cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); T = {4: .55, 10: .55, 2: .35, 12: .35, 5: .5, 9: .5}
            for i, ed in enumerate(me.edges):
                a, b = ed.vertices; cr.data[i].value = T.get(a % 14, 0) if a % 14 == b % 14 else .45 if abs(a - b) in (1, 13) and a // 14 in (3, 4, 6, 7) and a % 14 in (4, 5, 6, 7, 8, 9, 10) else 0
        if sub: d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = sub
        return o
    c = mat('laque', teinte, 0.22, 0.35, 1.0); g = mat('vitre', (0.012, 0.016, 0.02), 0.05); noir = mat('pneu', (0.012, 0.012, 0.013), 0.75); jante = mat('jante', (0.62, 0.63, 0.65), 0.25, 0.9); ph = mat('phare', (0.95, 0.96, 1.0), 0.1, em=1.6); fr = mat('feu', (0.55, 0.02, 0.02), 0.2, em=0.8); objet('caisse', V_, F_, [c, g], I_, 3)
    def disque(m, u, w, z, r, e, seg=36):   # cylindre d'axe Y
        v = [(u + r * math.cos(6.2832 * i / seg), w + d, z + r * math.sin(6.2832 * i / seg)) for d in (-e, e) for i in range(seg)]; objet('roue', v, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg)), tuple(range(seg, 2 * seg))], [m]).data.polygons.foreach_set('use_smooth', [i < seg for i in range(seg + 2)])
    def bloc(m, u0, u1, w0, w1, z0, z1, sub=2): objet('bloc', [(a, b, d) for a in (u0, u1) for b in (w0, w1) for d in (z0, z1)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], [m], None, sub)
    for u in (1.36, -1.42):
        for w in (-1, 1):
            disque(noir, u, w * .80, .35, .385, .115); disque(noir, u, w * .84, .335, .33, .10); disque(jante, u, w * .935, .335, .055, .012, 16)
            for q in range(5): a = 6.2832 * q / 5 + .3; t = .035; e = (math.cos(a), math.sin(a)); objet('rayon', [(u + e[0] * r + e[1] * s_, w * .945, .335 + e[1] * r - e[0] * s_) for r, s_ in ((.03, t), (.03, -t), (.235, -t * .8), (.235, t * .8))], [(0, 1, 2, 3)], [jante])
            seg = 36; objet('jonc', [(u + r * math.cos(6.2832 * i / seg), w * .944, .335 + r * math.sin(6.2832 * i / seg)) for r in (.225, .25) for i in range(seg)], [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], [jante])
    for w in (-1, 1): bloc(ph, 1.98, 2.24, w * .48, w * .80, .60, .72); bloc(fr, -2.22 - k * .5, -2.08, w * .50, w * .84, .78, .90); bloc(c, .42, .62, w * .90, w * 1.06, .93, 1.07)
    for w in (-1, 1):
        for u in (.62, -.42): bloc(noir, u - .008, u + .008, w * .905, w * .9235, .34, .93, 0)
        for u in (-.22, -1.12): bloc(jante, u - .09, u + .09, w * .91, w * .945, .83, .86, 1)
        bloc(noir, 1.0, -1.05, w * .86, w * .925, .20, .27, 0); bloc(noir, -.40, -.33, w * .60, w * .925, .95, 1.36 + k, 0) if False else None
    bloc(noir, 2.05, 2.275, -.48, .48, .36, .52, 1); root.location = (x, y, 0.10); root.rotation_euler = (0, 0, math.radians(cap)); return root


def auto(s):
    p = PAL['tech']; s.piece(lin('#c4c2bd'), lin('#e4e3df'), carre=1.6, lum=4.6, bandeau=lin('#23282f')); M, L = s.M, s.L
    for x0, x1 in ((-7.2, -2.6), (-1.9, 1.9), (2.6, 7.2)): M.box(x0, -0.10, 0.5, x1, -0.02, 2.5, lin('#2c3138'), R_MAT); [L.box(a, -0.11, b, c, -0.09, d, P.chaud2, EM(5)) for a, b, c, d in ((x0, 2.5, x1, 2.53), (x0, 0.47, x1, 0.5))]
    for x in (-6.6, -5.5, -4.4, -3.3):   # jantes au mur
        for r, c, e in ((0.36, P.noir, 0.0), (0.27, P.acier, 0.02), (0.20, P.noir, 0.03), (0.06, P.acier, 0.05)): s.env.H.ellipsoid((x, -0.17 - e, 1.5), r, 0.035, r, c, R_METAL if c is P.acier else R_MAT, n=36, m=8)
    [M.box(3.0 + 0.62 * k, -0.13, 1.1, 3.5 + 0.62 * k, -0.10, 1.95, lin(c), (0.15, 0.3, 0.6)) for k, c in enumerate(('#8f2b2b', '#24466e', '#e8e6e0', '#3c4147', '#a88b52', '#2f5a48'))]   # nuancier de laques
    for x in (-2.6, 2.6): M.cyl(x, -2.35, 0, 0.10, 2.3, lin('#f0efeb'), R_POLI, n=72); L.cyl(x, -2.35, 0.01, 0.05, 2.315, P.chaud2, EM(3), n=72)
    voiture3d(-2.6, -2.35, -152, lin('#8f2b2b')); voiture3d(2.6, -2.35, -32, lin('#2b4f7c'), True)
    s.plante(-7.0, -0.7, 1.2); s.plante(7.0, -0.7, 1.2); t = {'haut': lin('#23282f'), 'bas': lin('#23282f')}; s.gens([(-0.35, -2.0, 60, 'discute', dict(t, coiffure='queue')), (0.3, -2.15, -110, 'debout'), (-5.4, -1.2, 180, 'vitrine', {'coiffure': 'long'}), (5.6, -3.9, 200, 'marche', {'coiffure': 'chignon'}), (5.2, -1.2, 180, 'vitrine')])


CAT = {'pharmacie': pharmacie, 'epicerie': epicerie, 'supermarche': supermarche, 'hypermarche': lambda s: supermarche(s, True), 'mode': mode, 'luxe': luxe, 'brico': brico, 'tech': tech, 'maison': maison, 'sport': sport, 'boulangerie': boulangerie, 'cafe': cafe, 'restaurant': restaurant, 'auto': auto}


def rendre(id_, a):
    import blender_humains_v3 as V; B.effacer(); V._MATS.clear(); q = types.SimpleNamespace(spp=a.spp, threads=a.fils, rs=1, expo=0.0, soleil=0.0, ciel=0.35, rapide=False); sc = B.regler_rendu(q); sc.render.resolution_x, sc.render.resolution_y = a.w, a.h; sc.render.film_transparent = False
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
    except Exception: pass
    B.lumiere_et_monde(sc, q); s = Sc(id_); CAT[id_](s); s.env.sortir(); s.poser_gens(getattr(s, "foule", []))
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co; cd.lens_unit = 'FOV'; cd.angle = math.radians(66); cd.clip_start = 0.05
    co.location = (0.0, -10.6, 2.35); co.rotation_euler = (Vector((0.0, 0.0, 1.05)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    for x in (-4.5, 0, 4.5): ld = bpy.data.lights.new('douce', 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y, ld.energy, ld.color = 3.6, 2.0, 95, (1, 0.93, 0.83); lo = bpy.data.objects.new('douce', ld); lo.location = (x, -5.6, HT - 0.12); sc.collection.objects.link(lo); lo.visible_camera = False; lo.rotation_euler = (math.radians(24), 0, 0)
    sc.view_settings.exposure = a.expo; f = os.path.join(a.out, 'int_%s.png' % id_); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print('OK', id_, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--w', type=int, default=1680); ap.add_argument('--h', type=int, default=600); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--fils', type=int, default=4); ap.add_argument('--expo', type=float, default=0.45); ap.add_argument('--out', default='/tmp/int'); ap.add_argument('--liste', action='store_true'); a = ap.parse_args()
    if a.liste: print(' '.join(CAT)); sys.exit()
    os.makedirs(a.out, exist_ok=True)
    for i in (a.id.split(',') if a.id else CAT): rendre(i, a)
