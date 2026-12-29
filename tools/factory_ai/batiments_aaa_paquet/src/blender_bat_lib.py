#!/usr/bin/env python3
"""Bibliothèque « bâtiments AAA » : géométrie orientée (murs percés d'ouvertures avec ébrasements, fenêtres en retrait, volets, balcons, toits en dalles épaisses,
gouttières, cheminées, lucarnes, équipements techniques, végétation de pied) et matériaux procéduraux (enduit sali, brique, pierre, tuile, ardoise, zinc à joints debout,
verre à vernis, bois, fer, toile rayée, béton, trottoir, feuillage). Construit sur blender_iso_commun.py (caméra du jeu, Builder, Cycles CPU + OpenImageDenoise).

Ne se lance pas seul : importé par blender_batiments_aaa.py. Aucune texture image : tout est procédural (aucune licence tierce).

Repère d'un sprite (case de 10 m) : X, Y en mètres, Z en haut ; la caméra voit la face −Y (flanc gauche, éclairée) et la face +X (flanc droit, à l'ombre).
"""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
from blender_iso_commun import Builder, _n, _lk, _principled, _rgba, _bevel, coords_triplanaires


# ================================================================================================================================================================
# Géométrie orientée
# ================================================================================================================================================================
class Bt(Builder):
    """Builder dont les polygones sont orientés par une direction « vers l'extérieur » (aucune dépendance au recalcul de normales : les surfaces ouvertes sont permises)."""

    def qo(self, mat, pts, out, smooth=False):
        pts = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]; n += V(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.dot(V(out)) < 0: pts = pts[::-1]
        self.add(mat, [tuple(p) for p in pts], [tuple(range(len(pts)))], smooth)

    def cub(self, mat, x0, x1, y0, y1, z0, z1, sans=''):
        """Boîte alignée sur les axes, normales vers l'extérieur ; sans = faces omises parmi 'xX yY zZ' (minuscule = face −, majuscule = face +)."""
        P = lambda x, y, z: (x, y, z)
        F = {'x': ([P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)], (-1, 0, 0)), 'X': ([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], (1, 0, 0)),
             'y': ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], (0, -1, 0)), 'Y': ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], (0, 1, 0)),
             'z': ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], (0, 0, -1)), 'Z': ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], (0, 0, 1))}
        for k, (pts, o) in F.items():
            if k not in sans: self.qo(mat, pts, o)

    def plaque(self, mat, mat_bord, pts, ep, out):
        """Polygone plan épaissi (dalle de toit, auvent) : face haute (vers `out`), face basse décalée de `ep`, chants."""
        out = V(out).normalized(); pts = [V(p) for p in pts]
        self.qo(mat, pts, out); low = [p - out * ep for p in pts]; self.qo(mat_bord, low, -out)
        for i in range(len(pts)):
            j = (i + 1) % len(pts); mid = (pts[i] + pts[j]) / 2; ctr = sum(pts, V((0, 0, 0))) / len(pts)
            self.qo(mat_bord, [pts[i], pts[j], low[j], low[i]], (mid - ctr))

    def plaque_haut(self, mat, mat_bord, pts, ep):
        """Comme plaque(), la face haute étant celle dont la normale monte (versants de toit)."""
        pts = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]; n += V(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.z < 0: n = -n
        self.plaque(mat, mat_bord, pts, ep, n)

    def barre(self, mat, p0, p1, e=0.04, sans=''):
        """Section carrée e × e entre deux points (balustre, tige, poteau incliné) : prisme à 4 faces + extrémités."""
        p0, p1 = V(p0), V(p1); d = (p1 - p0); L = d.length
        if L < 1e-6: return
        d = d / L; a = d.cross(V((0, 0, 1)))
        if a.length < 1e-3: a = d.cross(V((1, 0, 0)))
        a = a.normalized() * e / 2; b = d.cross(a).normalized() * e / 2
        c = [(a + b), (a - b), (-a - b), (-a + b)]
        for i in range(4):
            j = (i + 1) % 4; self.qo(mat, [p0 + c[i], p0 + c[j], p1 + c[j], p1 + c[i]], (c[i] + c[j]))
        self.qo(mat, [p0 + k for k in c], -d); self.qo(mat, [p1 + k for k in c], d)

    def sphere(self, mat, cx, cy, cz, r, seg=10, rx=1.0, ry=1.0, rz=1.0, smooth=True):
        prof = [(0.001, cz - r * rz)] + [(r * math.sin(t), cz - r * rz * math.cos(t)) for t in [math.pi * k / 6 for k in range(1, 6)]] + [(0.001, cz + r * rz)]
        self.lathe(mat, cx, cy, prof, seg, smooth=smooth, rx=rx, ry=ry)

    def cyl(self, mat, cx, cy, z0, z1, r, seg=14, rx=1.0, ry=1.0, caps=True):
        self.frustum(mat, cx, cy, z0, z1, r, r, seg, rx, ry, True, caps)


class Face:
    """Repère d'une façade : point = o + u·U + z·Z − d·n (d > 0 vers l'intérieur) ; U = vers la droite quand on regarde le mur de l'extérieur."""
    def __init__(s, o, U, n):
        s.o = V(o); s.U = V(U); s.n = V(n); s.Z = V((0, 0, 1))

    def p(s, u, z, d=0.0):
        return s.o + s.U * u + s.Z * z - s.n * d


def face_moins_y(y0, x_gauche):   # façade avant (flanc gauche de l'image) : le mur est dans le plan y = y0, u = x − x_gauche
    return Face((x_gauche, y0, 0), (1, 0, 0), (0, -1, 0))


def face_plus_x(x0, y_debut):     # façade latérale droite (à l'ombre) : plan x = x0, u = y − y_debut
    return Face((x0, y_debut, 0), (0, 1, 0), (1, 0, 0))


def mur(B, F, mat, mat_ebr, u0, u1, z0, z1, ouv, prof):
    prof_def = prof
    """Mur plein (u0..u1, z0..z1) percé d'ouvertures [(a, b, c, d)] : cellules pleines + ébrasements de profondeur `prof`."""
    us = sorted({u0, u1} | {o[0] for o in ouv} | {o[1] for o in ouv}); zs = sorted({z0, z1} | {o[2] for o in ouv} | {o[3] for o in ouv})
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            a, b, c, d = us[i], us[i + 1], zs[j], zs[j + 1]
            if b - a < 1e-4 or d - c < 1e-4: continue
            uc, zc = (a + b) / 2, (c + d) / 2
            if any(o[0] < uc < o[1] and o[2] < zc < o[3] for o in ouv): continue
            B.qo(mat, [F.p(a, c), F.p(b, c), F.p(b, d), F.p(a, d)], F.n)
    for o in ouv:
        a, b, c, d = o[:4]; prof = o[4] if len(o) > 4 else prof_def
        B.qo(mat_ebr, [F.p(a, c), F.p(a, d), F.p(a, d, prof), F.p(a, c, prof)], F.U)
        B.qo(mat_ebr, [F.p(b, c), F.p(b, d), F.p(b, d, prof), F.p(b, c, prof)], -F.U)
        B.qo(mat_ebr, [F.p(a, c), F.p(b, c), F.p(b, c, prof), F.p(a, c, prof)], F.Z)
        B.qo(mat_ebr, [F.p(a, d), F.p(b, d), F.p(b, d, prof), F.p(a, d, prof)], -F.Z)


def boite_f(B, mat, F, a, b, c, d, d0, d1, sans=''):
    """Boîte dans le repère de façade : u ∈ [a, b], z ∈ [c, d], profondeur d ∈ [d0, d1] (négatif = en saillie)."""
    pts = lambda u, z, dd: F.p(u, z, dd)
    s = {'u-': ([pts(a, c, d0), pts(a, d, d0), pts(a, d, d1), pts(a, c, d1)], -F.U), 'u+': ([pts(b, c, d0), pts(b, d, d0), pts(b, d, d1), pts(b, c, d1)], F.U),
         'z-': ([pts(a, c, d0), pts(b, c, d0), pts(b, c, d1), pts(a, c, d1)], -F.Z), 'z+': ([pts(a, d, d0), pts(b, d, d0), pts(b, d, d1), pts(a, d, d1)], F.Z),
         'n+': ([pts(a, c, d0), pts(b, c, d0), pts(b, d, d0), pts(a, d, d0)], F.n), 'n-': ([pts(a, c, d1), pts(b, c, d1), pts(b, d, d1), pts(a, d, d1)], -F.n)}
    for k, (q, o) in s.items():
        if k not in sans: B.qo(mat, q, o)


# ================================================================================================================================================================
# Éléments d'architecture
# ================================================================================================================================================================
def appui(B, M, F, a, b, z, sail=0.10, ep=0.07, prof_ret=0.12, mat=None, deb=0.07):
    boite_f(B, mat or M.pierre_l, F, a - deb, b + deb, z - ep, z + 0.015, -sail, prof_ret)


def encadrement(B, M, F, a, b, c, d, l=0.15, sail=0.05, mat=None, linteau=0.0, clef=False):
    mat = mat or M.pierre_l
    boite_f(B, mat, F, a - l, a, c - 0.02, d + l, -sail, 0.0); boite_f(B, mat, F, b, b + l, c - 0.02, d + l, -sail, 0.0)
    boite_f(B, mat, F, a - l, b + l, d, d + l + linteau, -sail, 0.0)
    if clef: boite_f(B, mat, F, (a + b) / 2 - 0.11, (a + b) / 2 + 0.11, d - 0.12, d + l + linteau + 0.05, -sail - 0.04, 0.0)


def vitre(B, M, F, a, b, c, d, g, variante, rng):
    """Vitrage placé à la profondeur g (variantes : sombre, rideau, store, store_mi, rideaux, allumee) : le verre (vernis de reflet) couvre un fond de pièce ou de tissu."""
    n = F.n; Q = lambda mat, u0, u1, z0, z1: B.qo(mat, [F.p(u0, z0, g), F.p(u1, z0, g), F.p(u1, z1, g), F.p(u0, z1, g)], n)
    if variante == 'sombre': Q(M.v_sombre, a, b, c, d)
    elif variante == 'allumee': Q(M.v_allumee, a, b, c, d)
    elif variante == 'rideau': Q(M.v_rideau[rng.randrange(len(M.v_rideau))], a, b, c, d)
    elif variante == 'store': Q(M.v_store, a, b, c, d)
    elif variante == 'store_mi':
        h = c + (d - c) * rng.uniform(0.38, 0.62); Q(M.v_sombre, a, b, c, h); Q(M.v_store, a, b, h, d)
    elif variante == 'rideaux':
        w = (b - a) * rng.uniform(0.22, 0.30); mt = M.v_rideau[rng.randrange(len(M.v_rideau))]; Q(M.v_sombre, a + w, b - w, c, d); Q(mt, a, a + w, c, d); Q(mt, b - w, b, c, d)


def variante_fenetre(rng, mix=None):
    mix = mix or [('sombre', 3), ('rideau', 3), ('store_mi', 2), ('rideaux', 2), ('store', 1), ('allumee', 1)]
    t = sum(w for _, w in mix); r = rng.uniform(0, t)
    for k, w in mix:
        r -= w
        if r <= 0: return k
    return mix[0][0]


def fenetre(B, M, F, a, b, c, d, prof=0.34, rng=None, cadre=None, croisillons=1, traverse=0.72, variante=None, epais=0.06):
    """Fenêtre à battants : verre en retrait (prof − 0,1), dormant (4 pièces), montant central et traverse, appui saillant ; la variante de fond (rideau, store…) est tirée au sort."""
    rng = rng or random.Random(1); cadre = cadre or M.cadre_b; g = prof - 0.10
    vitre(B, M, F, a, b, c, d, g, variante or variante_fenetre(rng), rng)
    f0, f1 = g - 0.09, g + 0.005
    boite_f(B, cadre, F, a, a + epais, c, d, f0, f1); boite_f(B, cadre, F, b - epais, b, c, d, f0, f1)
    boite_f(B, cadre, F, a, b, c, c + epais * 1.2, f0, f1); boite_f(B, cadre, F, a, b, d - epais, d, f0, f1)
    if croisillons:
        m = (a + b) / 2; boite_f(B, cadre, F, m - 0.025, m + 0.025, c, d, f0 - 0.01, f1)
        if traverse: zt = c + (d - c) * traverse; boite_f(B, cadre, F, a, b, zt - 0.025, zt + 0.025, f0 - 0.01, f1)


def volets(B, M, F, a, b, c, d, rng, ouverts=True, lames=6, ferme=False):
    """Deux vantaux persiennés, rabattus de part et d'autre de la fenêtre (ou fermés)."""
    w = (b - a) / 2
    for s in (-1, 1):
        if ferme: u0, u1 = (a, a + w) if s < 0 else (a + w, b)
        else: u0, u1 = (a - w - 0.02, a - 0.02) if s < 0 else (b + 0.02, b + w + 0.02)
        boite_f(B, M.volet, F, u0, u1, c - 0.03, d + 0.03, -0.045, -0.01)
        for k in range(lames):
            z = c + 0.03 + (d - c - 0.0) * (k + 0.5) / lames; boite_f(B, M.volet_c, F, u0 + 0.05, u1 - 0.05, z - 0.016, z + 0.016, -0.057, -0.045)


def fenetre_moderne(B, M, F, a, b, c, d, prof=0.16, rng=None, variante=None, nvant=2, cadre=None):
    rng = rng or random.Random(2); cadre = cadre or M.alu; g = prof - 0.05
    vitre(B, M, F, a, b, c, d, g, variante or variante_fenetre(rng, [('sombre', 3), ('rideau', 2), ('store_mi', 2), ('store', 2), ('allumee', 1)]), rng)
    e = 0.05; f0, f1 = g - 0.07, g
    boite_f(B, cadre, F, a, a + e, c, d, f0, f1); boite_f(B, cadre, F, b - e, b, c, d, f0, f1); boite_f(B, cadre, F, a, b, c, c + e, f0, f1); boite_f(B, cadre, F, a, b, d - e, d, f0, f1)
    for k in range(1, nvant):
        m = a + (b - a) * k / nvant; boite_f(B, cadre, F, m - 0.03, m + 0.03, c, d, f0 - 0.02, f1)


def garde_corps_fer(B, M, F, a, b, z, h=1.0, sail=0.9, pas=0.15, mat=None, lisses=True, ret=0.0):
    """Garde-corps de fer forgé en façade : lisse haute, lisse basse, balustres, montants d'angle (sail = saillie de la dalle de balcon)."""
    mat = mat or M.fer; e = 0.028
    n = max(2, int((b - a) / pas)); xs = [a + (b - a) * i / n for i in range(n + 1)]
    for u in xs: B.barre(mat, F.p(u, z + 0.05, sail), F.p(u, z + h, sail), e)
    for zz, ee in ((z + h, 0.05), (z + 0.08, 0.035), (z + h * 0.55, 0.025)):
        B.barre(mat, F.p(a, zz, sail), F.p(b, zz, sail), ee)
    for (u0, u1) in ((a, a), (b, b)):
        B.barre(mat, F.p(u0, z, sail), F.p(u0, z, 0.0), 0.035); B.barre(mat, F.p(u0, z + h, sail), F.p(u0, z + h, 0.0), 0.04)
    # volutes décoratives : petits losanges entre balustres tous les 5 balustres
    for i in range(2, n - 1, 4):
        u = xs[i]; zc = z + h * 0.32; B.barre(mat, F.p(u - 0.06, zc, sail), F.p(u + 0.06, zc + 0.08, sail), 0.02); B.barre(mat, F.p(u - 0.06, zc + 0.08, sail), F.p(u + 0.06, zc, sail), 0.02)


def balcon_dalle(B, M, F, a, b, z, sail=0.9, ep=0.12, mat=None, consoles=True):
    mat = mat or M.pierre_l
    boite_f(B, mat, F, a, b, z - ep, z, -sail, 0.0)
    boite_f(B, mat, F, a, b, z - ep - 0.07, z - ep, -sail * 0.96, -0.02)
    if consoles:
        for u in (a + 0.18, b - 0.18, (a + b) / 2):
            boite_f(B, mat, F, u - 0.07, u + 0.07, z - ep - 0.52, z - ep - 0.07, -sail * 0.78, 0.0)


def gouttiere(B, M, p0, p1, sortant, r=0.075):
    """Chéneau demi-rond de zinc le long d'un égout (de p0 à p1) ; sortant = direction horizontale vers l'extérieur du mur."""
    prof = [(0.0 + r * (1 - math.cos(t)), -r * math.sin(t) * 0.0 - r * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
    prof = [(r + r * math.cos(math.pi + math.pi * k / 8), r * 0.2 - r * math.sin(math.pi * k / 8)) for k in range(9)]
    inner = [(r + (r - 0.014) * math.cos(math.pi + math.pi * k / 8), r * 0.2 - (r - 0.014) * math.sin(math.pi * k / 8)) for k in range(8, -1, -1)]
    B.molding(M.zinc_m, p0, p1, prof + inner, sortant)


def descente(B, M, x, y, z0, z1, r=0.045, sortant=(0, -1, 0)):
    B.cyl(M.zinc_m, x, y, z0, z1, r, 10)
    n = int((z1 - z0) / 1.6) + 1
    for k in range(n + 1):   # colliers
        z = z0 + (z1 - z0) * k / max(n, 1); B.cyl(M.fer, x, y, z - 0.025, z + 0.025, r + 0.012, 10)
    B.cyl(M.zinc_m, x, y + (-0.1 if sortant[1] < 0 else 0), z0 - 0.0, z0 + 0.25, r * 1.15, 10)


def cheminee(B, M, cx, cy, z0, h, w=0.75, d=0.55, pots=2, mat=None, chapeau=True):
    mat = mat or M.brique
    B.cub(mat, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0, z0 + h)
    if chapeau:
        B.cub(M.pierre_l, cx - w / 2 - 0.07, cx + w / 2 + 0.07, cy - d / 2 - 0.07, cy + d / 2 + 0.07, z0 + h, z0 + h + 0.09)
        B.cub(M.pierre_l, cx - w / 2 - 0.03, cx + w / 2 + 0.03, cy - d / 2 - 0.03, cy + d / 2 + 0.03, z0 + h + 0.09, z0 + h + 0.14)
    for k in range(pots):
        px = cx + (k - (pots - 1) / 2) * (w * 0.5); B.frustum(M.poterie, px, cy, z0 + h + 0.14, z0 + h + 0.55, 0.12, 0.09, 10, caps=True)
        B.frustum(M.poterie, px, cy, z0 + h + 0.55, z0 + h + 0.62, 0.12, 0.125, 10, caps=True)
    B.cub(M.zinc_m, cx - w / 2 - 0.04, cx + w / 2 + 0.04, cy - d / 2 - 0.04, cy + d / 2 + 0.04, z0, z0 + 0.14)   # solin


def clim(B, M, x, y, z, orient='X', w=0.8, h=0.55, e=0.30):
    """Groupe extérieur de climatisation : caisson, grille de ventilateur, pieds ; orient = face avec grille."""
    if orient == 'X': B.cub(M.clim, x, x + e, y - w / 2, y + w / 2, z, z + h); B.cyl(M.fer, x + e + 0.003, y, z + h / 2 - 0.0, z + h / 2 + 0.001, 0.0, 4)
    else: B.cub(M.clim, x - w / 2, x + w / 2, y - e, y, z, z + h)
    if orient == 'X':
        for k in range(5): B.cub(M.fer, x + e, x + e + 0.012, y - w / 2 + 0.06, y + w / 2 - 0.06, z + 0.08 + k * (h - 0.16) / 4 - 0.01, z + 0.08 + k * (h - 0.16) / 4 + 0.01)
    else:
        for k in range(5): B.cub(M.fer, x - w / 2 + 0.06, x + w / 2 - 0.06, y - e - 0.012, y - e, z + 0.08 + k * (h - 0.16) / 4 - 0.01, z + 0.08 + k * (h - 0.16) / 4 + 0.01)


def parabole(B, M, x, y, z, ang=0.0, r=0.34):
    prof = [(0.001, 0.0), (r * 0.5, 0.025), (r, 0.10)]
    xf = None
    B.lathe(M.alu_c, x, y, [(0.001, z), (r * 0.45, z + 0.035), (r, z + 0.12), (r - 0.01, z + 0.125), (r * 0.45, z + 0.045), (0.001, z + 0.012)], 14, smooth=True, rx=0.9, ry=0.9, closed=False)
    B.barre(M.alu_c, (x, y, z - 0.32), (x, y, z + 0.05), 0.04); B.barre(M.alu_c, (x, y, z + 0.06), (x - 0.2, y - 0.2, z + 0.28), 0.015)


def antenne_tv(B, M, x, y, z, h=1.6):
    B.barre(M.alu_c, (x, y, z), (x, y, z + h), 0.035)
    for k in range(5):
        zz = z + h * (0.45 + 0.11 * k); w = 0.55 - 0.07 * k; B.barre(M.alu_c, (x - w / 2, y, zz), (x + w / 2, y, zz), 0.014)
    B.barre(M.alu_c, (x, y - 0.15, z + h * 0.45), (x, y + 0.15, z + h * 0.45), 0.014)


def lucarne(B, M, cx, y_mur, z_base, larg=1.3, haut=1.45, prof=1.5, toit=None, mur_mat=None, rng=None, pente=0.55, fronton=False, cote_toit=None):
    """Lucarne sur versant orienté −Y : façade verticale à fenêtre, joues triangulaires, petit toit à deux pans ; y_mur = plan de la façade, la lucarne s'enfonce vers +Y."""
    rng = rng or random.Random(3); toit = toit or M.zinc; mur_mat = mur_mat or M.enduit_c
    x0, x1 = cx - larg / 2, cx + larg / 2; zt = z_base + haut
    F = face_moins_y(y_mur, x0)
    B.qo(mur_mat, [F.p(0, z_base), F.p(larg, z_base), F.p(larg, zt), F.p(0, zt)], F.n) if False else None
    ouv = [(0.24, larg - 0.24, z_base + 0.30, zt - 0.10)]
    mur(B, F, mur_mat, M.cadre_b, 0, larg, z_base, zt, ouv, 0.22)
    fenetre(B, M, F, 0.24, larg - 0.24, z_base + 0.30, zt - 0.10, 0.22, rng, croisillons=1, traverse=0.0)
    appui(B, M, F, 0.24, larg - 0.24, z_base + 0.30, 0.07, 0.05, 0.05, M.zinc_m, 0.04)
    ya = y_mur + prof
    for x in (x0, x1):   # joues
        B.qo(mur_mat, [(x, y_mur, z_base), (x, ya, z_base), (x, ya, zt), (x, y_mur, zt)], (-1 if x == x0 else 1, 0, 0))
    zf = zt + larg * 0.38
    # toit à deux pans (faîtage dans l'axe Y)
    zr = zt + 0.5 * larg * pente + 0.05
    B.plaque(toit, M.zinc_m, [(x0 - 0.12, y_mur - 0.15, zt), (cx, y_mur - 0.15, zr), (cx, ya, zr + 0.0), (x0 - 0.12, ya, zt + 0.0)], 0.05, (-pente, 0, 1))
    B.plaque(toit, M.zinc_m, [(x1 + 0.12, y_mur - 0.15, zt), (x1 + 0.12, ya, zt), (cx, ya, zr), (cx, y_mur - 0.15, zr)], 0.05, (pente, 0, 1))
    B.qo(mur_mat, [(x0, y_mur, zt), (x1, y_mur, zt), (cx, y_mur, zr - 0.03)], (0, -1, 0))   # fronton triangulaire
    B.cub(M.zinc_m, cx - 0.03, cx + 0.03, y_mur - 0.17, ya, zr - 0.0, zr + 0.05)


def lucarne_f(B, M, F, uc, larg, z_base, haut, prof, toit=None, mur_mat=None, rng=None, pente=0.55, mat_pignon=None, cadre=None):
    """Lucarne dans le repère d'une façade (F.n = vers l'extérieur) : fenêtre en retrait, joues, toit à deux pans (faîtage perpendiculaire au versant), fronton triangulaire, appui de zinc."""
    rng = rng or random.Random(3); toit = toit or M.zinc; mur_mat = mur_mat or M.enduit_c
    a, b = uc - larg / 2, uc + larg / 2; zt = z_base + haut
    ouv = [(a + 0.22, b - 0.22, z_base + 0.28, zt - 0.12)]
    mur(B, F, mur_mat, M.cadre_b, a, b, z_base, zt, ouv, 0.22)
    fenetre(B, M, F, a + 0.22, b - 0.22, z_base + 0.28, zt - 0.12, 0.22, rng, cadre=cadre, croisillons=1, traverse=0.0)
    appui(B, M, F, a + 0.22, b - 0.22, z_base + 0.28, 0.07, 0.05, 0.05, M.zinc_m, 0.04)
    zr = zt + 0.5 * larg * pente + 0.05
    for u in (a, b):   # joues
        B.qo(mur_mat, [F.p(u, z_base, 0), F.p(u, z_base, prof), F.p(u, zt, prof), F.p(u, zt, 0)], F.U if u == b else -F.U)
    uc_ = (a + b) / 2
    B.plaque_haut(toit, M.zinc_m, [F.p(a - 0.12, zt, -0.14), F.p(uc_, zr, -0.14), F.p(uc_, zr, prof), F.p(a - 0.12, zt, prof)], 0.05)
    B.plaque_haut(toit, M.zinc_m, [F.p(b + 0.12, zt, -0.14), F.p(uc_, zr, -0.14), F.p(uc_, zr, prof), F.p(b + 0.12, zt, prof)], 0.05)
    B.qo(mat_pignon or mur_mat, [F.p(a, zt, 0), F.p(b, zt, 0), F.p(uc_, zr - 0.03, 0)], F.n)
    B.barre(M.zinc_m, F.p(uc_, zr + 0.02, -0.16), F.p(uc_, zr + 0.02, prof), 0.07)
    B.sphere(M.zinc_m, *(F.p(uc_, zr + 0.14, -0.16)[0], F.p(uc_, zr + 0.14, -0.16)[1]), F.p(uc_, zr + 0.14, -0.16)[2], 0.06, 6)


def _plaquettes(B, mats, cx, cy, cz, rx, ry, rz, n, taille, rng, creux=0.35, vers_haut=0.55):
    """Feuillage en paquets de feuilles : n petites plaquettes hexagonales (rayon `taille`) semées dans un ellipsoïde (peau épaisse : `creux` = rayon intérieur relatif), inclinées au hasard avec un biais vers le haut,
    teinte par hauteur (dessus plus clair) ; les trous entre plaquettes laissent passer l'ombre : le houppier a un vrai volume et une silhouette dentelée, pas une boule lisse."""
    for k in range(n):
        while True:
            u, v, w = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1); q = u * u + v * v + w * w
            if creux * creux < q <= 1.0: break
        px, py, pz = cx + u * rx, cy + v * ry, cz + w * rz
        nrm = V((u * 0.6, v * 0.6, abs(w) * 0.2 + vers_haut + 0.3 * w)); nrm += V((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.4))); nrm.normalize()
        a = nrm.cross(V((0, 0, 1)))
        if a.length < 1e-3: a = V((1, 0, 0))
        a.normalize(); b = nrm.cross(a); r = taille * rng.uniform(0.75, 1.25); ph = rng.uniform(0, 6.28)
        pts = [V((px, py, pz)) + a * (r * math.cos(ph + t * 1.0472) * 1.15) + b * (r * math.sin(ph + t * 1.0472) * 0.9) for t in range(6)]
        m = mats[min(len(mats) - 1, max(0, int((w * 0.5 + 0.5) * len(mats) + rng.uniform(-0.8, 0.8))))]
        B.qo(m, pts, nrm)


def arbre(B, M, x, y, h=3.4, r=1.25, rng=None, essence='feuillu'):
    """Arbre : tronc avec départs de branches, houppier fait de grappes de plaquettes de feuilles (3 teintes) ; conifère : étages de rameaux en plaquettes."""
    rng = rng or random.Random(5)
    B.frustum(M.ecorce, x, y, 0, h * 0.58, 0.11 * (0.8 + 0.2 * r), 0.06, 9, caps=True)
    if essence == 'conifere':
        for k in range(6):
            zk = h * (0.20 + 0.13 * k); rk = r * (1.0 - 0.15 * k); _plaquettes(B, [M.feuille_c, M.feuille_c, M.feuille], x, y, zk + 0.2, rk, rk, 0.38, int(26 * (1 - 0.1 * k)) + 6, 0.2, rng, 0.45, 0.2)
        B.frustum(M.feuille_c, x, y, h * 0.9, h * 1.04, 0.18, 0.02, 7, caps=True)
        return
    nb = 3 + int(r > 1.0)
    for k in range(nb):   # charpentières
        a = 6.283 * k / nb + rng.uniform(-0.4, 0.4); L = r * rng.uniform(0.45, 0.7); z0 = h * rng.uniform(0.45, 0.58)
        B.barre(M.ecorce, (x, y, z0), (x + L * math.cos(a), y + L * math.sin(a), z0 + h * rng.uniform(0.16, 0.26)), 0.09)
    amas = 5 + int(2 * r)
    for k in range(amas):
        a = rng.uniform(0, 6.283); rr = rng.uniform(0.0, r * 0.62); cz = h * rng.uniform(0.66, 0.92); s = r * rng.uniform(0.42, 0.62)
        _plaquettes(B, [M.feuille_c, M.feuille, M.feuille_h], x + rr * math.cos(a), y + rr * math.sin(a), cz, s, s, s * 0.78, int(34 * r + 26), 0.19 + 0.04 * r, rng)


def buisson(B, M, x, y, r=0.5, rng=None, fleurs=None, mat=None, h=None):
    rng = rng or random.Random(6)
    hh = h or r
    _plaquettes(B, [M.feuille_c, mat or M.feuille, M.feuille_h], x, y, hh * 0.55, r * 0.95, r * 0.95, hh * 0.62, int(30 + 70 * r), 0.11 + 0.03 * r, rng, 0.3, 0.5)
    if fleurs:
        for k in range(14):
            a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.15, r * 0.8); z = hh * rng.uniform(0.55, 1.05)
            B.sphere(fleurs[k % len(fleurs)], x + d * math.cos(a), y + d * math.sin(a), z, 0.055, 5)


def haie(B, M, x0, x1, y0, y1, h=0.9, mat=None):
    B.cub(mat or M.feuille, x0, x1, y0, y1, 0.0, h, sans='z')


def sol_plat(B, mat, x0, x1, y0, y1, z=0.0):
    B.qo(mat, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1))


def parcelle(B, M, trottoir=0.95, haut_bord=0.11, mat_sol=None, bordure=None):
    """Dalle de la case (10 m × 10 m) : sol plat plein losange + trottoir en pavés surélevé de 0,11 m sur le pourtour (bordure de granit) : la silhouette de la dalle reste le losange de la case."""
    h = 5.0; t = h - trottoir
    sol_plat(B, mat_sol or M.sol_cour, -h, h, -h, h, 0.0)
    for (x0, x1, y0, y1) in ((-h, h, -h, -t), (-h, h, t, h), (-h, -t, -t, t), (t, h, -t, t)):
        B.cub(M.trottoir, x0, x1, y0, y1, 0.0, haut_bord, sans='z')
    # liseré de bordure (granit) du côté intérieur
    e = 0.12
    for (x0, x1, y0, y1) in ((-t, t, -t - e, -t), (-t, t, t, t + e), (-t - e, -t, -t - e, t + e), (t, t + e, -t - e, t + e)):
        B.cub(M.bordure, x0, x1, y0, y1, 0.0, haut_bord + 0.02, sans='z')


# ================================================================================================================================================================
# Matériaux (procéduraux, coordonnées monde)
# ================================================================================================================================================================
def _avec_swap(fn, *a, **k):
    """Applique fn en permutant les axes x/y des coordonnées de projection (toits dont la pente est selon X : joints debout et rangs de tuiles tournés de 90°)."""
    orig = C.coords_triplanaires
    def sw(nt, echelle=1.0):
        o = orig(nt, echelle); s = nt.nodes.new('ShaderNodeSeparateXYZ'); c = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(o, s.inputs[0]); nt.links.new(s.outputs['Y'], c.inputs['X']); nt.links.new(s.outputs['X'], c.inputs['Y']); nt.links.new(s.outputs['Z'], c.inputs['Z']); return c.outputs[0]
    C.coords_triplanaires = sw
    try: return fn(*a, **k)
    finally: C.coords_triplanaires = orig


def _mat_vide(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    return m, nt


def mat_enduit(nom, c1, c2=None, rug=0.88, salete=0.42, plinthe=1.0, grain=0.5, couleur_salete=(0.20, 0.17, 0.13)):
    """Enduit / crépi : variation de teinte à grande échelle, coulures verticales (bruit étiré), salissure qui monte du sol, grain fin en relief."""
    c2 = c2 or tuple(x * 0.93 for x in c1)
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug)
    co = coords_triplanaires(nt)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 5.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, nz.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    sc = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _lk(nt, co, sc.inputs[0]); sc.inputs[1].default_value = (6.0, 0.9, 1.0)
    st = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, sc.outputs[0], st.inputs['Vector']); st.inputs['Scale'].default_value = 1.0; st.inputs['Detail'].default_value = 6.0; st.inputs['Roughness'].default_value = 0.7
    rs = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, st.outputs['Fac'], rs.inputs['Fac']); rs.color_ramp.elements[0].position = 0.58; rs.color_ramp.elements[1].position = 0.95
    # salissure du pied de mur : fonction de z
    gz = _n(nt, 'ShaderNodeNewGeometry'); sz = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, gz.outputs['Position'], sz.inputs[0])
    rz = _n(nt, 'ShaderNodeMapRange'); _lk(nt, sz.outputs['Z'], rz.inputs['Value']); rz.inputs['From Min'].default_value = 0.0; rz.inputs['From Max'].default_value = 1.8; rz.inputs['To Min'].default_value = 0.55 * plinthe; rz.inputs['To Max'].default_value = 0.0
    mul = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); _lk(nt, rs.outputs['Color'], mul.inputs[0]); mul.inputs[1].default_value = salete
    add = _n(nt, 'ShaderNodeMath', operation='ADD', use_clamp=True); _lk(nt, mul.outputs[0], add.inputs[0]); _lk(nt, rz.outputs[0], add.inputs[1])
    mxs = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, add.outputs[0], mxs.inputs[0]); _lk(nt, mx.outputs[2], mxs.inputs[6]); mxs.inputs[7].default_value = _rgba(couleur_salete)
    _lk(nt, mxs.outputs[2], p.inputs['Base Color'])
    g = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, g.inputs['Vector']); g.inputs['Scale'].default_value = 140.0; g.inputs['Detail'].default_value = 3.0
    bm = _n(nt, 'ShaderNodeBump'); _lk(nt, g.outputs['Fac'], bm.inputs['Height']); bm.inputs['Strength'].default_value = grain; bm.inputs['Distance'].default_value = 0.02
    bv = _bevel(nt, 0.02, 4); _lk(nt, bv.outputs[0], bm.inputs['Normal']); _lk(nt, bm.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_pierre2(nom, c1, c2, joint, assise=0.55, largeur=1.15, jt=0.02, rug=0.72, bosse=0.8, bossage=False, salete=0.22, bevel=0.014, grain=0.7, variation=0.10, couleur_salete=(0.20, 0.17, 0.13), metal=0.0, plinthe=0.5):
    """Maçonnerie (pierre de taille, brique) sans taches parasites : appareil en assises (Brick), faible variation de teinte bloc à bloc, légère variation à grande échelle, coulures verticales
    discrètes (bruit étiré) et salissure du pied de mur (fonction de z), joints creux en relief, grain fin ; arêtes adoucies (Bevel)."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=metal)
    co = C.coords_triplanaires(nt)
    br = _n(nt, 'ShaderNodeTexBrick'); br.offset = 0.5; br.offset_frequency = 2; br.squash = 1.0; br.squash_frequency = 2
    _lk(nt, co, br.inputs['Vector']); br.inputs['Color1'].default_value = _rgba(c1); br.inputs['Color2'].default_value = _rgba(c2); br.inputs['Mortar'].default_value = _rgba(joint)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = jt; br.inputs['Mortar Smooth'].default_value = 0.4 if not bossage else 0.7
    br.inputs['Bias'].default_value = 0.0; br.inputs['Brick Width'].default_value = largeur; br.inputs['Row Height'].default_value = assise
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 3.0
    rv = _n(nt, 'ShaderNodeMapRange'); _lk(nt, nz.outputs['Fac'], rv.inputs['Value']); rv.inputs['To Min'].default_value = 1.0 - variation; rv.inputs['To Max'].default_value = 1.0 + variation * 0.4
    mul = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs[0].default_value = 1.0; _lk(nt, br.outputs['Color'], mul.inputs[6])
    cv = _n(nt, 'ShaderNodeCombineXYZ'); _lk(nt, rv.outputs[0], cv.inputs['X']); _lk(nt, rv.outputs[0], cv.inputs['Y']); _lk(nt, rv.outputs[0], cv.inputs['Z']); _lk(nt, cv.outputs[0], mul.inputs[7])
    sc = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _lk(nt, co, sc.inputs[0]); sc.inputs[1].default_value = (5.0, 0.6, 1.0)
    st = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, sc.outputs[0], st.inputs['Vector']); st.inputs['Scale'].default_value = 1.0; st.inputs['Detail'].default_value = 5.0
    rs = _n(nt, 'ShaderNodeMapRange'); _lk(nt, st.outputs['Fac'], rs.inputs['Value']); rs.inputs['From Min'].default_value = 0.45; rs.inputs['From Max'].default_value = 0.85; rs.inputs['To Min'].default_value = 0.0; rs.inputs['To Max'].default_value = salete
    gz = _n(nt, 'ShaderNodeNewGeometry'); sz = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, gz.outputs['Position'], sz.inputs[0])
    rz = _n(nt, 'ShaderNodeMapRange'); _lk(nt, sz.outputs['Z'], rz.inputs['Value']); rz.inputs['From Min'].default_value = 0.0; rz.inputs['From Max'].default_value = 1.6; rz.inputs['To Min'].default_value = plinthe; rz.inputs['To Max'].default_value = 0.0
    ad = _n(nt, 'ShaderNodeMath', operation='ADD', use_clamp=True); _lk(nt, rs.outputs[0], ad.inputs[0]); _lk(nt, rz.outputs[0], ad.inputs[1])
    ms = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, ad.outputs[0], ms.inputs[0]); _lk(nt, mul.outputs[2], ms.inputs[6]); ms.inputs[7].default_value = _rgba(couleur_salete)
    _lk(nt, ms.outputs[2], p.inputs['Base Color'])
    g = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, g.inputs['Vector']); g.inputs['Scale'].default_value = 70.0; g.inputs['Detail'].default_value = 4.0
    h = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, g.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.10 * grain; _lk(nt, br.outputs['Fac'], h.inputs[2])
    bmp = _n(nt, 'ShaderNodeBump'); _lk(nt, h.outputs[0], bmp.inputs['Height']); bmp.inputs['Strength'].default_value = bosse; bmp.inputs['Distance'].default_value = 0.06 if bossage else 0.03
    bv = _bevel(nt, bevel, 5); _lk(nt, bv.outputs[0], bmp.inputs['Normal']); _lk(nt, bmp.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_brique(nom, cs, joint, brique=(0.30, 0.108), jt=0.022, salete=0.22, rug=0.86, variation=0.16):
    """Brique de parement : appareil en panneresses, joints creux clairs, tons tirés au sort par brique, voile sombre de pied."""
    return mat_pierre2(nom, cs[0], cs[1], joint, brique[1], brique[0], jt, rug, 1.15, False, salete, 0.006, 0.8, variation, (0.10, 0.08, 0.06), plinthe=0.45)


def mat_tuiles(nom, c1, c2, joint, rang=0.21, larg=0.17, axe_x=False, jt=0.028, rug=0.62):
    f = lambda: mat_pierre2(nom, c1, c2, joint, rang, larg, jt, rug, 1.5, False, 0.20, 0.01, 1.0, 0.10, (0.07, 0.06, 0.05), plinthe=0.0)
    return _avec_swap(f) if axe_x else f()


def mat_zinc_joint(nom, couleur=(0.27, 0.28, 0.29), pas=0.62, axe_x=False):
    f = lambda: mat_pierre2(nom, couleur, tuple(x * 0.93 for x in couleur), tuple(x * 0.45 for x in couleur), 30.0, pas, 0.035, 0.60, 1.2, False, 0.10, 0.012, 0.3, 0.05, (0.07, 0.08, 0.09), metal=0.02, plinthe=0.0)
    return _avec_swap(f) if axe_x else f()


def mat_verre_v(nom, base, rug=0.04, pli=0.0, rayures=0.0, coat=1.0, emission=None):
    """Vitrage d'une fenêtre : fond de pièce ou de tissu (base) sous un vernis transparent très lisse qui reflète le ciel (Coat), plis verticaux ou lames horizontales en relief léger."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, **{'Base Color': _rgba(base), 'Roughness': rug if not pli else 0.8})
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = 0.025; p.inputs['Coat IOR'].default_value = 1.5
    if emission: p.inputs['Emission Color'].default_value = _rgba(emission[0]); p.inputs['Emission Strength'].default_value = emission[1]
    if pli or rayures:
        co = coords_triplanaires(nt); sc = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _lk(nt, co, sc.inputs[0]); sc.inputs[1].default_value = (11.0, 0.6, 1.0) if pli else (0.5, 26.0, 1.0)
        w = _n(nt, 'ShaderNodeTexWave', wave_type='BANDS'); _lk(nt, sc.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 1.0; w.inputs['Distortion'].default_value = 0.6
        bm = _n(nt, 'ShaderNodeBump'); _lk(nt, w.outputs['Fac'], bm.inputs['Height']); bm.inputs['Strength'].default_value = 0.5; bm.inputs['Distance'].default_value = 0.02
        _lk(nt, bm.outputs[0], p.inputs['Normal'])
        mc = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mc.inputs[0].default_value = 0.35; mc.inputs[6].default_value = _rgba(base); _lk(nt, w.outputs['Color'], mc.inputs[7]); _lk(nt, mc.outputs[2], p.inputs['Base Color'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_verre_facade(nom, couleur=(0.03, 0.07, 0.10), rug=0.02, variation=1.0):
    """Mur-rideau : verre teinté bleu-vert sombre qui reflète le ciel (Coat) ; panneau à panneau, teinte et reflet légèrement différents (bruit sur grille de 1,5 m)."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, **{'Roughness': rug, 'Metallic': 0.0})
    p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.02; p.inputs['Specular IOR Level'].default_value = 0.9
    g = _n(nt, 'ShaderNodeNewGeometry'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, g.outputs['Position'], sp.inputs[0])
    ax = _n(nt, 'ShaderNodeMath', operation='FLOOR'); ay = _n(nt, 'ShaderNodeMath', operation='FLOOR'); az = _n(nt, 'ShaderNodeMath', operation='FLOOR')
    for nd, k in ((ax, 'X'), (ay, 'Y'), (az, 'Z')):
        dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _lk(nt, sp.outputs[k], dv.inputs[0]); dv.inputs[1].default_value = 1.5 if k != 'Z' else 3.9; _lk(nt, dv.outputs[0], nd.inputs[0])
    cb = _n(nt, 'ShaderNodeCombineXYZ'); _lk(nt, ax.outputs[0], cb.inputs['X']); _lk(nt, ay.outputs[0], cb.inputs['Y']); _lk(nt, az.outputs[0], cb.inputs['Z'])
    wn = _n(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='3D'); _lk(nt, cb.outputs[0], wn.inputs['Vector'])
    rp = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, wn.outputs['Value'], rp.inputs['Fac'])
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = _rgba((couleur[0] * 0.6, couleur[1] * 0.7, couleur[2] * 0.8))
    rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = _rgba((couleur[0] * 1.9, couleur[1] * 1.6, couleur[2] * 1.4))
    _lk(nt, rp.outputs['Color'], p.inputs['Base Color']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_bois(nom, c1, c2, rug=0.6, veine=1.0, bevel=0.01, lames=None):
    """Bois peint ou lasuré : veinage étiré (bruit anisotrope), teinte par lame."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug)
    co = coords_triplanaires(nt); sc = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _lk(nt, co, sc.inputs[0]); sc.inputs[1].default_value = (3.0, 28.0 * veine, 1.0)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, sc.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 6.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, nz.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    _lk(nt, mx.outputs[2], p.inputs['Base Color'])
    bm = _n(nt, 'ShaderNodeBump'); _lk(nt, nz.outputs['Fac'], bm.inputs['Height']); bm.inputs['Strength'].default_value = 0.25; bm.inputs['Distance'].default_value = 0.01
    bv = _bevel(nt, bevel, 3); _lk(nt, bv.outputs[0], bm.inputs['Normal']); _lk(nt, bm.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_lames(nom, c1, c2, pas=0.14, rug=0.6):
    """Bardage bois à claire-voie / lames horizontales : lames de `pas` m, teinte par lame, joints sombres creux."""
    return C.mat_pierre(nom, c1, c2, tuple(x * 0.35 for x in c1), hauteur_assise=pas, largeur=40.0, decalage=0.0, joint_taille=0.07, rugosite=rug, bosse=0.9, bevel=0.01, grain=1.2, echelle_variation=5.0)


def mat_toile(nom, c1, c2, pas=0.42, rug=0.95):
    """Toile de store banne rayée : bandes de largeur `pas` le long de X, tissage en relief."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug)
    g = _n(nt, 'ShaderNodeNewGeometry'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, g.outputs['Position'], sp.inputs[0])
    dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _lk(nt, sp.outputs['X'], dv.inputs[0]); dv.inputs[1].default_value = pas
    fl = _n(nt, 'ShaderNodeMath', operation='FLOOR'); _lk(nt, dv.outputs[0], fl.inputs[0])
    md = _n(nt, 'ShaderNodeMath', operation='MODULO'); _lk(nt, fl.outputs[0], md.inputs[0]); md.inputs[1].default_value = 2.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, md.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    _lk(nt, mx.outputs[2], p.inputs['Base Color'])
    co = coords_triplanaires(nt); w = _n(nt, 'ShaderNodeTexBrick'); _lk(nt, co, w.inputs['Vector']); w.inputs['Scale'].default_value = 90.0; w.inputs['Mortar Size'].default_value = 0.2
    bm = _n(nt, 'ShaderNodeBump'); _lk(nt, w.outputs['Fac'], bm.inputs['Height']); bm.inputs['Strength'].default_value = 0.3; bm.inputs['Distance'].default_value = 0.004
    _lk(nt, bm.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_feuilles(nom, c1, c2, c3=None, rug=0.7):
    """Feuillage : cellules de Voronoï (paquets de feuilles) teintées + grain, relief fort ; léger transmis simulé par éclaircissement des arêtes."""
    m, nt = _mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug)
    p.inputs['Sheen Weight'].default_value = 0.0
    co = coords_triplanaires(nt)
    vo = _n(nt, 'ShaderNodeTexVoronoi'); _lk(nt, co, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 7.5
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 4.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, nz.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    mm = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 0.8; _lk(nt, mx.outputs[2], mm.inputs[6]); _lk(nt, vo.outputs['Distance'], mm.inputs[7])
    br = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); _lk(nt, mm.outputs[2], br.inputs[0]) if False else None
    _lk(nt, mm.outputs[2], p.inputs['Base Color'])
    bm = _n(nt, 'ShaderNodeBump'); _lk(nt, vo.outputs['Distance'], bm.inputs['Height']); bm.inputs['Strength'].default_value = 1.0; bm.inputs['Distance'].default_value = 0.12
    _lk(nt, bm.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def materiaux_communs():
    """Matériaux partagés entre les six bâtiments ; chaque bâtiment ajoute les siens."""
    M = type('M', (), {})()
    S = C.mat_simple
    M.pierre_l = mat_pierre2('pierre_blonde_lisse', (0.80, 0.74, 0.62), (0.77, 0.71, 0.59), (0.55, 0.50, 0.42), 1.8, 3.0, 0.012, 0.7, 0.3, False, 0.12, 0.02, 0.5, 0.05)
    M.pierre = mat_pierre2('pierre_blonde', (0.81, 0.75, 0.62), (0.76, 0.70, 0.57), (0.50, 0.45, 0.37), 0.54, 1.15, 0.02, 0.75, 0.8, False, 0.2, 0.014, 0.7, 0.07)
    M.cadre_b = mat_bois('cadre_blanc', (0.88, 0.87, 0.82), (0.82, 0.81, 0.76), 0.45, 0.3, 0.008)
    M.alu = S('alu_anthracite', (0.045, 0.05, 0.055), 0.38, 0.8, bevel=0.006)
    M.alu_c = C.mat_metal('alu_clair', (0.68, 0.70, 0.72), 0.32, bruit=0.1)
    M.fer = C.mat_metal('fer_forge', (0.025, 0.027, 0.03), 0.5, bruit=0.15, bevel=0.004)
    M.zinc_m = C.mat_metal('zinc_clair', (0.52, 0.55, 0.57), 0.38, bruit=0.18, bevel=0.006)
    M.poterie = S('poterie', (0.55, 0.28, 0.17), 0.65, bevel=0.01)
    M.clim = S('clim', (0.80, 0.81, 0.80), 0.5, bevel=0.01)
    M.volet = mat_bois('volet', (0.22, 0.35, 0.30), (0.19, 0.31, 0.27), 0.55, 0.6, 0.006)
    M.volet_c = mat_bois('volet_lames', (0.17, 0.28, 0.24), (0.15, 0.25, 0.21), 0.55, 0.6, 0.004)
    M.ecorce = S('ecorce', (0.17, 0.12, 0.08), 0.95, bevel=0.0)
    M.feuille = mat_feuilles('feuille_a', (0.10, 0.23, 0.05), (0.20, 0.36, 0.07)); M.feuille_c = mat_feuilles('feuille_b', (0.07, 0.17, 0.05), (0.14, 0.27, 0.06))
    M.feuille_h = mat_feuilles('feuille_h', (0.22, 0.38, 0.08), (0.34, 0.48, 0.10))
    M.gazon = C.mat_gazon('gazon', (0.17, 0.30, 0.07), (0.26, 0.40, 0.09))
    M.terre = S('terre', (0.30, 0.21, 0.14), 0.95, bevel=0.0)
    M.trottoir = C.mat_pavage('trottoir', (0.60, 0.58, 0.54), (0.55, 0.53, 0.49), (0.33, 0.32, 0.30), dalle=(0.9, 0.9), joint_taille=0.03)
    M.bordure = C.mat_pierre('bordure_granit', (0.44, 0.44, 0.45), (0.40, 0.40, 0.42), (0.28, 0.28, 0.29), hauteur_assise=2.0, largeur=1.0, joint_taille=0.015, rugosite=0.5, bosse=0.3, bevel=0.01, grain=0.8)
    M.sol_cour = C.mat_pavage('sol_cour', (0.50, 0.47, 0.41), (0.44, 0.41, 0.36), (0.27, 0.25, 0.22), dalle=(0.7, 0.45), joint_taille=0.025)
    M.gravier = C.mat_gravier('gravier')
    # vitrages
    M.v_sombre = mat_verre_v('v_sombre', (0.020, 0.024, 0.032)); M.v_allumee = mat_verre_v('v_allumee', (0.55, 0.40, 0.20), 0.05, emission=((1.0, 0.72, 0.38), 0.35), coat=0.7)
    M.v_store = mat_verre_v('v_store', (0.62, 0.60, 0.54), 0.05, rayures=1.0)
    M.v_rideau = [mat_verre_v('v_rid_%d' % i, c, 0.05, pli=1.0) for i, c in enumerate([(0.62, 0.58, 0.48), (0.50, 0.36, 0.22), (0.36, 0.42, 0.48), (0.68, 0.66, 0.62), (0.45, 0.20, 0.17)])]
    return M


def lumiere_chaude_scene(sc, taille_soleil=2.0, force_soleil=4.6, force_ciel=0.50, exposition=0.0):
    pass


def preparer(cam, echantillons=96, force_soleil=5.0, force_ciel=0.03, exposition=0.0, graine=11, reflet_ciel=0.42, sat_ciel=0.9):
    """Scène : caméra du jeu, soleil chaud (≈ 4 500 K) et ciel froid ; le ciel est faible pour l'éclairage diffus (ombres franches : flanc droit nettement plus sombre que le flanc gauche) mais
    forte pour les rayons réfléchis (verre, zinc, métal et vernis reflètent un ciel bleu lumineux : « Is Glossy Ray »)."""
    sc, co = C.preparer_scene(cam, echantillons, taille_soleil_deg=2.0, force_soleil=force_soleil, force_ciel=force_ciel, exposition=exposition, graine=graine)
    for l in bpy.data.lights:
        if l.type == 'SUN': l.color = (1.0, 0.91, 0.76)
    nt = sc.world.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; hs = [n for n in nt.nodes if n.type == 'HUE_SAT'][0]; hs.inputs['Saturation'].default_value = sat_ciel
    lp = nt.nodes.new('ShaderNodeLightPath'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'
    nt.links.new(lp.outputs['Is Glossy Ray'], mu.inputs[0]); mu.inputs[1].default_value = reflet_ciel - force_ciel; mu.inputs[2].default_value = force_ciel
    for l in list(bg.inputs['Strength'].links): nt.links.remove(l)
    nt.links.new(mu.outputs[0], bg.inputs['Strength'])
    return sc, co


# ================================================================================================================================================================
# OBJETS DE TOIT : contact obligatoire avec la membrane + emprise à l'intérieur de l'acrotère (retour client : panneaux et climatiseurs « en lévitation gravitationnelle »)
# Cause d'origine : les recettes posaient ces objets à la hauteur du SOMMET de l'acrotère / de l'édicule (m['_top']) au lieu de la membrane (m['_zc']).
# Règle : tout objet de toit est créé par ces fonctions ; chacune l'enregistre (nom, face basse, emprise) ; controle_toit() échoue si |z_bas - z_toit| > 0,02 m ou si l'emprise sort de la zone utile.
# ================================================================================================================================================================
TOIT_TOL = 0.02       # m : écart toléré entre la face basse d'un objet de toit et la membrane
TOIT_MARGE = 0.4      # m : distance minimale entre un objet de toit et le bord intérieur de l'acrotère
ACROTERE = 0.3        # m : épaisseur de l'acrotère (toit_plat, imm_g, moderne_g)


class Toit:
    """Un toit plat : z = hauteur de la membrane ; (x0, x1, y0, y1) = contour extérieur du toit ; zone utile = contour - acrotère - marge."""
    def __init__(s, B, nom, z, x0, x1, y0, y1, acrotere=ACROTERE, marge=TOIT_MARGE):
        s.B = B; s.nom = nom; s.z = z; s.cont = (x0, x1, y0, y1); m = acrotere + marge; s.zone = (x0 + m, x1 - m, y0 + m, y1 - m)
        B.__dict__.setdefault('_toits', []).append(s); s.objets = []

    def reg(s, nom, zmin, x0, x1, y0, y1):
        s.objets.append((nom, zmin, x0, x1, y0, y1))


def toit_def(B, nom, z, x0, x1, y0, y1, acrotere=ACROTERE):
    return Toit(B, nom, z, x0, x1, y0, y1, acrotere)


def poser(B, R, nom, mat, x0, x1, y0, y1, h, socle=0.0, mat_socle=None):
    """Boîte posée sur la membrane (face basse = R.z). socle > 0 : plot/longrine visible de hauteur `socle` sous la boîte. Renvoie le sommet."""
    z = R.z
    if socle > 0: B.cub(mat_socle or mat, x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, z, z + socle)
    B.cub(mat, x0, x1, y0, y1, z + socle, z + socle + h); R.reg(nom, z, x0, x1, y0, y1); return z + socle + h


def clim_toit(B, M, R, nom, x, y, orient='X', w=0.9, h=0.6, e=0.7, socle=0.14):
    """Groupe de climatisation de toiture : 2 longrines/plots bétonnés sur la membrane, caisson dessus, grille de ventilateur sur le dessus. (x, y) = centre."""
    x0, x1, y0, y1 = (x - e / 2, x + e / 2, y - w / 2, y + w / 2) if orient == 'X' else (x - w / 2, x + w / 2, y - e / 2, y + e / 2)
    z = R.z
    if orient == 'X': B.cub(M.beton, x0 + 0.05, x0 + 0.17, y0, y1, z, z + socle); B.cub(M.beton, x1 - 0.17, x1 - 0.05, y0, y1, z, z + socle)
    else: B.cub(M.beton, x0, x1, y0 + 0.05, y0 + 0.17, z, z + socle); B.cub(M.beton, x0, x1, y1 - 0.17, y1 - 0.05, z, z + socle)
    B.cub(M.clim, x0, x1, y0, y1, z + socle, z + socle + h)
    B.cyl(M.fer, (x0 + x1) / 2, (y0 + y1) / 2, z + socle + h, z + socle + h + 0.02, min(w, e) * 0.36, 12)
    R.reg(nom, z, x0, x1, y0, y1); return z + socle + h


def gaine_toit(B, M, R, nom, p0, p1, r=0.05, mat=None):
    """Gaine ou tuyau posé à même la membrane entre deux points (x, y) ; face basse = R.z."""
    mat = mat or M.alu_c; zc = R.z + r
    B.barre(mat, (p0[0], p0[1], zc), (p1[0], p1[1], zc), 2 * r)
    R.reg(nom, R.z, min(p0[0], p1[0]) - r, max(p0[0], p1[0]) + r, min(p0[1], p1[1]) - r, max(p0[1], p1[1]) + r)


def edicule_toit(B, M, R, nom, x0, x1, y0, y1, h=1.6):
    """Local technique (ascenseur / ventilation) : béton nu, couronnement fin, porte et grille sur les faces visibles (-Y et +X)."""
    z = R.z; B.cub(M.beton, x0, x1, y0, y1, z, z + h); B.cub(M.beton, x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z + h, z + h + 0.08)
    B.cub(M.fer, x0 + 0.25, x0 + min(1.0, (x1 - x0) * 0.5) + 0.25, y0 - 0.025, y0, z, z + min(1.9, h - 0.15))       # porte, face avant (-Y)
    for k in range(4): B.cub(M.fer, x1, x1 + 0.025, y0 + 0.3, y1 - 0.3, z + h * 0.55 + k * 0.1, z + h * 0.55 + k * 0.1 + 0.04)   # grille de ventilation, face +X
    R.reg(nom, z, x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06); return z + h + 0.08


def pv_champ(B, M, R, nom, x0, y0, ncol, nrow, pw=1.5, pd=1.1, ecart=0.06, pas_rang=None, bas=0.22, pente=0.22):
    """Champ photovoltaïque régulier : ncol x nrow panneaux contigus (écart constant), alignés sur les murs, inclinés de `pente` (m de dénivelé), sur longrines de béton
    visibles : une longrine AVANT (hauteur `bas`) et une ARRIERE (hauteur bas+pente) par rangée, toutes deux posées sur la membrane. (x0, y0) = angle avant-gauche du champ."""
    z = R.z; pas_rang = pas_rang or (pd + 0.55)
    for j in range(nrow):
        ya = y0 + j * pas_rang; xa0 = x0; xa1 = x0 + ncol * pw + (ncol - 1) * ecart
        B.cub(M.beton, xa0, xa1, ya, ya + 0.08, z, z + bas); B.cub(M.beton, xa0, xa1, ya + pd - 0.08, ya + pd, z, z + bas + pente)
        for i in range(ncol):
            xa = x0 + i * (pw + ecart)
            B.plaque_haut(M.pv, M.alu_c, [(xa, ya, z + bas), (xa + pw, ya, z + bas), (xa + pw, ya + pd, z + bas + pente), (xa, ya + pd, z + bas + pente)], 0.04)
        R.reg('%s_rang%d' % (nom, j), z, xa0, xa1, ya, ya + pd)
    return z + bas + pente


def antenne_toit(B, M, R, nom, x, y, h=1.6):
    """Mât d'antenne fin sur platine posée sur la membrane."""
    z = R.z; B.cub(M.alu_c, x - 0.12, x + 0.12, y - 0.12, y + 0.12, z, z + 0.04); antenne_tv(B, M, x, y, z + 0.04, h); R.reg(nom, z, x - 0.12, x + 0.12, y - 0.12, y + 0.12); return z + 0.04 + h


def mat_toit(B, M, R, nom, x, y, h=5.0, mat_drap=None, haut_drap=1.2):
    """Mât à drapeau sur platine posée sur la membrane (contact contrôlé) ; le drapeau flotte vers +X."""
    z = R.z; B.cub(M.alu_c, x - 0.12, x + 0.12, y - 0.12, y + 0.12, z, z + 0.04); B.barre(M.alu_c, (x, y, z + 0.04), (x, y, z + h), 0.08)
    B.cub(mat_drap or M.bleu_p, x, x + 1.2, y - 0.02, y + 0.02, z + h - haut_drap, z + h - 0.1); R.reg(nom, z, x - 0.12, x + 0.12, y - 0.12, y + 0.12)


def controle_toit(B, ident, sortie=None):
    """Contrôle automatique de contact et d'emprise de tous les objets de toit enregistrés. Écrit un rapport JSON ; lève RuntimeError au moindre défaut."""
    import json
    rap = []; mauvais = []
    for R in getattr(B, '_toits', []):
        zx0, zx1, zy0, zy1 = R.zone
        for (nom, zmin, x0, x1, y0, y1) in R.objets:
            dz = round(zmin - R.z, 4); dedans = (x0 >= zx0 - 1e-6 and x1 <= zx1 + 1e-6 and y0 >= zy0 - 1e-6 and y1 <= zy1 + 1e-6)
            r = dict(toit=R.nom, objet=nom, dz=dz, contact=abs(dz) <= TOIT_TOL, emprise=bool(dedans)); rap.append(r)
            if not (r['contact'] and r['emprise']): mauvais.append(r)
    if sortie:
        try: json.dump(dict(id=ident, n=len(rap), defauts=mauvais, objets=rap), open(sortie, 'w'), indent=1)
        except Exception: pass
    if mauvais: raise RuntimeError('CONTROLE TOIT %s : %d objet(s) hors contact/emprise : %s' % (ident, len(mauvais), mauvais[:6]))
    return len(rap)
