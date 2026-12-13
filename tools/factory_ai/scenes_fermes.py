#!/usr/bin/env python3
"""Gabarits extérieur (méthode alignée, losange 6x6, sol plat) et intérieur (coupe iso, toit et murs avant retirés) construits depuis le MÊME dossier de conception.
    /root/imggen/venv/bin/python scenes_fermes.py cochons    -> écrit les gabarits dans travail/v2/gab/"""
import math, os, random, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
import contrat as K
from dossiers_fermes import DOSSIERS, HERBE
from scenes_objets import pig, loc
CLE = (205, 205, 205)
BETON, GRAVIER, TERRE, PAILLE = (186, 186, 180), (158, 156, 148), (104, 80, 58), (190, 160, 92)
ACIER, BOIS, VERT_P = (176, 180, 184), (150, 112, 70), (70, 98, 54)


# ------------------------------------------------------------------ bétail posé en groupes irréguliers (jamais en grille)
def dans(poly, u, v):
    c = False
    for i in range(len(poly)):
        (a, b), (c2, d) = poly[i], poly[(i + 1) % len(poly)]
        if (b > v) != (d > v) and u < (c2 - a) * (v - b) / (d - b) + a: c = not c
    return c


def grappes(poly, n, dmin, rnd, k=3, sigma=2.2):
    us = [p[0] for p in poly]; vs = [p[1] for p in poly]; cs = []
    while len(cs) < k:
        u, v = rnd.uniform(min(us), max(us)), rnd.uniform(min(vs), max(vs))
        if dans(poly, u, v): cs.append((u, v))
    pts = []; t = 0
    while len(pts) < n and t < 40000:
        t += 1; cu, cv = rnd.choice(cs); u, v = rnd.gauss(cu, sigma), rnd.gauss(cv, sigma)
        if dans(poly, u, v) and all(math.hypot(u - a, v - b) >= dmin for a, b in pts): pts.append((u, v))
    return pts


def vache(s, u, v, th, col=(238, 238, 234), tache=(40, 40, 42), pose='stand', E=1.0, z0=0.0, prof=0.0):
    """Vache (E = facteur de lisibilité ; z0 = hauteur du sol : plateforme de traite). pose : stand, lie, graze (tête basse), walk (comme stand)."""
    z = -0.25 if pose == 'lie' else 0.0
    L = lambda f, lat, zz: loc(u, v, th, f * E, lat * E, z0 + zz * E)
    for (f, lat) in ((0.6, -0.22), (0.6, 0.22), (-0.6, -0.22), (-0.6, 0.22)):
        if pose == 'lie': s.ecyl(L(f, lat, 0.4), L(f + 0.3, lat * 1.4, 0.1), 0.07 * E, ombre(col, 0.8), prof=prof - 0.3)
        else: s.ecyl(L(f, lat, 0.7), L(f, lat, 0.0), 0.075 * E, ombre(col, 0.8), prof=prof - 0.3)
    s.ell(*L(0, 0, 0)[:2], z0 + (1.0 + z) * E, 1.05 * E, 0.45 * E, 0.55 * E, th, col, prof=prof)
    s.ell(*L(0.1, 0.12, 0)[:2], z0 + (1.2 + z) * E, 0.5 * E, 0.3 * E, 0.3 * E, th, tache, prof=prof + 0.01)
    tb = pose == 'graze'
    s.ell(*L(1.25 if not tb else 1.35, 0, 0)[:2], z0 + ((1.15 + z) if not tb else 0.35) * E, 0.32 * E, 0.2 * E, 0.22 * E, th, ombre(col, 0.95), prof=prof + 0.02)


def poule(s, u, v, th, col=(236, 226, 208)):
    s.ell(u, v, 0.3, 0.2, 0.12, 0.16, th, col); s.ell(*loc(u, v, th, 0.2, 0, 0)[:2], 0.46, 0.07, 0.06, 0.1, th, ombre(col, 1.0))


def ouvrier(s, u, v, th=0.0, prof=0.0, z0=0.0):
    s.ecyl((u, v, z0), (u, v, z0 + 0.85), 0.11, (46, 62, 96), prof=prof); s.ecyl((u, v, z0 + 0.85), (u, v, z0 + 1.45), 0.17, (200, 120, 40), prof=prof + 0.01)
    s.ell(u, v, z0 + 1.62, 0.12, 0.12, 0.13, th, (222, 180, 150), prof=prof + 0.02)


ROBES = [((228, 152, 148), False, 5), ((238, 176, 168), False, 3), ((206, 124, 112), False, 2), ((166, 98, 66), False, 3), ((184, 112, 82), False, 2), ((222, 160, 140), False, 2)]      # rose, rose clair, rose soutenu, Duroc brun, Pietrain blanc + noir, rose tacheté noir


def robe(rnd):
    r = rnd.choices(ROBES, [x[2] for x in ROBES])[0]; return r[0], r[1]


def porcs(s, zones, n, rnd, E=1.0, dessiner=True):
    """Porcs en groupes irréguliers : ~70 % en grappes serrées, ~30 % isolés (un troupeau réel n'est ni en grille ni en nuage uniforme)."""
    out = []
    for poly in zones:
        n_g = max(1, round(n * 0.7 / len(zones))); n_i = max(1, round(n * 0.3 / len(zones)))
        pts = grappes(poly, n_g, 1.15 * E, rnd, k=2, sigma=0.9 * E)
        us = [p[0] for p in poly]; vs = [p[1] for p in poly]; t = 0
        while len(pts) < n_g + n_i and t < 5000:
            t += 1; u, v = rnd.uniform(min(us), max(us)), rnd.uniform(min(vs), max(vs))
            if dans(poly, u, v) and all(math.hypot(u - a, v - b) >= 2.7 * E for a, b in pts): pts.append((u, v))
        for (u, v) in pts:
            pose = rnd.choice(['stand', 'stand', 'lie', 'eat', 'walk'])
            col, tach = robe(rnd)
            th, ph = rnd.uniform(0, 2 * math.pi), rnd.random()
            if dessiner: pig(s, u, v, th, ph, pose, col, E=E, taches=tach)
            out.append((u, v, pose, col, th, ph))
    return out



PARC = [(1, 1), (59, 1), (59, 23.2), (1, 23.2)]
BAUGE = [(36, 11), (42, 9.5), (48, 11.5), (49.5, 16.5), (43, 18.8), (36.5, 16)]
TROUGHS = (24, 31, 38)
ABRI = (8, 3.5, 19, 10.5)


def parc_porcs(s, rnd, E, n, dessiner=True, occ=()):
    """Troupeau du grand parc : ~9 à l'auge, ~7 dans la bauge, le reste en grappes irrégulières + isolés ; poses variées. Rien sous l'abri, ni sur les auges."""
    out = []; excl = lambda u, v: (u > 44 and v > 5.5) or (ABRI[0] - 3 <= u <= ABRI[2] + 1 and ABRI[1] - 3 <= v <= ABRI[3] + 1.0) or (19 <= u <= 45 and 3.6 <= v <= 5.2)
    from PIL import ImageDraw
    from scipy.spatial import ConvexHull
    cam = s.cam; Hh, Ww = cam.H, cam.W; mk = Image.new('L', (Ww, Hh), 0); dr = ImageDraw.Draw(mk)
    for pts in occ:
        pa = np.array([cam.p(*p) for p in pts]); hl = ConvexHull(pa); dr.polygon([tuple(pa[i]) for i in hl.vertices], fill=255)
    mk = np.asarray(mk) > 0
    def cache(u, v):                                                # le porc serait (en partie) derrière le bâtiment ou un silo : on ne le place pas
        x, y = cam.p(u, v, 0); x, y = int(x), int(y)
        return any(0 <= yy < Hh and 0 <= xx < Ww and mk[yy, xx] for xx, yy in ((x, y), (x, y - 14), (x, y - 26), (x - 22, y - 10), (x + 22, y - 10), (x + 22, y - 24), (x - 22, y - 24)))
    ok = lambda u, v: all(math.hypot(u - a[0], v - a[1]) >= 2.1 for a in out) and not cache(u, v)
    def ajoute(u, v, pose, th):
        col, _ = robe(rnd); ph = rnd.random()
        if dessiner: pig(s, u, v, th, ph, pose, col, E=E)
        out.append((u, v, pose, col, th, ph))
    for cu in TROUGHS:                                              # à l'auge, la tête vers l'auge (cap -v)
        for k in range(3):
            u = cu - 1.6 + k * 1.7 + rnd.uniform(-0.15, 0.15); v = 6.9 + rnd.uniform(-0.15, 0.2)
            if ok(u, v): ajoute(u, v, 'eat', -math.pi / 2)
    t = 0; nb = 0
    while nb < 7 and t < 4000:                                      # dans la boue, couchés
        t += 1; u, v = rnd.uniform(36, 44), rnd.uniform(9.5, 18.8)
        if dans(BAUGE, u, v) and ok(u, v): ajoute(u, v, 'lie', rnd.uniform(0, 6.28)); nb += 1
    zone = [(1.5, 3), (58.5, 3), (58.5, 18.6), (1.5, 18.6)]
    cs = [(uc + rnd.uniform(-1.5, 1.5), vc + rnd.uniform(-1.2, 1.2)) for uc in (6, 15, 24, 33, 42, 52) for vc in (5.5, 11, 16.5)]
    cs = [c for c in cs if dans(zone, *c) and not excl(*c) and not dans(BAUGE, *c)]; rnd.shuffle(cs)
    t = 0; n_g = int((n - len(out)) * 0.62)
    while len(out) < len(TROUGHS) * 3 + nb + n_g and t < 40000:    # grappes serrées
        t += 1; cu, cv = rnd.choice(cs); u, v = rnd.gauss(cu, 3.4), rnd.gauss(cv, 2.6)
        if dans(zone, u, v) and not excl(u, v) and not dans(BAUGE, u, v) and ok(u, v): ajoute(u, v, rnd.choice(['stand', 'walk', 'walk', 'lie', 'lie', 'stand', 'lie']), rnd.uniform(0, 6.28))
    t = 0
    while len(out) < n and t < 40000:                               # isolés, répartis sur tout le parc
        t += 1; u, v = rnd.uniform(2, 58), rnd.uniform(3, 18.6)
        if dans(zone, u, v) and not excl(u, v) and not dans(BAUGE, u, v) and all(math.hypot(u - a[0], v - a[1]) >= 4.5 for a in out): ajoute(u, v, rnd.choice(['stand', 'walk', 'lie', 'stand']), rnd.uniform(0, 6.28))
    return out


PRE = [(1, 1), (59, 1), (59, 23.2), (1, 23.2)]
ABREUVOIRS = ((20, 10), (42, 7))


def parc_vaches(s, rnd, E, n, dessiner=True, occ=()):
    """Troupeau du grand pré : ~70 % en groupes irréguliers, ~30 % isolés ; poses variées (debout, marche, broute, couchée) ; rien derrière le bâtiment."""
    from PIL import ImageDraw
    from scipy.spatial import ConvexHull
    cam = s.cam; Hh, Ww = cam.H, cam.W; mk = Image.new('L', (Ww, Hh), 0); dr = ImageDraw.Draw(mk)
    for pts in occ:
        pa = np.array([cam.p(*p) for p in pts]); hl = ConvexHull(pa); dr.polygon([tuple(pa[i]) for i in hl.vertices], fill=255)
    mk = np.asarray(mk) > 0; out = []
    def cache(u, v):
        x, y = cam.p(u, v, 0); x, y = int(x), int(y)
        return any(0 <= yy < Hh and 0 <= xx < Ww and mk[yy, xx] for xx, yy in ((x, y), (x, y - 16), (x, y - 30), (x - 26, y - 12), (x + 26, y - 12), (x + 26, y - 28), (x - 26, y - 28)))
    near_water = lambda u, v: any(abs(u - a) < 3.2 and abs(v - b) < 1.6 for a, b in ABREUVOIRS)
    ok = lambda u, v: all(math.hypot(u - a[0], v - a[1]) >= 3.2 for a in out) and not cache(u, v) and not near_water(u, v)
    zone = [(2, 2.5), (58, 2.5), (58, 18.5), (2, 18.5)]
    def ajoute(u, v, pose, th):
        col = (238, 238, 234) if rnd.random() < 0.85 else (176, 112, 76)
        if dessiner: vache(s, u, v, th, col=col, tache=(40, 40, 42) if col[0] > 200 else (236, 226, 214), pose=pose, E=E)
        out.append((u, v, pose, col, th, rnd.random()))
    for (au, av) in ABREUVOIRS:                                        # 2-3 vaches qui boivent à chaque abreuvoir (tête vers l'abreuvoir)
        for k in range(2):
            u, v = au - 1.3 + k * 2.6, av + 2.3
            if ok(u, v): ajoute(u, v, 'stand', -math.pi / 2)
    cs = [(uc + rnd.uniform(-2, 2), vc + rnd.uniform(-1.5, 1.5)) for uc in (8, 20, 32, 44, 53) for vc in (6, 14)]
    cs = [c for c in cs if not cache(*c)]; rnd.shuffle(cs); t = 0; n_g = int((n - len(out)) * 0.7)
    while len(out) < 4 + n_g and t < 40000:
        t += 1; cu, cv = rnd.choice(cs); u, v = rnd.gauss(cu, 4.0), rnd.gauss(cv, 3.0)
        if dans(zone, u, v) and ok(u, v): ajoute(u, v, rnd.choice(['stand', 'graze', 'graze', 'lie', 'lie', 'walk']), rnd.uniform(0, 6.28))
    t = 0
    while len(out) < n and t < 40000:
        t += 1; u, v = rnd.uniform(2, 58), rnd.uniform(2.5, 18.5)
        if dans(zone, u, v) and ok(u, v) and all(math.hypot(u - a[0], v - a[1]) >= 6.0 for a in out): ajoute(u, v, rnd.choice(['stand', 'graze', 'walk', 'lie']), rnd.uniform(0, 6.28))
    return out

# ------------------------------------------------------------------ éléments extérieurs communs
def bat_ext(s, b, mur=None, portes=(), pignon_porte=False, vent=True):
    u0, v0, u1, v1 = b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    s.batiment(u0, v0, u1, v1, b['egout'], b['faite'], mur or b['mur'], b['toit'], axe='u')
    dep = (u0 + u1 + v0 + v1) / 2 + 0.01
    for x in portes:                                           # portes à double battant sur le long pan avant (+v)
        P = s.cam.p
        s.quad([(u0 + x, v1 + 0.02, 0), (u0 + x + 2.6, v1 + 0.02, 0), (u0 + x + 2.6, v1 + 0.02, 2.6), (u0 + x, v1 + 0.02, 2.6)], (60, 56, 52), dep + x * 0.01 + 5)
    n = int(b['L'] // 7)
    for i in range(n):                                         # fenêtres hautes / volets de ventilation
        x = 3.5 + i * 7
        if not any(abs(x - p - 1.3) < 3 for p in portes):
            s.quad([(u0 + x, v1 + 0.02, 1.7), (u0 + x + 1.4, v1 + 0.02, 1.7), (u0 + x + 1.4, v1 + 0.02, 2.6), (u0 + x, v1 + 0.02, 2.6)], (70, 84, 96), dep + x * 0.01 + 5)
    if vent:                                                   # lanterneaux / extracteurs de faîtage
        vm = (v0 + v1) / 2
        for i in range(max(2, int(b['L'] // 8))):
            x = 4 + i * 8
            s.obox(u0 + x, vm, b['faite'], 1.3, 0.9, 0.7, 0, (150, 154, 156), toit=(170, 174, 176), prof=1.0)
    return u0, v0, u1, v1


def silos_ext(s, silos, vers=None):
    for (typ, u, v, r, h) in silos:
        s.cyl_v(u, v, r, h, (196, 198, 202) if typ != 'fourrage' else (170, 190, 150), cone=0.9)
        s.ecyl((u, v, 0), (u, v, 0.6), r * 0.9, (120, 124, 128))
        if vers:                                                # vis de transfert inclinée jusqu'au bâtiment + tuyau de descente
            tu, tv, tz = vers(v)
            s.tube((u - r * 0.6, v, 1.6), (tu, tv, tz), 9, (150, 154, 158), prof=u + v + 3)
            s.tube((u - r * 0.6, v, 1.6), (u - r * 0.6, v, 0.0), 8, (120, 124, 128), prof=u + v + 0.5)


def quai_ext(s, b, q, y=None, mur=(150, 150, 146)):
    u0 = b['bu0'] + q['x0']; u1 = b['bu0'] + q['x1']; v = b['bv0'] + (b['W'] if y is None else y)
    s.obox((u0 + u1) / 2, v + q['prof'] / 2 - 0.0, 0, u1 - u0, q['prof'], q['haut'], 0, (170, 170, 164), toit=(196, 196, 190), prof=2.0)
    s.rampe(u0, v + q['prof'], u1, v + q['prof'] + 4.5, q['haut'], 'v+', (176, 176, 170))


def auvent(s, u0, v0, u1, v1, nb=12, rnd=None):
    for (a, b) in ((u0, v0), (u1, v0), (u0, v1), (u1, v1)):
        s.ecyl((a, b, 0), (a, b, 3.2), 0.12, (110, 82, 58), prof=a + b)
    k = 0
    for i in range(4):
        for j in range(3):
            if k >= nb: break
            u = u0 + 1.8 + i * (u1 - u0 - 3.6) / 3; v = v0 + 1.8 + j * (v1 - v0 - 3.6) / 2; k += 1
            for z in (0, 1.4) if (i + j) % 2 == 0 else (0,):
                s.ecyl((u, v, z), (u, v, z + 1.4), 0.92, (200, 170, 92), prof=u + v + 0.3 + z * 0.1, capcol=(218, 188, 108))
    s.obox((u0 + u1) / 2, (v0 + v1) / 2, 3.2, u1 - u0 + 1.0, v1 - v0 + 1.0, 0.25, 0, (130, 134, 134), toit=(150, 154, 154), prof=60)


def balles_stock(s, u0, v0, cols, rangs, h=3):
    for i in range(cols):
        for j in range(rangs):
            for k in range(max(1, h - (abs(i - cols // 2) + abs(j - rangs // 2)) // 2)):
                u = u0 + i * 1.6; v = v0 + j * 1.6
                s.ecyl((u, v, k * 1.2), (u, v, k * 1.2 + 1.2), 0.78, (200, 170, 92), prof=u + v + 0.4 + k * 0.1, capcol=(214, 184, 106))


# ------------------------------------------------------------------ EXTÉRIEUR
def exterieur(cle, seed=None, sans_porcs=None):
    if sans_porcs is None: sans_porcs = (cle == 'cochons')           # cochons : les porcs sont des sprites posés ensuite (porcs_lib), jamais dessinés par FLUX
    D = DOSSIERS[cle]; seed = seed if seed is not None else D.get('graine_gabarit', 3); rnd = random.Random(seed); b = D['bat']
    w, h = D['emprise']; W_, H_ = 1024, 640
    wc = (W_ - 64) * 2 / (w + h)
    cam = Cam(w, h, wc, W_, H_, marge_bas=24); s = Scene3(cam, fond=CLE, sol=HERBE); meta = dict(vehicules=[], animaux=[], zones={})
    # chemin d'accès : du bord u=60 (route) jusqu'à la cour, portail
    if cle == 'cochons':
        Ep = D['E_porc_ext']; P = PARC
        s.plat(1, 46.5, 60, 59, GRAVIER); s.plat(52, 48, 60, 56, (170, 168, 160))
        meta['acces'] = [(52, 48), (60, 48), (60, 56), (52, 56)]; meta['cour'] = [(30, 46.5), (52, 46.5), (52, 59), (30, 59)]
        s.plat(1, 1, 59, 23.2, TERRE)                                     # grand parc de terre battue (partie HAUTE du terrain)
        s.plat(20, 3.0, 44, 6.4, BETON)                                                                     # dalle des auges
        s.plat_poly(BAUGE, (66, 50, 36), 'bauge')                                                           # bauge / boue
        s.barriere([(1, 23.2), (59, 23.2)], h=1.2, col=(120, 100, 80))
        s.barriere([(30, 23.2), (30, 1)], h=1.2, col=(120, 100, 80))
        for cu in TROUGHS: s.obox(cu, 4.4, 0, 4.4, 0.55, 0.42, 0, ACIER, toit=(210, 214, 218), prof=cu + 5.4)           # auges
        for cu in (24, 31, 38): s.cyl_v(cu - 1.8, 2.6, 0.26, 1.0, (200, 160, 60), cone=0.3)                              # nourrisseurs
        auvent(s, ABRI[0], ABRI[1], ABRI[2], ABRI[3], nb=0, rnd=rnd)                                       # abri ouvert (sans balles)
        portes = [x for x in D['portes_x']]
        u0, v0, u1, v1 = bat_ext(s, b, portes=portes)
        silos_ext(s, D['silos'], vers=lambda v: (u1 + 0.3, v, 5.2))
        quai_ext(s, b, D['quai'])
        qd = D['quai']; dep = (u0 + u1 + v0 + v1) / 2 + 0.01 + 6
        s.quad([(u0 + qd['x0'] + 1.2, v1 + 0.03, qd['haut']), (u0 + qd['x1'] - 1.2, v1 + 0.03, qd['haut']), (u0 + qd['x1'] - 1.2, v1 + 0.03, 3.4), (u0 + qd['x0'] + 1.2, v1 + 0.03, 3.4)], (52, 48, 44), dep + 3)       # porte de quai (même que dedans)
        s.cyl_v(11.5, 51.0, 3.0, 3.0, (160, 160, 154), cone=0.35)                                         # cuve à lisier ronde, devant le bâtiment
        s.tube((11.5, 48.2, 1.0), (11.5, v1 + 0.4, 0.9), 6, (110, 80, 50), prof=60)
        balles_stock(s, 24, 53, 3, 2, h=2)                                                                  # balles rondes stockées sobrement
        for v_ in (48.0, 56.0): s.ecyl((60, v_, 0), (60, v_, 2.2), 0.18, (90, 90, 90), prof=60 + v_)
        occ = []
        for (cx0, cx1, cy0, cy1, hz) in ((u0, u1, v0, v1, b['faite']),) + tuple((x[1] - x[3], x[1] + x[3], x[2] - x[3], x[2] + x[3], x[4]) for x in D['silos']):
            occ.append([(a, c, z) for a in (cx0, cx1) for c in (cy0, cy1) for z in (0, hz)])
        meta['occulteurs'] = occ; meta['animaux'] += parc_porcs(s, rnd, Ep, D['n_ext'], dessiner=not sans_porcs, occ=occ)
        meta['parc'] = P; meta['porte_quai'] = [(u0 + qd['x0'] + 1.2, v1 + 0.03, qd['haut']), (u0 + qd['x1'] - 1.2, v1 + 0.03, qd['haut']), (u0 + qd['x1'] - 1.2, v1 + 0.03, 3.4), (u0 + qd['x0'] + 1.2, v1 + 0.03, 3.4)]
        meta['zones_sans_porcs'] = dict(gravier=[[(1, 46.5), (60, 46.5), (60, 59), (1, 59)], [(1, 42), (6, 42), (6, 46.5), (1, 46.5)]], auvent=[], haut_auvent=3.4)
        meta['emprises'] = [('batiment', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), ('quai', [(u0 + qd['x0'], v1), (u0 + qd['x1'], v1), (u0 + qd['x1'], v1 + 8.5), (u0 + qd['x0'], v1 + 8.5)]),
                            ('silos', [(55.9, 25.6), (59.7, 25.6), (59.7, 41.4), (55.9, 41.4)]), ('parc', P), ('cuve', [(8, 48), (15, 48), (15, 54), (8, 54)]), ('balles', [(23, 52), (29, 52), (29, 57), (23, 57)]),
                            ('camion', [(40, 48), (50, 48), (50, 57), (40, 57)]), ('cour_gravier', [(1, 46.5), (60, 46.5), (60, 59), (1, 59)])]
    elif cle == 'poulets':
        s.plat(4, 40, 60, 58, GRAVIER); s.plat(52, 47, 60, 55, (170, 168, 160)); meta['acces'] = [(52, 47), (60, 47), (60, 55), (52, 55)]; meta['cour'] = [(4, 40), (52, 40), (52, 58), (4, 58)]
        s.plat(2, 19, 58, 25, GRAVIER)
        u0, v0, u1, v1 = bat_ext(s, b, portes=D['portes_x'], vent=True)
        b2 = dict(b, bu0=D['bat2']['bu0'], bv0=D['bat2']['bv0']); bat_ext(s, b2, portes=D['portes_x'])
        silos_ext(s, D['silos'], vers=lambda v: (u1 + 0.3, v, 4.2))
        quai_ext(s, b2, D['quai'])
        s.cyl_v(60, 46, 1.6, 2.6, (140, 170, 190), cone=0.3)                               # cuve d'eau
        for x in (12, 30, 48): s.cyl_v(b['bu0'] + x, b['bv0'] + b['W'] + 1.6, 0.0, 0.0, (0, 0, 0)) if False else None
        for u in range(8, 54, 8): s.ecyl((u, 38.6, 0), (u, 38.6, 0.6), 0.3, (150, 150, 146))       # trappes d'accès / extracteurs de bas de mur
        s.barriere([(4, 58.5), (60, 58.5)], h=1.4); s.barriere([(60, 40), (60, 47)], h=1.4)
    else:
        L = b['L']; pl = D['parloir']; r = pl['r']; Er = D['E_vache']
        s.plat(1, 49, 60, 59.5, GRAVIER); s.plat(52, 50, 60, 58, (170, 168, 160))
        meta['acces'] = [(52, 50), (60, 50), (60, 58), (52, 58)]; meta['cour'] = [(30, 49), (52, 49), (52, 59.5), (30, 59.5)]
        s.barriere([(1, 23.2), (59, 23.2)], h=1.3, col=(120, 100, 80))                                      # clôture du grand pré (herbe, partie haute)
        for (au, av) in ABREUVOIRS: s.obox(au, av, 0, 4.6, 0.8, 0.5, 0, ACIER, toit=(120, 150, 170), prof=au + av + 1)    # abreuvoirs
        u0, v0, u1, v1 = bat_ext(s, b, mur=b['mur'], portes=D['portes_x'], vent=True)
        cx, cy = u1 + r, v0 + b['W'] / 2                                                                     # salle de traite rotative accolée au pignon droit
        s.cyl_v(cx, cy, r, pl['egout'], pl['mur'], cone=0.0)
        s.cyl_v(cx, cy, r + 0.5, 0.05, pl['toit'], z0=pl['egout'], cone=pl['faite'] - pl['egout'])           # toit conique
        for k in range(12):                                                                                 # nervures du toit conique (lisibilité à l'écran)
            a = 2 * math.pi * k / 12; s.tube((cx + r * math.cos(a), cy + r * math.sin(a), pl['egout']), (cx, cy, pl['faite']), 4, (86, 92, 96), prof=cx + cy + 3)
        s.cyl_v(cx, cy, 0.8, 0.9, (150, 154, 156), z0=pl['faite'] - 0.2)                                     # lanterneau de faîtage
        s.quad([(cx - 1.6, cy + r + 0.02, 0), (cx + 1.6, cy + r + 0.02, 0), (cx + 1.6, cy + r + 0.02, 2.8), (cx - 1.6, cy + r + 0.02, 2.8)], (60, 56, 52), 900) if False else None
        s.ecyl((39.0, 49.4, 1.5), (44.8, 49.4, 1.5), 1.2, (214, 218, 222), n=22, prof=60, capcol=(226, 230, 234))   # tank à lait inox
        for uu in (40.0, 43.8): s.ecyl((uu, 49.4, 0.0), (uu, 49.4, 0.4), 0.3, (120, 124, 128), prof=uu + 50)
        s.tube((cx - 5.0, cy + r - 0.6, 1.6), (43.5, 48.8, 1.7), 8, (190, 194, 198), prof=70)                # tuyau de lait salle de traite -> tank
        s.obox(50.0, 48.2, 0, 8.0, 3.2, 1.1, 0, (170, 170, 164), toit=(196, 196, 190), prof=2.0)             # quai du camion-citerne
        s.rampe(46.0, 49.8, 54.0, 54.3, 1.1, 'v+', (176, 176, 170))
        silos_ext(s, D['silos']); balles_stock(s, 13, 50, 4, 3, h=3)
        for v_ in (50.0, 58.0): s.ecyl((60, v_, 0), (60, v_, 2.2), 0.18, (90, 90, 90), prof=60 + v_)
        occ = [[(a, c, z) for a in (u0, u1) for c in (v0, v1) for z in (0, b['faite'])],
               [(cx + r * math.cos(t), cy + r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False) for z in (0, pl['egout'])] + [(cx, cy, pl['faite'])]]
        meta['occulteurs'] = occ; meta['animaux'] += parc_vaches(s, rnd, Er, D['n_ext'], dessiner=True, occ=occ)
        meta['parc'] = PRE
        meta['emprises'] = [('batiment', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), ('parloir', [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]), ('quai', [(46, 46.6), (54, 46.6), (54, 54.3), (46, 54.3)]),
                            ('tank', [(38, 48), (45.5, 48), (45.5, 51), (38, 51)]), ('pre', PRE), ('silos', [(5.8, 48.8), (10.2, 48.8), (10.2, 53.2), (5.8, 53.2)]), ('balles', [(12, 49), (21, 49), (21, 56), (12, 56)]),
                            ('camion', [(45, 51), (55, 51), (55, 59.5), (45, 59.5)]), ('cour_gravier', [(1, 49), (60, 49), (60, 59.5), (1, 59.5)])]
    # silo / bâtiments dessinés ; les véhicules sont posés ensuite (sprites séparés, à l'échelle) : zone réservée
    for (nom, u, v, ax, *fc) in D['vehicules']: meta['vehicules'].append(dict(nom=nom, u=u, v=v, axe=ax, facteur=(fc[0] if fc else 1.0)))
    meta['bat'] = dict(b); meta['hauteur_max_m'] = max([x[4] for x in D['silos']] + [b['faite']] + [D.get('parloir', {}).get('faite', 0)])
    return s, meta


# ------------------------------------------------------------------ INTÉRIEUR (coupe iso)
def cam_int(L, W, Wc=1280, Hc=800, haut=6.5):
    kx = (Wc - 80) / (L + W); wc = 2 * K.CASE_M * kx
    c = Cam(1, 1, wc, Wc, Hc); ky = kx / 2
    c.ox = Wc / 2 + (W - L) * kx / 2                   # centre horizontal de l'emprise
    c.oy = Hc - 40 - (L + W) * ky                      # le bord bas de la coupe à 40 px du bas
    return c


def interieur(cle, seed=5):
    D = DOSSIERS[cle]; b = D['bat']; rnd = random.Random(seed)
    L = b['L'] + (2 * D['parloir']['r'] if cle == 'bovins' else 0); W = b['W']; eg, fa = b['egout'], b['faite']
    Lw = b['L'] if cle == 'bovins' else L                              # longueur de la stabulation (la salle de traite ronde est dessinée à part)
    cam = cam_int(L, W + 0.0); s = Scene3(cam, fond=CLE, sol=(150, 146, 136)); P = cam.p
    s.plat(0, 0, Lw, W, BETON if cle != 'poulets' else (190, 164, 108), 'sol')
    mur = ombre(b['mur'], 0.95)
    # murs arrière (long pan y=0 et pignon x=0) pleine hauteur ; les murs avant (y=W, x=L) sont retirés : il ne reste que des soubassements de 0,5 m
    s.obox(Lw / 2, 0.15, 0, Lw, 0.3, eg, 0, mur, prof=-50); s.obox(0.15, W / 2, 0, 0.3, W, eg, 0, mur, prof=-50)
    s.quad([(0, 0.31, eg), (L, 0.31, eg), (L, 0.31, fa * 0.9), (0, 0.31, eg)], mur, -49) if False else None
    for x in range(3, int(Lw) - 2, 6):                                    # fenêtres / entrées d'air sur le mur arrière
        s.quad([(x, 0.32, 1.9), (x + 1.8, 0.32, 1.9), (x + 1.8, 0.32, 2.7), (x, 0.32, 2.7)], (96, 128, 150), -40)
    s.obox(Lw / 2, W - 0.1, 0, Lw, 0.2, 0.5, 0, ombre(mur, 0.9), prof=200)
    if cle != 'bovins': s.obox(L - 0.1, W / 2, 0, 0.2, W, 0.5, 0, ombre(mur, 0.8), prof=200)
    for i in range(0, int(Lw) + 1, 5):                                    # fermes de charpente (toit retiré) : poteaux + entraits
        s.tube((i, 0.3, eg), (i, W / 2, fa), 5, (120, 90, 60), prof=-30); s.tube((i, W / 2, fa), (i, W, eg), 5, (120, 90, 60), prof=300 + i * 0.01)
    s.tube((0, W / 2, fa), (Lw, W / 2, fa), 6, (120, 90, 60), prof=300)                     # panne faîtière
    if cle == 'cochons':
        al0, al1 = W / 2 - 1.4, W / 2 + 1.4
        s.plat(0, al0, L, al1, (200, 198, 190), 'allee')
        pen_w = 5.4; pens = []
        for k in range(int(L // pen_w)):
            for (y0, y1) in ((0.3, al0), (al1, W)):
                x0 = k * pen_w; col = (120, 116, 108)
                s.plat(x0 + 0.1, y0, x0 + pen_w - 0.1, y1, col, 'caillebotis')
                pens.append([(x0 + 0.5, y0 + 0.5), (x0 + pen_w - 0.5, y0 + 0.5), (x0 + pen_w - 0.5, y1 - 0.5), (x0 + 0.5, y1 - 0.5)] if y0 < 1 else [(x0 + 0.5, y0 + 0.9), (x0 + pen_w - 0.5, y0 + 0.9), (x0 + pen_w - 0.5, y1 - 0.5), (x0 + 0.5, y1 - 0.5)])
                s.obox(x0 + pen_w, (y0 + y1) / 2, 0, 0.1, y1 - y0, 1.0, 0, (110, 150, 170), prof=x0 + (y0 + y1) / 2)
                yt = y0 + 0.25 if y0 > 1 else y1 - 0.25
                s.obox(x0 + pen_w / 2, yt, 0, 3.4, 0.45, 0.35, 0, ACIER, toit=(210, 214, 218), prof=x0 + yt + 1)       # auge
                s.cyl_v(x0 + 1.0, yt, 0.28, 1.0, (200, 160, 60), cone=0.3)                                          # nourrisseur automatique
                s.tube((x0 + 1.0, yt, 1.3), (x0 + 1.0, W / 2, 3.0), 4, (160, 164, 168), prof=900)                   # descente d'aliment depuis la ligne
        s.tube((0, W / 2, 3.0), (L + 4, W / 2, 3.0), 8, (170, 174, 178), prof=905)                                 # ligne d'alimentation (liaison silos)
        s.tube((0, 0.6, 0.8), (L, 0.6, 0.8), 3, (60, 120, 170), prof=-20)                                           # ligne d'abreuvoirs
        n = 0; animaux_int = []
        for poly in pens: animaux_int += porcs(s, [poly], max(2, D['n_int'] // len(pens) + rnd.randint(-1, 2)), rnd, E=D['E_porc_int'])
        ouvrier(s, 22, W / 2, prof=500)
    elif cle == 'poulets':
        for y in (2.2, 4.4, 7.6, 9.8):
            s.tube((0.6, y, 0.45), (L - 0.6, y, 0.45), 6, (190, 190, 186), prof=y * 3)                               # chaîne de mangeoires
            for x in range(2, int(L), 4): s.ecyl((x, y, 0.4), (x, y, 0.5), 0.22, (214, 214, 210), prof=x + y + 5)       # assiettes
        for y in (3.3, 8.7):
            s.tube((0.6, y, 1.4), (L - 0.6, y, 1.4), 3, (70, 130, 190), prof=y * 3 + 0.5)                            # ligne d'abreuvoirs suspendue
        s.obox(L / 2, 6.0, 0, L - 3, 1.0, 1.3, 0, BOIS, toit=(180, 140, 90), prof=200)                                 # pondoirs centraux (2 étages)
        for x in range(1, int(L) - 3, 2): s.quad([(x + 1.5, 6.5, 0.2), (x + 2.3, 6.5, 0.2), (x + 2.3, 6.5, 1.1), (x + 1.5, 6.5, 1.1)], (70, 50, 36), 205)
        s.obox(L / 2, 0.9, 0, L - 3, 0.9, 1.1, 0, BOIS, toit=(180, 140, 90), prof=-5)                                  # pondoirs contre le mur
        for y in (3.3, 8.7):
            for x in range(3, int(L) - 3, 9): s.obox(x, y + 0.9, 0.5, 5.0, 0.12, 0.12, 0, (140, 100, 60), prof=x + y + 3)   # perchoirs
        s.tube((0, 6.0, 3.8), (L + 4, 6.0, 3.8), 10, (170, 174, 178), prof=900)                                    # vis d'aliment venant des silos
        poly = [(2, 1.5), (L - 2, 1.5), (L - 2, W - 1), (2, W - 1)]
        for (u, v) in grappes(poly, D['n_int'], 0.9, rnd, k=9, sigma=4.0): poule(s, u, v, rnd.uniform(0, 6.28), rnd.choice([(236, 226, 208), (200, 150, 96), (236, 226, 208)]))
        ouvrier(s, 14, W - 1.5, prof=500)
        for x in range(4, int(L), 10): s.ecyl((x, W / 2, fa), (x, W / 2, fa + 0.7), 0.5, (140, 144, 146), prof=800)   # extracteurs faîtiers
    else:
        # étable : cubicles A | couloir | cubicles B/C dos à dos | couloir | table d'alimentation + râteliers à balles rondes | allée tracteur
        Lb = b['L']
        for (y0, y1, kind) in ((0.3, 2.9, 'cub'), (2.9, 6.0, 'rac'), (6.0, 8.6, 'cub'), (8.6, 11.2, 'cub'), (11.2, 14.3, 'rac'), (14.3, 17.0, 'table'), (17.0, W, 'allee')):
            s.plat(0, y0, Lb, y1, {'cub': (170, 150, 100), 'rac': (150, 150, 144), 'table': (196, 194, 186), 'allee': (176, 176, 170)}[kind], kind)
        for (ya, yb, tete) in ((0.3, 2.9, 0), (6.0, 8.6, 1), (8.6, 11.2, -1)):
            for x in range(1, int(Lb) - 1):
                s.obox(x + 0.02, (ya + yb) / 2, 0, 0.05, yb - ya - 0.2, 1.0, 0, (120, 140, 150), prof=x + ya)
            s.obox(Lb / 2, ya if tete >= 0 else yb, 0, Lb - 2, 0.12, 0.5, 0, (130, 130, 124), prof=ya)
        s.obox(Lb / 2, 8.6, 0, Lb - 2, 0.25, 1.1, 0, (140, 144, 148), prof=8.6 + 30)
        for yc in (4.4, 12.7):                                                                                  # racleur : rail + lame
            s.tube((1, yc, 0.15), (Lb - 1, yc, 0.15), 5, (90, 94, 100), prof=yc + 10); s.obox(22, yc, 0, 0.3, 2.6, 0.35, 0, (60, 66, 72), prof=yc + 12)
        s.obox(Lb / 2, 14.4, 0, Lb - 1, 0.5, 1.1, 0, (120, 124, 128), toit=(140, 144, 148), prof=200)             # cornadis / barrière d'alimentation
        for x in range(4, int(Lb) - 2, 9):                                                                      # râteliers à balles rondes avec balle
            s.ecyl((x, 15.6, 0), (x, 15.6, 0.7), 1.25, (170, 174, 178), prof=x + 15.6 + 2, capcol=(196, 200, 204))
            s.ecyl((x, 15.6, 0.7), (x, 15.6, 1.9), 0.78, (200, 170, 92), prof=x + 15.6 + 2.2, capcol=(218, 188, 108))
        # --- salle de traite ROTATIVE accolée au pignon droit : plateforme circulaire surélevée, 20 postes en rayon, bras de traite, tank inox, ouvrier au centre
        pl = D['parloir']; r = pl['r']; cx, cy = Lb + r, W / 2; hp = pl['h_plateau']; nb = pl['nb']
        s.cyl_v(cx, cy, r, 0.06, BETON, cone=0.0)                                                              # sol de la salle ronde
        for k in range(36):                                                                                   # mur circulaire : seulement l'arc arrière (l'avant est coupé)
            a = math.radians(135 + k * 5.0)
            if 135 + k * 5.0 > 315: break
            s.obox(cx + r * math.cos(a), cy + r * math.sin(a), 0, 1.4, 0.3, pl['egout'], a + math.pi / 2, pl['mur'], prof=-50)
        for k in range(36):                                                                                   # soubassement bas sur l'arc avant
            a = math.radians(315 + k * 5.0)
            if 315 + k * 5.0 > 495: break
            s.obox(cx + r * math.cos(a), cy + r * math.sin(a), 0, 1.4, 0.2, 0.5, a + math.pi / 2, ombre(pl['mur'], 0.85), prof=200)
        s.cyl_v(cx, cy, pl['r_plateau'], hp, (168, 170, 168), cone=0.0)                                        # plateforme tournante surélevée
        s.cyl_v(cx, cy, 1.5, 3.0, (196, 200, 204), z0=hp)                                                      # moyeu central (colonne de tuyauterie)
        for k in range(nb):
            a = 2 * math.pi * k / nb; ca, sa = math.cos(a), math.sin(a)
            s.obox(cx + (pl['r_postes'] + 0.2) * ca, cy + (pl['r_postes'] + 0.2) * sa, hp, 3.4, 0.07, 0.8, a, (170, 176, 182), prof=cx + cy + 20)  # séparation (barrière de poste) radiale
            ang = a + math.pi / nb
            vache(s, cx + pl['r_postes'] * math.cos(ang), cy + pl['r_postes'] * math.sin(ang), ang, pose='stand', z0=hp, prof=cx + cy + 35)     # queue vers le centre, tête vers l'extérieur
            s.tube((cx + 1.5 * math.cos(ang), cy + 1.5 * math.sin(ang), hp + 2.2), (cx + 4.0 * math.cos(ang), cy + 4.0 * math.sin(ang), hp + 1.0), 3, (60, 66, 72), prof=cx + cy + 30)   # bras de traite
            s.tube((cx + 1.5 * math.cos(ang), cy + 1.5 * math.sin(ang), hp + 2.2), (cx + 1.5 * math.cos(ang + 2 * math.pi / nb), cy + 1.5 * math.sin(ang + 2 * math.pi / nb), hp + 2.2), 3, (196, 200, 204), prof=cx + cy + 31)    # collecteur de lait en anneau
        ouvrier(s, cx + 0.6, cy + 0.2, prof=cx + cy + 40, z0=hp)
        for sg in (-1, 1):                                                                                    # couloirs d'entrée / sortie des vaches (depuis la stabulation)
            for dy in (sg * 1.6, sg * 3.2):
                s.obox(Lb + 1.6, cy + dy, 0, 3.4, 0.1, 1.2, 0, (176, 180, 184), prof=cx + cy + 5)
        tx, ty = cx - 0.74 * (r - 1.0), cy - 0.74 * (r - 1.0)                                                                           # tank à lait inox, arc arrière, tuyau de lait depuis le moyeu
        s.ecyl((tx - 1.8, ty + 1.8, 1.0), (tx + 1.8, ty - 1.8, 1.0), 0.8, (214, 218, 222), n=22, prof=600, capcol=(226, 230, 234))
        s.tube((cx, cy, hp + 3.0), (tx, ty, 2.4), 6, (196, 200, 204), prof=cx + cy + 50)
        ouvrier(s, Lb - 2.0, 18.4, prof=500)
        # troupeau : vaches couchées dans les logettes, vaches debout à la table d'alimentation et dans les couloirs
        for (ya, yb, tete) in ((0.3, 2.9, 0), (6.0, 8.6, 1), (8.6, 11.2, -1)):
            for x in [2.0 + 1.25 * i for i in range(int((Lb - 4) / 1.25))]:
                if rnd.random() < 0.72: vache(s, x, (ya + yb) / 2 + rnd.uniform(-0.1, 0.1), math.pi / 2 if tete >= 0 else -math.pi / 2, pose='lie', prof=x + (ya + yb) / 2 + 2.5)
        for x in [3.0 + 2.3 * i for i in range(int((Lb - 6) / 2.3))]:
            if rnd.random() < 0.8: vache(s, x + rnd.uniform(-0.3, 0.3), 13.6, math.pi / 2, pose='stand', prof=x + 13.6 + 2.5)                      # à la table d'alimentation
        for k in range(6): vache(s, rnd.uniform(5, Lb - 6), rnd.choice([4.5, 12.7]) + rnd.uniform(-0.4, 0.4), rnd.choice([0, math.pi]), pose='stand', prof=40)     # dans les couloirs
    # quai de chargement : MÊME position que dehors (mêmes x0..x1 le long du long pan avant, même rampe) ; porte du long pan avant ouverte entre deux jambages
    q = D['quai']
    if cle != 'bovins':
        for x in (q['x0'] + 1.2, q['x1'] - 1.2): s.obox(x, W - 0.1, 0, 0.4, 0.4, 3.4, 0, (52, 48, 44), prof=210)
        s.obox((q['x0'] + q['x1']) / 2, W - 0.1, 3.4, q['x1'] - q['x0'] - 2.0, 0.4, 0.4, 0, (52, 48, 44), prof=212)          # linteau de la porte de quai
        s.obox((q['x0'] + q['x1']) / 2, W - 0.1, 0, q['x1'] - q['x0'] - 2.4, 0.3, q['haut'], 0, (150, 150, 146), prof=205)          # seuil / bord du quai
        quai_ext(s, dict(bu0=0.0, bv0=0.0, W=W), q)
    return s, dict(L=L, W=W, animaux=locals().get('animaux_int', []))


if __name__ == '__main__':
    cle = sys.argv[1]; D = '/root/imggen/../../home/user/U2/tools/factory_ai/travail/v2/gab'; D = os.path.join(ICI, 'travail', 'v2', 'gab'); os.makedirs(D, exist_ok=True)
    s, m = exterieur(cle); s.rendu().convert('RGB').save(os.path.join(D, f'{cle}_ext.png'))
    s, m = interieur(cle); s.rendu().convert('RGB').save(os.path.join(D, f'{cle}_int.png')); print('ok', cle)
