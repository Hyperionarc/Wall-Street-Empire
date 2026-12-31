#!/usr/bin/env python3
"""Commerces de quartier, génération v7 (une case = 16 m) : boulangerie, café, restaurant, pharmacie, mode ; logements au-dessus, vitrines transparentes.
Le nom du commerce est en relief dans l'image (façade -Y) ; B.fum[0] = centre du bandeau d'enseigne (« fum » du .json, comme les écoles et la mairie v6).
Usage : python3 blender_commerces_v7.py [--id boulangerie7,cafe7] [--ppc 260] [--samples 30] --out DIR"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_boutiques_v6 as BO
import blender_iso_commun as C
import blender_bat_lib as L
from mathutils import Vector as V
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f
POLICE = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


# ------------------------------------------------------------------------------------------------ lettres en relief
def _texte(t):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = t; c.size = 1; c.extrude = .5; c.space_character = 1.06
    if os.path.exists(POLICE): c.font = bpy.data.fonts.load(POLICE, check_existing=True)
    o = bpy.data.objects.new('txt', c); m = o.to_mesh(); vs = [tuple(v.co) for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]
    o.to_mesh_clear(); bpy.data.objects.remove(o); return vs, fs


def enseigne(B, F, u0, u1, z0, z1, fond, encre, t, h, prof=-.2, u=None):
    """Bandeau et nom découpé en relief ; h = hauteur des capitales, réduite si le nom ne tient pas dans le bandeau."""
    bf(B, fond, F, u0, u1, z0, z1, prof, 0); p = F.p((u0 + u1) / 2, (z0 + z1) / 2, prof); B.fum.append((p[0], p[1], p[2], (u1 - u0) * .92 * .7071))
    hv, _ = _texte('H'); k = h / max(v[1] for v in hv); vs, fs = _texte(t); a, b = min(v[0] for v in vs), max(v[0] for v in vs); k = min(k, (u1 - u0 - .5) / (b - a)); hr = k * max(v[1] for v in hv)
    um = (u0 + u1) / 2 if u is None else u; zp = (z0 + z1) / 2 - hr / 2 - (.09 * hr if 'É' in t else 0)
    B.add(encre, [tuple(F.p(um + (x - (a + b) / 2) * k, zp + y * k, prof - .045 - .09 * z)) for x, y, z in vs], fs)


# ------------------------------------------------------------------------------------------------ enveloppe et baies
def dos(B, m, x0, x1, y0, y1, z0, z1):   # murs arrière et mitoyen (non vus) : ferment le volume pour les ombres
    B.qo(m, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)); B.qo(m, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0))


def encadre(B, M, F, a, b, c, d, l=.15, sail=.05, mat=None):   # encadrement en quatre pièces jointives (deux faces confondues sortent noires)
    bf(B, mat, F, a - l, a, c, d, -sail, 0); bf(B, mat, F, b, b + l, c, d, -sail, 0); bf(B, mat, F, a - l, b + l, d, d + l, -sail, 0)


def souche(B, M, x, y, z0, h, w, d, pots, mat):   # souche de brique, couronnement de pierre, mitrons répartis sur la souche
    B.cub(mat, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z0 + h); B.cub(M.pierre5, x - w / 2 - .08, x + w / 2 + .08, y - d / 2 - .08, y + d / 2 + .08, z0 + h, z0 + h + .14)
    [B.frustum(M.poterie, x - w / 2 + w * (i + .5) / pots, y, z0 + h + .14, z0 + h + .62, .13, .1, 12) for i in range(pots)]


def lot(B, M, cour, t=1.6, a=8.0):   # parvis, trottoir et bordure en pièces jointives
    U.sol_plat(B, cour, -a, a, -a, a, 0); k = t * .6
    for q in ((-a, a, -a, -a + t), (a - t, a, -a + t, a), (-a, a - t, a - k, a), (-a, -a + k, -a + t, a - k)): B.cub(M.trot, *q, 0, .13, 'z')
    B.cub(M.bordure, -a + k, a - t, -a + t, -a + t + .16, 0, .15, 'z'); B.cub(M.bordure, a - t - .16, a - t, -a + t + .16, a - k, 0, .15, 'z')


def mur_perce(B, M, F, W, m, z0, z1, baies, rng, enc=None, volets=False, prof=.26, moderne=False, cadre=None, gc=()):
    """Mur percé de vraies baies en retrait ; baies = [(u centre, z, largeur, hauteur)]."""
    ouv = [(u - l / 2, u + l / 2, z, z + h) for u, z, l, h in baies]; L.mur(B, F, m, enc or m, 0, W, z0, z1, ouv, prof)
    for i, (a, b, c, d) in enumerate(ouv):
        if moderne: L.fenetre_moderne(B, M, F, a, b, c, d, prof, rng, nvant=2 if b - a < 2.2 else 3, cadre=cadre)
        else: L.fenetre(B, M, F, a, b, c, d, prof, rng, cadre=cadre)
        if enc: encadre(B, M, F, a, b, c, d, .16, .06, enc)
        L.appui(B, M, F, a, b, c, .16, .1, .1, enc or M.pierre5, .16)
        if volets: L.volets(B, M, F, a, b, c, d, rng, lames=8)
        if i in gc: garde(B, M, F, a - .04, b + .04, c + .05, .85, .1)


def garde(B, M, F, a, b, z, h=.95, sail=.7, pas=.2, retour=True, mat=None):   # garde-corps de fer, barreaux verticaux
    m = mat or M.fer; n = max(2, round((b - a) / pas)); [B.barre(m, F.p(a + (b - a) * i / n, z, -sail), F.p(a + (b - a) * i / n, z + h, -sail), .035) for i in range(n + 1)]
    for zz, e in ((z + h, .06), (z + .1, .04)):
        B.barre(m, F.p(a, zz, -sail), F.p(b, zz, -sail), e)
        if retour: [B.barre(m, F.p(u, zz, -sail), F.p(u, zz, 0), e) for u in (a, b)]
    if retour: [B.barre(m, F.p(u, z, -sail * t), F.p(u, z + h, -sail * t), .035) for u in (a, b) for t in (.35, .7)]


def devanture(B, M, F, W, m, zl, zt, trav, zb=.55, prof=.12):
    """Rez-de-chaussée commercial : piles et bandeau menuisés, vitres claires. trav = [(a, b, 'v' vitrine | 'p' porte)] ; zl = linteau."""
    W -= .012; bords = [0] + [x for a, b, _ in trav for x in (a, b)] + [W]
    for a, b in zip(bords[::2], bords[1::2]):
        if b - a > .02: bf(B, m, F, a, b, 0, zl, -prof, .22); (b - a > .3) and bf(B, m, F, a + .09, b - .09, .5, zl - .25, -prof - .05, -prof)
    bf(B, m, F, 0, W, zl, zt, -prof, .22)
    for a, b, k in trav:
        if k == 'v':
            bf(B, m, F, a, b, 0, zb, -prof + .03, .22); bf(B, M.pierre5, F, a - .04, b + .04, zb, zb + .07, -prof - .06, .2); BO.vitre(B, M, F, a, b, zb + .07, zl, 1.7, m, .08)
        else:
            BO.vitre(B, M, F, a, b, .16, zl, (b - a) / 2 if b - a > 1.3 else b - a, m, .11, (2.45,)); bf(B, M.pierre5, F, a - .1, b + .1, 0, .15, -.4, .25); [B.barre(M.laiton, F.p((a + b) / 2 + s, .95, -.12), F.p((a + b) / 2 + s, 1.55, -.12), .06) for s in ((-.14, .14) if b - a > 1.3 else (.3,))]


def piece(B, M, x0, x1, y0, y1, h, sol, fond):   # intérieur visible, éclairé
    BO.salle(B, M, x0, x1, y0, y1, h, sol, fond)


def banne(B, F, a, b, z, prof, m1, m2, chute=.38, lamb=.24, larg=.5):   # store banne : lés rayés, lambrequin, bras et coffre
    n = max(3, round((b - a) / larg)) | 1
    for i in range(n):
        u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = m2 if i % 2 else m1; B.plaque_haut(m, m, [F.p(u0, z, 0), F.p(u1, z, 0), F.p(u1, z - chute, -prof), F.p(u0, z - chute, -prof)], .04)
        q = [(u0, z - chute), (u1, z - chute), (u1, z - chute - lamb), (u0, z - chute - lamb)]; [B.qo(m, [F.p(u, zz, -prof - s) for u, zz in q], F.n * d) for s, d in ((.012, 1), (-.012, -1))]
    for u in (a, b): B.qo(m1, [F.p(u, z, 0), F.p(u, z - chute, -prof), F.p(u, z - chute - .06, -prof), F.p(u, z - .06, 0)], F.U if u == b else -F.U)


def pans(B, M, m_mur, x0, x1, y0, y1, h, rise, toit, deb=.35):   # toit à deux versants, faîtage selon X, rives et gouttière de zinc
    g = M.galva; M.galva = M.gout; U.pignon(B, M, m_mur, x0, x1, y0, y1, h, rise, 'x', toit, faitage=False, deb=deb); M.galva = g; ym = (y0 + y1) / 2; B.cub(toit, x0 - deb, x1 + deb, ym - .16, ym + .16, h + rise - .04, h + rise + .12)


# ------------------------------------------------------------------------------------------------ mobilier
def chaise(B, M, x, y, r, m, m2=None):   # assise tournée vers u > 0
    q = Loc(B, x, y, r); k = m2 or M.gris_f; q.box(m, -.24, .24, -.24, .24, .44, .5); q.box(m, -.28, -.22, -.24, .24, .5, 1.0); [q.box(k, u, u + .05, v, v + .05, .02, .44) for u in (-.24, .19) for v in (-.24, .19)]


def table_ronde(B, M, x, y, m, chaises=(0, 2), sol=.02, tasses=True):
    B.cyl(M.gris_f, x, y, sol, sol + .05, .26, 14); B.cyl(M.gris_f, x, y, sol + .05, .74, .04, 8); B.cyl(M.blanc, x, y, .74, .79, .42, 20)
    if tasses: [B.cyl(M.poterie, x + a, y + b, .79, .9, .06, 8) for a, b in ((-.16, .1), (.17, -.08))]
    for r in chaises: q = Loc(B, x, y, r).p(-.72, 0, 0); chaise(B, M, q[0], q[1], r, m)


def table_nappe(B, M, x, y, m, chaises=(0, 2), l=.48):   # table dressée : nappe blanche, assiettes, verres
    B.cub(M.nappe, x - l, x + l, y - l, y + l, .38, .8); B.cyl(M.gris_f, x, y, .02, .4, .05, 8)
    for r in chaises: q = Loc(B, x, y, r); a = q.p(-.26, 0, 0); B.cyl(M.blanc, a[0], a[1], .8, .82, .15, 14); B.cyl(M.verre_a, *q.p(-.1, .22, 0)[:2], .8, .98, .045, 8); c = q.p(-.82, 0, 0); chaise(B, M, c[0], c[1], r, m)
    B.cyl(M.fleurs[0], x, y, .8, .95, .05, 8)


def parasol(B, M, x, y, r, m, z=2.35, h=.62, carre=False):
    B.cyl(M.gris_f, x, y, .02, .12, .34, 14); B.cyl(M.bois5, x, y, .12, z + h + .12, .04, 8); k = 4 if carre else 8; a0 = math.pi / 4 if carre else math.pi / 8; q = r * (1.414 if carre else 1.0); P = [(x + q * math.cos(a0 + 6.2832 * i / k), y + q * math.sin(a0 + 6.2832 * i / k)) for i in range(k)]
    for i in range(k):
        a, b = P[i], P[(i + 1) % k]; mx, my = (a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y; B.qo(m, [(*a, z), (*b, z), (x, y, z + h)], (mx, my, 2)); B.qo(m, [(*a, z - .01), (*b, z - .01), (x, y, z + h - .03)], (-mx, -my, -2)); [B.qo(m, [(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z - .17), (a[0], a[1], z - .17)], (s * mx, s * my, 0)) for s in (1, -1)]; B.barre(M.bois5, (a[0], a[1], z - .02), (x, y, z + h - .05), .03)


def boule(B, M, x, y, z, r, rng):   # arbuste taillé : cœur sombre et feuilles
    B.sphere(M.feuil6[0], x, y, z, r * .86, 10); L._plaquettes(B, (M.feuille, M.feuille_c), x, y, z, r, r, r, int(150 * r / .3), .13, rng)


def topiaire(B, M, x, y, rng, r=.34, z=.02):   # oranger en bac : tige et boule taillée
    B.cub(M.gris_f, x - r, x + r, y - r, y + r, z, z + .55); B.cub(M.terre, x - r + .05, x + r - .05, y - r + .05, y + r - .05, z + .55, z + .57); B.cyl(M.ecorce, x, y, z + .55, z + 1.15, .045, 6); boule(B, M, x, y, z + 1.45, .42, rng)


def jardiniere(B, M, x0, x1, y0, y1, rng, m=None, z=.02, h=.55, fleurs=False):   # bac plein de terre et d'arbustes taillés
    B.cub(m or M.gris_f, x0, x1, y0, y1, z, z + h); B.cub(M.terre, x0 + .06, x1 - .06, y0 + .06, y1 - .06, z + h, z + h + .02); lx = x1 - x0 > y1 - y0; n = max(1, round(max(x1 - x0, y1 - y0) / .42))
    for i in range(n):
        t = (i + .5) / n; x, y = (x0 + (x1 - x0) * t, (y0 + y1) / 2) if lx else ((x0 + x1) / 2, y0 + (y1 - y0) * t); boule(B, M, x, y, z + h + .16, .29 * rng.uniform(.9, 1.15), rng)
        if fleurs: [B.sphere(rng.choice(M.fleurs[:2]), x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), z + h + .42, .07, 6) for _ in range(4)]


def balconniere(B, M, F, a, b, z, rng, sail=.26):   # jardinière fleurie d'appui de fenêtre
    bf(B, M.poterie, F, a, b, z, z + .2, -sail - .02, -.04); n = max(2, round((b - a) / .22))
    for i in range(n): p = F.p(a + (b - a) * (i + .5) / n, z + .28, -sail / 2 - .06); B.sphere(M.feuil6[i % 2], p.x, p.y, p.z, .14, 7); q = F.p(a + (b - a) * (i + rng.random()) / n, z + .4, -sail / 2 - .12); B.sphere(M.fleurs[0], q.x, q.y, q.z, .07, 6)


def ardoise_menu(B, M, x, y, r=0):   # chevalet : ardoise du jour
    q = Loc(B, x, y, r); q.profil(M.bois5, [(-.32, .02), (-.24, .02), (.02, 1.15), (-.04, 1.15)], -.36, .36); q.profil(M.noir, [(.24, .02), (.32, .02), (.05, 1.15), (-.02, 1.15)], -.36, .36); [B.barre(M.blanc, q.p(.335 - .239 * (z - .02), -.24, z), q.p(.335 - .239 * (z - .02), v, z), .035) for z, v in ((.92, .1), (.72, .24), (.54, .16), (.36, .22))]


def applique(B, M, F, u, z): B.barre(M.fer, F.p(u, z + .15, 0), F.p(u, z + .15, -.34), .05); p = F.p(u, 0, -.36); B.cyl(M.lampe, p.x, p.y, z - .16, z + .1, .1, 10); B.cyl(M.fer, p.x, p.y, z + .1, z + .18, .14, 10)


# ------------------------------------------------------------------------------------------------ pains
def baguette(B, M, p0, p1, r=.075, k=0): U.cylh(B, M.pains[k % 3], p0, p1, r, 8, .12)


def corbeille(B, M, x, y, z, rng, n=8):   # haute corbeille d'osier, baguettes debout
    B.lathe(M.osier, x, y, [(.2, z), (.3, z + .55), (.33, z + .55), (.33, z + .6)], 14, closed=False)
    for i in range(n): a = 6.2832 * i / n + rng.random(); r = .17 if i % 3 else .05; baguette(B, M, (x + r * math.cos(a), y + r * math.sin(a), z + .15), (x + r * 1.7 * math.cos(a), y + r * 1.7 * math.sin(a), z + rng.uniform(1.12, 1.35)), .09, i)


def miche(B, M, x, y, z, r=.2, k=0): B.sphere(M.pains[k % 3], x, y, z + r * .55, r, 10, rz=.62); [B.barre(M.farine, (x - r * .5, y + s, z + r * 1.1), (x + r * .5, y + s, z + r * 1.1), .025) for s in (-.05, .06)]


# ================================================================================================ BOULANGERIE
def boulangerie(B, M, rng):   # maison de bourg enduite à toit de tuiles, devanture de bois bleu nuit ; fournil de brique attenant, vitré, à souche de four
    lot(B, M, M.sol_cour, 1.6); x0, x1, y0, y1 = -7.0, 3.4, -3.4, 5.8; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, H = 4.75, 7.9; M.volet, M.volet_c = M.vol_gris, M.vol_gris_c
    dos(B, M.end_ocre, x0, x1, y0, y1, 0, H); devanture(B, M, A, W, M.bleu_nuit, 3.3, hb - .1, [(.5, 4.5, 'v'), (4.85, 6.35, 'p'), (6.7, 9.9, 'v')]); enseigne(B, A, .15, W - .15, 3.42, 4.62, M.bleu_nuit, M.creme_l, 'BOULANGERIE', .8, -.24); [bf(B, M.creme_l, A, .15, W - .15, z, z + .05, -.27, -.2) for z in (3.42, 4.57)]
    bf(B, M.pierre5, A, -.1, W + .1, hb - .1, hb + .12, -.32, 0); L.mur(B, D, M.end_ocre, M.end_ocre, 0, D_, 0, H, [(.5, 2.2, .62, 3.3)], .2); bf(B, M.pierre5, D, 0, D_, 0, .5, -.05, 0); BO.vitre(B, M, D, .5, 2.2, .62, 3.3, 1.7, M.bleu_nuit, .09); encadre(B, M, D, .5, 2.2, .62, 3.3, .16, .06, M.pierre5)
    mur_perce(B, M, A, W, M.end_ocre, hb, H, [(1.5 + i * (W - 3) / 3, hb + .75, 1.05, 1.75) for i in range(4)], rng, M.pierre5, True); [balconniere(B, M, A, u - .5, u + .5, hb + .78, rng) for u in (1.5, 1.5 + (W - 3) / 3, W - 1.5)]
    [bf(B, M.pierre5, F, a, a + (.55 if k % 2 else .38), hb + .15 + .3 * k, hb + .42 + .3 * k, -.05, 0) for F, a in ((A, 0), (D, 0)) for k in range(10)]; [bf(B, M.pierre5, A, W - (.55 if k % 2 else .38), W, hb + .15 + .3 * k, hb + .42 + .3 * k, -.05, 0) for k in range(10)]
    for F, w in ((A, W),): bf(B, M.pierre5, F, -.05, w + .05, H - .22, H, -.2, 0)
    r = 3.9; pans(B, M, M.end_ocre, x0, x1, y0, y1, H, r, M.tuile7, .32); k = r / (D_ / 2)
    for u in (2.4, 5.2, 8.0): L.lucarne_f(B, M, FY(y0 + .75, x0), u, 1.45, H + .72, 1.5, 2.1, M.tuile7, M.end_ocre, rng, .8, cadre=M.cadre_b)
    # pignon droit : fenêtre de comble et souche du four adossée
    bf(B, M.pierre5, D, 4.0, 5.2, H + .5, H + 2.1, -.06, 0); bf(B, M.v_sombre, D, 4.15, 5.05, H + .65, H + 1.95, -.09, 0); bf(B, M.cadre_b, D, 4.57, 4.63, H + .65, H + 1.95, -.12, 0)
    L.descente(B, M, x1 + .1, y0 + .12, .1, H - .1, .06)
    # intérieur : corbeilles et pains en vitrine, comptoir de pâtisseries à droite, mur à pains derrière
    piece(B, M, x0 + .2, x1 - .02, y0 + .25, y0 + 4.2, 3.6, M.plancher, M.bois_f); f = y0 + .32
    a, b = x0 + .55, x0 + 4.45; B.cub(M.bois_c, a, b, f, f + .55, .12, .7); [miche(B, M, a + .3 + i * (b - a - .6) / 6, f + .28, .7, .25, i) for i in range(7)]   # miches devant, corbeilles de baguettes derrière
    B.cub(M.bois_c, a - .3, b, f + .62, f + 1.3, .12, .62); [corbeille(B, M, a + .05 + i * .88, f + .96, .62, rng, 9) for i in range(5)]; B.cub(M.bois_f, a - .4, b, f + 1.42, f + 1.48, .12, 2.7)
    a, b = x0 + 6.75, x0 + 9.85; B.cub(M.bois_c, a, b, f + .35, f + 1.15, .12, .82); B.cub(M.blanc, a, b, f + .4, f + 1.1, .82, .87)   # comptoir
    for j in range(2): [B.sphere((M.pains[1], M.fraise, M.creme_l, M.choco)[(i // 2 + j) % 4], a + .18 + .21 * i, f + .55 + .3 * j, .96, .095, 7, rz=.8) for i in range(14)]
    B.cub(M.vitre, a, b, f + .33, f + .36, .85, 1.3); B.cub(M.vitre, a, b, f + .33, f + 1.0, 1.28, 1.31); B.cub(M.inox, a + 2.2, a + 2.65, f + .9, f + 1.15, 1.3, 1.6)
    wa, wb = x0 + 4.4, x0 + 9.9; B.cub(M.bois_f, wa, wb, f + 2.1, f + 2.15, .12, 2.8); [B.cub(M.bois_c, wa, wb, f + 1.7, f + 2.1, z - .05, z) for z in (.6, 1.12, 1.64, 2.16)]; [baguette(B, M, (wa + .12 + .2 * i, f + 1.82, z + .03), (wa + .12 + .2 * i, f + 2.0, z + .4), .075, i) for z in (1.12, 1.64) for i in range(27)]; [miche(B, M, wa + .25 + .42 * i, f + 1.9, .6, .19, i) for i in range(13)]
    # fournil : brique, grande verrière sur le côté, four et chariots
    q0, q1, r0, r1, h2 = x1, 6.9, -.6, 5.8, 3.7; w, d = q1 - q0, r1 - r0; P, Q = FY(r0, q0), FX(q1, r0); dos(B, M.br_o, q0, q1, r0, r1, 0, h2); L.mur(B, P, M.br_o, M.br_o, 0, w, 0, h2, [(.5, 1.6, .02, 2.45), (2.0, 3.1, 1.0, 2.45)], .16); U.vitrage_atelier(B, M, P, 2.0, 3.1, 1.0, 2.45, rng, .12, M.bleu_nuit, .55, .72); bf(B, M.bleu_nuit, P, .5, 1.6, .02, 2.45, .05, .14); bf(B, M.v_allumee, P, .72, 1.38, 1.2, 2.2, .02, .06); [encadre(B, M, P, a, b, c, e, .14, .05, M.pierre5) for a, b, c, e in ((.5, 1.6, .02, 2.45), (2.0, 3.1, 1.0, 2.45))]
    L.mur(B, Q, M.br_o, M.br_o, 0, d, 0, h2, [(.6, 4.4, .75, 3.0)], .2); encadre(B, M, Q, .6, 4.4, .75, 3.0, .16, .05, M.pierre5); BO.vitre(B, M, Q, .6, 4.4, .75, 3.0, .95, M.bleu_nuit, .07, (1.5, 2.25)); L.appui(B, M, Q, .6, 4.4, .75, .16, .1, .1, M.pierre5, .16)
    piece(B, M, q0 + .1, q1 - .22, r0 + .2, r1 - .2, h2 - .3, M.carrel, M.creme); B.cub(M.inox, q0 + .5, q0 + 1.6, r0 + 2.2, r0 + 4.6, .12, 2.3); [B.cub(M.noir, q0 + 1.58, q0 + 1.63, r0 + 2.4, r0 + 4.4, z, z + .3) for z in (.7, 1.2, 1.7)]; [B.cub(M.feu, q0 + 1.62, q0 + 1.64, r0 + 2.6, r0 + 4.2, z + .06, z + .22) for z in (.7, 1.2, 1.7)]
    for y in (r0 + 1.0, r0 + 3.2): x = q1 - .75; [B.barre(M.inox, (x + a, y + b, .15), (x + a, y + b, 1.75), .05) for a in (-.35, .35) for b in (-.55, .55)]; [(B.cub(M.inox, x - .35, x + .35, y - .55, y + .55, z, z + .03), [baguette(B, M, (x - .25 + .16 * i, y - .42, z + .1), (x - .25 + .16 * i, y + .42, z + .1), .07, i) for i in range(4)]) for z in (.4, .8, 1.2, 1.6)]
    U.plat(B, M, M.br_o, q0, q1, r0, r1, h2, .45, M.memb_c, M.pierre5); B.cub(M.br_o, x1, x1 + .8, 2.35, 3.45, h2, H + r + .7); W6.corniche(B, M.pierre5, x1, x1 + .8, 2.35, 3.45, H + r + .7, .1, .16); [B.cyl(M.poterie, x1 + .4, y, H + r + .86, H + r + 1.4, .15, 12) for y in (2.62, 3.18)]; U.tourelles(B, M, q0 + 2.2, 4.6, h2, 1)
    # trottoir : ardoise du jour, banc, vélo, bacs à pain vides près du fournil
    BO.appuis_velos(B, M, .9, -5.4, 2, random.Random(1), [M.rouge, M.bleu_nuit]); ardoise_menu(B, M, -2.6, -4.3, 3); [B.cub(M.bois5, x, x + 1.8, -5.4, -4.95, .45, .53) for x in (-5.8,)]; [B.cub(M.gris_f, -5.8 + a, -5.7 + a, -5.35, -5.0, .02, .45) for a in (.2, 1.5)]; [B.cub(M.bois_c, 5.4 + .02 * i, 6.3 + .02 * i, -1.6, -.95, .02 + .24 * i, .22 + .24 * i) for i in range(4)]
    jardiniere(B, M, 3.7, 4.2, -3.4, -1.4, rng, fleurs=True); L.arbre(B, M, -6.9, -6.9, 4.6, 1.25, rng); L.arbre(B, M, 7.2, -6.0, 3.6, .95, rng) if False else None


# ================================================================================================ CAFÉ
def cafe(B, M, rng):   # immeuble de pierre blonde à deux étages, brisis de zinc à lucarnes ; devanture bordeaux, store banne, terrasse de bistrot
    lot(B, M, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.8, 4.8, -1.6, 6.7; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, hf = 4.9, 3.05; H = hb + 2 * hf; m = M.bordeaux
    dos(B, M.pierre_bl, x0, x1, y0, y1, 0, H); devanture(B, M, A, W, m, 3.2, hb - .1, [(.45, 4.6, 'v'), (5.0, 6.6, 'p'), (7.0, W - .45, 'v')], .45); devanture(B, M, D, 4.4, m, 3.2, hb - .1, [(.45, 4.0, 'v')], .45)
    L.mur(B, FX(x1, y0 + 4.4), M.pierre_bl, M.pierre_bl, 0, D_ - 4.4, 0, hb, [(1.2, 2.3, .15, 2.6)], .2); bf(B, m, FX(x1, y0 + 4.4), 1.2, 2.3, .15, 2.6, .06, .16); encadre(B, M, FX(x1, y0 + 4.4), 1.2, 2.3, .15, 2.6, .16, .06, M.pierre5)
    enseigne(B, A, .1, W - .1, 3.44, 4.78, m, M.creme_l, 'CAFÉ', .86, -.24); bf(B, m, D, .1, 4.4, 3.36, 4.76, -.18, 0)
    [bf(B, M.pierre5, F, -.1, w + .1, z, z + .22, -s, 0) for F, w in ((A, W), (D, D_)) for z, s in ((hb - .1, .34), (H - .3, .22))]; W6.corniche(B, M.pierre5, x0, x1, y0, y1, H - .08, .45, .32)
    for F, w, n in ((A, W, 5), (D, D_, 3)):
        us = [w * (i + .5) / n for i in range(n)]; mur_perce(B, M, F, w, M.pierre_bl, hb, H, [(u, hb + .28 + hf * k, 1.15, 2.25) for k in range(2) for u in us], rng, M.pierre5, gc=range(n, 2 * n)); bf(B, M.pierre5, F, .25, w - .25, hb + .1, hb + .26, -.75, 0); garde(B, M, F, .3, w - .3, hb + .26, .95, .7); bf(B, M.pierre5, F, 0, w, hb + hf - .12, hb + hf + .06, -.1, 0)
    T = W6.mansarde(B, M, x0, x1, y0, y1, H + .24, 1.15, 2.5, M.zinc5); [L.lucarne_f(B, M, FY(y0 + .28, x0), W * i / 5, 1.35, H + .34, 1.75, 1.3, M.zinc5, M.pierre5, rng, .5) for i in (1, 2, 3, 4)]; [L.lucarne_f(B, M, FX(x1 - .28, y0), D_ * i / 3, 1.35, H + .34, 1.75, 1.3, M.zinc5, M.pierre5, rng, .5) for i in (1, 2)]
    souche(B, M, x0 + 1.9, y1 - 1.7, T, 1.5, 1.6, .7, 4, M.br_o); souche(B, M, x1 - 2.0, y1 - 1.7, T, 1.5, 1.6, .7, 4, M.br_o)
    banne(B, A, .3, W - .3, 3.12, 1.35, M.bord_toile, M.creme_t)
    # intérieur : comptoir de zinc, étagère à bouteilles, banquettes
    piece(B, M, x0 + .2, x1 - .25, y0 + .25, y0 + 4.2, 3.6, M.plancher, M.creme); B.cub(M.bois_f, x0 + .8, x0 + 4.4, y0 + 1.5, y0 + 2.1, .12, 1.1); B.cub(M.galva, x0 + .7, x0 + 4.5, y0 + 1.4, y0 + 2.2, 1.1, 1.17); [(B.cyl(M.gris_f, x0 + 1.1 + .8 * i, y0 + 1.0, .12, .72, .04, 8), B.cyl(m, x0 + 1.1 + .8 * i, y0 + 1.0, .72, .8, .19, 12)) for i in range(4)]
    [table_ronde(B, M, x0 + 7.9 + 1.7 * i, y0 + 1.1, m, (1,), .13) for i in range(2)]; [table_ronde(B, M, x1 - 1.1, y0 + 2.7, m, (1,), .13)]
    # terrasse : guéridons, chaises de rotin, deux parasols, jardinières
    for i, (x, y) in enumerate(((-6.0, -3.6), (-3.8, -3.6), (.9, -3.6), (3.1, -3.6), (-5.6, -5.5), (-3.0, -5.5), (-.4, -5.5), (2.2, -5.5))): table_ronde(B, M, x, y, M.rotin, ((0, 2), (0, 2), (0, 2), (0, 2), (0, 2, 3), (0, 2), (0, 2, 1), (0, 2))[i])
    [parasol(B, M, x, -4.95, 1.35, M.creme_t) for x in (-4.3, .9)] if False else [parasol(B, M, x, y, 1.4, M.bord_toile) for x, y in ((-5.6, -5.0), (-.4, -5.0))] if False else [parasol(B, M, x, -5.5, 1.3, k) for x, k in ((-5.6, M.creme_t), (-.4, M.creme_t), (4.6, M.creme_t))]
    table_ronde(B, M, 4.6, -5.5, M.rotin, (0, 1)); [jardiniere(B, M, a, b, c, d, rng, M.gris_f) for a, b, c, d in ((-7.0, -6.5, -4.8, -2.6), (5.3, 5.8, -4.2, -2.0))]; ardoise_menu(B, M, -.9, -3.0, 3); table_ronde(B, M, 6.2, 1.0, M.rotin, (1, 3)); L.arbre(B, M, 6.9, 5.6, 4.4, 1.15, rng)


# ================================================================================================ RESTAURANT
def restaurant(B, M, rng):   # maison de brique à pignon à redents, véranda d'acier à gauche, terrasse dressée sous grands parasols carrés, gaine de hotte
    lot(B, M, M.sol_cour, 1.6); x0, x1, y0, y1 = -2.8, 6.4, -2.2, 6.7; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, H = 4.75, 8.1; m = M.vert_f
    dos(B, M.br_r, x0, x1, y0, y1, 0, H); devanture(B, M, A, W, m, 3.25, hb - .1, [(.45, 3.6, 'v'), (3.95, 5.3, 'p'), (5.65, W - .45, 'v')], .5); enseigne(B, A, .1, W - .1, 3.42, 4.62, m, M.creme_l, 'RESTAURANT', .84, -.24); [bf(B, M.laiton, A, .1, W - .1, z, z + .05, -.27, -.2) for z in (3.42, 4.57)]
    bf(B, M.pierre5, A, -.08, W + .08, hb - .1, hb + .14, -.32, 0)
    mur_perce(B, M, A, W, M.br_r, hb, H, [(W * (i + .5) / 4, hb + .75, 1.1, 1.85) for i in range(4)], rng, M.pierre5); mur_perce(B, M, D, D_, M.br_r, 0, H, [(1.7, .9, 1.7, 2.1), (4.6, 1.5, 1.1, 1.3), (1.7, hb + .75, 1.1, 1.85), (4.6, hb + .75, 1.1, 1.85), (7.4, hb + .75, 1.1, 1.85)], rng, M.pierre5); bf(B, M.pierre5, D, 0, D_, 0, .5, -.06, 0); U.porte(B, M, D, 7.4, 1.0, 2.2, m, False)
    [bf(B, M.pierre5, F, 0, w, z, z + .16, -.05, 0) for F, w in ((A, W), (D, D_)) for z in (hb + .6, hb + 2.75)]; bf(B, M.pierre5, D, 0, D_, H - .2, H + .02, -.18, 0)
    # pignon à redents et toit d'ardoise
    n, e = 7, .5; dx = (W / 2 - .7) / (n - 1); dz = .72
    for i in range(n): a, b, z = x0 + dx * i, x1 - dx * i, H + dz * i; B.cub(M.br_r, a, b, y0, y0 + e, z, z + dz); [B.cub(M.pierre5, u, v, y0 - .08, y0 + e + .08, z + dz, z + dz + .12) for u, v in ((a - .06, a + dx + .02), (b - dx - .02, b + .06))] if i < n - 1 else B.cub(M.pierre5, a - .06, b + .06, y0 - .08, y0 + e + .08, z + dz, z + dz + .14)
    R = dz * n - .55; xm = (x0 + x1) / 2; [B.plaque_haut(M.ard5, M.gris_f, [(xe + s * .3, y0 + e, H - .3 * R / (W / 2)), (xe + s * .3, y1 + .2, H - .3 * R / (W / 2)), (xm, y1 + .2, H + R), (xm, y0 + e, H + R)], .14) for s, xe in ((-1, x0), (1, x1))]; B.qo(M.br_r, [(x0, y1, H), (x1, y1, H), (xm, y1, H + R)], (0, 1, 0)); B.cub(M.gout, xm - .12, xm + .12, y0 + e, y1 + .2, H + R - .02, H + R + .1); U.cylh(B, M.gout, (x1 + .4, y0 + e, H - .3), (x1 + .4, y1 + .2, H - .3), .1, 8); L.descente(B, M, x1 + .12, y0 + .75, .1, H - .3, .06)
    for u in (W / 2 - 1.25, W / 2 + 1.25): bf(B, M.pierre5, A, u - .68, u + .68, H + .5, H + 2.35, -.06, 0); bf(B, rng.choice((M.v_sombre, M.v_store)), A, u - .5, u + .5, H + .68, H + 2.18, -.09, 0); bf(B, M.cadre_b, A, u - .03, u + .03, H + .68, H + 2.18, -.13, 0); bf(B, M.cadre_b, A, u - .5, u + .5, H + 1.65, H + 1.7, -.13, 0)
    U.cylh(B, M.pierre5, A.p(W / 2, H + 3.55, .02), A.p(W / 2, H + 3.55, -.07), .5, 24); U.cylh(B, M.v_sombre, A.p(W / 2, H + 3.55, 0), A.p(W / 2, H + 3.55, -.1), .34, 24)
    for y in (1.4, 4.6): xx = x1 - 1.35; L.lucarne_f(B, M, FX(xx, y0), y - y0, 1.35, H + 1.55, 1.45, 1.8, M.ard5, M.pierre5, rng, .7)
    souche(B, M, x0 + 2.4, 5.2, H + R * .45, 3.1, 1.3, .7, 3, M.br_o)
    # gaine de hotte de la cuisine, le long du mur droit
    ug = y0 + 6.15; B.cub(M.gaine, x1 + .02, x1 + .5, ug - .26, ug + .26, 2.7, H + .9); [B.cub(M.gris_f, x1, x1 + .54, ug - .3, ug + .3, z, z + .08) for z in (3.4, 5.0, 6.6, 8.0)]; B.cyl(M.gaine, x1 + .26, ug, H + .9, H + 1.5, .24, 14); B.cyl(M.gris_f, x1 + .26, ug, H + 1.55, H + 1.68, .36, 14)
    # salles : rez-de-chaussée et véranda
    piece(B, M, x0 + .25, x1 - .3, y0 + .25, y0 + 4.0, 3.6, M.plancher, M.creme); [table_nappe(B, M, x0 + 1.3 + 1.7 * i, y0 + 1.15, M.bois_f, (0, 2) if i % 2 else (0, 2)) for i in (0, 1)]; [table_nappe(B, M, x0 + 6.6 + 1.6 * i, y0 + 1.15, M.bois_f, (1, 3)) for i in range(2)]
    vx0, vy0, vy1, h1, h2 = -7.1, -1.9, 4.2, 3.1, 4.2; w, d = x0 - vx0, vy1 - vy0; P = FY(vy0, vx0); B.cub(M.plancher, vx0, x0, vy0, vy1, 0, .12); bf(B, m, P, 0, w, 0, .5, -.05, .1); BO.vitre(B, M, P, 0, w, .5, h1, 1.08, m, .09, (2.45,)); B.qo(M.br_r, [(vx0, vy1, 0), (x0, vy1, 0), (x0, vy1, h2), (vx0, vy1, h2)], (0, -1, 0)); B.barre(m, (vx0, vy0, h1), (vx0, vy1, h1), .12); [B.barre(m, (vx0, vy0 + d * i / 4, .1), (vx0, vy0 + d * i / 4, h1), .09) for i in range(5)]
    B.qo(M.vitre, [(vx0, vy0, h1), (x0, vy0, h2), (x0, vy1, h2), (vx0, vy1, h1)], (-.3, 0, 1)); [B.barre(m, (vx0, vy0 + d * i / 6, h1 + .03), (x0, vy0 + d * i / 6, h2 + .03), .09) for i in range(7)]; [B.barre(m, (vx0 + w * t, vy0, h1 + (h2 - h1) * t + .03), (vx0 + w * t, vy1, h1 + (h2 - h1) * t + .03), .08) for t in (0, .5, 1)]; B.qo(M.vitre, [(vx0, vy0, h1), (x0, vy0, h1), (x0, vy0, h2)], (0, -1, 0))
    [table_nappe(B, M, x, y, M.bois_f, (0, 2)) for x in (-5.95, -3.95) for y in (-.8, 1.2, 3.1)]; [B.sphere(M.lampe, x, y, 2.3, .13, 9) for x in (-5.95, -3.95) for y in (-.8, 1.2, 3.1)]; [B.barre(M.noir, (x, y, 2.4), (x, y, h1 + (h2 - h1) * (x - vx0) / w), .02) for x in (-5.95, -3.95) for y in (-.8, 1.2, 3.1)]
    # terrasse
    B.cub(M.lames5, -7.0, 5.6, -6.3, -3.9 + .9, .0, .06); [table_nappe(B, M, x, -4.7, M.bois_f, (0, 2)) for x in (-5.6, -2.7, 1.6, 4.4)]; [parasol(B, M, x, -4.7 - .55, 1.45, M.creme_t, 2.45, .55, True) for x in (-4.15, 3.0)]
    [jardiniere(B, M, a, b, -6.35, -5.95, rng, M.gris_f, fleurs=True) for a, b in ((-7.0, -5.0), (-3.4, -1.4), (1.2, 2.6), (4.0, 5.6))]; applique(B, M, A, 3.78, 2.6); applique(B, M, A, 5.48, 2.6); bf(B, M.noir, A, 3.62, 3.92, 1.2, 1.9, -.2, -.1) if False else None; ardoise_menu(B, M, .2, -3.4, 3)
    L.arbre(B, M, 7.1, 6.6, 4.2, 1.0, rng) if False else None; B.cub(M.vert_f, 6.75, 7.5, 4.3, 5.1, .13, 1.15); B.cub(M.noir, 6.72, 7.53, 4.27, 5.13, 1.15, 1.23)


# ================================================================================================ PHARMACIE
def croix(B, M, c, U_, n, r, e=.16):   # croix verte lumineuse à bras égaux, caisson blanc ; c = centre, U_ = axe horizontal, n = face
    c, U_, n = V(c), V(U_), V(n); Z = V((0, 0, 1)); b = r * .36
    for m, r2, b2, ep in ((M.blanc, r + .09, b + .09, e), (M.croix, r, b, e + .03)):
        P = [(-b2, r2), (b2, r2), (b2, b2), (r2, b2), (r2, -b2), (b2, -b2), (b2, -r2), (-b2, -r2), (-b2, -b2), (-r2, -b2), (-r2, b2), (-b2, b2)]; B.extrude(m, P, c, U_, Z, n, -ep, ep)
    for q in (r * .52,): [B.extrude(M.blanc, [(-q, -.035), (q, -.035), (q, .035), (-q, .035)], c, U_, Z, n, s * (e + .02), s * (e + .05)) for s in ()]


def pharmacie(B, M, rng):   # résidence récente : enduit blanc et bardage de bois, loggias vitrées, attique en retrait planté ; officine toute vitrée, croix verte
    lot(B, M, M.dalle, 1.6); x0, x1, y0, y1 = -6.9, 5.4, -3.6, 6.7; W, D_ = x1 - x0, y1 - y0; A, D = FY(y0, x0), FX(x1, y0); hb, hf = 4.7, 2.95; H = hb + 2 * hf; m = M.enduit_b; cad = M.gris_f
    dos(B, m, x0, x1, y0, y1, 0, H); r = 4.0
    # officine
    devanture(B, M, A, W, M.t_blanc6, 3.25, hb - .1, [(.35, 4.9, 'v'), (5.2, 7.1, 'p'), (7.4, W - .3, 'v')], .3, .06); devanture(B, M, D, r, M.t_blanc6, 3.25, hb - .1, [(.3, r - .3, 'v')], .3, .06); enseigne(B, A, 0, W + .2, 3.36, 4.66, M.vert_ph, M.blanc_l, 'PHARMACIE', .94, -.2, W / 2 + .75); bf(B, M.vert_ph, D, 0, r, 3.36, 4.66, -.2, 0)
    E = FX(x1, y0 + r); L.mur(B, E, M.brique_c, M.brique_c, 0, D_ - r, 0, hb, [(.8, 1.9, .05, 2.5), (3.0, 5.4, .9, 2.6)], .2); bf(B, M.lames5, E, .8, 1.9, .05, 2.5, .06, .16); bf(B, M.v_allumee, E, 1.05, 1.65, 1.3, 2.3, .03, .07); L.fenetre_moderne(B, M, E, 3.0, 5.4, .9, 2.6, .2, rng, 'store', 3, cad)
    piece(B, M, x0 + .15, x1 - .1, y0 + .2, y0 + r, 3.6, M.sol_b, M.blanc); cols = M.boites
    def gondole(a, b, y, h, prof=.4):   # rayonnage blanc garni de boîtes
        B.cub(M.blanc, a, b, y, y + prof, .12, .3); B.cub(M.blanc, a, b, y + prof - .05, y + prof, .3, h); ne = max(1, round((h - .3) / .42))
        for j in range(ne):
            z = .3 + (h - .3) * j / ne; B.cub(M.blanc, a, b, y, y + prof, z, z + .04); u = a + .08
            while u < b - .25: l = rng.uniform(.14, .26); B.cub(rng.choice(cols), u, u + l, y + .06, y + prof - .08, z + .04, z + rng.uniform(.2, .34)); u += l + .04
    gondole(x0 + .5, x0 + 4.7, y0 + .45, .78); gondole(x0 + .5, x0 + 4.7, y0 + 1.75, 2.1); gondole(x0 + 7.6, x1 - .5, y0 + 1.75, 2.1); B.cub(M.blanc, x0 + 7.7, x1 - .8, y0 + .7, y0 + 1.2, .12, 1.0); B.cub(M.vert_ph, x0 + 7.7, x1 - .8, y0 + .66, y0 + .7, .2, .85); [(B.cub(M.gris_f, x0 + 8.2 + 1.5 * i, x0 + 8.6 + 1.5 * i, y0 + .9, y0 + .95, 1.05, 1.35)) for i in range(2)]; B.cub(M.blanc, x0 + 7.6, x1 - .7, y0 + .64, y0 + 1.25, 1.0, 1.05)
    croix(B, M, (x0 + .95, y0 - .3, 4.01), (1, 0, 0), (0, -1, 0), .4, .08); croix(B, M, (x1 + 1.4, y0 + .32, 5.95), (1, 0, 0), (0, -1, 0), 1.0); [B.barre(M.gris_f, (x1 + .4, y0 + .32, z), (x1, y0 + .32, z), .09) for z in (5.75, 6.15)]
    # étages : loggias, baies hautes
    for k in range(2):
        z = hb + hf * k; lg = [(1.0, 4.3), (6.0, 9.3)] if not k else [(1.0, 4.3), (6.0, 9.3)]; ouv = [(a, b, z + .12, z + 2.55, 1.25) for a, b in lg] + [(10.3, 11.4, z + .5, z + 2.45, .2)]; L.mur(B, A, m, M.lames5, 0, W, z, z + hf, ouv, .2)
        for a, b in lg:
            G = FY(y0 + 1.25, x0); bf(B, M.lames5, G, a, b, z + .12, z + 2.55, -.02, .02); L.fenetre_moderne(B, M, FY(y0 + 1.2, x0), a + .5, b - .6, z + .14, z + 2.35, .06, rng, nvant=2, cadre=cad); bf(B, M.vitre, A, a, b, z + .16, z + 1.1, .02, .05); bf(B, cad, A, a, b, z + 1.08, z + 1.14, -.01, .07)
            if (k + a) % 2 < 1: topiaire(B, M, x0 + a + .5, y0 + .6, rng, .24, z + .12)
        L.fenetre_moderne(B, M, A, 10.3, 11.4, z + .5, z + 2.45, .2, rng, nvant=1, cadre=cad)
        us = (1.4, 4.2, 6.6, 8.9); mur_perce(B, M, D, D_, m, z, z + hf, [(u, z + .35, 1.3, 2.1) for u in us], rng, None, prof=.2, moderne=True, cadre=cad); [garde(B, M, D, u - .65, u + .65, z + .4, .85, .06, .16, False) for u in us]
    [bf(B, M.rive, F, 0, w, z, z + .1, -.04, 0) for F, w in ((A, W), (D, D_)) for z in (hb, hb + hf)]
    U.plat(B, M, m, x0, x1, y0, y1, H, .55, M.memb_c, M.rive); garde(B, M, FY(y0 + .15, x0), .1, W - .1, H + .6, .5, 0, .3, False); garde(B, M, FX(x1 - .15, y0), .1, D_ - .1, H + .6, .5, 0, .3, False)
    ax0, ax1, ay0, h3 = x0 + .3, x1 - 1.9, y0 + 2.3, H + 2.85; f, g = FY(ay0, ax0), FX(ax1, ay0); dos(B, M.lames5, ax0, ax1, ay0, y1 - .3, H, h3); mur_perce(B, M, f, ax1 - ax0, M.lames5, H, h3, [(1.9, H + .15, 2.4, 2.2), (5.2, H + .15, 2.4, 2.2), (8.4, H + .15, 1.8, 2.2)], rng, None, prof=.16, moderne=True, cadre=cad); mur_perce(B, M, g, y1 - .3 - ay0, M.lames5, H, h3, [(2.0, H + .15, 2.0, 2.2), (5.4, H + .15, 2.0, 2.2)], rng, None, prof=.16, moderne=True, cadre=cad)
    B.cub(M.rive, ax0 - .1, ax1 + .5, ay0 - .5, y1 - .1, h3, h3 + .24); B.cub(M.memb_c, ax0, ax1 + .4, ay0 - .4, y1 - .2, h3 + .24, h3 + .26); U.solaire(B, M, ax0 + .5, ax1 - 3.4, ay0 + .2, y1 - 1.0, h3 + .26, 2.0); U.cta(B, M, ax1 - 1.6, y1 - 2.2, h3 + .26, 2.2, 1.3, 1.1); [jardiniere(B, M, x0 + a, x0 + a + 2.4, y0 + .45, y0 + .9, rng, M.gris_f, H, .4) for a in (.7, 4.0, 7.3)]; jardiniere(B, M, x1 - .95, x1 - .5, 1.0, 4.4, rng, M.gris_f, H, .4)
    # trottoir
    BO.appuis_velos(B, M, 1.6, -6.2, 3, rng, M.tissus); [B.cub(M.bois5, -4.6, -2.4, y, y + .14, .45, .52) for y in (-6.0, -5.82, -5.64)]; [B.cub(M.gris_f, x, x + .1, -6.0, -5.5, .02, .45) for x in (-4.3, -2.8)]; L.arbre(B, M, -6.9, -6.9, 4.8, 1.25, rng); L.arbre(B, M, 7.0, 5.0, 4.6, 1.15, rng); jardiniere(B, M, 6.1, 6.6, -2.6, .6, rng)


# ================================================================================================ MODE
def mode(B, M, rng):   # immeuble 1930 à angle arrondi : enduit crème, bandeaux filants, balcons courbes ; boutique d'angle à vitrine courbe et mannequins
    lot(B, M, M.sol_cour, 1.6); x0, x1, y0, y1, R = -6.8, 5.6, -3.8, 6.7, 3.2; hb, hf = 4.8, 3.0; H = hb + 3 * hf; m = M.end_creme; n = 10; cx, cy = x1 - R, y0 + R; W1, W2 = cx - x0, y1 - cy; A, D = FY(y0, x0), FX(x1, cy)
    arc = lambda d: [(cx + (R + d) * math.sin(math.pi / 2 * i / n), cy - (R + d) * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]; tour = lambda d: [(x0, y0 - d)] + arc(d) + [(x1 + d, y1)]
    def ruban(mt, z0, z1, d0, d1, ch=tour):   # bande continue le long de la façade (d0 = nu extérieur, d1 = nu intérieur)
        P, Q = ch(d0), ch(d1)
        for a, b, c, e in zip(P, P[1:], Q, Q[1:]): o = (b[1] - a[1], a[0] - b[0], 0); B.qo(mt, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], o); B.qo(mt, [(*c, z0), (*e, z0), (*e, z1), (*c, z1)], (-o[0], -o[1], 0)); B.qo(mt, [(*a, z1), (*b, z1), (*e, z1), (*c, z1)], (0, 0, 1)); B.qo(mt, [(*a, z0), (*b, z0), (*e, z0), (*c, z0)], (0, 0, -1))
        for a, c, o in ((P[0], Q[0], (P[0][0] - P[1][0], P[0][1] - P[1][1], 0)), (P[-1], Q[-1], (P[-1][0] - P[-2][0], P[-1][1] - P[-2][1], 0))): B.qo(mt, [(*a, z0), (*c, z0), (*c, z1), (*a, z1)], o)
    def dalle(mt, z, d=0): B.ngon(mt, [(*p, z) for p in tour(d)] + [(x0, y1, z)])
    def lisse(mt, z, d, e, ch=tour): P = ch(d); [B.barre(mt, (*a, z), (*b, z), e) for a, b in zip(P, P[1:])]
    dos(B, m, x0, x1, y0, y1, 0, H + .8)
    # boutique : socle de granit noir, vitrine courbe, bandeau
    g0, g1 = .42, 3.35; vit = [(.35, 3.5), (5.6, W1)]; pa, pb = 3.8, 5.3; bd = [(0, .35), (3.5, 3.8), (5.3, 5.6)]
    [bf(B, M.granit, A, a, b, 0, g1, -.08, .25) for a, b in bd]; [bf(B, M.granit, A, a, b, 0, g0, -.08, .2) for a, b in vit]; [BO.vitre(B, M, A, a, b, g0, g1, 1.6, M.laiton, .06) for a, b in vit]; BO.vitre(B, M, A, pa, pb, .14, g1, .75, M.laiton, .08, (2.5,)); bf(B, M.pierre5, A, pa - .1, pb + .1, 0, .14, -.35, .2); [B.barre(M.laiton, A.p((pa + pb) / 2 + s, .95, -.1), A.p((pa + pb) / 2 + s, 1.6, -.1), .06) for s in (-.13, .13)]
    ruban(M.granit, 0, g0, .08, -.2, arc); P = arc(-.06); [B.qo(M.vitre, [(*a, g0), (*b, g0), (*b, g1), (*a, g1)], (b[1] - a[1], a[0] - b[0], 0)) for a, b in zip(P, P[1:])]; [B.barre(M.laiton, (*P[i], g0), (*P[i], g1), .06) for i in (0, 5, 10)]; lisse(M.laiton, g0 + .03, -.04, .08, arc); lisse(M.laiton, g1 - .03, -.04, .08, arc)
    vd = (0, 2.6); bf(B, M.granit, D, *vd, 0, g0, -.08, .2); BO.vitre(B, M, D, *vd, g0, g1, 1.3, M.laiton, .06); L.mur(B, D, m, m, 2.6, W2, 0, hb, [(4.0, 5.1, .1, 2.5)], .2); bf(B, M.granit, D, 2.6, 4.0, 0, g0, -.08, 0); bf(B, M.granit, D, 5.1, W2, 0, g0, -.08, 0); bf(B, M.t_anth, D, 4.0, 5.1, .1, 2.5, .06, .14); bf(B, M.v_allumee, D, 4.3, 4.8, 1.2, 2.2, .04, .08)
    ruban(M.granit, g1, hb - .02, .08, -.2); enseigne(B, A, .2, W1 - .1, 3.4, 4.74, M.granit, M.laiton_l, 'MODE', 1.06, -.14, 3.9)
    dal = [(p[0], p[1]) for p in tour(-.25)]; B.ngon(M.sol_b, [(*p, .12) for p in dal] + [(x0, y1, .12)]); B.ngon(M.blanc, [(*p, 3.55) for p in reversed(dal + [(x0, y1)])]); B.cub(M.creme, x0 + .2, x1 - .3, y0 + 4.4, y0 + 4.6, .12, 3.5); B.cub(M.creme, x0 + .1, x0 + .25, y0 + .3, y0 + 4.4, .12, 3.5); [B.cub(M.led, x0 + .8 + 2.3 * i, x0 + 2.2 + 2.3 * i, y0 + .7, y0 + 3.8, 3.46, 3.5) for i in range(4)]; B.cub(M.led, cx + .2, cx + 1.9, cy - 1.4, cy + 2.2, 3.46, 3.5)
    T = M.tissus; mann = lambda x, y, i: (B.cyl(M.blanc, x, y, .12, .5, .42, 18), silhouette(B, M, x, y, .5, T[i % 5], (M.noir, T[(i + 2) % 5], M.creme_l)[i % 3], i % 2 == 0))
    [mann(x0 + x, y0 + .85, i) for i, x in enumerate((1.0, 2.0, 3.0, 6.3, 7.3, 8.3))]; [mann(cx + 1.95 * math.sin(a), cy - 1.95 * math.cos(a), i + 3) for i, a in enumerate((.32, .82, 1.32))]; mann(x1 - .95, cy + 1.3, 7)
    for a, b in ((x0 + .6, x0 + 3.3), (x0 + 5.6, x0 + 8.6)): B.barre(M.laiton, (a, y0 + 2.3, 1.75), (b, y0 + 2.3, 1.75), .05); [B.barre(M.laiton, (x, y0 + 2.3, .12), (x, y0 + 2.3, 1.75), .05) for x in (a, b)]; [B.cub(rng.choice(T), a + .1 + .15 * i, a + .2 + .15 * i, y0 + 2.05, y0 + 2.55, rng.uniform(.55, .85), 1.7) for i in range(int((b - a - .2) / .15))]
    # étages : fenêtres en longueur, angle courbe entièrement vitré, bandeaux filants
    for k in range(3):
        z = hb + hf * k; a, h = z + .85, 1.6
        mur_perce(B, M, A, W1, m, z, z + hf, [(1.9, a, 2.3, h), (5.1, a, 2.3, h), (8.0, a, 1.5, h)] if W1 > 9 else [(1.6, a, 2.2, h), (4.6, a, 2.2, h), (7.6, a, 2.2, h)], rng, None, prof=.2, moderne=True, cadre=M.blanc); mur_perce(B, M, D, W2, m, z, z + hf, [(1.6, a, 2.0, h), (5.0, a, 2.0, h)], rng, None, prof=.2, moderne=True, cadre=M.blanc)
        ruban(m, z, a - .6, 0, -.25, arc); ruban(m, a + h, z + hf, 0, -.25, arc); G = arc(-.14); vr = [rng.choice((M.v_sombre, M.verre, M.v_rideau[3], M.v_sombre)) for _ in range(5)]; [B.qo(vr[i // 2], [(*G[i], a - .6), (*G[i + 1], a - .6), (*G[i + 1], a + h), (*G[i], a + h)], (G[i + 1][1] - G[i][1], G[i][0] - G[i + 1][0], 0)) for i in range(n)]; [B.barre(M.blanc, (*G[i], a - .6), (*G[i], a + h), .07) for i in range(0, n + 1, 2)]; lisse(M.blanc, a - .57, -.12, .07, arc); lisse(M.blanc, a + h - .03, -.12, .07, arc)
        ruban(M.pierre5, a + h + .12, a + h + .26, .1, -.02); ruban(M.pierre5, a - .16, a - .02, .1, -.02, lambda d: [(x0, y0 - d), (cx, y0 - d)]); ruban(M.pierre5, a - .16, a - .02, .1, -.02, lambda d: [(x1 + d, cy), (x1 + d, y1)])
        if True:   # balcon courbe
            ruban(M.pierre5, z + .06, z + .22, .85, -.1, arc); Q = arc(.8); [B.barre(M.fer, (*q, z + .22), (*q, z + 1.2), .05) for q in Q[::1]]; [lisse(M.fer, z + q, .8, .05 if q < 1.1 else .07, arc) for q in (.45, .7, .95, 1.2)]; E0, E1 = arc(.8), arc(0); [B.barre(M.fer, (*E0[i], z + q), (*E1[i], z + q), .05) for i in (0, n) for q in (.45, .7, .95, 1.2)]
    # couronnement : acrotère, attique en retrait, terrasse
    dalle(M.memb_c, H + .02, -.1); ruban(m, H, H + .55, 0, -.25); ruban(M.pierre5, H + .55, H + .68, .08, -.32); [lisse(M.fer, H + q, -.12, .05) for q in (.88, 1.12)]; P = tour(-.12); pts = P[1:-1:2] + [(x0 + W1 * t, y0 + .12) for t in (0, .2, .4, .6, .8)] + [(x1 - .12, cy + W2 * t) for t in (.33, .66, 1)]; [B.barre(M.fer, (*q, H + .6), (*q, H + 1.12), .05) for q in pts]
    ax1, ay0, h3 = x1 - 3.0, y0 + 3.0, H + 2.85; f, g = FY(ay0, x0 + .1), FX(ax1, ay0); w, d = ax1 - x0 - .1, y1 - .2 - ay0; dos(B, m, x0 + .1, ax1, ay0, y1 - .2, H, h3); mur_perce(B, M, f, w, m, H, h3, [(1.8, H + .15, 2.2, 2.15), (5.0, H + .15, 2.2, 2.15), (7.7, H + .15, 1.2, 2.15)], rng, None, prof=.18, moderne=True, cadre=M.blanc); mur_perce(B, M, g, d, m, H, h3, [(2.0, H + .15, 2.2, 2.15), (5.4, H + .15, 1.6, 2.15)], rng, None, prof=.18, moderne=True, cadre=M.blanc)
    B.cub(M.pierre5, x0, ax1 + .55, ay0 - .55, y1, h3, h3 + .2); B.cub(M.memb_c, x0 + .15, ax1 + .4, ay0 - .4, y1 - .15, h3 + .2, h3 + .22); B.cub(m, x0 + 1.2, x0 + 3.8, y1 - 3.0, y1 - .6, h3 + .2, h3 + 1.9); B.cub(M.zinc5, x0 + 1.1, x0 + 3.9, y1 - 3.1, y1 - .5, h3 + 1.9, h3 + 2.02); souche(B, M, ax1 - 1.6, y1 - 1.2, h3 + .2, 1.2, 1.3, .6, 3, M.br_o)
    [jardiniere(B, M, x0 + a, x0 + a + 1.8, y0 + .5, y0 + .95, rng, M.gris_f, H, .42) for a in (.8, 3.6, 6.4)]; table_h(B, M, cx + .7, cy - .6, H)
    # trottoir
    [topiaire(B, M, x0 + u, y0 - .75, rng) for u in (3.45, 5.65)]; [B.cub(M.bois5, -5.9, -3.9, y, y + .14, .45, .52) for y in (-6.0, -5.82, -5.64)]; [B.cub(M.gris_f, x, x + .1, -6.0, -5.5, .02, .45) for x in (-5.6, -4.3)]; L.arbre(B, M, 7.1, 5.4, 4.6, 1.15, rng); [B.cyl(M.fer, x, -6.9, .1, 1.0, .06, 8) for x in (-2.4, -.8, .8, 2.4)]


def table_h(B, M, x, y, z):   # salon de terrasse d'un logement
    B.cyl(M.bois_c, x, y, z + .68, z + .74, .5, 18); B.cyl(M.gris_f, x, y, z, z + .68, .05, 8); [(B.cub(M.gris_f, x + a - .22, x + a + .22, y + b - .22, y + b + .22, z + .4, z + .46), B.cub(M.gris_f, x + a * 1.28 - (.03 if a else .22), x + a * 1.28 + (.03 if a else .22), y + b * 1.28 - (.03 if b else .22), y + b * 1.28 + (.03 if b else .22), z + .4, z + .9), [B.cyl(M.gris_f, x + a + s, y + b + t, z, z + .4, .02, 6) for s in (-.18, .18) for t in (-.18, .18)]) for a, b in ((.85, 0), (-.85, 0))]


def silhouette(B, M, x, y, z, m, m2, robe=True):   # mannequin de vitrine : robe évasée, ou veste et pantalon
    if robe: B.lathe(m, x, y, [(.36, z + .55), (.17, z + 1.08), (.21, z + 1.42), (.06, z + 1.52)], 14, closed=False); [B.cyl(M.peau, x + s, y, z, z + .6, .05, 8) for s in (-.09, .09)]
    else: [B.cyl(m2, x + s, y, z, z + .9, .09, 8) for s in (-.1, .1)]; B.lathe(m, x, y, [(.24, z + .8), (.2, z + 1.1), (.25, z + 1.42), (.07, z + 1.53)], 14, closed=False)
    [B.barre(m if not robe else M.peau, (x + s * .22, y, z + 1.42), (x + s * .33, y - .06, z + .88), .1) for s in (-1, 1)]; B.cyl(M.peau, x, y, z + 1.48, z + 1.62, .055, 8); B.sphere(M.peau, x, y, z + 1.74, .13, 10, rz=1.2)


LOTS = {'boulangerie7': (1, 1, boulangerie, 560), 'cafe7': (1, 1, cafe, 560), 'restaurant7': (1, 1, restaurant, 560), 'pharmacie7': (1, 1, pharmacie, 560), 'mode7': (1, 1, mode, 560)}


def matieres7(base):
    M = W6.plus(base()); lis = lambda nom, c, r=.45, **k: S(nom, c, r, bevel=0, **k)
    M.vitre = lis('vitre7', (.36, .46, .50), .05, alpha=.10); M.led = lis('led7', (1, .93, .80), .5, emission=((1.0, .88, .70), 5.0)); M.parq = L.mat_lames('parq7', (.46, .31, .18), (.40, .26, .15), .18); M.bois_c = S('boisc7', (.52, .37, .22), .6); M.bois_f = lis('boisf7', (.20, .11, .06), .55); M.creme = lis('creme7', (.70, .64, .52), .85)
    M.end_ocre = L.mat_enduit('endo7', (.74, .63, .46), (.68, .57, .41), salete=.35); M.end_creme = L.mat_enduit('endc7', (.78, .73, .62), (.73, .68, .57), salete=.3); M.enduit_b = L.mat_enduit('endb7', (.76, .75, .71), (.71, .70, .66), rug=.85, salete=.14); M.pierre_bl = L.mat_pierre2('pbl7', (.74, .68, .56), (.69, .63, .51), (.46, .42, .34), .42, 1.0, .016, salete=.2); M.brique_c = L.mat_brique('brc7', ((.56, .45, .34), (.48, .38, .28)), (.52, .47, .40), salete=.2)
    M.tuile7 = L.mat_tuiles('tuile7', (.235, .082, .042), (.17, .06, .032), (.07, .035, .022), .3, .26); M.vol_gris = lis('volg7', (.27, .33, .37), .6); M.vol_gris_c = lis('volgc7', (.21, .26, .30), .6)
    M.bleu_nuit = lis('bleun7', (.028, .055, .105), .35); M.bordeaux = lis('bord7', (.165, .016, .022), .35); M.vert_f = lis('vertf7', (.025, .085, .058), .35); M.granit = lis('gran7', (.022, .023, .026), .18); M.vert_ph = lis('vph7', (.012, .235, .085), .4); M.t_blanc6 = lis('tbl7', (.74, .74, .72), .4)
    M.creme_l = lis('lcre7', (.88, .78, .52), .5); M.blanc_l = lis('lbla7', (.90, .90, .88), .5); M.laiton_l = lis('llai7', (.86, .66, .30), .4); M.laiton = C.mat_metal('lai7', (.55, .39, .16), .32, bruit=.1); M.croix = lis('croix7', (.01, .42, .10), .4, emission=((.005, .60, .08), .9))
    M.bord_toile = lis('bto7', (.30, .035, .04), .9); M.creme_t = lis('cto7', (.80, .74, .60), .9); M.rotin = S('rot7', (.50, .33, .16), .75); M.nappe = lis('nap7', (.84, .83, .79), .9); M.verre_a = lis('ver7', (.7, .78, .8), .1, alpha=.5); M.osier = S('osi7', (.36, .22, .10), .85); M.carrel = lis('car7', (.60, .58, .53), .4); M.sol_b = lis('solb7', (.66, .66, .64), .25)
    M.gout = lis('gout7', (.25, .27, .29), .5); M.gaine = lis('gai7', (.46, .48, .49), .42); M.plancher = lis('pla7', (.40, .27, .155), .55); M.rive = lis('riv7', (.42, .44, .45), .5)
    M.pains = [lis('pain%d' % i, c, .65) for i, c in enumerate(((.60, .27, .055), (.68, .35, .085), (.48, .19, .035)))]; M.farine = lis('far7', (.82, .70, .50), .9); M.fraise = lis('fra7', (.55, .05, .05), .4); M.choco = lis('cho7', (.13, .06, .03), .5); M.peau = lis('peau7', (.62, .52, .43), .6)
    M.tissus = [lis('tis%d' % i, c, .8) for i, c in enumerate(((.50, .05, .06), (.06, .17, .36), (.68, .45, .08), (.10, .30, .22), (.72, .68, .60)))]; M.fleurs = [lis('fle%d' % i, c, .8) for i, c in enumerate(((.60, .06, .10), (.72, .55, .10), (.40, .14, .38)))]; M.boites = [lis('boi%d' % i, c, .5) for i, c in enumerate(((.10, .38, .22), (.12, .28, .52), (.72, .34, .10), (.60, .10, .12), (.70, .70, .66), (.20, .52, .52)))]
    return M


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=30); ap.add_argument('--out', default='/dev/shm/g1'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres; U.matieres = lambda: matieres7(base)
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
