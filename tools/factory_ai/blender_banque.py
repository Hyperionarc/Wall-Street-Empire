#!/usr/bin/env python3
"""Banque néoclassique (type Banque de France / Banque d'Angleterre, XIXe) rendue en 3D, projection ISOMÉTRIQUE EXACTE du jeu (gabarit tools/factory_ai/blender_iso_gabarit.py).

Usage (bpy installé par pip, Blender 5.x, Cycles CPU) :
    python3 tools/factory_ai/blender_banque.py --ppc 396 --samples 64 --out /tmp/banque_v2.png            # essai rapide
    python3 tools/factory_ai/blender_banque.py --ppc 1584 --samples 160 --out assets/phase2_hd/banque_v2.png   # livraison (4 x l'échelle du jeu)
    --mesures : ne rend pas, imprime la vérification de la caméra et la géométrie.

Emprise : 1 x 1 case (comme le type `bank`), losange de la dalle = socle de pierre 30 m x 30 m (une « case » de 30 m pour ce sprite : un corps de bâtiment de 25 m de façade ne tient
pas dans 10 m ; la projection est exacte, seule l'échelle change ; hauteur de corniche 11,2 m, fronton 13,7 m, dôme et lanterneau 20 m, mât 24 m).
Repère : X = largeur de la façade, −Y = devant (façade éclairée, flanc gauche de l'image), +X = flanc droit (ombre), Z = haut ; le soubassement est le plan z = 0.
Aucun texte, aucune marque : seules des formes (fronton à groupe sculpté, médaillon, grille de fonte, drapeau bicolore sans emblème).
"""
import math, os, sys, argparse, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import blender_iso_commun as C
from blender_iso_commun import Builder

S = 30.0          # côté du socle (une « case »)
X = 12.5          # demi-largeur du corps de bâtiment
YF = -5.0         # plan de la façade des ailes et de la cella
YB = 10.5         # fond du corps de bâtiment
ZP = 2.2          # hauteur du soubassement à bossages
ZW = 9.2          # sommet des murs d'étage (sous l'entablement)
ZE = 11.2         # sommet de l'entablement
ZB = 12.2         # sommet de la balustrade
XPAV = 9.3        # début du pavillon d'angle (|x|)
YPAV = -6.2       # façade du pavillon d'angle (saillant)
XCEL = 5.7        # demi-largeur de la cella (mur derrière le portique)
YCOL = -8.0       # axe des colonnes de façade
COLX = [-4.75, -2.85, -0.95, 0.95, 2.85, 4.75]
ZATT = 14.0       # sommet du bloc d'attique central


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Matériaux
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def materiaux():
    M = type('M', (), {})()
    M.pierre = C.mat_pierre('pierre_taille', (0.84, 0.735, 0.57), (0.79, 0.69, 0.53), (0.42, 0.36, 0.28), hauteur_assise=0.62, largeur=1.5, joint_taille=0.035, rugosite=0.66, bosse=0.5, patine=0.10)
    M.bossage = C.mat_pierre('pierre_bossages', (0.78, 0.67, 0.51), (0.72, 0.62, 0.47), (0.26, 0.21, 0.16), hauteur_assise=0.74, largeur=1.7, joint_taille=0.085, rugosite=0.72, bosse=1.0, bossage=True, bevel=0.05, patine=0.28)
    M.lisse = C.mat_pierre('pierre_lisse', (0.87, 0.78, 0.62), (0.84, 0.75, 0.59), (0.5, 0.44, 0.35), hauteur_assise=2.5, largeur=5.0, joint_taille=0.012, rugosite=0.55, bosse=0.25, bevel=0.025, grain=0.6, patine=0.05)
    M.colonne = C.mat_pierre('colonne', (0.89, 0.81, 0.66), (0.87, 0.79, 0.64), (0.55, 0.49, 0.40), hauteur_assise=1.45, largeur=6.0, joint_taille=0.012, rugosite=0.5, bosse=0.3, bevel=0.02, grain=0.5)
    M.relief = C.mat_pierre('relief', (0.93, 0.86, 0.72), (0.91, 0.84, 0.70), (0.6, 0.54, 0.45), hauteur_assise=3.0, largeur=6.0, joint_taille=0.01, rugosite=0.45, bosse=0.2, bevel=0.015, grain=0.4)
    M.tympan = C.mat_pierre('tympan', (0.50, 0.42, 0.31), (0.47, 0.40, 0.30), (0.25, 0.21, 0.16), hauteur_assise=0.55, largeur=1.3, joint_taille=0.03, rugosite=0.7, bosse=0.5)
    M.granit = C.mat_pierre('granit', (0.47, 0.465, 0.47), (0.42, 0.42, 0.435), (0.25, 0.25, 0.26), hauteur_assise=1.0, largeur=2.5, joint_taille=0.02, rugosite=0.4, bosse=0.35, bevel=0.03, grain=0.9)
    M.granit_plat = C.mat_simple('granit_plat', (0.46, 0.45, 0.46), 0.5, 0.0, bevel=0)
    M.pavage = C.mat_pavage('pavage', (0.72, 0.66, 0.55), (0.67, 0.61, 0.51), (0.34, 0.30, 0.25), dalle=(1.8, 1.2))
    M.ardoise = C.mat_ardoise('ardoise', (0.115, 0.13, 0.165), (0.17, 0.19, 0.23))
    M.plomb = C.mat_toiture_plomb('plomb', (0.36, 0.38, 0.38))
    M.cuivre = C.mat_simple('cuivre_patine', (0.36, 0.48, 0.43), 0.5, 0.1, bevel=0.02)
    M.bronze = C.mat_metal('bronze', (0.56, 0.36, 0.15), 0.30, bruit=0.2)
    M.or_ = C.mat_metal('or', (0.95, 0.68, 0.20), 0.26, bruit=0.08)
    M.fonte = C.mat_metal('fonte', (0.035, 0.04, 0.045), 0.42, bruit=0.12)
    M.verre = C.mat_verre('verre')
    M.verre_rond = C.mat_verre('verre_dome', (0.03, 0.05, 0.08), 0.02)
    M.bois = C.mat_simple('cadre_blanc', (0.90, 0.88, 0.82), 0.45, bevel=0.012)
    M.gazon = C.mat_gazon('gazon', (0.22, 0.36, 0.10), (0.30, 0.45, 0.13))
    M.haie = C.mat_feuillage('haie')
    M.lampe = C.mat_simple('lampe', (1.0, 0.86, 0.55), 0.3, emission=((1.0, 0.8, 0.42), 2.0), bevel=0)
    M.mat_blanc = C.mat_simple('mat_drapeau', (0.92, 0.9, 0.84), 0.4, 0.0)
    M.drap1 = C.mat_simple('drapeau_bordeaux', (0.42, 0.07, 0.09), 0.55, bevel=0)
    M.drap2 = C.mat_simple('drapeau_creme', (0.90, 0.84, 0.66), 0.55, bevel=0)
    M.pelouse_bord = C.mat_simple('terre_massif', (0.20, 0.13, 0.08), 0.95, bevel=0)
    return M


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Repère attaché à un mur : u le long du mur, v en hauteur, n vers l'extérieur
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
class Mur:
    def __init__(self, B, genre, plan):
        self.B = B; self.k = genre; self.p = plan
        if genre == 'F':   # façade avant : normale −Y
            self.U = (1, 0, 0); self.W = (0, -1, 0)
        else:              # flanc droit : normale +X
            self.U = (0, 1, 0); self.W = (1, 0, 0)

    def w(self, u, v, n):
        return (u, self.p - n, v) if self.k == 'F' else (self.p + n, u, v)

    def box(self, mat, u0, u1, v0, v1, n0, n1):
        a = self.w(u0, v0, n0); b = self.w(u1, v1, n1)
        self.B.box(mat, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), min(a[2], b[2]), max(a[2], b[2]))

    def poly(self, mat, pts, n0, n1):
        o = self.w(0, 0, n0)
        self.B.extrude(mat, pts, o, self.U, (0, 0, 1), self.W, 0.0, n1 - n0)

    def quad(self, mat, p0, p1, p2, p3, n):
        self.B.quad(mat, self.w(p0[0], p0[1], n), self.w(p1[0], p1[1], n), self.w(p2[0], p2[1], n), self.w(p3[0], p3[1], n))

    def molding(self, mat, u0, u1, v, profil):
        a = self.w(u0, v, 0); b = self.w(u1, v, 0)
        self.B.molding(mat, a, b, profil, self.W)


def arc_pts(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Éléments d'architecture
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
PROF_ENTAB = [(0, 0), (0.07, 0), (0.07, 0.22), (0.12, 0.22), (0.12, 0.42), (0.16, 0.45), (0.16, 0.52), (0.04, 0.52), (0.04, 1.12), (0.14, 1.12), (0.14, 1.22), (0.20, 1.22), (0.22, 1.26), (0.72, 1.26), (0.72, 1.46), (0.82, 1.46), (0.82, 1.64), (0.56, 1.82), (0.56, 2.0), (0.0, 2.0)]
# architrave (0 -> 0,45) saillie 0, frise (0,5 -> 1,15) en retrait, corniche : gorge, larmier (corona), cymaise ; 2,0 m de haut
PROF_SOCLE = [(0, 0), (0.20, 0), (0.20, 0.55), (0.12, 0.62), (0.12, 0.75), (0, 0.75)]
PROF_BELT = [(0, 0), (0.14, 0), (0.14, 0.10), (0.22, 0.10), (0.22, 0.30), (0.10, 0.36), (0.10, 0.42), (0, 0.42)]
PROF_IMPOSTE = [(0, 0), (0.12, 0), (0.12, 0.12), (0.06, 0.16), (0, 0.16)]


def entablement(B, M, F, u0, u1, z0, ext0=0.0, ext1=0.0, denticules=True):
    """Entablement ionique/composite : architrave, frise, denticules, corniche à larmier, cymaise. F : Mur ; u0..u1 le long du mur."""
    P = [(a, b) for (a, b) in PROF_ENTAB]
    F.molding(M.lisse, u0 - ext0, u1 + ext1, z0, P)
    if denticules:
        n = int((u1 - u0) / 0.42)
        for i in range(n + 1):
            u = u0 + 0.21 + i * (u1 - u0 - 0.42) / max(1, n)
            F.box(M.lisse, u - 0.1, u + 0.1, z0 + 1.18, z0 + 1.42, 0.12, 0.34)   # denticules sous le larmier


def balustrade(B, M, F, u0, u1, z0, retrait=0.35, h=1.0, pas=0.52):
    """Balustrade à balustres tournés + piles + main courante."""
    n0, n1 = retrait, retrait + 0.5
    F.box(M.lisse, u0, u1, z0, z0 + 0.14, n0 - 0.05, n1 + 0.05)
    F.box(M.lisse, u0, u1, z0 + h - 0.12, z0 + h, n0 - 0.06, n1 + 0.06)
    nb = int((u1 - u0) / pas)
    prof = [(0.001, 0), (0.15, 0), (0.15, 0.04), (0.10, 0.07), (0.11, 0.15), (0.17, 0.30), (0.17, 0.42), (0.10, 0.55), (0.11, 0.62), (0.14, 0.68), (0.14, 0.74), (0.001, 0.74)]
    prof = [(r * 0.95, z * (h - 0.26) / 0.74) for (r, z) in prof]
    for i in range(nb + 1):
        u = u0 + 0.12 + i * (u1 - u0 - 0.24) / max(1, nb)
        cx, cy, cz = F.w(u, z0 + 0.14, (n0 + n1) / 2); B.lathe(M.lisse, cx, cy, [(r, cz + z) for (r, z) in prof], 10)
    # piles aux extrémités et au milieu
    for u in (u0 + 0.22, u1 - 0.22) if (u1 - u0) < 7 else (u0 + 0.22, (u0 + u1) / 2, u1 - 0.22):
        F.box(M.lisse, u - 0.28, u + 0.28, z0, z0 + h + 0.08, n0 - 0.12, n1 + 0.12)
        F.box(M.lisse, u - 0.34, u + 0.34, z0 + h + 0.08, z0 + h + 0.20, n0 - 0.18, n1 + 0.18)


def fenetre(B, M, F, u, z0, w, h, hood, fr=0.24, prof_n=0.28):
    """Fenêtre haute : encadrement (chambranle) saillant, appui, glace sombre réfléchissante, petits bois, fronton (triangulaire 'tri' ou cintré 'seg') ou rien."""
    F.box(M.lisse, u - w / 2 - fr, u - w / 2, z0 - 0.02, z0 + h, 0, prof_n)
    F.box(M.lisse, u + w / 2, u + w / 2 + fr, z0 - 0.02, z0 + h, 0, prof_n)
    F.box(M.lisse, u - w / 2 - fr, u + w / 2 + fr, z0 + h, z0 + h + fr, 0, prof_n + 0.04)
    F.box(M.lisse, u - w / 2 - fr - 0.12, u + w / 2 + fr + 0.12, z0 - 0.2, z0 - 0.02, 0, prof_n + 0.14)
    F.box(M.verre, u - w / 2, u + w / 2, z0, z0 + h, 0.0, 0.03)
    # petits bois : 2 montants + traverses
    nbh = max(2, int(h / 0.95))
    F.box(M.bois, u - 0.03, u + 0.03, z0, z0 + h, 0.02, 0.09)
    for k in range(1, nbh):
        F.box(M.bois, u - w / 2, u + w / 2, z0 + k * h / nbh - 0.025, z0 + k * h / nbh + 0.025, 0.02, 0.08)
    F.box(M.bois, u - w / 2, u - w / 2 + 0.05, z0, z0 + h, 0.02, 0.09); F.box(M.bois, u + w / 2 - 0.05, u + w / 2, z0, z0 + h, 0.02, 0.09)
    zt = z0 + h + fr
    if hood == 'tri':
        F.box(M.lisse, u - w / 2 - fr - 0.18, u + w / 2 + fr + 0.18, zt, zt + 0.12, 0, prof_n + 0.12)
        F.poly(M.lisse, [(u - w / 2 - fr - 0.18, zt + 0.12), (u + w / 2 + fr + 0.18, zt + 0.12), (u, zt + 0.12 + 0.62)], 0, prof_n + 0.1)
        F.poly(M.tympan, [(u - w / 2 - fr - 0.02, zt + 0.12), (u + w / 2 + fr + 0.02, zt + 0.12), (u, zt + 0.12 + 0.50)], prof_n + 0.1, prof_n + 0.12)
    elif hood == 'seg':
        F.box(M.lisse, u - w / 2 - fr - 0.18, u + w / 2 + fr + 0.18, zt, zt + 0.12, 0, prof_n + 0.12)
        R = w / 2 + fr + 0.18; arc = arc_pts(u, zt + 0.12, R, 0, 180, 14); arc2 = arc_pts(u, zt + 0.12, R - 0.16, 0, 180, 14)
        # segment de cercle aplati (flèche 0,55 m)
        pts = [(u + (x - u) * 1.0, zt + 0.12 + (z - zt - 0.12) * 0.30) for (x, z) in arc]
        F.poly(M.lisse, pts, 0, prof_n + 0.1)
        pts2 = [(u + (x - u), zt + 0.12 + (z - zt - 0.12) * 0.30 * 0.78) for (x, z) in arc2]
        F.poly(M.tympan, pts2, prof_n + 0.1, prof_n + 0.12)
    else:
        F.box(M.lisse, u - w / 2 - fr - 0.15, u + w / 2 + fr + 0.15, zt, zt + 0.2, 0, prof_n + 0.14)


def fenetre_cintree(B, M, F, u, z0, w, h):
    """Petite fenêtre cintrée du soubassement (arc segmentaire + clef saillante)."""
    r = w / 2; zt = z0 + h - r * 0.6
    pts = [(u - w / 2, z0)] + [(u + (x - u), zt + (z - zt) * 0.62) for (x, z) in arc_pts(u, zt, r, 180, 0, 14)] + [(u + w / 2, z0)]
    pts = [(u - w / 2, z0), (u + w / 2, z0)] + [(u + r * math.cos(math.radians(a)), zt + r * 0.62 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    F.poly(M.verre, pts, 0.0, 0.03)
    F.box(M.lisse, u - w / 2 - 0.2, u - w / 2, z0 - 0.05, zt, 0, 0.18); F.box(M.lisse, u + w / 2, u + w / 2 + 0.2, z0 - 0.05, zt, 0, 0.18)
    # voussoirs : couronne autour de l'arc
    ext = [(u + (r + 0.22) * math.cos(math.radians(a)), zt + (r * 0.62 + 0.18) * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    inn = [(u + r * math.cos(math.radians(a)), zt + r * 0.62 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    for i in range(len(ext) - 1):
        F.B.quad(M.lisse, F.w(*ext[i], 0.17), F.w(*ext[i + 1], 0.17), F.w(*inn[i + 1], 0.17), F.w(*inn[i], 0.17))
        F.B.quad(M.lisse, F.w(*ext[i], 0.0), F.w(*ext[i + 1], 0.0), F.w(*ext[i + 1], 0.17), F.w(*ext[i], 0.17))
    F.box(M.lisse, u - 0.14, u + 0.14, zt + r * 0.62 - 0.02, zt + r * 0.62 + 0.30, 0, 0.26)    # clef
    F.box(M.bois, u - 0.02, u + 0.02, z0, zt + r * 0.62 - 0.05, 0.02, 0.07); F.box(M.bois, u - w / 2, u + w / 2, z0 + h * 0.4, z0 + h * 0.4 + 0.04, 0.02, 0.07)


def quoins(B, M, F, u, v0, v1, sens, larg=(0.95, 0.5), saillie=0.07, assise=0.62):
    """Chaîne d'angle à bossages alternés (sens = +1 : vers la droite de u, −1 : vers la gauche)."""
    k = 0; v = v0
    while v + assise <= v1 + 1e-6:
        wd = larg[k % 2]; a, b = (u, u + sens * wd) if sens > 0 else (u - wd, u)
        F.box(M.pierre, a, b, v, v + assise - 0.03, 0, saillie); v += assise; k += 1


def colonne(B, M, cx, cy, z0, R=0.425, haut=7.0):
    """Colonne ionique cannelée à entasis : base attique, fût (24 cannelures), chapiteau à volutes (visibles sur les faces avant/arrière)."""
    # base attique
    pb = [(0.001, z0), (0.60, z0), (0.60, z0 + 0.10)] + [(0.56 + 0.04 * math.cos(math.radians(a)) * 1.0, z0 + 0.15 + 0.05 * math.sin(math.radians(a))) for a in range(-90, 91, 30)] + \
         [(0.50, z0 + 0.22), (0.47, z0 + 0.25)] + [(0.52 + 0.035 * math.cos(math.radians(a)), z0 + 0.30 + 0.05 * math.sin(math.radians(a))) for a in range(-90, 91, 30)] + [(0.46, z0 + 0.38), (0.45, z0 + 0.45)]
    B.box(M.colonne, cx - 0.66, cx + 0.66, cy - 0.66, cy + 0.66, z0, z0 + 0.10)
    B.lathe(M.colonne, cx, cy, [(r, z) for (r, z) in pb][2:], 28)
    # fût cannelé
    zs = z0 + 0.45; zt = z0 + haut - 0.55; nz = 14; fl = 24; per = 5; verts = []
    rings = []
    for k in range(nz + 1):
        s = k / nz; z = zs + (zt - zs) * s; r = R * (1 - 0.14 * s) + 0.012 * math.sin(math.pi * s)   # entasis
        ring = []
        for j in range(fl):
            for q in range(per):
                t = q / per; prof = math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2)); rr = r - 0.032 * prof * (0.9 - 0.2 * s)
                a = 2 * math.pi * (j + t) / fl; ring.append(Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
        rings.append(ring)
    B.loft(M.colonne, rings, smooth=True, caps=False)
    # astragale + col
    B.lathe(M.colonne, cx, cy, [(0.40, zt - 0.02), (0.44, zt + 0.01), (0.44, zt + 0.06), (0.40, zt + 0.09), (0.405, zt + 0.16)], 24)
    # échine à oves
    B.lathe(M.colonne, cx, cy, [(0.405, zt + 0.16), (0.46, zt + 0.19), (0.50, zt + 0.25), (0.52, zt + 0.31), (0.51, zt + 0.35)], 28)
    zc = zt + 0.35
    # coussinet entre les volutes, abaque, volutes (disques d'axe Y)
    B.box(M.colonne, cx - 0.62, cx + 0.62, cy - 0.30, cy + 0.30, zc, zc + 0.20)
    B.box(M.colonne, cx - 0.72, cx + 0.72, cy - 0.40, cy + 0.40, zc + 0.20, zc + 0.28)
    circ = [(0.20 * math.cos(2 * math.pi * i / 18), 0.20 * math.sin(2 * math.pi * i / 18)) for i in range(18)]
    ring2 = [(0.115 * math.cos(2 * math.pi * i / 14), 0.115 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
    for sx in (-1, 1):
        ux = cx + sx * 0.60
        for sy_ in (-1, 1):
            y0 = cy + sy_ * 0.30
            B.extrude(M.colonne, circ, (ux, y0, zc + 0.11), (1, 0, 0), (0, 0, 1), (0, sy_, 0), 0.0, 0.05)
            B.extrude(M.colonne, ring2, (ux, y0, zc + 0.11), (1, 0, 0), (0, 0, 1), (0, sy_, 0), 0.05, 0.085)
            B.lathe(M.colonne, ux, y0 + sy_ * 0.1, [(0.001, zc + 0.11 - 0.05), (0.05, zc + 0.11 - 0.04), (0.05, zc + 0.11 + 0.04), (0.001, zc + 0.11 + 0.05)], 8)
        B.extrude(M.colonne, circ, (ux, cy, zc + 0.11), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.30, 0.30)


def pilastre(B, M, cx, y_face, z0, largeur=0.62, haut=7.0, sens=-1):
    """Pilastre d'ante (faces plates) à chapiteau simplifié."""
    B.box(M.colonne, cx - largeur / 2 - 0.1, cx + largeur / 2 + 0.1, y_face + sens * 0.04, y_face - sens * 0.50, z0, z0 + 0.42)
    B.box(M.colonne, cx - largeur / 2 - 0.08, cx + largeur / 2 + 0.08, y_face, y_face - sens * 0.50, z0 + haut - 0.5, z0 + haut)


def figure(B, M, cx, y, z0, h, pose=0, larg=1.0):
    """Personnage drapé stylisé en haut-relief (tympan) : socle, drapé (cône évasé), buste, tête, bras levé ou tendu."""
    r = 0.20 * h
    B.lathe(M.relief, cx, y, [(0.001, z0), (r * 1.4, z0), (r * 1.25, z0 + 0.18 * h), (r * 0.95, z0 + 0.45 * h), (r * 0.62, z0 + 0.62 * h), (r * 0.5, z0 + 0.72 * h)], 12, rx=1.0, ry=0.55)
    B.lathe(M.relief, cx, y, [(r * 0.5, z0 + 0.72 * h), (r * 0.62, z0 + 0.80 * h), (r * 0.5, z0 + 0.88 * h), (0.02, z0 + 0.9 * h)], 12, ry=0.6)
    B.lathe(M.relief, cx, y, [(0.001, z0 + 0.88 * h), (r * 0.36, z0 + 0.92 * h), (r * 0.40, z0 + 0.96 * h), (r * 0.3, z0 + h), (0.001, z0 + 1.02 * h)], 10, ry=0.8)
    ax = cx + (r * 0.6 * larg if pose >= 0 else -r * 0.6 * larg)
    B.lathe(M.relief, ax + (0.4 * r if pose >= 0 else -0.4 * r) * (1 if pose != 2 else 0), y, [(0.001, z0 + 0.78 * h), (r * 0.16, z0 + 0.84 * h), (r * 0.13, z0 + 1.0 * h), (0.001, z0 + 1.08 * h)], 8, ry=1.0)


def palmette(B, M, cx, y, z0, w=0.9, h=1.1):
    """Acrotère à palmette (éventail de pétales extrudé), dorée."""
    pts = [(-w * 0.12, 0), (w * 0.12, 0)]
    n = 9
    for i in range(n):
        a = math.radians(30 + (120 * i / (n - 1))) if False else math.radians(0 + 180 * (n - 1 - i) / (n - 1))
        # pétale : pointe à distance h, largeur aux deux côtés
        px = math.cos(a) * w / 2 * 1.1; pz = 0.15 * h + math.sin(a) * (h - 0.15 * h)
        pts.append((px, pz))
        pts.append((px * 0.93 + 0.0, pz * 0.82))
    pts = sorted(pts, key=lambda p: math.atan2(p[1] - 0.12 * h, p[0]))
    pts = [(w * 0.18, 0), (w * 0.5, 0.35 * h), (w * 0.42, 0.62 * h), (w * 0.22, 0.88 * h), (0, h), (-w * 0.22, 0.88 * h), (-w * 0.42, 0.62 * h), (-w * 0.5, 0.35 * h), (-w * 0.18, 0)]
    B.extrude(M.or_, [(cx + p[0], z0 + p[1]) for p in pts], (0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.08, 0.08)


def urne(B, M, cx, cy, z0, s=1.0):
    prof = [(0.001, z0), (0.30 * s, z0), (0.30 * s, z0 + 0.10 * s), (0.20 * s, z0 + 0.16 * s), (0.17 * s, z0 + 0.30 * s), (0.30 * s, z0 + 0.50 * s), (0.38 * s, z0 + 0.72 * s), (0.34 * s, z0 + 0.92 * s), (0.26 * s, z0 + 1.0 * s), (0.30 * s, z0 + 1.06 * s), (0.001, z0 + 1.06 * s)]
    B.lathe(M.relief, cx, cy, prof, 16)
    B.lathe(M.relief, cx, cy, [(0.001, z0 + 1.0 * s), (0.18 * s, z0 + 1.03 * s), (0.10 * s, z0 + 1.20 * s), (0.001, z0 + 1.30 * s)], 12)


def lampadaire(B, M, cx, cy, z0, h=4.6):
    """Réverbère de fonte sur piédestal de pierre : base cannelée, fût, lanterne vitrée, couronnement doré."""
    B.box(M.granit, cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, z0, z0 + 0.20)
    B.box(M.pierre, cx - 0.32, cx + 0.32, cy - 0.32, cy + 0.32, z0 + 0.20, z0 + 1.1)
    B.box(M.granit, cx - 0.40, cx + 0.40, cy - 0.40, cy + 0.40, z0 + 1.1, z0 + 1.22)
    zb = z0 + 1.22
    B.lathe(M.fonte, cx, cy, [(0.001, zb), (0.24, zb), (0.22, zb + 0.14), (0.12, zb + 0.28), (0.075, zb + 0.5), (0.075, zb + h * 0.62), (0.11, zb + h * 0.62 + 0.08), (0.06, zb + h * 0.62 + 0.14)], 12)
    zl = zb + h * 0.62 + 0.14
    B.frustum(M.fonte, cx, cy, zl, zl + 0.08, 0.28, 0.28, 8)
    B.frustum(M.lampe, cx, cy, zl + 0.08, zl + 0.72, 0.24, 0.30, 8, caps=False)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        B.box(M.fonte, cx + 0.265 * math.cos(a) - 0.015, cx + 0.265 * math.cos(a) + 0.015, cy + 0.265 * math.sin(a) - 0.015, cy + 0.265 * math.sin(a) + 0.015, zl + 0.08, zl + 0.72)
    B.frustum(M.fonte, cx, cy, zl + 0.72, zl + 0.98, 0.34, 0.06, 8)
    B.lathe(M.or_, cx, cy, [(0.001, zl + 0.98), (0.05, zl + 1.0), (0.06, zl + 1.08), (0.001, zl + 1.2)], 8)


def grille(B, M, p0, p1, z0, h=2.0, pas=0.21, trous=None):
    """Grille de fonte : montants à fer de lance, lisses haute et basse, volutes ; p0 → p1 le long de X ou de Y."""
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; L = d.length; dd = d.normalized(); n = max(2, int(L / pas))
    for i in range(n + 1):
        t = i / n; c = p0 + d * t
        if trous and any(a < t * L + 0 < b for (a, b) in trous): continue
        B.frustum(M.fonte, c.x, c.y, z0, z0 + h, 0.022, 0.022, 6, caps=False, smooth=False)
        B.frustum(M.or_, c.x, c.y, z0 + h, z0 + h + 0.15, 0.04, 0.001, 6, smooth=False)
    # lisses
    for zz, e in ((z0 + 0.15, 0.03), (z0 + h * 0.55, 0.025), (z0 + h - 0.12, 0.03)):
        s0 = 0.0
        segs = [(0.0, L)] if not trous else _complement(trous, L)
        for (a, b) in segs:
            q0 = p0 + dd * a; q1 = p0 + dd * b
            B.box(M.fonte, min(q0.x, q1.x) - e, max(q0.x, q1.x) + e, min(q0.y, q1.y) - e, max(q0.y, q1.y) + e, zz - e, zz + e)


def _complement(trous, L):
    out = []; a = 0.0
    for (x0, x1) in sorted(trous):
        if x0 > a: out.append((a, x0))
        a = x1
    if a < L: out.append((a, L))
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Composition
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def construire(M, col):
    B = Builder('banque')
    F0 = Mur(B, 'F', YF); FP = Mur(B, 'F', YPAV); FC = Mur(B, 'F', YCOL - 0.35)
    E0 = Mur(B, 'E', X)
    random.seed(4)

    # --- Site : pavage, bordures, gazons, haies -----------------------------------------------------------------------------------------------------------------
    h = S / 2
    B.quad(M.pavage, (-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))
    C.anneau_plat(B, M.granit_plat, h, h - 0.7)
    # massifs de gazon encadrés de haies basses (devant, de part et d'autre de l'allée centrale)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.4, sx * 13.0)); y0, y1 = -13.0, -9.6
        B.box(M.gazon, x0, x1, y0, y1, 0.0, 0.10)
        for (a0, a1, b0, b1) in ((x0, x1, y0, y0 + 0.5), (x0, x1, y1 - 0.5, y1), (x0, x0 + 0.5, y0, y1), (x1 - 0.5, x1, y0, y1)):
            B.box(M.haie, a0, a1, b0, b1, 0.0, 0.62)
        # boules de buis aux angles
        for (px, py) in ((x0 + 0.25, y0 + 0.25), (x1 - 0.25, y0 + 0.25)):
            B.lathe(M.haie, px, py, [(0.001, 0.62), (0.32, 0.8), (0.42, 1.05), (0.34, 1.35), (0.001, 1.5)], 12)
    # arrière-cour (gazon) à droite et à gauche du corps de bâtiment : bande étroite
    for (x0, x1) in ((-14.3, -12.9), (12.9, 14.3)):
        B.box(M.gazon, x0, x1, -8.0, 14.3, 0.0, 0.08)
    B.box(M.gazon, -12.9, 12.9, YB + 0.6, 14.3, 0.0, 0.08)

    # --- Mur de clôture et grille de fonte --------------------------------------------------------------------------------------------------------------------
    for (x0, x1, y0, y1) in ((-14.8, 14.8, -14.8, -14.2), (-14.8, 14.8, 14.2, 14.8), (-14.8, -14.2, -14.2, 14.2), (14.2, 14.8, -14.2, 14.2)):
        # le mur bas est interrompu devant le portail
        if y0 == -14.8:
            B.box(M.granit, x0, -2.3, y0, y1, 0.0, 0.62); B.box(M.granit, 2.3, x1, y0, y1, 0.0, 0.62)
        else:
            B.box(M.granit, x0, x1, y0, y1, 0.0, 0.62)
    grille(B, M, (-14.1, -14.5, 0.62), (-2.6, -14.5, 0.62), 0.62, trous=None)
    grille(B, M, (2.6, -14.5, 0.62), (14.1, -14.5, 0.62), 0.62)
    grille(B, M, (14.5, -14.1, 0.62), (14.5, 14.1, 0.62), 0.62)
    grille(B, M, (-14.1, 14.5, 0.62), (14.1, 14.5, 0.62), 0.62)
    grille(B, M, (-14.5, -14.1, 0.62), (-14.5, 14.1, 0.62), 0.62)
    # piles de pierre à boule et lanternes (portail et angles)
    for (px, py) in ((-2.5, -14.5), (2.5, -14.5), (-14.05, -14.05), (14.05, -14.05), (14.05, 14.05), (-14.05, 14.05), (14.5, 0.0), (-14.5, 0.0), (7.5, -14.5), (-7.5, -14.5)):
        B.box(M.pierre, px - 0.34, px + 0.34, py - 0.34, py + 0.34, 0.0, 3.0)
        B.box(M.lisse, px - 0.42, px + 0.42, py - 0.42, py + 0.42, 2.7, 2.9)
        B.box(M.lisse, px - 0.46, px + 0.46, py - 0.46, py + 0.46, 3.0, 3.16)
        B.lathe(M.relief, px, py, [(0.001, 3.16), (0.30, 3.2), (0.34, 3.42), (0.25, 3.62), (0.001, 3.72)], 14)
    # vantaux du portail : deux battants entrouverts rendus fermés, ornés d'un cartouche doré
    grille(B, M, (-2.45, -14.5, 0.0), (-0.04, -14.5, 0.0), 0.05, h=2.6, pas=0.2)
    grille(B, M, (0.04, -14.5, 0.0), (2.45, -14.5, 0.0), 0.05, h=2.6, pas=0.2)
    for sx in (-1, 1):
        B.lathe(M.or_, sx * 1.25, -14.5, [(0.001, 1.1), (0.3, 1.1), (0.3, 1.2), (0.001, 1.2)], 14, rx=1.0, ry=0.1)

    # --- Soubassement à bossages --------------------------------------------------------------------------------------------------------------------------------
    B.box(M.bossage, -X, X, YF, YB, 0.0, ZP)
    B.box(M.bossage, -X, -XPAV, YPAV, YF, 0.0, ZP); B.box(M.bossage, XPAV, X, YPAV, YF, 0.0, ZP)
    B.box(M.bossage, -6.8, 6.8, -9.4, YF, 0.0, ZP)          # stylobate du portique
    # socle moulure + cordon sommital
    for (Fm, a, b) in ((FP, -X, -XPAV), (F0, -XPAV, -6.8), (F0, 6.8, XPAV), (FP, XPAV, X + 0.2)):
        Fm.molding(M.granit, a, b, 0.0, PROF_SOCLE); Fm.molding(M.lisse, a, b, ZP - 0.42 + 0.0, PROF_BELT)
    E0.molding(M.granit, YPAV - 0.2, YB, 0.0, PROF_SOCLE); E0.molding(M.lisse, YPAV - 0.2, YB, ZP - 0.42, PROF_BELT)
    Fs = Mur(B, 'F', -9.4)
    Fs.molding(M.granit, -6.8, 6.8, 0.0, PROF_SOCLE); Fs.molding(M.lisse, -6.8, 6.8, ZP - 0.42, PROF_BELT)
    # petites fenêtres cintrées du soubassement (ailes, pavillons, flanc droit)
    for u in (-8.55, -6.95, 6.95, 8.55):
        fenetre_cintree(B, M, F0, u, 0.55, 0.8, 1.5)
    for u in (-10.9, 10.9):
        fenetre_cintree(B, M, FP, u, 0.55, 1.05, 1.5)
    for y in (-3.6, -0.5, 2.6, 5.7, 8.8):
        fenetre_cintree(B, M, E0, y, 0.55, 1.05, 1.5)

    # --- Étage noble : murs, chaînes d'angle, fenêtres, entablement ----------------------------------------------------------------------------------------------
    B.box(M.pierre, -X, X, YF, YB, ZP, ZW)
    B.box(M.pierre, -X, -XPAV, YPAV, YF, ZP, ZW); B.box(M.pierre, XPAV, X, YPAV, YF, ZP, ZW)
    B.box(M.pierre, -XCEL, XCEL, YF - 0.001, YF + 0.01, ZP, ZE)
    # chaînes d'angle des pavillons
    quoins(B, M, FP, -X, ZP, ZW, +1); quoins(B, M, FP, -XPAV, ZP, ZW, -1); quoins(B, M, FP, XPAV, ZP, ZW, +1); quoins(B, M, FP, X, ZP, ZW, -1)
    quoins(B, M, E0, YPAV, ZP, ZW, +1); quoins(B, M, E0, YB - 0.1, ZP, ZW, -1)
    # fenêtres des ailes (fronton triangulaire / cintré en alternance) et des pavillons
    ail = [(-8.55, 'seg'), (-6.95, 'tri'), (6.95, 'tri'), (8.55, 'seg')]
    for (u, hd) in ail: fenetre(B, M, F0, u, ZP + 1.2, 0.8, 3.8, hd, fr=0.2)
    for u, hd in ((-10.9, 'tri'), (10.9, 'tri')): fenetre(B, M, FP, u, ZP + 1.2, 1.2, 3.8, hd)
    for k, y in enumerate((-3.6, -0.5, 2.6, 5.7, 8.8)): fenetre(B, M, E0, y, ZP + 1.2, 1.2, 3.8, 'tri' if k % 2 == 0 else 'seg')
    # entablement : pavillons, ailes, flanc droit
    entablement(B, M, FP, -X, -XPAV, ZW, 0.0, 0.0); entablement(B, M, FP, XPAV, X, ZW, 0.0, 0.9)
    entablement(B, M, F0, -XPAV, -6.7, ZW); entablement(B, M, F0, 6.7, XPAV, ZW)
    entablement(B, M, E0, YPAV - 0.9, YB, ZW)
    # retours du pavillon gauche (face +X visible)
    Er = Mur(B, 'E', -XPAV); entablement(B, M, Er, YPAV, YF, ZW, 0.0, 0.0, denticules=False)
    # balustrade des ailes
    balustrade(B, M, F0, -XPAV, -6.7, ZE); balustrade(B, M, F0, 6.7, XPAV, ZE)
    balustrade(B, M, E0, YPAV - 0.9, YB, ZE, retrait=0.35)
    # pavillons : étage d'attique, corniche, toit en pavillon
    for sx in (-1, 1):
        x0, x1 = (-X, -XPAV) if sx < 0 else (XPAV, X)
        B.box(M.pierre, x0, x1, YPAV + 0.35, -1.8, ZE, ZE + 2.3)
        F1 = Mur(B, 'F', YPAV + 0.35)
        F1.molding(M.lisse, x0 - 0.0, x1 + (0.7 if sx > 0 else 0), ZE + 2.3, [(0, 0), (0.18, 0), (0.18, 0.12), (0.32, 0.12), (0.32, 0.26), (0.1, 0.34), (0.1, 0.5), (0, 0.5)])
        fenetre(B, M, F1, (x0 + x1) / 2, ZE + 0.55, 0.7, 1.1, 'none', fr=0.14, prof_n=0.18)
        # toit pavillon (pyramide d'ardoise) et lanterne dorée
        cxp = (x0 + x1) / 2; ry = (YPAV + 0.35 - 0.3 + (-1.8) + 0.3) / 2; wx = (x1 - x0) / 2 + 0.35; wy = (-1.8 - (YPAV + 0.35)) / 2 + 0.35
        zb, zt = ZE + 2.8, ZE + 5.2
        v = [(cxp - wx, ry - wy, zb), (cxp + wx, ry - wy, zb), (cxp + wx, ry + wy, zb), (cxp - wx, ry + wy, zb), (cxp - 0.3, ry - 0.3, zt), (cxp + 0.3, ry - 0.3, zt), (cxp + 0.3, ry + 0.3, zt), (cxp - 0.3, ry + 0.3, zt)]
        B.add(M.ardoise, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        B.box(M.lisse, cxp - wx + 0.0, cxp + wx, ry - wy, ry + wy, ZE + 2.3 + 0.5, zb)
        B.lathe(M.or_, cxp, ry, [(0.001, zt), (0.28, zt), (0.2, zt + 0.12), (0.06, zt + 0.5), (0.04, zt + 1.0), (0.001, zt + 1.5)], 10)
        # arêtiers de plomb
        for (a, b) in ((0, 4), (1, 5), (2, 6), (3, 7)):
            pa, pb = Vector(v[a]), Vector(v[b])
            B.molding(M.plomb, pa, pb, [(-0.07, 0), (0.07, 0), (0.07, 0.07), (-0.07, 0.07)], (0, 0, 1))
        urne(B, M, x0 + 0.45 if sx < 0 else x1 - 0.45, YPAV + 0.55, ZE, 0.8)

    # --- Corps central : cella, attique, corniche, toits ---------------------------------------------------------------------------------------------------------
    B.box(M.pierre, -6.0, 6.0, YF, 6.5, ZE, ZATT)
    # cornice de l'attique (sur 3 faces visibles : avant, droite) et balustres
    F0.molding(M.lisse, -6.2, 6.2, ZATT, PROF_ENTAB[:0] + [(0, 0), (0.15, 0), (0.15, 0.12), (0.45, 0.12), (0.45, 0.30), (0.62, 0.30), (0.62, 0.45), (0.3, 0.70), (0.3, 0.9), (0, 0.9)])
    Ea = Mur(B, 'E', 6.0); Ea.molding(M.lisse, YF - 0.2, 6.7, ZATT, [(0, 0), (0.15, 0), (0.15, 0.12), (0.45, 0.12), (0.45, 0.30), (0.62, 0.30), (0.62, 0.45), (0.3, 0.70), (0.3, 0.9), (0, 0.9)])
    # panneaux aveugles de l'attique
    for u in (-3.9, -1.3, 1.3, 3.9):
        F0.box(M.lisse, u - 0.95, u - 0.85, ZE + 0.45, ZATT - 0.40, 0, 0.1); F0.box(M.lisse, u + 0.85, u + 0.95, ZE + 0.45, ZATT - 0.40, 0, 0.1)
        F0.box(M.lisse, u - 0.95, u + 0.95, ZE + 0.45, ZE + 0.55, 0, 0.1); F0.box(M.lisse, u - 0.95, u + 0.95, ZATT - 0.50, ZATT - 0.40, 0, 0.1)
    # pilastres de l'attique
    for u in (-5.6, 5.6): F0.box(M.lisse, u - 0.3, u + 0.3, ZE, ZATT, 0, 0.16)
    # toit plat d'attique (plomb) + balustrade basse
    B.box(M.plomb, -6.2, 6.2, YF - 0.2, 6.7, ZATT + 0.9, ZATT + 0.96)
    # balustrade et urnes du couronnement de l'attique ; lanterneaux vitrés sur la couverture de plomb
    zr = ZATT + 0.96
    balustrade(B, M, F0, -5.9, 5.9, zr, retrait=-0.2, h=0.95)
    Eb = Mur(B, 'E', 5.9); balustrade(B, M, Eb, YF + 0.3, 6.4, zr, retrait=-0.15, h=0.95)
    for (ux, uy) in ((-5.6, YF + 0.5), (5.6, YF + 0.5), (5.6, 6.1), (-5.6, 6.1)): urne(B, M, ux, uy, zr, 0.95)
    for ux in (-3.1, 3.1):
        yy0 = 4.3; w_ = 1.5
        B.box(M.lisse, ux - w_, ux + w_, yy0 - 0.9, yy0 + 0.9, zr, zr + 0.35)
        B.add(M.verre_rond, [(ux - w_ + 0.15, yy0 - 0.75, zr + 0.35), (ux + w_ - 0.15, yy0 - 0.75, zr + 0.35), (ux + w_ - 0.15, yy0 + 0.75, zr + 0.35), (ux - w_ + 0.15, yy0 + 0.75, zr + 0.35), (ux - 0.5, yy0 - 0.3, zr + 1.15), (ux + 0.5, yy0 - 0.3, zr + 1.15), (ux + 0.5, yy0 + 0.3, zr + 1.15), (ux - 0.5, yy0 + 0.3, zr + 1.15)],
              [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        for (a_, b_) in ((0, 4), (1, 5), (2, 6), (3, 7)):
            pass
    # mansard des ailes
    zr0, zr1, ins = ZE + 0.8, ZE + 3.0, 3.6
    xa0, xa1, ya0, ya1 = X - 0.6, X - 0.6, YF + 0.7, YB - 0.6
    v = [(-xa0, ya0, zr0), (xa1, ya0, zr0), (xa1, ya1, zr0), (-xa0, ya1, zr0), (-xa0 + ins, ya0 + ins, zr1), (xa1 - ins, ya0 + ins, zr1), (xa1 - ins, ya1 - ins, zr1), (-xa0 + ins, ya1 - ins, zr1)]
    B.add(M.ardoise, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    B.add(M.plomb, v, [(4, 5, 6, 7)])
    # lignes de plomb et lucarnes sur les pentes d'ardoise (devant et à droite)
    for (a, b) in ((0, 4), (1, 5), (2, 6)):
        pa, pb = Vector(v[a]), Vector(v[b]); B.molding(M.plomb, pa, pb, [(-0.07, 0), (0.07, 0), (0.07, 0.07), (-0.07, 0.07)], (0, 0, 1))
    for u in (-8.55, -6.95, 6.95, 8.55):
        yy = ya0 + (zr0 + 0.6 - zr0) / (zr1 - zr0) * ins   # position de la lucarne sur la pente avant
        B.box(M.lisse, u - 0.55, u + 0.55, yy - 0.25, yy + 0.9, zr0 + 0.35, zr0 + 1.35); B.box(M.verre, u - 0.4, u + 0.4, yy - 0.27, yy - 0.25, zr0 + 0.5, zr0 + 1.15)
        B.add(M.ardoise, [(u - 0.65, yy - 0.3, zr0 + 1.35), (u + 0.65, yy - 0.3, zr0 + 1.35), (u + 0.65, yy + 1.0, zr0 + 1.35), (u - 0.65, yy + 1.0, zr0 + 1.35), (u - 0.0, yy - 0.3, zr0 + 1.75), (u, yy + 1.0, zr0 + 1.75)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5)])
    # cheminées
    for (cx, cy) in ((-8.6, 5.5), (8.6, 5.0), (-8.6, 8.5), (8.6, 8.2), (-2.0, 8.0), (2.0, 8.0)):
        B.box(M.pierre, cx - 0.55, cx + 0.55, cy - 0.45, cy + 0.45, zr1 - 0.2, zr1 + 2.2); B.box(M.lisse, cx - 0.65, cx + 0.65, cy - 0.55, cy + 0.55, zr1 + 2.2, zr1 + 2.45)
        for k in (-0.25, 0.25): B.frustum(M.bronze, cx + k, cy, zr1 + 2.45, zr1 + 2.9, 0.15, 0.12, 8)

    # --- Rotonde : tambour à baies, dôme discret, lanterneau, mât et drapeau ----------------------------------------------------------------------------------------
    zt0 = ZATT + 0.96; rc = 3.7; cy0 = 1.4
    B.lathe(M.lisse, 0.0, cy0, [(rc + 0.5, zt0), (rc + 0.5, zt0 + 0.25), (rc + 0.3, zt0 + 0.4), (rc + 0.0, zt0 + 0.45)], 32, closed=False)
    B.frustum(M.pierre, 0.0, cy0, zt0, zt0 + 3.0, rc, rc, 32, smooth=True, caps=False)
    for i in range(16):
        a = 2 * math.pi * i / 16 + math.pi / 16
        # pilastres du tambour
        px, py = rc * math.cos(a), cy0 + rc * math.sin(a)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8; px, py = (rc + 0.01) * math.cos(a), cy0 + (rc + 0.01) * math.sin(a)
        B.add(M.verre, [(px + 0.4 * math.cos(a + math.pi / 2) * 1.0, py + 0.4 * math.sin(a + math.pi / 2), zt0 + 0.6), (px - 0.4 * math.cos(a + math.pi / 2), py - 0.4 * math.sin(a + math.pi / 2), zt0 + 0.6),
                          (px - 0.4 * math.cos(a + math.pi / 2), py - 0.4 * math.sin(a + math.pi / 2), zt0 + 2.0), (px + 0.4 * math.cos(a + math.pi / 2), py + 0.4 * math.sin(a + math.pi / 2), zt0 + 2.0)], [(0, 1, 2, 3)])
        for s_ in (-1, 1):   # pilastres de part et d'autre des baies
            qx = (rc + 0.04) * math.cos(a) + s_ * 0.62 * math.cos(a + math.pi / 2); qy = cy0 + (rc + 0.04) * math.sin(a) + s_ * 0.62 * math.sin(a + math.pi / 2)
            B.frustum(M.lisse, qx, qy, zt0, zt0 + 2.9, 0.11, 0.11, 8, caps=True)
    zc = zt0 + 3.0
    B.lathe(M.lisse, 0.0, cy0, [(rc + 0.0, zc), (rc + 0.4, zc), (rc + 0.4, zc + 0.12), (rc + 0.15, zc + 0.3), (rc - 0.05, zc + 0.36)], 32, closed=False)
    # dôme surbaissé à côtes de plomb
    prof = [(rc - 0.05, zc + 0.36)] + [((rc - 0.05) * math.cos(math.radians(a)) * 1.0, zc + 0.36 + 2.1 * math.sin(math.radians(a))) for a in range(5, 86, 8)]
    B.lathe(M.cuivre, 0.0, cy0, prof, 40, closed=False)
    for i in range(16):
        a = 2 * math.pi * i / 16
        pts = [Vector(((rc - 0.02) * math.cos(math.radians(b)) * math.cos(a), cy0 + (rc - 0.02) * math.cos(math.radians(b)) * math.sin(a), zc + 0.36 + 2.1 * math.sin(math.radians(b)) + 0.03)) for b in range(2, 84, 8)]
        for j in range(len(pts) - 1):
            B.molding(M.plomb, pts[j], pts[j + 1], [(-0.06, 0), (0.06, 0), (0.06, 0.08), (-0.06, 0.08)], (math.cos(a), math.sin(a), 0.0))
    zl = zc + 0.36 + 2.1
    B.lathe(M.lisse, 0.0, cy0, [(1.35, zl - 0.15), (1.35, zl + 0.15), (1.15, zl + 0.15)], 20, closed=False)
    B.frustum(M.verre_rond, 0.0, cy0, zl + 0.15, zl + 1.65, 1.0, 1.0, 12, caps=False, smooth=False)
    for i in range(12):
        a = 2 * math.pi * i / 12
        B.frustum(M.bois, 1.02 * math.cos(a), cy0 + 1.02 * math.sin(a), zl + 0.15, zl + 1.65, 0.05, 0.05, 6, caps=False)
    B.lathe(M.cuivre, 0.0, cy0, [(1.15, zl + 1.65), (1.15, zl + 1.72), (0.98, zl + 1.9), (0.5, zl + 2.3), (0.15, zl + 2.7), (0.001, zl + 2.8)], 20)
    B.lathe(M.or_, 0.0, cy0, [(0.001, zl + 2.7), (0.14, zl + 2.8), (0.10, zl + 2.95), (0.001, zl + 3.1)], 12)
    zm = zl + 3.0; B.frustum(M.mat_blanc, 0.0, cy0, zm, zm + 3.6, 0.045, 0.03, 8)
    # drapeau : bandeau de 6 segments légèrement ondulé (deux couleurs, sans emblème)
    fl = 2.4; fh = 1.5; nseg = 8
    for ci, mat in enumerate((M.drap1, M.drap2)):
        za, zb_ = zm + 3.5 - fh * (ci * 0.5 + 0.0) - fh * 0.0, zm + 3.5 - fh * (ci * 0.5 + 0.5)
        zt1 = zm + 3.55 - ci * fh / 2; zt2 = zm + 3.55 - (ci + 1) * fh / 2
        pts = []
        for i in range(nseg + 1):
            t = i / nseg; wx = 0.07 * math.sin(t * 5.0) * t
            pts.append((0.03 + t * fl * 0.90, cy0 + wx * 2.0 - 0.0, t))
        for i in range(nseg):
            (x0_, y0_, _), (x1_, y1_, _) = pts[i], pts[i + 1]
            B.add(mat, [(x0_, y0_, zt1), (x1_, y1_, zt1), (x1_, y1_, zt2), (x0_, y0_, zt2)], [(0, 1, 2, 3), (3, 2, 1, 0)])

    # --- Portique : escalier, cheeks, colonnes, entablement, fronton sculpté, porte de bronze ---------------------------------------------------------------------------
    nst = 12; ht = ZP / nst; dt = 0.33; y0 = -9.4
    for i in range(nst - 1):
        B.box(M.granit if i % 2 == 0 else M.pierre, -5.3, 5.3, y0 - dt * (i + 1), y0, 0.0, ZP - ht * (i + 1))
    B.box(M.lisse, -5.3, 5.3, y0 - dt * nst, y0, 0.0, 0.02)
    # joues d'escalier (pente) et socles à lampadaire
    for sx in (-1, 1):
        x0_, x1_ = (sx * 5.3, sx * 6.8) if sx > 0 else (sx * 6.8, sx * 5.3)
        B.extrude(M.pierre, [(y0, 0.0), (y0 - dt * nst, 0.0), (y0 - dt * nst, 0.75), (y0, ZP + 0.75)], (x0_, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, x1_ - x0_)
        B.extrude(M.lisse, [(y0, ZP + 0.75), (y0 - dt * nst, 0.75), (y0 - dt * nst, 0.9), (y0, ZP + 0.9)], (x0_ - 0.05 if sx < 0 else x0_ - 0.05, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, x1_ - x0_ + 0.1)
        lampadaire(B, M, sx * 6.25, y0 - dt * nst - 0.35, 0.0, 4.4)
        urne(B, M, sx * 6.15, y0 + 0.6, ZP + 0.9, 0.9)
    # sol du portique
    B.box(M.granit, -6.2, 6.2, YCOL - 0.9, YF, ZP, ZP + 0.02)
    # colonnes et pilastres d'ante
    for cx in COLX: colonne(B, M, cx, YCOL, ZP, haut=ZW - ZP)
    for sx in (-1, 1):
        pilastre(B, M, sx * 6.0, YCOL + 0.45, ZP, largeur=0.62, haut=ZW - ZP)
        B.box(M.colonne, sx * 6.0 - 0.31, sx * 6.0 + 0.31, YCOL - 0.0, YF, ZP, ZW)    # mur d'ante jusqu'à la cella
    # cella : mur du fond du portique, éléments : porte de bronze, fenêtres latérales, niches
    Fc = Mur(B, 'F', YF)
    B.box(M.pierre, -XCEL, XCEL, YF - 0.12, YF, ZP, ZW)
    Fc = Mur(B, 'F', YF - 0.12)
    for u in (-3.6, 3.6): fenetre(B, M, Fc, u, ZP + 1.3, 1.3, 4.6, 'tri', fr=0.26)
    # porte monumentale : chambranle à crossettes, linteau, corniche, vantaux de bronze à panneaux, imposte à grille
    Fc.box(M.lisse, -1.9, -1.55, ZP, ZP + 5.6, 0, 0.35); Fc.box(M.lisse, 1.55, 1.9, ZP, ZP + 5.6, 0, 0.35)
    Fc.box(M.lisse, -2.0, 2.0, ZP + 5.6, ZP + 6.0, 0, 0.42); Fc.box(M.lisse, -2.2, 2.2, ZP + 6.0, ZP + 6.18, 0, 0.55)
    Fc.poly(M.lisse, [(-2.15, ZP + 6.18), (2.15, ZP + 6.18), (0, ZP + 6.9)], 0, 0.45)
    Fc.poly(M.tympan, [(-1.85, ZP + 6.3), (1.85, ZP + 6.3), (0, ZP + 6.72)], 0.45, 0.47)
    Fc.box(M.bronze, -1.55, 1.55, ZP, ZP + 4.45, 0.03, 0.10)
    for sx in (-1, 1):
        u0_, u1_ = (0.04, 1.52) if sx > 0 else (-1.52, -0.04)
        for r in range(3):
            for c in range(2):
                a0 = u0_ + 0.12 + c * (u1_ - u0_ - 0.12) / 2; a1 = a0 + (u1_ - u0_ - 0.12) / 2 - 0.12
                Fc.box(M.bronze, a0, a1, ZP + 0.2 + r * 1.35, ZP + 0.2 + r * 1.35 + 1.15, 0.10, 0.20)
                Fc.box(M.or_, a0 + 0.08, a1 - 0.08, ZP + 0.28 + r * 1.35, ZP + 0.28 + r * 1.35 + 0.99, 0.20, 0.215)
        Fc.box(M.or_, sx * 0.14 - 0.03, sx * 0.14 + 0.03, ZP + 2.0, ZP + 2.55, 0.14, 0.24)   # poignée
    Fc.box(M.fonte, -1.55, 1.55, ZP + 4.45, ZP + 5.6, 0.03, 0.08)
    for k in range(-6, 7): Fc.box(M.bronze, k * 0.24 - 0.025, k * 0.24 + 0.025, ZP + 4.5, ZP + 5.55, 0.08, 0.13)
    Fc.box(M.bronze, -1.55, 1.55, ZP + 5.0, ZP + 5.04, 0.08, 0.13)
    # entablement du portique (architrave, frise, corniche) : face avant, retours latéraux
    zA = ZW
    Fp = Mur(B, 'F', YCOL - 0.45)
    entablement(B, M, Fp, -6.9, 6.9, zA)
    for sx in (-1, 1):
        Ep = Mur(B, 'E', sx * 6.45 if sx > 0 else -6.45)
        if sx > 0: Ep.molding(M.lisse, YF, YCOL - 0.45, zA, PROF_ENTAB)
        else:
            Em = Mur(B, 'E', -6.45); Em.molding(M.lisse, YF, YCOL - 0.45, zA, PROF_ENTAB)
    # fronton : tympan, corniche rampante, groupe sculpté, acrotères
    zb0 = ZE; zap = ZE + 3.1; yf = YCOL - 0.45
    B.extrude(M.tympan, [(-6.45, zb0), (6.45, zb0), (0, zap)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), yf + 0.35, YF + 0.0)
    for sx in (-1, 1):
        a = Vector((sx * 6.9, yf - 0.1, zb0 + 0.0)); b = Vector((0.0, yf - 0.1, zap + 0.25))
        B.molding(M.lisse, a, b, [(0, -0.22), (0.62, -0.22), (0.62, 0.02), (0.48, 0.02), (0.48, 0.16), (0.30, 0.16), (0.30, 0.46), (0, 0.46)], (0, -1, 0))
        # arrière de la corniche rampante (toit du portique en plomb)
    B.add(M.plomb, [(-7.0, yf - 0.1, zb0 + 0.48), (0.0, yf - 0.1, zap + 0.73), (0.0, YF, zap + 0.73), (-7.0, YF, zb0 + 0.48)], [(0, 1, 2, 3)])
    B.add(M.plomb, [(7.0, yf - 0.1, zb0 + 0.48), (0.0, yf - 0.1, zap + 0.73), (0.0, YF, zap + 0.73), (7.0, YF, zb0 + 0.48)], [(3, 2, 1, 0)])
    yg = yf + 0.30
    # décor du tympan : médaillon à couronne de lauriers au centre, rinceaux d'acanthe de part et d'autre, deux figures couchées aux extrémités (haut-relief)
    zc_ = zb0 + 1.45
    ring = [(0.0 + 0.78 * math.cos(2 * math.pi * i / 40) + 0.0, zc_ + 0.78 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    B.extrude(M.relief, ring, (0, yg - 0.14, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0, 0.16)
    disc = [(0.58 * math.cos(2 * math.pi * i / 40), zc_ + 0.58 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    B.extrude(M.tympan, disc, (0, yg - 0.15, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0, 0.18)
    B.lathe(M.or_, 0.0, yg - 0.17, [(0.001, zc_ - 0.30), (0.30, zc_ - 0.28), (0.34, zc_), (0.30, zc_ + 0.28), (0.001, zc_ + 0.30)], 24, ry=0.18)
    for i in range(18):   # couronne de lauriers : petites feuilles sur le cercle
        t = 2 * math.pi * i / 18; px, pz = 0.78 * math.cos(t), zc_ + 0.78 * math.sin(t)
        B.lathe(M.relief, px, yg - 0.17, [(0.001, pz - 0.11), (0.07, pz - 0.05), (0.07, pz + 0.05), (0.001, pz + 0.11)], 6, ry=0.8)
    def rinceau(x0, x1, z0_, amp, nvol):
        pts = []
        n = 40
        for i in range(n + 1):
            u_ = i / n; x_ = x0 + (x1 - x0) * u_; z_ = z0_ + amp * math.sin(u_ * math.pi * nvol) * (1 - 0.35 * u_)
            pts.append((x_, z_))
        rings = []
        for i, (x_, z_) in enumerate(pts):
            j = min(i + 1, n); k = max(i - 1, 0); tx, tz = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]; L = math.hypot(tx, tz); tx, tz = tx / L, tz / L
            nx, nz = -tz, tx; rr = 0.085 * (1 - 0.45 * i / n)
            rings.append([Vector((x_ + rr * math.cos(th) * nx, yg - 0.05 + rr * math.sin(th), z_ + rr * math.cos(th) * nz)) for th in [2 * math.pi * q / 7 for q in range(7)]])
        B.loft(M.relief, rings, smooth=True, caps=True)
        for i in range(2, n, 6):   # feuilles d'acanthe le long de la tige
            x_, z_ = pts[i]
            B.lathe(M.relief, x_, yg - 0.05, [(0.001, z_ - 0.02), (0.12, z_ + 0.04), (0.14, z_ + 0.16), (0.001, z_ + 0.36)], 6, ry=0.45)
    for sx in (-1, 1):
        rinceau(sx * 1.05, sx * 4.7, zb0 + 0.62, 0.30, 2.5)
        rinceau(sx * 1.05, sx * 3.6, zb0 + 1.7, -0.22, 2.0)
        # figure couchée à l'extrémité du tympan : corps allongé, tête, bras
        fx = sx * 5.15
        B.lathe(M.relief, fx, yg, [(0.001, zb0 + 0.18), (0.28, zb0 + 0.20), (0.34, zb0 + 0.34), (0.22, zb0 + 0.5), (0.001, zb0 + 0.52)], 12, rx=1.9, ry=0.55)
        B.lathe(M.relief, fx - sx * 0.85, yg, [(0.001, zb0 + 0.38), (0.15, zb0 + 0.50), (0.14, zb0 + 0.66), (0.001, zb0 + 0.76)], 10)
    palmette(B, M, 0.0, yf - 0.1, zap + 0.46, 1.2, 1.2); palmette(B, M, -6.9, yf - 0.1, zb0 + 0.50, 0.9, 0.95); palmette(B, M, 6.9, yf - 0.1, zb0 + 0.50, 0.9, 0.95)
    # attique du portique : corniche de couronnement et statues d'angle sur socles
    return B


def post_traitement(chemin, cam, case_m, rapide=False):
    """Limite l'ombre portée hors dalle (alpha <= 0,14 au-delà du losange : elle ne gonfle ni l'emprise ni la silhouette lue par le jeu) et fondu doux vers les bords de l'image."""
    import numpy as np
    from PIL import Image
    im = Image.open(chemin).convert('RGBA'); a = np.array(im).astype(np.float32)
    h, w = a.shape[:2]
    ins = C.masque_losange((w, h), cam, case_m, (1, 1), marge=0.15)
    # pixels d'ombre pure : noirs (rgb ~ 0) ; le bâtiment est coloré
    al = a[..., 3] / 255.0; lum = a[..., :3].max(axis=2)
    ombre = (lum < 8) & (~ins)
    k = 0.30
    a[..., 3] = np.where(ombre, np.minimum(a[..., 3], 255 * 0.11 * np.clip(al / 0.6, 0, 1)), a[..., 3])
    # fondu vers les bords (marge de 40 px)
    yy, xx = np.mgrid[0:h, 0:w]; m = 40
    f = np.clip(np.minimum.reduce([xx / m, (w - 1 - xx) / m, yy / m, (h - 1 - yy) / m]), 0, 1)
    a[..., 3] = np.where(ombre, a[..., 3] * f, a[..., 3])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(chemin, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--samples', type=int, default=64); ap.add_argument('--out', default='/tmp/banque_v2.png')
    ap.add_argument('--mesures', action='store_true'); ap.add_argument('--blend', default=''); ap.add_argument('--haut-m', type=float, default=15.5); ap.add_argument('--sans-post', action='store_true'); ap.add_argument('--zone', default='')
    a = ap.parse_args(sys.argv[1:] if '--' not in sys.argv else sys.argv[sys.argv.index('--') + 1:])
    cam = C.camera_case(S, (1, 1), a.ppc, a.haut_m, marge_px=int(24 * a.ppc / 396))
    sc, co = C.preparer_scene(cam, a.samples, force_soleil=4.2, force_ciel=0.045, exposition=0.0)
    ok, mes = C.verifier_camera(sc, co, cam, S, (1, 1), a.ppc)
    print('CAMERA', 'OK' if ok else 'ECHEC', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mes.items()})
    if not ok: sys.exit(1)
    M = materiaux(); B = construire(M, sc.collection); B.finish(sc.collection)
    C.ombre_sol(sc, 400.0, -0.012)
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    if a.mesures: return
    zone = tuple(float(v) for v in a.zone.split(',')) if a.zone else None
    C.rendre(sc, a.out, zone)
    if not a.sans_post and not zone: post_traitement(a.out, cam, S)
    print('RENDU', a.out, cam['res'])


if __name__ == '__main__':
    main()
