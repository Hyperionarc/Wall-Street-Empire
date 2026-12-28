#!/usr/bin/env python3
"""Acteurs VACHES et VEAUX 3D (Blender) pour Wall Street Empire : maillage organique unique (union voxel de tubes lissés), squelette + peau par pondération, marche sans patinage,
12 robes appliquées en post-traitement sur des calques de rendu (robe blanche, robe noire, coordonnées de repos), 4 ou 8 directions iso, caméra EXACTE du jeu.

Usage (module Python `bpy`, ou `blender -b -P ... -- args`) :
    nice -n 10 python3 tools/factory_ai/blender_vaches.py --apercu vache marche [--dirs E,SE] [--robe 3]   # planche rapide (basse définition) dans le dossier d'aperçus
    nice -n 10 python3 tools/factory_ai/blender_vaches.py --livrer [--espece vache|veau|paire|eleveur] [--pose marche]    # atlas @2x/@1x par robe + ombres + index.json (reprise possible)
    python3 tools/factory_ai/blender_vaches.py --verifier                                                      # contrôles chiffrés sur les atlas livrés (sans Blender)
    python3 tools/factory_ai/blender_vaches.py --planches                                                      # planches de contrôle à 100 % (planche_<pose>.png, globale, marche, comparatif)

Convention : monde Blender (X, Y) = (u, -v) du jeu ; la vache regarde +Y local (comme les acteurs humains) ; direction « S » = vers le spectateur.
Échelle = celle de humains_v2 : 6 x 132 px par case de 10 m en @2x ; 1 m au sol = 56,0 px, 1 m vertical = 48,55 px (@2x) ; vache de 2,4 m = 134 px @2x / 67 px @1x (sens E-O).
Méthode des robes (une seule géométrie, 12 patrons, aucun rendu supplémentaire par robe) : pour chaque (frame, direction) on rend (1) la bête en robe « blanche » (albédo 0,9),
(2) la même en robe « noire » (albédo 0,02), (3) les coordonnées de repos (x, y, z de la bête au repos, collées à la peau) ; la couleur finale d'un pixel est B + (W - B) * t avec
t = (albédo voulu - 0,02) / 0,88, l'albédo étant calculé par un patron en 3D (bruit fractal seuillé + règles : pattes blanches, ventre, tête, mufle, sabots, pis).
"""
import math, os, sys, json, argparse, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import blender_iso_gabarit as GAB

REPO = os.path.dirname(os.path.dirname(HERE))
SORTIE = os.path.join(REPO, 'wall-street-empire', 'assets', 'vaches_v7')
APERCUS = os.path.join(REPO, 'wall-street-empire', 'assets', '_apercus_jeu', 'vaches_v7')
SCRATCH = '/tmp/claude-0/s/008671911035/scratchpad/v'
DIRS8 = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO']
DIRS4 = ['NE', 'SE', 'SO', 'NO']                    # directions alignées sur la grille du jeu (axes u, v)
DIRS6 = ['NE', 'SE', 'SO', 'NO', 'E', 'O']           # + les deux profils (la bête broute / boit / rumine / est couchée vue de côté, comme le dessin vectoriel du jeu)
DIR_VEC = {'S': (1, -1), 'E': (1, 1), 'N': (-1, 1), 'O': (-1, -1), 'NE': (0, 1), 'SE': (1, 0), 'SO': (0, -1), 'NO': (-1, 0)}
PPC_BASE = 132
ECH_RENDU = 12                                    # v4 : rendu natif @4x (cellule 576 x 448), @2x et @1x en sont déduits par réduction (aucun agrandissement)
ECH = 6                                           # @2x : 6 x 132 = 792 px par case
CELL = (288, 224)     # = cellule humains_v2 ; corps de la vache +-83 px, -107 +30 px autour de l ancre (sondage), ombre ~ +100 px
ANCRE = (136, 144)
ALB_W, ALB_B = 0.90, 0.02                         # albédos des deux rendus de référence


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Algèbre : matrices 4x4 numpy
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def T4(v):
    m = np.eye(4); m[:3, 3] = v; return m


def Rx4(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c; return m


def Ry4(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c; return m


def Rz4(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c; return m


def S4(k):
    m = np.eye(4); m[0, 0], m[1, 1], m[2, 2] = (k if isinstance(k, (tuple, list)) else (k, k, k)); return m


def euler4(r):
    return Rz4(r[2]) @ Ry4(r[1]) @ Rx4(r[0])


def about(piv, M):
    """Transformation M (4x4, en repère local) appliquée autour du pivot piv."""
    return T4(piv) @ M @ T4(-np.asarray(piv, float))


def nrm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v


def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def smv(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def apply4(M, V):
    return V @ M[:3, :3].T + M[:3, 3]


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Géométrie : tubes elliptiques lissés le long d'un chemin (maillage fermé), ellipsoïdes
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def loft_path(P, RX, RZ, OU=None, sides=14, up=(0, 0, 1), caps=(0.0, 0.0), ph=0.0, sub=4):
    """Tube le long de la polyligne P (n,3) ; RX = demi-largeur latérale, RZ = demi-épaisseur (axe U), OU = décalage du centre selon U.
    caps = longueur (m) de l'arrondi de chaque extrémité (0 = bout plat fermé). Renvoie (V (m,3), F liste de tuples)."""
    P = np.asarray(P, float); n = len(P); RX = np.asarray(RX, float); RZ = np.asarray(RZ, float); OU = np.zeros(n) if OU is None else np.asarray(OU, float)
    if sub > 1 and n > 2:                                            # interpolation de Catmull-Rom : anneaux plus denses, silhouette lisse
        X = np.column_stack([P, RX, RZ, OU]); Y = []
        for i in range(n - 1):
            p0 = X[max(i - 1, 0)]; p1 = X[i]; p2 = X[i + 1]; p3 = X[min(i + 2, n - 1)]
            for j in range(sub):
                t = j / sub; Y.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        Y.append(X[-1]); Y = np.array(Y); P, RX, RZ, OU = Y[:, :3], np.maximum(Y[:, 3], 1e-3), np.maximum(Y[:, 4], 1e-3), Y[:, 5]; n = len(P)
    up = np.asarray(up, float); rings = []
    Tg = np.zeros((n, 3))
    for k in range(n):
        a = P[max(k - 1, 0)]; b = P[min(k + 1, n - 1)]; Tg[k] = nrm(b - a)
    S = np.zeros((n, 3)); U = np.zeros((n, 3)); prevS = None
    for k in range(n):
        s = np.cross(Tg[k], up)
        if np.linalg.norm(s) < 0.2: s = prevS if prevS is not None else np.array([1.0, 0, 0])
        s = nrm(s)
        if prevS is not None and np.dot(s, prevS) < 0: s = -s
        S[k] = s; prevS = s; U[k] = np.cross(S[k], Tg[k])
    data = [(P[k], Tg[k], S[k], U[k], RX[k], RZ[k], OU[k]) for k in range(n)]
    ext1 = []
    if caps[1] > 0:
        p0, t0, s0, u0, rx0, rz0, ou0 = data[-1]
        for ang in (30, 55, 75, 88):
            s_, c_ = math.sin(math.radians(ang)), math.cos(math.radians(ang)); ext1.append((p0 + t0 * caps[1] * s_, t0, s0, u0, rx0 * c_, rz0 * c_, ou0 * c_))
    ext0 = []
    if caps[0] > 0:
        p0, t0, s0, u0, rx0, rz0, ou0 = data[0]
        for ang in (88, 75, 55, 30):
            s_, c_ = math.sin(math.radians(ang)), math.cos(math.radians(ang)); ext0.append((p0 - t0 * caps[0] * s_, t0, s0, u0, rx0 * c_, rz0 * c_, ou0 * c_))
    rings = ext0 + data + ext1
    V = []; m = len(rings)
    for (c, t, s, u, rx, rz, ou) in rings:
        for q in range(sides):
            a = 2 * math.pi * q / sides + ph; V.append(c + u * ou + s * rx * math.cos(a) + u * rz * math.sin(a))
    F = []
    for i in range(m - 1):
        for q in range(sides):
            q2 = (q + 1) % sides; F.append((i * sides + q, i * sides + q2, (i + 1) * sides + q2, (i + 1) * sides + q))
    for (ri, rev) in ((0, True), (m - 1, False)):
        cidx = len(V); row = [ri * sides + q for q in range(sides)]; V.append(np.mean([V[j] for j in row], axis=0))
        for q in range(sides):
            a_, b_ = row[q], row[(q + 1) % sides]; F.append((a_, cidx, b_) if rev else (a_, b_, cidx))
    return np.array(V), F


def ellipsoid_mesh(c, r, n=8, seg=12, rot=None):
    """Ellipsoïde centré en c, demi-axes r=(rx, ry, rz) ; rot = matrice 3x3 locale->monde optionnelle."""
    V = []; F = []
    for k in range(n + 1):
        th = math.pi * k / n; z = -math.cos(th); rr = math.sin(th)
        for q in range(seg):
            a = 2 * math.pi * q / seg; V.append((rr * math.cos(a), rr * math.sin(a), z))
    V = np.array(V) * np.array(r)
    if rot is not None: V = V @ np.asarray(rot).T
    V = V + np.asarray(c)
    for k in range(n):
        for q in range(seg):
            q2 = (q + 1) % seg; F.append((k * seg + q, k * seg + q2, (k + 1) * seg + q2, (k + 1) * seg + q))
    return V, F


def torus_x(c, ry, rz, r, nu=26, nv=8, a0=0.0, a1=2 * math.pi, sd=1):
    """Tore (ou arc) dont l'anneau est dans le plan (y, z) autour de l'axe x ; tube de rayon r. Normales orientées vers l'extérieur du tube."""
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6; n_u = nu if full else nu + 1
    V = []; F = []
    for i in range(n_u):
        u = a0 + (a1 - a0) * i / nu; P = np.array([0.0, ry * math.cos(u), rz * math.sin(u)]); rad = np.array([0.0, math.cos(u) / ry if ry else 0, math.sin(u) / rz if rz else 0]); rad[1] *= ry * ry; rad[2] *= rz * rz
        rad = rad / (np.linalg.norm(rad) + 1e-9)
        for j in range(nv):
            w = 2 * math.pi * j / nv; V.append(np.asarray(c) + P + r * (math.cos(w) * rad + math.sin(w) * np.array([sd, 0.0, 0.0])))
    for i in range(n_u - 1 if not full else nu):
        i2 = (i + 1) % n_u
        for j in range(nv):
            j2 = (j + 1) % nv; F.append((i * nv + j, i * nv + j2, i2 * nv + j2, i2 * nv + j))
    V = np.array(V)
    # orientation : normale de face vers l'extérieur du tube (vers l'écart au centre du tube)
    pos = 0; tot = 0
    for (a, b, c_, d) in F[:200]:
        nrm_ = np.cross(V[b] - V[a], V[d] - V[a]); ctr = V[[a, b, c_, d]].mean(0)
        i = a // nv; u = a0 + (a1 - a0) * i / nu; tc = np.asarray(c) + np.array([0.0, ry * math.cos(u), rz * math.sin(u)])
        pos += 1 if np.dot(nrm_, ctr - tc) > 0 else 0; tot += 1
    if pos < tot / 2: F = [tuple(reversed(f)) for f in F]
    return V, F


class PartMesh:
    """Un morceau de maillage : sommets de repos, faces, et la manière de le poser."""
    def __init__(s, name, V, F, kind='robe', rigid=None):
        s.name = name; s.V = np.asarray(V, float); s.F = F; s.kind = kind; s.rigid = rigid      # rigid = nom d'os (transformation rigide) ou None
        s.ob = None


def merge_parts(parts):
    V = []; F = []; off = 0
    for (v, f) in parts:
        V.append(v); F += [tuple(i + off for i in fc) for fc in f]; off += len(v)
    return np.vstack(V), F


def to_bpy_mesh(name, V, F, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    for p in me.polygons: p.use_smooth = smooth
    return me


def remesh_union(V, F, voxel=0.012, smooth_iter=4, smooth_f=0.5, name='union'):
    """Union de tous les volumes fermés par remaillage voxel, puis lissage de Laplace : une peau continue sans couture. Renvoie (V', F')."""
    me = to_bpy_mesh(name, V, F, False); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.adaptivity = 0.0; md.use_smooth_shade = True
    sm_ = ob.modifiers.new('s', 'SMOOTH'); sm_.factor = smooth_f; sm_.iterations = smooth_iter
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m2 = ev.to_mesh()
    n = len(m2.vertices); co = np.empty(n * 3, np.float32); m2.vertices.foreach_get('co', co); V2 = co.reshape(n, 3).astype(float)
    F2 = [tuple(p.vertices) for p in m2.polygons]
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return V2, F2


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Profils (vache adulte, veau) : l'anatomie est définie pour la vache adulte ; le veau applique une affine (x, y, z) + une tête et des oreilles plus grosses
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
PROFILS = {
    'vache': dict(sx=1.0, sy=1.0, sz=1.0, tete=1.0, oreille=1.0, pis=True, bosse=0.025, label='Vache laitière Holstein (2,4 m x 1,45 m)'),
    # 4 gabarits de corpulence (silhouettes différentes) : légère / standard / forte / haute et longue ; variations de queue et d'oreilles par gabarit
    'vache_g1': dict(sx=0.92, sy=0.95, sz=0.95, tete=1.03, oreille=1.06, pis=True, bosse=0.025, queue_ax=12, queue_lift=6, oreilles=(5, -3), label='légère (2,28 m x 1,38 m)'),
    'vache_g2': dict(sx=1.0, sy=1.0, sz=1.0, tete=1.0, oreille=1.0, pis=True, bosse=0.025, queue_ax=0, queue_lift=0, oreilles=(0, 0), label='standard (2,4 m x 1,45 m)'),
    'vache_g3': dict(sx=1.09, sy=1.04, sz=1.03, tete=0.97, oreille=0.95, pis=True, bosse=0.025, queue_ax=-6, queue_lift=-4, oreilles=(-4, 4), label='forte (2,50 m x 1,49 m)'),
    'vache_g4': dict(sx=0.97, sy=1.075, sz=1.07, tete=1.0, oreille=1.1, pis=True, bosse=0.025, queue_ax=8, queue_lift=10, oreilles=(-6, 6), label='haute et longue (2,58 m x 1,55 m)'),
    'veau': dict(sx=0.50, sy=0.47, sz=0.60, tete=1.28, oreille=1.35, pis=False, bosse=0.0, label='Veau Holstein (1,1 m x 0,87 m)'),
}

for _g in ('vache_g1', 'vache_g2', 'vache_g3', 'vache_g4'): PROFILS[_g]['relief'] = 1.22
PROFILS['vache']['relief'] = 1.22; PROFILS['veau']['relief'] = 1.0
# variantes individuelles à l'intérieur d'un gabarit (3 robes par gabarit) : échelle +-3 %, longueur de queue, oreilles écartées / tombantes, pis, relief du dos
VARIANTES = [
    dict(ms=(1.0, 1.0, 1.0), ql=1.0, oy=(0, 0), op=0, pis=1.0, relief=1.22, oreille=1.0),
    dict(ms=(1.03, 1.02, 0.985), ql=1.14, oy=(8, -5), op=-4, pis=1.14, relief=1.34, oreille=1.06),
    dict(ms=(0.97, 0.98, 1.025), ql=0.86, oy=(-6, 7), op=12, pis=0.88, relief=1.10, oreille=0.95),
]


def profil_robe(R, rang):
    """Profil de la bête d'une robe : gabarit de corpulence + variante individuelle (rang 0..2 dans le gabarit)."""
    b = dict(PROFILS['vache_' + R['gab']]); v = VARIANTES[rang]
    b['sx'] *= v['ms'][0]; b['sy'] *= v['ms'][1]; b['sz'] *= v['ms'][2]; b['queue_len'] = v['ql']; b['pis_s'] = v['pis']; b['relief'] = v['relief']; b['oreille'] *= v['oreille']
    b['oreilles'] = (b['oreilles'][0] + v['oy'][0], b['oreilles'][1] + v['oy'][1]); b['oreilles_pitch'] = v['op']; b['label'] = R['label']
    import random as _rd; rg = _rd.Random(R['seed'] * 7 + 3)
    # v61 : écarts individuels VRAIMENT marqués (+-10-15 %) : les trois bêtes d'un même gabarit reçoivent trois niveaux distincts (mince / moyenne / forte) tirés dans un ordre propre à chacune
    go = int(R['gab'][1]); niv = lambda lo, mi, hi: [lo, mi, hi][(rang + go) % 3]
    emb = niv(0.89, 1.00, 1.12); cou = [1.12, 0.91, 1.0][(rang * 2 + go) % 3]
    taille = [0.955, 1.0, 1.055][(rang * 2 + go + 1) % 3]; th = [1.07, 0.94, 1.0][(rang * 2 + go) % 3]
    b['emb'] = emb * (0.98 + 0.04 * rg.random()); b['cou'] = cou * (0.98 + 0.04 * rg.random()); b['yaw'] = -8.0 + 16.0 * rg.random(); b['tete'] *= th
    b['sx'] *= taille; b['sy'] *= 1.0 + (taille - 1.0) * 0.8; b['sz'] *= 1.0 + (taille - 1.0) * 0.9
    return b


BONES = ['pelvis', 'spine', 'chest', 'neck', 'head', 'fl1', 'fl2', 'fl3', 'fr1', 'fr2', 'fr3', 'hl1', 'hl2', 'hl3', 'hr1', 'hr2', 'hr3']
LEGS = {'fl': dict(front=True, side=+1), 'fr': dict(front=True, side=-1), 'hl': dict(front=False, side=+1), 'hr': dict(front=False, side=-1)}
# points clés de repos (vache adulte), x = latéral (gauche de la vache = +x), y = avant, z = haut
PIV = dict(pelvis=(0, -0.70, 1.10), spine=(0, -0.15, 1.05), chest=(0, 0.30, 1.05), neck=(0, 0.58, 1.20), head=(0, 1.01, 1.31), jaw=(0, 1.09, 1.215))
LEG_PTS = {   # hanche/épaule, genou ou jarret, boulet, bout du sabot (sol)
    'f': [(0.19, 0.46, 1.08), (0.18, 0.52, 0.52), (0.18, 0.535, 0.125), (0.18, 0.62, 0.0)],
    'h': [(0.23, -0.60, 1.18), (0.20, -0.90, 0.60), (0.17, -0.80, 0.125), (0.17, -0.72, 0.0)],
}
def head_k(prof):
    """v6 : tête plus courte en profil chez l'adulte (le veau garde sa tête : la tétée en dépend)."""
    return np.array([1.0, 1.0 if prof['sx'] < 0.6 else 0.945, 1.0])


LEG_POLE = {'f': (0, 1, 0), 'h': (0, -1, 0)}


def leg_pts(key, side):
    p = np.array(LEG_PTS[key], float); p[:, 0] *= side; return p


def build_rest(prof):
    """Construit toutes les pièces au repos. Renvoie un dict : union (V, F), pièces rigides (yeux, narines, mâchoire, oreilles, pis…), points clés et longueurs de segments."""
    A = np.array([prof['sx'], prof['sy'], prof['sz']], float); hs = prof['tete']; es = prof['oreille']
    poll = np.array(PIV['head'], float); rel = prof.get('relief', 1.0); dz_h = (rel - 1.0) * 0.045; dz_g = (rel - 1.0) * 0.05; ps = prof.get('pis_s', 1.0)

    def hd(p):                       # agrandit un point de la tête autour du crâne (veau : tête relativement plus grosse)
        p = np.asarray(p, float); return poll + (p - poll) * hs * head_k(prof)

    def aff(V): return np.asarray(V, float) * A
    parts = []                       # (V, F) fusionnés en une peau
    # ---- tronc (anneaux : y, demi-largeur, demi-hauteur, centre z) ----
    # (y, demi-largeur, dessus, dessous) : ligne de dos de Holstein (garrot haut, dos creux, hanches saillantes, croupe qui descend vers les ischions), tonneau moins large
    emb = prof.get('emb', 1.0); cou = prof.get('cou', 1.0)
    tt = [(-1.03, 0.06, 1.31, 1.13), (-0.98, 0.12, 1.37, 1.04), (-0.90, 0.19, 1.42, 0.92), (-0.76, 0.26, 1.465, 0.80), (-0.58, 0.288, 1.50, 0.775), (-0.38, 0.295, 1.465, 0.725),
          (-0.15, 0.315, 1.425, 0.675), (0.10, 0.335, 1.415, 0.630), (0.32, 0.340, 1.455, 0.610), (0.48, 0.310, 1.505, 0.640), (0.62, 0.26, 1.47, 0.70), (0.72, 0.20, 1.41, 0.78), (0.79, 0.13, 1.35, 0.91)]
    tt = [(y, hw * (1.0 + (emb - 1.0) * (0.7 if -0.8 < y < 0.7 else 0.2)), top, bot - (emb - 1.0) * 0.30 * (1.0 if -0.5 < y < 0.6 else 0.3)) for (y, hw, top, bot) in tt]
    tt = [(y, hw, (top + (rel - 1.0) * (top - 1.455) if -0.62 < y < 0.58 else top), bot) for (y, hw, top, bot) in tt]      # relief de la ligne de dos (garrot, creux, hanches) réglable
    tr = [(y, hw, (top - bot) / 2, (top + bot) / 2) for (y, hw, top, bot) in tt]
    P = [(0, y, cz) for (y, hw, hh, cz) in tr]
    parts.append(loft_path(P, [t[1] for t in tr], [t[2] for t in tr], sides=30, caps=(0.04, 0.05), sub=5))
    # hanches : masse des cuisses (croupe large, vue de derrière) et muscle de l'épaule
    for sd in (1, -1):
        parts.append(ellipsoid_mesh((sd * 0.165, -0.76, 0.97), (0.095, 0.27, 0.31), 8, 14))
        parts.append(ellipsoid_mesh((sd * 0.17, 0.50, 0.99), (0.045, 0.17, 0.20), 8, 14))
    for sd in (1, -1):
        parts.append(ellipsoid_mesh((sd * 0.232, -0.55, 1.365 + dz_h), (0.034 + 0.006 * (rel - 1), 0.095, 0.030 + 0.006 * (rel - 1)), 7, 12))      # pointes de hanche saillantes (v7 : plus marquées)
    for sd in (1, -1):
        parts.append(ellipsoid_mesh((sd * 0.085, -1.00, 1.255), (0.040, 0.070, 0.046), 6, 10))                                  # ischions (pointes de fesse)
    parts.append(ellipsoid_mesh((0, 0.46, 1.455 + dz_g), (0.06, 0.22, 0.016 + 0.006 * (rel - 1)), 7, 12)); parts.append(ellipsoid_mesh((0, -0.22, 1.432), (0.020, 0.48, 0.022), 6, 12))       # v7 : colonne vertébrale légèrement visible                      # garrot
    # ---- cou ----
    nk = [((0, 0.34, 1.16), 0.255, 0.385), ((0, 0.58, 1.225), 0.230, 0.355), ((0, 0.80, 1.275), 0.190, 0.300), ((0, 1.00, 1.315), 0.148, 0.215)]
    nkp = [np.array(p) for (p, _, _) in nk]
    parts.append(loft_path(nkp, [r[1] * cou for r in nk], [r[2] * cou for r in nk], OU=[-0.02, -0.035, -0.05, -0.04], sides=22))
    parts.append(ellipsoid_mesh((0, 0.58, 0.88), (0.100, 0.30, 0.19), 8, 14)); parts.append(ellipsoid_mesh((0, 0.40, 0.84), (0.11, 0.14, 0.12), 8, 14))                       # fanon (peau lâche sous l'encolure)
    parts.append(ellipsoid_mesh((0, 0.50, 0.84), (0.17, 0.21, 0.14), 8, 14))                        # poitrail
    # ---- tête (crâne + face, sans la mâchoire inférieure) : chemin du crâne au mufle ----
    hp = [hd(p) for p in [(0, 1.01, 1.335), (0, 1.075, 1.30), (0, 1.145, 1.24), (0, 1.22, 1.16), (0, 1.29, 1.08), (0, 1.355, 1.005)]]
    hrx = [0.138, 0.154, 0.142, 0.122, 0.112, 0.118]; hrz = [0.114, 0.132, 0.130, 0.118, 0.104, 0.094]; hou = [0.0, -0.004, -0.012, -0.012, -0.002, 0.004]
    parts.append(loft_path(hp, np.array(hrx) * hs, np.array(hrz) * hs, np.array(hou) * hs, sides=20, caps=(0.03 * hs, 0.045 * hs)))
    parts.append(ellipsoid_mesh(hd((0, 1.07, 1.36)), (0.125 * hs, 0.08 * hs, 0.05 * hs), 7, 12))            # front bombé entre les cornes
    # joues (masse des mâchoires sous l'œil), arcades
    for sd in (1, -1):
        parts.append(ellipsoid_mesh(hd((sd * 0.078, 1.11, 1.16)), (0.064 * hs, 0.12 * hs, 0.10 * hs), 8, 14))
        parts.append(ellipsoid_mesh(hd((sd * 0.108, 1.150, 1.288)), (0.046 * hs, 0.062 * hs, 0.040 * hs), 6, 10))    # arcade sourcilière (orbite saillante)
        parts.append(ellipsoid_mesh(hd((sd * 0.100, 1.025, 1.335)) , (0.040 * hs * es, 0.042 * hs * es, 0.034 * hs * es), 6, 10))   # bourrelet d'attache de l'oreille (cache la couture)
    # museau large et plat, bout du nez (mufle)
    parts.append(ellipsoid_mesh(hd((0, 1.350, 1.020)), (0.122 * hs, 0.072 * hs, 0.098 * hs), 8, 14, rot=Rx4(-52)[:3, :3]))
    parts.append(ellipsoid_mesh(hd((0, 1.395, 0.985)), (0.106 * hs, 0.034 * hs, 0.062 * hs), 7, 12, rot=Rx4(-52)[:3, :3]))
    for sd in (1, -1):
        parts.append(ellipsoid_mesh(hd((sd * 0.046, 1.398, 0.972)), (0.034 * hs, 0.026 * hs, 0.044 * hs), 7, 12, rot=Rx4(-52)[:3, :3]))      # v7 : bourrelet de la narine (soudé au mufle)
    parts.append(ellipsoid_mesh(hd((0, 1.385, 0.945)), (0.090 * hs, 0.040 * hs, 0.034 * hs), 8, 14))                  # v7 : lèvre supérieure (dans la masse du mufle, fusionnée)
    # cornes : bourgeons d'écornage
    if prof['bosse'] > 0:
        for sd in (1, -1): parts.append(ellipsoid_mesh(hd((sd * 0.072, 1.005, 1.395)), (0.024, 0.028, 0.028), 6, 10))
    # ---- pattes ----
    L = {}
    for key, lg in LEGS.items():
        fr = 'f' if lg['front'] else 'h'; pts = leg_pts(fr, lg['side']); P0, P1, P2, P3 = pts
        if lg['front']:
            path = [P0 + (0, 0.0, 0.05), P0 * 0.6 + P1 * 0.4, P0 * 0.25 + P1 * 0.75, P1, P1 * 0.7 + P2 * 0.3, P1 * 0.3 + P2 * 0.7, P2]
            rx = [0.128, 0.110, 0.094, 0.092, 0.080, 0.074, 0.074]; rz = [0.136, 0.118, 0.104, 0.100, 0.086, 0.080, 0.082]
        else:
            path = [P0 + (0, 0.0, 0.05), P0 * 0.6 + P1 * 0.4, P0 * 0.3 + P1 * 0.7, P1 + (0, 0.02, 0.04), P1 * 0.6 + P2 * 0.4 + (0, 0.0, 0.0), P1 * 0.25 + P2 * 0.75, P2]
            rx = [0.150, 0.126, 0.102, 0.086, 0.074, 0.070, 0.072]; rz = [0.175, 0.158, 0.124, 0.100, 0.082, 0.078, 0.080]
        parts.append(loft_path(np.array(path), rx, rz, sides=14, up=(0, 1, 0)))
        # paturon + sabot : du boulet vers l'avant-bas
        ph = P2 + (0, 0.015, -0.015); pe = P3 + (0, -0.015, 0.012)
        parts.append(loft_path(np.array([P2, (P2 + P3) / 2 + (0, 0.015, 0.0), P3 + (0, -0.02, 0.018)]), [0.060, 0.070, 0.080], [0.062, 0.070, 0.098], sides=14, up=(0, 1, 0), caps=(0.0, 0.0)))
        parts.append(ellipsoid_mesh(P2 + (0, 0.0, 0.01), (0.058, 0.066, 0.056), 7, 12))      # v7 : boulet marqué
        if not lg['front']:   # pointe du jarret
            parts.append(ellipsoid_mesh(P1 + (0, -0.03, 0.03), (0.056, 0.075, 0.095), 6, 10))
        else:
            parts.append(ellipsoid_mesh(P1 + (0, 0.02, 0.0), (0.066, 0.070, 0.075), 8, 12))   # genou
        L[key] = (path, pts)
    # ---- pis, mamelle ----
    if prof['pis']:
        parts.append(ellipsoid_mesh((0, -0.58, 0.68), (0.225 * ps, 0.265 * ps, 0.19 * ps), 9, 16)); parts.append(ellipsoid_mesh((0, -0.40, 0.70), (0.15 * ps, 0.14 * ps, 0.105 * ps), 7, 12))
    # ---- fusion en une peau continue ----
    V, F = merge_parts([(aff(v), f) for (v, f) in parts])
    out = dict(V=V, F=F)
    # ---- pièces rigides (non fusionnées) ----
    rig = []; ear_piv = {}
    # mâchoire inférieure (pivot au condyle)
    jaw_p = [hd(p) for p in [(0, 1.09, 1.215), (0, 1.155, 1.145), (0, 1.23, 1.07), (0, 1.29, 1.00), (0, 1.340, 0.945)]]
    jv, jf = loft_path(np.array(jaw_p), np.array([0.056, 0.068, 0.070, 0.074, 0.076]) * hs, np.array([0.045, 0.045, 0.040, 0.034, 0.030]) * hs, np.array([-0.018, -0.030, -0.026, -0.016, -0.008]) * hs, sides=12, caps=(0.0, 0.03 * hs))
    rig.append(PartMesh('machoire', aff(jv), jf, 'robe', 'jaw'))
    # oreilles : feuille horizontale, nervure, étiquette
    for sd in (1, -1):
        base = hd((sd * 0.104, 1.025, 1.335)); ln = 0.24 * es * (hs ** 0.5); ear_piv['ear_%s' % ('g' if sd > 0 else 'd')] = aff(base[None])[0]
        ep = np.array([base + (sd * ln * k, -0.10 * k, -0.050 * k * es - 0.03 * es * k * k) for k in (0.0, 0.25, 0.5, 0.75, 1.0)])
        ew = np.array([0.036, 0.075, 0.092, 0.078, 0.034]) * es; et = np.array([0.020, 0.014, 0.011, 0.009, 0.007]) * es
        # feuille d'oreille : large dans le sens avant-arrière, épaisse de ~2 cm à la base, bord arrondi
        ev_, ef_ = loft_path(ep, ew, et, sides=12, up=(0, 0, 1), caps=(0.0, 0.03 * es))
        rig.append(PartMesh('oreille_%s' % ('g' if sd > 0 else 'd'), aff(ev_), ef_, 'robe', 'ear_%s' % ('g' if sd > 0 else 'd')))
        if sd > 0:   # étiquette d'oreille jaune, plaquette bien visible qui pend au bord de l'oreille gauche
            tag_c = ep[3] + (0.0, 0.0, -0.040 * es)
            tv, tf = loft_path(np.array([tag_c + (0, 0, 0.026 * es), tag_c + (0, 0, -0.026 * es)]), [0.026 * es, 0.026 * es], [0.007 * es, 0.007 * es], sides=8, up=(1, 0, 0), caps=(0.0, 0.0))
            rig.append(PartMesh('etiquette', aff(tv), tf, 'fixe_jaune', 'ear_g'))
    # yeux, narines, langue (fixes sur la tête)
    for sd in (1, -1):
        c = hd((sd * 0.128, 1.150, 1.262))
        # v7 : oeil de bovin lisible à 25-30 px de tête : globe sombre à cornée vernie, iris brun foncé large (plus large que haut), pupille horizontale, paupières épaisses, cils sur la paupière supérieure, petit reflet net
        ev_, ef_ = ellipsoid_mesh(c, (0.030 * hs, 0.036 * hs, 0.035 * hs), 9, 16); rig.append(PartMesh('oeil_%d' % sd, aff(ev_), ef_, 'fixe_oeil', 'head'))
        iv_, if_ = ellipsoid_mesh(c + np.array([sd * 0.0045, 0.0, 0.0]) * hs, (0.0282 * hs, 0.0345 * hs, 0.0275 * hs), 9, 16); rig.append(PartMesh('iris_%d' % sd, aff(iv_), if_, 'fixe_iris', 'head'))
        qv_, qf_ = ellipsoid_mesh(c + np.array([sd * 0.0275, 0.0, 0.0]) * hs, (0.0060 * hs, 0.0225 * hs, 0.0075 * hs), 7, 12); rig.append(PartMesh('pupille_%d' % sd, aff(qv_), qf_, 'fixe_pupille', 'head'))
        tv_, tf_ = torus_x(c + np.array([sd * 0.0165, 0.0, 0.0]) * hs, 0.0405 * hs, 0.0335 * hs, 0.0085 * hs, 28, 8, sd=sd); rig.append(PartMesh('paupiere_%d' % sd, aff(tv_), tf_, 'fixe_paupiere', 'head'))
        lv_, lf_ = torus_x(c + np.array([sd * 0.0190, 0.0, 0.0035]) * hs, 0.0435 * hs, 0.0365 * hs, 0.0052 * hs, 20, 6, a0=0.30, a1=math.pi - 0.30, sd=sd); rig.append(PartMesh('cils_%d' % sd, aff(lv_), lf_, 'fixe_cils', 'head'))     # arc de cils (paupière supérieure)
        hv_, hf_ = ellipsoid_mesh(c + np.array([sd * 0.0285, 0.0115, 0.0140]) * hs, (0.0048 * hs, 0.0055 * hs, 0.0055 * hs), 6, 10); rig.append(PartMesh('reflet_%d' % sd, aff(hv_), hf_, 'fixe_reflet', 'head'))
        c = hd((sd * 0.046, 1.418, 0.972)); rot_ = Rx4(-52)[:3, :3]
        nv, nf = ellipsoid_mesh(c + np.array([-sd * 0.003, -0.001, -0.002]) * hs, (0.021 * hs, 0.018 * hs, 0.033 * hs), 6, 10, rot=rot_); rig.append(PartMesh('narine_%d' % sd, aff(nv), nf, 'fixe_narine', 'head'))      # cavité profonde, très sombre
    # trayons
    if prof['pis']:
        for (x, y) in ((0.075, -0.52), (-0.075, -0.52), (0.07, -0.67), (-0.07, -0.67)):
            tv, tf = loft_path(np.array([(x, y, 0.57), (x, y, 0.50), (x, y, 0.455)]), [0.021, 0.019, 0.017], [0.021, 0.019, 0.017], sides=8, up=(0, 1, 0), caps=(0.0, 0.015)); rig.append(PartMesh('trayon', aff(tv), tf, 'robe', 'pelvis'))
    out['rig'] = rig; out['ear_piv'] = ear_piv; out['jaw_piv'] = aff(hd(np.array(PIV['jaw']))[None])[0]; out['tail_head'] = np.array([0, -1.00, 1.215]) * A
    # points clés mis à l'échelle
    out['A'] = A; out['hs'] = hs; out['piv'] = {k: np.array(v) * A for k, v in PIV.items()}
    out['legs'] = {k: np.array([pt * A for pt in leg_pts('f' if LEGS[k]['front'] else 'h', LEGS[k]['side'])]) for k in LEGS}
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Peau : pondération des sommets de l'union par rapport au squelette
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def seg_dist(V, a, b):
    """Distance de chaque sommet au segment [a, b] et paramètre le long du segment."""
    ab = b - a; L2 = float(np.dot(ab, ab)); t = np.clip(((V - a) @ ab) / max(L2, 1e-9), 0, 1); d = np.linalg.norm(V - (a + t[:, None] * ab), axis=1); return d, t


def skin_weights(V, rest):
    """Matrice de poids (N, len(BONES)). Tronc : par abscisse y (bassin -> colonne -> poitrail), cou et tête par projection sur leur axe, pattes par distance à la chaîne osseuse."""
    A = rest['A']; N = len(V); piv = rest['piv']; W = np.zeros((N, len(BONES)), np.float32); bi = {b: i for i, b in enumerate(BONES)}
    y = V[:, 1]; z = V[:, 2]
    yp, ys, yc, yn = piv['pelvis'][1], piv['spine'][1], piv['chest'][1], piv['neck'][1]
    # tronc par tentes en y (transitions larges)
    wp = 1 - smv((y - (yp - 0.05)) / 0.50); wc = smv((y - (ys + 0.0)) / 0.50); ws = np.clip(1 - wp - wc, 0, 1)
    tors = np.zeros((N, 3)); tors[:, 0] = wp; tors[:, 1] = ws; tors[:, 2] = wc; tors /= np.maximum(tors.sum(1, keepdims=True), 1e-6)
    # cou : projection sur l'axe poitrail -> point de la tête
    cp = piv['chest'].copy(); hp = piv['head']; nd = nrm(hp - cp); tneck = ((V - cp) @ nd) / np.linalg.norm(hp - cp)
    g_neck = smv((tneck - 0.50) / 0.30) * (z > piv['neck'][2] - 0.22 * A[2]) 
    # tête : au-delà du point de la tête, mesurée le long de l'axe de la tête (vers le museau)
    hd_dir = nrm(np.array([0, 0.40, -0.37]) * A); th = (V - hp) @ hd_dir
    g_head = smv((th + 0.03 * A[1]) / (0.12 * A[1]))
    wb = np.zeros((N, len(BONES)), np.float32)
    body = (1 - g_head)[:, None] * (1 - g_neck)[:, None] * tors
    wb[:, bi['pelvis']] = body[:, 0]; wb[:, bi['spine']] = body[:, 1]; wb[:, bi['chest']] = body[:, 2]
    wb[:, bi['neck']] = (1 - g_head) * g_neck; wb[:, bi['head']] = g_head
    # pattes
    gl = {}; lw = {}
    for key, lg in LEGS.items():
        P0, P1, P2, P3 = rest['legs'][key]
        d0, t0 = seg_dist(V, P0, P1); d1, t1 = seg_dist(V, P1, P2); d2, t2 = seg_dist(V, P2, P3)
        d = np.minimum(np.minimum(d0, d1), d2)
        rad = np.where(d0 <= np.minimum(d1, d2), 0.15 - 0.07 * t0, np.where(d1 <= d2, 0.075, 0.06)) * (A[0] if lg['front'] is False else A[0]) * (1.15 if not lg['front'] else 1.0)
        g = 1 - smv((d - rad * 0.9) / (0.07 * A[0]))
        ztop = P0[2] + 0.02; g = g * (1 - smv((z - (ztop - 0.10 * A[2])) / (0.25 * A[2]))) if not lg['front'] else g * (1 - smv((z - (ztop - 0.10 * A[2])) / (0.22 * A[2])))
        # côté : le membre ne tire que la peau de son côté
        g = g * (1 - smv((np.abs(V[:, 0] - P0[0]) - 0.20 * A[0]) / (0.12 * A[0])))
        # répartition entre les 3 os de la patte par la hauteur le long de la chaîne
        h = z; zk = P1[2]; zf = P2[2]; w1 = 1 - smv((zk - h) / (0.14 * A[2]) + 0.5); w3 = smv((zf + 0.04 * A[2] - h) / (0.10 * A[2]) + 0.5)
        if lg['front'] is False:
            w1 = 1 - smv((zk - h) / (0.16 * A[2]) + 0.5)
        w1 = np.clip(w1, 0, 1); w3 = np.clip(w3, 0, 1); w2 = np.clip(1 - w1 - w3, 0, 1); s_ = np.maximum(w1 + w2 + w3, 1e-6)
        gl[key] = g; lw[key] = (w1 / s_, w2 / s_, w3 / s_)
    gsum = sum(gl.values()); norm = np.maximum(gsum, 1.0)
    for key in LEGS:
        g = gl[key] / norm; w1, w2, w3 = lw[key]
        wb *= (1 - np.clip(gsum / norm, 0, 1))[:, None] if key == 'fl' else 1
    # recombinaison propre : base (corps) * (1 - sum g) + legs
    gtot = np.clip(sum(gl[k] / norm for k in LEGS), 0, 1); base = wb  # wb a été atténué plusieurs fois : on le recalcule
    base = np.zeros((N, len(BONES)), np.float32)
    base[:, bi['pelvis']] = body[:, 0]; base[:, bi['spine']] = body[:, 1]; base[:, bi['chest']] = body[:, 2]; base[:, bi['neck']] = (1 - g_head) * g_neck; base[:, bi['head']] = g_head
    Wt = base * (1 - gtot)[:, None]
    for key in LEGS:
        g = gl[key] / norm; w1, w2, w3 = lw[key]
        Wt[:, bi[key + '1']] += g * w1; Wt[:, bi[key + '2']] += g * w2; Wt[:, bi[key + '3']] += g * w3
    Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-6)
    return Wt.astype(np.float32)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Matériaux Blender
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
POS_LO = np.array([-0.55, -1.30, -0.10]); POS_HI = np.array([0.55, 1.75, 1.80])        # boîte des coordonnées de repos (repère adulte) encodées dans le calque « position »
_MAT = {}


def _principled(m):
    return m.node_tree.nodes['Principled BSDF']


def mat_fixe(nom, rgb, rough=0.5, spec=0.3, coat=0.0):
    k = ('f', nom)
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = _principled(m)
    b.inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1); b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = spec
    if coat and 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.1
    if nom == 'reflet':
        for kk in ('Emission Color',):
            if kk in b.inputs: b.inputs[kk].default_value = (1, 1, 1, 1)
        if 'Emission Strength' in b.inputs: b.inputs['Emission Strength'].default_value = 3.0
    _MAT[k] = m; return m


def mat_robe(alb=None):
    """Matériau poil v4 : couleur de robe portée par les sommets (attribut 'alb', bords de taches fondus par le maillage dense), rugosité / reflet par sommet (attribut 'mat' : mufle humide, sabots luisants, pis),
    grain de poil en bosse (deux échelles) collé à la peau, reflet de poil (sheen) et légère diffusion sous la peau."""
    k = ('r4',)
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('robe_v4'); m.use_nodes = True; nt = m.node_tree; b = _principled(m)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'alb'; vc2 = nt.nodes.new('ShaderNodeVertexColor'); vc2.layer_name = 'alb2'
    vp = nt.nodes.new('ShaderNodeVertexColor'); vp.layer_name = 'plq'; spp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vp.outputs['Color'], spp.inputs['Color'])
    atr = nt.nodes.new('ShaderNodeAttribute'); atr.attribute_name = 'rest'; atr.attribute_type = 'GEOMETRY'
    mpf = nt.nodes.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = (70, 70, 70); nt.links.new(atr.outputs['Vector'], mpf.inputs['Vector'])
    nzf = nt.nodes.new('ShaderNodeTexNoise'); nzf.inputs['Scale'].default_value = 1.0; nzf.inputs['Detail'].default_value = 3.0; nt.links.new(mpf.outputs['Vector'], nzf.inputs['Vector'])
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5; nt.links.new(nzf.outputs['Fac'], sub.inputs[0])
    mulf = nt.nodes.new('ShaderNodeMath'); mulf.operation = 'MULTIPLY'; mulf.inputs[1].default_value = 0.20; nt.links.new(sub.outputs[0], mulf.inputs[0])      # bord effiloché (poil)
    mpg = nt.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (16, 16, 16); nt.links.new(atr.outputs['Vector'], mpg.inputs['Vector'])
    nzg = nt.nodes.new('ShaderNodeTexNoise'); nzg.inputs['Scale'].default_value = 1.0; nzg.inputs['Detail'].default_value = 2.0; nt.links.new(mpg.outputs['Vector'], nzg.inputs['Vector'])
    sbg = nt.nodes.new('ShaderNodeMath'); sbg.operation = 'SUBTRACT'; sbg.inputs[1].default_value = 0.5; nt.links.new(nzg.outputs['Fac'], sbg.inputs[0])
    mlg = nt.nodes.new('ShaderNodeMath'); mlg.operation = 'MULTIPLY'; mlg.inputs[1].default_value = 0.34; nt.links.new(sbg.outputs[0], mlg.inputs[0])             # irrégularité large du bord de tache
    adg = nt.nodes.new('ShaderNodeMath'); adg.operation = 'ADD'; nt.links.new(mulf.outputs[0], adg.inputs[0]); nt.links.new(mlg.outputs[0], adg.inputs[1])
    addf = nt.nodes.new('ShaderNodeMath'); addf.operation = 'ADD'; nt.links.new(spp.outputs['Red'], addf.inputs[0])
    # le bruit de bord de tache n'agit qu'au voisinage du seuil (là où la plaque est ni pleine ni vide) : plus de salissures sur les aplats
    e1 = nt.nodes.new('ShaderNodeMath'); e1.operation = 'MULTIPLY_ADD'; e1.inputs[1].default_value = 2.0; e1.inputs[2].default_value = -1.0; nt.links.new(spp.outputs['Red'], e1.inputs[0])
    e2 = nt.nodes.new('ShaderNodeMath'); e2.operation = 'ABSOLUTE'; nt.links.new(e1.outputs[0], e2.inputs[0])
    e3 = nt.nodes.new('ShaderNodeMath'); e3.operation = 'POWER'; e3.inputs[1].default_value = 3.0; nt.links.new(e2.outputs[0], e3.inputs[0])
    e4 = nt.nodes.new('ShaderNodeMath'); e4.operation = 'SUBTRACT'; e4.inputs[0].default_value = 1.0; nt.links.new(e3.outputs[0], e4.inputs[1])
    e5 = nt.nodes.new('ShaderNodeMath'); e5.operation = 'MULTIPLY'; nt.links.new(adg.outputs[0], e5.inputs[0]); nt.links.new(e4.outputs[0], e5.inputs[1])
    nt.links.new(e5.outputs[0], addf.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = 0.38; mr.inputs['From Max'].default_value = 0.62; nt.links.new(addf.outputs[0], mr.inputs['Value'])
    mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; nt.links.new(mr.outputs['Result'], mx2.inputs['Factor']); nt.links.new(vc2.outputs['Color'], mx2.inputs[6]); nt.links.new(vc.outputs['Color'], mx2.inputs[7])
    # poil : veinage allongé dans le sens du corps (modulation de teinte douce) + occlusion ambiante (plis, dessous, contact)
    mps = nt.nodes.new('ShaderNodeMapping'); mps.inputs['Scale'].default_value = (20, 7, 20); nt.links.new(atr.outputs['Vector'], mps.inputs['Vector'])
    nzs = nt.nodes.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 1.0; nzs.inputs['Detail'].default_value = 2.0; nzs.inputs['Roughness'].default_value = 0.5; nt.links.new(mps.outputs['Vector'], nzs.inputs['Vector'])
    mrs = nt.nodes.new('ShaderNodeMapRange'); mrs.inputs['From Min'].default_value = 0.30; mrs.inputs['From Max'].default_value = 0.70; mrs.inputs['To Min'].default_value = 0.962; mrs.inputs['To Max'].default_value = 1.038; nt.links.new(nzs.outputs['Fac'], mrs.inputs['Value'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.22; ao.only_local = True; ao.samples = 8
    mra = nt.nodes.new('ShaderNodeMapRange'); mra.inputs['From Min'].default_value = 0.0; mra.inputs['From Max'].default_value = 1.0; mra.inputs['To Min'].default_value = 0.72; mra.inputs['To Max'].default_value = 1.0; nt.links.new(ao.outputs['AO'], mra.inputs['Value'])
    mgs = nt.nodes.new('ShaderNodeMath'); mgs.operation = 'MULTIPLY'; nt.links.new(mrs.outputs['Result'], mgs.inputs[0]); nt.links.new(mra.outputs['Result'], mgs.inputs[1])
    mxc = nt.nodes.new('ShaderNodeMix'); mxc.data_type = 'RGBA'; mxc.blend_type = 'MULTIPLY'; mxc.inputs['Factor'].default_value = 1.0; nt.links.new(mx2.outputs[2], mxc.inputs[6]); nt.links.new(mgs.outputs[0], mxc.inputs[7])
    nt.links.new(mxc.outputs[2], b.inputs['Base Color'])
    vm = nt.nodes.new('ShaderNodeVertexColor'); vm.layer_name = 'mat'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vm.outputs['Color'], sp.inputs['Color'])
    rgh = nt.nodes.new('ShaderNodeMath'); rgh.operation = 'MULTIPLY'; rgh.inputs[1].default_value = 0.16; nt.links.new(nzs.outputs['Fac'], rgh.inputs[0])
    rg2 = nt.nodes.new('ShaderNodeMath'); rg2.operation = 'ADD'; nt.links.new(sp.outputs['Red'], rg2.inputs[0]); nt.links.new(rgh.outputs[0], rg2.inputs[1])
    rg3 = nt.nodes.new('ShaderNodeMath'); rg3.operation = 'SUBTRACT'; nt.links.new(rg2.outputs[0], rg3.inputs[0]); rg3.inputs[1].default_value = 0.08       # rugosité variable par zone (centrée sur la valeur du sommet)
    nt.links.new(rg3.outputs[0], b.inputs['Roughness'])
    if 'Specular IOR Level' in b.inputs: nt.links.new(sp.outputs['Green'], b.inputs['Specular IOR Level'])
    if 'Sheen Weight' in b.inputs: nt.links.new(sp.outputs['Blue'], b.inputs['Sheen Weight']); b.inputs['Sheen Roughness'].default_value = 0.5
    vs = nt.nodes.new('ShaderNodeVertexColor'); vs.layer_name = 'sss'; sps = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vs.outputs['Color'], sps.inputs['Color'])
    if 'Subsurface Weight' in b.inputs: nt.links.new(sps.outputs['Red'], b.inputs['Subsurface Weight'])
    if 'Coat Weight' in b.inputs: nt.links.new(sps.outputs['Green'], b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = 0.16
    if 'Subsurface Weight' in b.inputs: b.inputs['Subsurface Radius'].default_value = (0.012, 0.006, 0.004); b.inputs['Subsurface Scale'].default_value = 1.0
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'rest'; at.attribute_type = 'GEOMETRY'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (34, 10, 34); nt.links.new(at.outputs['Vector'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 2.0; nz.inputs['Roughness'].default_value = 0.5; nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (18, 18, 18); nt.links.new(at.outputs['Vector'], mp2.inputs['Vector'])
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 1.0; nz2.inputs['Detail'].default_value = 3.0; nt.links.new(mp2.outputs['Vector'], nz2.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'ADD'; nt.links.new(nz.outputs['Fac'], mx.inputs[0]); nt.links.new(nz2.outputs['Fac'], mx.inputs[1])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.wave_profile = 'SIN'; wv.inputs['Scale'].default_value = 11.0; wv.inputs['Distortion'].default_value = 1.2; wv.inputs['Detail'].default_value = 0.0; nt.links.new(at.outputs['Vector'], wv.inputs['Vector'])
    zy = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'], zy.inputs['Vector'])
    mz = nt.nodes.new('ShaderNodeMapRange'); mz.interpolation_type = 'SMOOTHSTEP'; mz.inputs['From Min'].default_value = 0.95; mz.inputs['From Max'].default_value = 0.40; nt.links.new(zy.outputs['Z'], mz.inputs['Value'])      # côtes : seulement le flanc
    rb = nt.nodes.new('ShaderNodeMath'); rb.operation = 'MULTIPLY'; nt.links.new(wv.outputs['Fac'], rb.inputs[0]); nt.links.new(mz.outputs['Result'], rb.inputs[1])
    rb2 = nt.nodes.new('ShaderNodeMath'); rb2.operation = 'MULTIPLY'; rb2.inputs[1].default_value = 0.9; nt.links.new(rb.outputs[0], rb2.inputs[0])
    mxr = nt.nodes.new('ShaderNodeMath'); mxr.operation = 'ADD'; nt.links.new(mx.outputs[0], mxr.inputs[0]); nt.links.new(rb2.outputs[0], mxr.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.09; bp.inputs['Distance'].default_value = 0.0030; nt.links.new(mxr.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    _MAT[k] = m; return m


LISSAGE = dict(it=26)
ROUAN = dict(m=0.97, a=0.18, s=240.0)      # rouan : moyenne du mélange roux/blanc, amplitude et échelle du moucheté
ZT = dict(n1=0.16, n2=0.08, t=0.10)       # v61 : variation de teinte par zone (réglable)
POIL = dict(actif=True, parents=3500, enfants=28, longueur=0.009, rayon=0.00035, segments=3)      # v6 : vrai poil (particules de cheveux Blender), régable pour le LOD


def mat_poil(rgb=None):
    """Poil v6 : BSDF de cheveu (Principled Hair) dont la couleur est celle de la robe sous le poil (couleurs de sommets de l'émetteur : alb / alb2 mêlées par la plaque)."""
    k = ('poil6',) if rgb is None else ('poil6', tuple(round(float(x), 3) for x in rgb))
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('poil_v6'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); hb = nt.nodes.new('ShaderNodeBsdfPrincipled')
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'alb'; vb = nt.nodes.new('ShaderNodeVertexColor'); vb.layer_name = 'alb2'; vp = nt.nodes.new('ShaderNodeVertexColor'); vp.layer_name = 'plq'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vp.outputs['Color'], sp.inputs['Color'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = 0.38; mr.inputs['From Max'].default_value = 0.62; nt.links.new(sp.outputs['Red'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(mr.outputs['Result'], mx.inputs['Factor']); nt.links.new(vb.outputs['Color'], mx.inputs[6]); nt.links.new(va.outputs['Color'], mx.inputs[7])
    if rgb is None: nt.links.new(mx.outputs[2], hb.inputs['Base Color'])
    else: hb.inputs['Base Color'].default_value = (float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0)
    hb.inputs['Roughness'].default_value = 0.75; hb.inputs['Specular IOR Level'].default_value = 0.08
    if 'Sheen Weight' in hb.inputs: hb.inputs['Sheen Weight'].default_value = 0.25; hb.inputs['Sheen Roughness'].default_value = 0.35
    nt.links.new(hb.outputs[0], out.inputs[0]); _MAT[k] = m; return m


def ajouter_poil(c, cfg=None, nom='union', echelle=1.0):
    """Ajoute à la peau (objet 'union') un système de particules de poil court qui suit le corps (dos vers l'arrière, pattes vers le bas), plus rare au mufle, aux sabots et au pis."""
    cfg = dict(POIL, **(cfg or {}))
    if not cfg['actif']: return None
    ob = c.obj[nom]; me = ob.data; n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); V = co.reshape(n, 3)
    rv = np.asarray(V / c.A, float); X, Y, Z = rv[:, 0], rv[:, 1], rv[:, 2]
    w = np.ones(n)
    w *= 1.0 - sstep(1.36, 1.40, Y) * (Z < 1.05)                        # bout du mufle : peau nue et humide
    w *= 1.0 - sstep(0.12, 0.05, np.abs(Z)) * (np.abs(X) > 0.10)       # sabots
    pis = (Z < 0.80) & (Y < -0.18) & (Y > -0.92) & (np.abs(X) < 0.28) & (Z > 0.40); w[pis] *= 0.25
    w = np.clip(w, 0.0, 1.0)
    rgb_moy = None
    if nom != 'union':                       # petites pièces (oreilles) : couleur moyenne de la robe en ce lieu (la couleur de sommets n'est pas relue de façon fiable sur ces pièces)
        def _mean(nm_):
            a = me.color_attributes[nm_]; v = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', v); return v.reshape(-1, 4)[:, :3]
        pl_ = _mean('plq')[:, :1]; rgb_moy = (_mean('alb') * pl_ + _mean('alb2') * (1 - pl_)).mean(0) * 0.95
    vg = ob.vertex_groups.new(name='poil'); vg.add(list(range(n)), 0.0, 'REPLACE')
    for i in np.where(w > 0.01)[0]: vg.add([int(i)], float(w[i]), 'REPLACE')
    ps_mod = ob.modifiers.new('poil', 'PARTICLE_SYSTEM'); ps = ps_mod.particle_system; st_ = ps.settings
    st_.type = 'HAIR'; st_.count = max(50, int(cfg['parents'] * echelle)); st_.hair_length = cfg['longueur']; st_.use_advanced_hair = True
    st_.hair_step = cfg['segments']; st_.display_step = 2; st_.render_step = cfg['segments']
    st_.emit_from = 'FACE'; st_.use_emit_random = True; st_.use_even_distribution = True
    v_ = cfg['longueur'] / 4.0; st_.normal_factor = cfg.get('normale', 0.55) * v_; st_.object_align_factor = (0.0, -0.80 * v_, -0.10 * v_); st_.factor_random = 0.0      # (la longueur du poil = 4 x la vitesse initiale)
    st_.child_type = 'INTERPOLATED'; st_.rendered_child_count = int(cfg['enfants'])
    st_.child_radius = 0.02; st_.child_roundness = 0.8; st_.clump_factor = 0.0; st_.child_length = 0.85; st_.child_length_threshold = 0.5
    st_.virtual_parents = 0.0; st_.child_parting_factor = 0.0
    st_.roughness_1 = 0.05; st_.roughness_1_size = 1.5; st_.roughness_2 = 0.03; st_.roughness_endpoint = 0.04
    st_.root_radius = 1.0; st_.tip_radius = 0.25; st_.radius_scale = cfg['rayon']; st_.use_close_tip = False
    st_.use_hair_bspline = True; ob.data.materials.append(mat_poil(rgb_moy)); st_.material_slot = ob.data.materials[-1].name
    ps.vertex_group_density = 'poil'
    if not hasattr(c, 'poils'): c.poils = []
    c.poils.append(ps_mod); return ps_mod


def mat_cartes():
    """Poil « cuit » en géométrie : mèches (quadrilatères effilés) opaques, plus sombres à la racine et plus claires à la pointe ; un seul matériau partagé par toutes les instances ; couleur de sommet = couleur de la robe à la racine."""
    k = ('cartes6',)
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('poil_cartes'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'alb'
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], sp.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.90; mr.inputs['To Max'].default_value = 1.03; nt.links.new(sp.outputs['Y'], mr.inputs['Value'])
    mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.blend_type = 'MULTIPLY'; mc.inputs['Factor'].default_value = 1.0; nt.links.new(vc.outputs['Color'], mc.inputs[6]); nt.links.new(mr.outputs['Result'], mc.inputs[7])
    nt.links.new(mc.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.75; b.inputs['Specular IOR Level'].default_value = 0.08
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.25
    nt.links.new(b.outputs[0], out.inputs[0]); _MAT[k] = m; return m


def bake_cartes(c, n=6000, L=0.030, Wd=0.017):
    """Cuit le poil en cartes (quadrilatères effilés posés sur la peau, couchés vers l'arrière/bas) : un maillage supplémentaire 'poil_cartes' (kind 'poil'), peau liée aux mêmes os, partageable entre instances."""
    V0 = c.V0; F = c.F; rs = np.random.RandomState(int(c.robe['seed']) * 13 + 1)
    tris = []
    for f in F:
        if len(f) == 3: tris.append(tuple(f))
        else: tris.append((f[0], f[1], f[2])); tris.append((f[0], f[2], f[3]))
    T = np.array(tris); a, b, d = V0[T[:, 0]], V0[T[:, 1]], V0[T[:, 2]]; cr = np.cross(b - a, d - a); ar = np.linalg.norm(cr, axis=1) * 0.5
    nrm_t = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    rest = V0 / c.A; Xr, Yr, Zr = rest[:, 0], rest[:, 1], rest[:, 2]
    dens = np.ones(len(V0)); dens *= 1.0 - sstep(1.36, 1.40, Yr) * (Zr < 1.05); dens *= 1.0 - sstep(0.12, 0.05, np.abs(Zr)) * (np.abs(Xr) > 0.10)
    wt = ar * dens[T[:, 0]]; wt /= wt.sum(); idx = rs.choice(len(T), size=n, p=wt)
    u = rs.random_sample((n, 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]; t = T[idx]
    P = V0[t[:, 0]] + (V0[t[:, 1]] - V0[t[:, 0]]) * u[:, :1] + (V0[t[:, 2]] - V0[t[:, 0]]) * u[:, 1:2]; N = nrm_t[idx]
    flow = np.array([0.0, -1.0, -0.30]); tg = flow[None] - N * (N @ flow)[:, None]; tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-6); sd = np.cross(N, tg)
    jit = (0.7 + 0.6 * rs.random_sample(n))[:, None]; Ls = L * jit * np.array([c.A[1]])[None]; Ws = Wd * (0.8 + 0.4 * rs.random_sample(n))[:, None]
    lift = 0.004 * np.ones((n, 1))
    r0 = P - sd * Ws / 2 + N * 0.001; r1 = P + sd * Ws / 2 + N * 0.001; r2 = P + tg * Ls + N * lift + sd * Ws * 0.15; r3 = P + tg * Ls + N * lift - sd * Ws * 0.15
    Vq = np.stack([r1, r0, r3, r2], 1).reshape(-1, 3); Fq = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]
    uv = np.tile(np.array([[1, 0], [0, 0], [0.15, 1], [0.85, 1]], float), (n, 1))
    # couleur : la robe à la racine (mélange alb / alb2 par la plaque), poids de peau de la racine
    ob = c.obj['union']; me = ob.data; vcol = {}
    for nm_ in ('alb', 'alb2', 'plq'):
        ca = me.color_attributes[nm_]; arr = np.empty(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', arr); arr = arr.reshape(-1, 4)[:, :3]
        vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); out = np.zeros((len(V0), 3), np.float32); out[vi] = arr; vcol[nm_] = out
    k = t[:, 0]; pl = vcol['plq'][k][:, :1]; q = sstep(0.38, 0.62, pl[:, 0])[:, None]; col = (vcol['alb2'][k] * (1 - q) + vcol['alb'][k] * q) * (0.92 + 0.16 * rs.random_sample((n, 1)))
    colq = np.repeat(col, 4, axis=0); Wq = np.repeat(c.W[k], 4, axis=0)
    mesh = bpy.data.meshes.new('poil_cartes'); mesh.from_pydata([tuple(v) for v in Vq], [], Fq); mesh.update()
    uvl = mesh.uv_layers.new(name='UVMap'); vi2 = np.empty(len(mesh.loops), np.int32); mesh.loops.foreach_get('vertex_index', vi2); uvl.data.foreach_set('uv', uv[vi2].reshape(-1))
    ca = mesh.color_attributes.new('alb', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.column_stack([colq, np.ones(len(colq))]).astype(np.float32).reshape(-1))
    cob = bpy.data.objects.new('poil_cartes', mesh); bpy.context.scene.collection.objects.link(cob); cob.parent = c.root; cob['kind'] = 'poil'; mesh.materials.append(mat_cartes())
    c.obj['poil_cartes'] = cob; c.V0p = Vq; c.Wp = Wq; return cob


def mat_aov_pos():
    k = ('aov', 'pos')
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('aov_pos'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'rest'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
    sc_ = 1.0 / (POS_HI - POS_LO); mp.inputs['Scale'].default_value = tuple(sc_); mp.inputs['Location'].default_value = tuple(-POS_LO * sc_)
    # Mapping « POINT » : (v * scale) + location
    nt.links.new(at.outputs['Vector'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0; nt.links.new(em.outputs[0], out.inputs[0])
    _MAT[k] = m; return m


def mat_aov_noir():
    k = ('aov', 'noir')
    if k in _MAT:
        try: _MAT[k].name; return _MAT[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('aov_noir'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0, 0, 0, 1); nt.links.new(em.outputs[0], out.inputs[0])
    _MAT[k] = m; return m


FIXES = {'fixe_iris': ('iris', (0.105, 0.046, 0.018), 0.10, 0.8, 1.0), 'fixe_pupille': ('pupille', (0.003, 0.0025, 0.002), 0.10, 0.6, 0.5), 'fixe_cils': ('cils', (0.007, 0.006, 0.006), 0.5, 0.15, 0.0), 'fixe_oeil': ('oeil', (0.030, 0.017, 0.010), 0.05, 1.0, 1.0), 'fixe_paupiere': ('paupiere', (0.085, 0.050, 0.042), 0.5, 0.25, 0.0), 'fixe_reflet': ('reflet', (1.0, 1.0, 1.0), 0.2, 0.5, 0.0), 'fixe_narine': ('narine', (0.004, 0.003, 0.003), 0.35, 0.2, 0.0), 'fixe_levre': ('levre', (0.075, 0.034, 0.030), 0.30, 0.45, 0.0), 'fixe_jaune': ('etiquette', (0.85, 0.62, 0.04), 0.35, 0.5, 0.0),
         'fixe_inox': ('inox', (0.62, 0.64, 0.66), 0.28, 0.6, 0.0), 'fixe_noir': ('caoutchouc', (0.03, 0.03, 0.035), 0.55, 0.3, 0.0), 'fixe_bleu': ('tuyau', (0.10, 0.22, 0.42), 0.45, 0.4, 0.0),
         'fixe_foin': ('foin', (0.62, 0.50, 0.22), 0.8, 0.1, 0.0), 'fixe_langue': ('langue', (0.55, 0.20, 0.20), 0.45, 0.3, 0.0), 'fixe_lait': ('lait', (0.82, 0.80, 0.72), 0.35, 0.4, 0.0),
         'fixe_biberon': ('biberon', (0.93, 0.93, 0.90), 0.3, 0.5, 0.0), 'fixe_tetine': ('tetine', (0.86, 0.55, 0.20), 0.4, 0.4, 0.0), 'fixe_verre': ('verre', (0.80, 0.85, 0.85), 0.12, 0.6, 0.0)}


def mat_kind(kind, alb=None, aov=None):
    if aov == 'pos': return mat_aov_pos() if kind == 'robe' else mat_aov_noir()
    if kind == 'robe': return mat_robe()
    if kind == 'poil': return mat_cartes() if aov != 'pos' else mat_aov_noir()
    nm, rgb, rough, spec, coat = FIXES[kind]; return mat_fixe(nm, rgb, rough, spec, coat)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  La bête : maillage unique + pièces rigides + queue ; squelette, cinématique inverse des pattes, pose
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def seg_mat(a_r, b_r, a_w, b_w, s_w):
    tr = nrm(b_r - a_r); sr = nrm(np.array([1.0, 0, 0]) - tr * tr[0]); cr = np.cross(sr, tr)
    tw = nrm(b_w - a_w); sw = nrm(np.asarray(s_w) - tw * (np.asarray(s_w) @ tw)); cw = np.cross(sw, tw)
    R = np.column_stack([sw, tw, cw]) @ np.column_stack([sr, tr, cr]).T
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = a_w - R @ a_r; return M


def ik2(J0, F, L1, L2, pole):
    d = F - J0; D = np.linalg.norm(d); Dc = min(max(D, abs(L1 - L2) + 1e-3), (L1 + L2) * 0.9995); u = d / max(D, 1e-9)
    a = (L1 * L1 - L2 * L2 + Dc * Dc) / (2 * Dc); h = math.sqrt(max(L1 * L1 - a * a, 0.0)); n = pole - u * (pole @ u)
    if np.linalg.norm(n) < 1e-6: n = np.array([0, 1.0, 0]) - u * u[1]
    n = nrm(n); J1 = J0 + u * a + n * h; return J1, J0 + u * Dc


def lisse_bosses(V, F, A, it=26, lam=0.5, mu=-0.53):
    """v61 : adoucit les bosses d'épaule / hanche / garrot du tronc (lissage de Taubin pondéré, sans rétrécissement) ; les jambes, la tête, le pis et le contour des os restent intacts."""
    V = np.asarray(V, np.float64).copy(); F = np.asarray(F, np.int64); n = len(V); P = V / A
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    deg = np.bincount(e[:, 0], minlength=n).astype(np.float64)
    y, z = P[:, 1], P[:, 2]
    w = np.clip((y + 1.30) / 0.14, 0, 1) * np.clip((0.78 - y) / 0.18, 0, 1) * np.clip((z - 0.80) / 0.10, 0, 1)
    for k in range(it):
        for f_ in (lam, mu):
            S = np.zeros_like(V); np.add.at(S, e[:, 0], V[e[:, 1]]); S = S / np.maximum(deg, 1)[:, None]
            V += f_ * w[:, None] * (S - V)
    return V


class Cow:
    """Une bête (vache ou veau) : géométrie de repos, poids de peau, objets Blender (sous un empty racine orientable), pose(P)."""
    def __init__(c, espece='vache', voxel=0.012, robe=None, poil=False):
        c.robe = robe if robe is not None else ROBES[0]; DEBRUIT['actif'] = DEBRUIT.get('base', True) and not (robe or {}).get('rouan'); c.esp = espece; c.prof = PROFILS[espece] if isinstance(espece, str) else espece; espece = espece if isinstance(espece, str) else 'vache'; c.rest = build_rest(c.prof); A = c.rest['A']; c.A = A
        V, F = remesh_union(c.rest['V'], c.rest['F'], voxel * (0.62 if espece == 'veau' else 1.0), smooth_iter=95)
        if espece != 'veau' and LISSAGE['it'] > 0: V = lisse_bosses(V, F, np.asarray(A, float), it=LISSAGE['it'])
        c.V0 = V; c.F = F; c.W = skin_weights(V, c.rest); c.rest_pat = V / A
        c.root = bpy.data.objects.new('root_' + espece, None); bpy.context.scene.collection.objects.link(c.root)
        c.obj = {}; c.mats = {}
        c.obj['union'] = c._mk('union', V, F, 'robe')
        c.rigparts = c.rest['rig']
        for p in c.rigparts: c.obj[p.name] = c._mk(p.name, p.V, p.F, p.kind, rest_v=p.V / A)
        c.tail_ob = None; c.extras = []
        c.state = None; c.poils = []
        if poil == 'cartes': bake_cartes(c, n=int(os.environ.get('WSE_POIL_CARTES', '6000')) if espece != 'veau' else 2500)
        elif poil:                                 # v6 : vrai poil (particules) sur la peau et les oreilles ; densité au prorata de la surface (le veau est plus petit)
            ech = float(c.A[0] * c.A[2]); ajouter_poil(c, None, 'union', ech)
            for nm_ in ('oreille_g', 'oreille_d'):
                if nm_ in c.obj and os.environ.get('WSE_POIL_OREILLES', '1') != '0': ajouter_poil(c, dict(parents=1500, enfants=18, longueur=0.007, normale=-0.55), nm_, 1.0)

    def _mk(c, name, V, F, kind, rest_v=None):
        me = to_bpy_mesh(name, V, F, True); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = c.root
        ob['kind'] = kind
        if kind == 'robe':
            rv = np.asarray((V / c.A) if rest_v is None else rest_v, np.float32)
            at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', rv.reshape(-1))
            D, Lc, pl, mat, sss = albedo_sommets(c.robe, rv, F, name)
            for nm_, arr in (('alb', D), ('alb2', Lc), ('mat', mat), ('plq', np.column_stack([pl, pl, pl])), ('sss', sss)):
                vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)       # v6 : domaine « coin de face » (lu aussi par le poil, qui hérite de la couleur de la peau à sa racine)
                ca = me.color_attributes.new(nm_, 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.column_stack([np.asarray(arr)[vi], np.ones(len(vi))]).astype(np.float32).reshape(-1))
        ob.data.materials.append(mat_kind(kind, ALB_W)); return ob

    def objects(c):
        return list(c.obj.values()) + ([c.tail_ob] if c.tail_ob else []) + c.extras

    def set_look(c, mode):
        """mode : 'W' (robe blanche), 'B' (robe noire), 'pos' (coordonnées de repos), 'rgb' (rendu direct : robe noire/blanche moyenne pour aperçu)."""
        return None      # v4 : rendu direct (couleur de robe portée par les sommets), plus de calques W / B / POS

    def clear_extras(c):
        for ob in c.extras:
            me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        c.extras = []

    def add_extra(c, name, V, F, kind, rest_v=None):
        ob = c._mk(name, V, F, kind, rest_v); c.extras.append(ob); return ob

    def _setco(c, ob, V):
        me = ob.data; me.vertices.foreach_set('co', np.asarray(V, np.float32).reshape(-1)); me.update()

    # ------------------------------------------------------------------ pose
    def bone_mats(c, P):
        A = c.A; piv = c.rest['piv']; R = P.get('root', {}); t = np.array(R.get('t', (0, 0, 0)), float) * A; r = R.get('r', (0, 0, 0))
        Root = T4(t) @ euler4(r); br = P.get('bones', {}); sc = P.get('scale', {})
        M = {}
        def bm(name, parent):
            rot = br.get(name, (0, 0, 0)); k = sc.get(name, 1.0); m = parent @ about(piv[name], euler4(rot) @ S4(k)); return m
        M['pelvis'] = bm('pelvis', Root); M['spine'] = bm('spine', M['pelvis']); M['chest'] = bm('chest', M['spine'])
        M['neck'] = bm('neck', M['chest']); M['head'] = bm('head', M['neck'])
        M['root'] = Root; return M

    def legs(c, P, M):
        out = {}; Root = M['root']; A = c.A
        for key, lg in LEGS.items():
            parent = M['chest'] if lg['front'] else M['pelvis']; P0, P1, P2, P3 = c.rest['legs'][key]
            L1 = np.linalg.norm(P1 - P0); L2 = np.linalg.norm(P2 - P1); v3 = P3 - P2
            tgt = P['feet'][key]; H = np.array(tgt[:3], float) * A; flex = tgt[3] if len(tgt) > 3 else 0.0
            v3w = apply4(Rx4(flex), v3[None])[0] if False else (Rx4(flex)[:3, :3] @ v3)
            F = H - v3w; J0 = apply4(parent, P0[None])[0]
            pole = Root[:3, :3] @ np.array(LEG_POLE['f' if lg['front'] else 'h'], float)
            J1, F2 = ik2(J0, F, L1, L2, pole); sw = Root[:3, 0]
            out[key + '1'] = seg_mat(P0, P1, J0, J1, sw); out[key + '2'] = seg_mat(P1, P2, J1, F2, sw); out[key + '3'] = seg_mat(P2, P3, F2, F2 + v3w, sw)
            out[key + '_pts'] = (J0, J1, F2, F2 + v3w)
        return out

    def skin(c, Ms):
        V = np.zeros_like(c.V0); W = c.W
        for i, b in enumerate(BONES):
            w = W[:, i]
            if not w.any(): continue
            Mb = Ms[b]; V += w[:, None] * (c.V0 @ Mb[:3, :3].T + Mb[:3, 3])
        return V

    def skin_p(c, Ms):
        V = np.zeros_like(c.V0p)
        for i, b in enumerate(BONES):
            w = c.Wp[:, i]
            if not w.any(): continue
            Mb = Ms[b]; V += w[:, None] * (c.V0p @ Mb[:3, :3].T + Mb[:3, 3])
        return V

    def tail_path(c, P, n=10):
        A = c.A; base = c.rest['tail_head']; tl = P.get('tail', {}); L = 0.98 * A[2] * c.prof.get('queue_len', 1.0); seg = L / (n - 1)
        amp_x, amp_y, ph, lift = tl.get('ax', 0.0), tl.get('ay', 0.0), tl.get('ph', 0.0), tl.get('lift', 0.0)
        pts = [base.copy()]; ax = 0.0; ay = 0.0
        for k in range(n - 1):
            u = k / (n - 2)
            ax += math.radians(amp_x) * math.sin(ph - 1.1 * u * 3.0) * (0.3 + u) / (n - 1) * 3.0
            ay += math.radians(amp_y) * math.sin(ph - 1.1 * u * 3.0 + 1.0) * (0.3 + u) / (n - 1) * 3.0
            ay += math.radians(lift) / (n - 1) * (1.0 if k < 3 else 0.2)
            # direction : basculement fore-aft (ay) autour de l'axe x, latéral (ax) autour de l'axe y
            dd = np.array([0.0, -0.10, -1.0]); dd = Rx4(math.degrees(ay))[:3, :3] @ dd; dd = Rz4(math.degrees(ax))[:3, :3] @ dd; dd = nrm(dd)
            pts.append(pts[-1] + dd * seg)
        return np.array(pts)

    def tail_mesh(c, P):
        n = 10; A = c.A
        rad = np.array([0.036, 0.031, 0.027, 0.023, 0.020, 0.018, 0.024, 0.052, 0.060, 0.036]) * A[0]
        pts = c.tail_path(P, n); rest_pts = c.tail_path({}, n)
        V, F = loft_path(pts, rad, rad * 0.9, sides=8, up=(1, 0, 0), caps=(0.0, 0.02), sub=2); Vr, _ = loft_path(rest_pts, rad, rad * 0.9, sides=8, up=(1, 0, 0), caps=(0.0, 0.02), sub=2)
        return V, F, Vr / A

    def pose(c, P):
        """Applique la pose P (voir les fonctions pose_* ci-dessous) : met à jour tous les objets."""
        pr = c.prof
        if 'queue_ax' in pr:    # variations de gabarit : port de queue et d'oreilles
            P = dict(P); tl = dict(P.get('tail', {})); tl['ax'] = tl.get('ax', 0) + pr['queue_ax']; tl['lift'] = tl.get('lift', 0) + pr['queue_lift']; P['tail'] = tl
            ea = dict(P.get('ears', {}))
            for q, nm in enumerate(('ear_g', 'ear_d')):
                if nm in ea: e_ = ea[nm]; ea[nm] = (e_[0] + pr.get('oreilles_pitch', 0), e_[1], e_[2] + pr['oreilles'][q])
            P['ears'] = ea
        yw = pr.get('yaw', 0.0)
        if yw and 'bones' in P:                                  # v6 : torsion / souplesse du cou et de la tête dans TOUTES les poses (port de tête propre à chaque bête)
            P = dict(P); bn = dict(P['bones'])
            for nm_, k_ in (('neck', 1.0), ('head', 0.5)):
                if nm_ in bn: b_ = bn[nm_]; bn[nm_] = (b_[0], b_[1], b_[2] + k_ * yw)
                else: bn[nm_] = (0, 0, k_ * yw)
            P['bones'] = bn
        M = c.bone_mats(P); L = c.legs(P, M); Ms = {b: (M[b] if b in M else L[b]) for b in BONES}
        c._setco(c.obj['union'], c.skin(Ms))
        if 'poil_cartes' in c.obj: c._setco(c.obj['poil_cartes'], c.skin_p(Ms))
        jaw = P.get('jaw', (0, 0, 0)); Mj = M['head'] @ about(c.rest['jaw_piv'], euler4((-jaw[0], 0, jaw[1])))
        for p in c.rigparts:
            ob = c.obj[p.name]; r = p.rigid
            if r == 'jaw': Mt = Mj
            elif r in ('ear_g', 'ear_d'): Mt = M['head'] @ about(c.rest['ear_piv'][r], euler4(P.get('ears', {}).get(r, (0, 0, 0))))
            elif r == 'head': Mt = M['head']
            else: Mt = M[r]
            c._setco(ob, apply4(Mt, p.V))
        # queue
        if c.tail_ob is not None:
            me = c.tail_ob.data; bpy.data.objects.remove(c.tail_ob); bpy.data.meshes.remove(me)
        V, F, Vr = c.tail_mesh(P); c.tail_ob = c._mk('queue', apply4(M['pelvis'], V), F, 'robe', rest_v=Vr)
        c.clear_extras(); c.state = dict(M=M, L=L, Mj=Mj)
        for ex in P.get('extras', []): ex(c, M, L, Mj)
        c.set_look(c._look)
        return c.state

    _look = 'W'


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Studio : caméra EXACTE du jeu, soleil du jeu, sol récepteur d'ombre ; rendu des calques
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
DIR_VEC_SCREEN = DIR_VEC


class Studio:
    def __init__(st, ech=ECH_RENDU, cell=CELL, anc=ANCRE, samples=24, threads=2, ss=1):
        bpy.ops.wm.read_factory_settings(use_empty=True); _MAT.clear()
        sc = bpy.context.scene; st.sc = sc; st.ech = ech; st.ss = ss
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 3
        c.glossy_bounces = 2; c.transmission_bounces = 0; c.volume_bounces = 0; c.transparent_max_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.sample_clamp_indirect = 8.0
        sc.render.use_persistent_data = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
        sc.render.film_transparent = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.filter_size = 1.1
        f = ech / 6.0; W, H = int(round(cell[0] * f)), int(round(cell[1] * f)); ax, ay = anc[0] * f, anc[1] * f
        st.W, st.H, st.ax, st.ay = W, H, ax, ay
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W * ss, H * ss, 100
        ppc = PPC_BASE * ech * ss; cam = GAB.camera((1, 1), ppc, 5.0); st.ppm4 = cam['px_par_m'] / ss; st.ppm_v4 = GAB.PX_PAR_M_V_JEU * PPC_BASE * ech / GAB.TW; st.k = ech / ECH; st.ppm = st.ppm4 / st.k; st.ppm_v = st.ppm_v4 / st.k
        cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / st.ppm4; cd.clip_start = 1; cd.clip_end = 400
        co = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(co); sc.camera = co; st.cam = co
        co.rotation_euler = tuple(math.radians(x) for x in cam['rotation_deg']); co.location = tuple(cam['location'])
        cd.shift_x = -(ax - W / 2) / max(W, H); cd.shift_y = (H / 2 - ay) / max(W, H)
        bpy.context.view_layer.update(); px = st.project4((0, 0, 0))
        if abs(px[1] - ay) > 1.0: cd.shift_y = -cd.shift_y; bpy.context.view_layer.update(); px = st.project4((0, 0, 0))
        assert abs(px[0] - ax) < 1.0 and abs(px[1] - ay) < 1.0, ('ancre', px, (ax, ay))
        sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 4.9; sd.angle = math.radians(5.0); sd.color = (1.0, 0.96, 0.9)
        so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = Vector((0.80, 0.35, -0.70)).normalized().to_track_quat('-Z', 'Y').to_euler(); st.sun = so
        fd = bpy.data.lights.new('remplissage', 'SUN'); fd.energy = 0.9; fd.angle = math.radians(25.0); fd.color = (0.78, 0.86, 1.0); fd.use_shadow = False
        fo = bpy.data.objects.new('remplissage', fd); sc.collection.objects.link(fo); fo.rotation_euler = Vector((-0.80, -0.35, -0.40)).normalized().to_track_quat('-Z', 'Y').to_euler()
        wd = bpy.data.worlds.new('ciel'); wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.60, 0.68, 0.82, 1); bg.inputs['Strength'].default_value = 0.95; sc.world = wd; st.world = wd
        bpy.ops.mesh.primitive_plane_add(size=14); g = bpy.context.active_object; g.name = 'sol'
        gm = bpy.data.materials.new('sol'); gm.use_nodes = True; b = _principled(gm); b.inputs['Base Color'].default_value = (0.30, 0.26, 0.20, 1); b.inputs['Roughness'].default_value = 1.0; g.data.materials.append(gm)
        g.visible_camera = False; st.ground = g
        st.actors = []

    def project4(st, p):
        from bpy_extras.object_utils import world_to_camera_view
        v = world_to_camera_view(st.sc, st.cam, Vector(p)); return v.x * st.W, (1 - v.y) * st.H

    def project(st, p):
        """Position écran en px @2x (coordonnées de l'index) : le rendu natif @4x est divisé par st.k."""
        x, y = st.project4(p); return x / st.k, y / st.k

    def set_dir(st, root, name, extra_yaw=0.0):
        x, y = DIR_VEC[name]; phi = math.degrees(math.atan2(y, x)); root.rotation_euler = (0, 0, math.radians(phi - 90 + extra_yaw))

    def _render_exr(st, path):
        st.sc.render.filepath = path; bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path, check_existing=False); img.colorspace_settings.name = 'Non-Color'
        w, h = img.size; arr = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(arr); bpy.data.images.remove(img)
        return arr.reshape(h, w, 4)[::-1].copy()

    def layers(st, cows, tmp, samples=None, shadow=True, ssamples=8, holdout=(), passes=('W',)):
        """Rend les calques de la scène (cows = liste de Cow déjà posées et orientées) : robe blanche W, robe noire B, coordonnées de repos POS, ombre SH (demi-résolution).
        Renvoie dict(W, B, POS, SH) en float32 (H, W, 4) / (H, W, 3) / (h, w)."""
        sc = st.sc; os.makedirs(tmp, exist_ok=True); out = {}
        if samples: sc.cycles.samples = samples
        allobs = [o for c in cows for o in c.objects()]
        sc.render.resolution_percentage = 100; st.ground.visible_camera = False; st.ground.is_shadow_catcher = False
        for o in holdout: o.is_holdout = True        # objets « trous » : cachent ce qui est derrière sans apparaître (alpha correct sur les bords)
        for mode, key in (('W', 'W'), ('B', 'B')):
            if key not in passes: continue
            for c in cows: c._look = mode; c.set_look(mode)
            for o in allobs: o.visible_camera = True
            sc.cycles.use_denoising = True
            out[key] = st._render_exr(os.path.join(tmp, 'l_%s.exr' % key))
        # coordonnées de repos : émission pure, sans lumière ni débruitage
        s0 = sc.cycles.samples
        if 'POS' in passes:
            for c in cows: c._look = 'pos'; c.set_look('pos')
            sc.cycles.use_denoising = False; sc.cycles.samples = 6; fs = sc.render.filter_size; sc.render.filter_size = 0.8
            out['POS'] = st._render_exr(os.path.join(tmp, 'l_pos.exr')); sc.cycles.samples = s0; sc.render.filter_size = fs; sc.cycles.use_denoising = True
        for c in cows: c._look = 'W'; c.set_look('W')
        for o in holdout: o.is_holdout = False
        if shadow:
            for c_ in cows:
                for m_ in getattr(c_, 'poils', []): m_.show_render = False       # l'ombre ne dépend pas du poil
            for o in allobs: o.visible_camera = False
            st.ground.visible_camera = True; st.ground.is_shadow_catcher = True; sc.render.resolution_percentage = 50; sc.cycles.samples = ssamples; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
            out['SH'] = st._render_exr(os.path.join(tmp, 'l_sh.exr'))[..., 3]
            sc.render.resolution_percentage = 100; sc.cycles.samples = s0; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; st.ground.visible_camera = False; st.ground.is_shadow_catcher = False
            for o in allobs: o.visible_camera = True
            for c_ in cows:
                for m_ in getattr(c_, 'poils', []): m_.show_render = True
        return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Robes : patrons 3D (bruit fractal seuillé + règles anatomiques), évalués par pixel sur les coordonnées de repos
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def _hash3(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177; h = (h ^ (h >> 16)) & 0xFFFFFFFF
    return h.astype(np.float64) / 4294967295.0


def vnoise(p, seed=0):
    """Bruit de valeur 3D lissé, p (N,3) -> (N,) dans [0,1]."""
    i = np.floor(p).astype(np.int64); f = p - i; u = f * f * (3 - 2 * f); r = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r += w * _hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return r


def fbm(p, seed=0, octaves=3, lac=2.1, gain=0.5):
    a = 1.0; tot = 0.0; r = np.zeros(len(p)); q = p.copy()
    for o in range(octaves):
        r += a * vnoise(q + 17.3 * o, seed + 31 * o); tot += a; a *= gain; q = q * lac
    return r / tot


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)


NOIR = np.array([0.040, 0.036, 0.034]); BLANC = np.array([0.72, 0.70, 0.65]); ROUGE = np.array([0.30, 0.115, 0.065]); ROUGE_F = np.array([0.15, 0.050, 0.030]); ROUAN_B = np.array([0.30, 0.075, 0.032])
BRUN = np.array([0.105, 0.050, 0.028]); GRIS_BRUN = np.array([0.15, 0.165, 0.19]); FAUVE = np.array([0.46, 0.27, 0.12]); ACAJOU = np.array([0.20, 0.060, 0.032]); CREME = np.array([0.62, 0.50, 0.34]); ORANGE = np.array([0.46, 0.19, 0.075]); SALERS = np.array([0.185, 0.052, 0.026])
NOIR_B = np.array([0.075, 0.062, 0.050]); NOIR_G = np.array([0.050, 0.052, 0.058]); NOIR_P = np.array([0.022, 0.020, 0.020]); BAI = np.array([0.20, 0.085, 0.050]); ROSE = np.array([0.62, 0.38, 0.35])
SABOT = np.array([0.030, 0.026, 0.024]); MUFLE_N = np.array([0.032, 0.024, 0.022]); BOUE = np.array([0.20, 0.145, 0.09])

# id, libellé, base (couleur des plaques), couverture (0..1), échelle (taches/m), graine, jambes blanches, ventre blanc, tête ('noire'|'liste'|'blanche'|'rouge_liste'), queue blanche, selle, boue
ROBES_VEAU = ['r01', 'r02', 'r03', 'r04', 'r05', 'r06', 'r07', 'r08', 'r09', 'r10', 'r11', 'r12']       # v41 : le veau et la paire ont les 12 robes (une entrée par robe)
ROBES = [
    dict(id='r01', gab='g2', label='Holstein classique noire et blanche', base=NOIR, cov=0.50, sc=1.5, seed=3, jambes=1.0, ventre=0.8, tete='liste', queue=1.0, selle=0.0, boue=0.15),
    dict(id='r02', gab='g4', label='Brun et blanc (chocolat, liste en tête)', base=BRUN, cov=0.62, sc=1.3, seed=11, jambes=1.0, ventre=0.9, tete='liste', queue=1.0, selle=0.0, boue=0.2),
    dict(id='r03', gab='g1', label='Gris ardoise uniforme (bleue grise), mufle clair', base=GRIS_BRUN, cov=1.5, sc=1.7, seed=23, jambes=0.0, ventre=0.0, tete='noire', queue=0.0, selle=0.0, boue=0.1, mufle_clair=True),
    dict(id='r04', gab='g3', label='Holstein noire à grandes taches blanches', base=NOIR_B, cov=0.62, sc=0.85, seed=41, jambes=1.0, ventre=0.7, tete='liste', queue=1.0, selle=0.0, boue=0.25),
    dict(id='r05', gab='g4', label='Rouan rouge (poils blancs et roux mêlés)', base=ROUGE, cov=0.5, sc=1.4, seed=57, jambes=0.5, ventre=0.7, tete='noire', queue=0.6, selle=0.0, boue=0.1, rouan=True),
    dict(id='r06', gab='g2', label='Holstein blanche à croupe noire', base=NOIR, cov=0.58, sc=1.4, seed=63, jambes=1.0, ventre=0.9, tete='noire', queue=1.0, selle=1.0, boue=0.15),
    dict(id='r07', gab='g1', label='Jersey fauve clair uniforme (tête blanche en liste)', base=FAUVE, cov=1.5, sc=1.2, seed=77, jambes=0.0, ventre=0.0, tete='liste', queue=0.0, selle=0.0, boue=0.2, mufle_noir=True),
    dict(id='r08', gab='g3', label='Holstein presque noire', base=NOIR_P, cov=0.90, sc=1.2, seed=89, jambes=1.0, ventre=0.9, tete='noire', queue=1.0, selle=0.0, boue=0.2),
    dict(id='r09', gab='g3', label='Pie rouge acajou (tête rousse)', base=ACAJOU, cov=0.86, sc=1.3, seed=99, jambes=1.0, ventre=0.8, tete='rouge_liste', queue=1.0, selle=0.0, boue=0.1),
    dict(id='r10', gab='g1', label='Blonde crème (charolaise), mufle rose', base=CREME, cov=1.5, sc=1.8, seed=101, jambes=0.0, ventre=0.0, tete='noire', queue=0.0, selle=0.0, boue=0.1, mufle_clair=True),
    dict(id='r11', gab='g4', label='Montbéliarde blanche à larges taches orangées, tête blanche', base=ORANGE, cov=0.30, sc=0.9, seed=117, jambes=1.0, ventre=1.0, tete='montbeliarde', queue=1.0, selle=0.0, boue=0.2),
    dict(id='r12', gab='g2', label='Salers châtaigne uniforme', base=SALERS, cov=1.5, sc=1.0, seed=127, jambes=0.0, ventre=0.0, tete='noire', queue=0.0, selle=0.0, boue=0.25),
]


def albedo_robe(R, X, Y, Z, force=None, ret_p=False):
    """Albédo (N,3) linéaire d'une robe aux points de repos (X, Y, Z) (repère adulte). Toutes les règles anatomiques sont ici."""
    N = len(X); p = np.column_stack([X, Y, Z]); sd = R['seed']
    f = fbm(p * R['sc'] + sd * 3.1, sd, 3); thr = 0.5 - (R['cov'] - 0.5) * 0.46
    fine = vnoise(p * 22.0, sd + 5); frange = vnoise(p * 14.0, sd + 8)                    # bord de plaque légèrement effiloché (poil)
    rw = R.get('ramp', 0.11)         # rampe LARGE (interpolée proprement par les sommets) ; le shader la raidit ensuite pixel par pixel : bord net, indépendant du maillage
    plaque = sstep(thr - rw, thr + rw, f + (frange - 0.5) * 0.07 + (fine - 0.5) * 0.012)
    if R.get('rouan'):               # rouan : poils blancs et colorés mélangés (fin moucheté) sur un fond plus coloré vers l'avant
        gr = 0.5 * vnoise(p * 70.0, sd + 41) + 0.5 * vnoise(p * 150.0, sd + 43); loc = sstep(0.25, 0.75, f)
        plaque = sstep(0.5 - rw, 0.5 + rw, gr + (loc - 0.5) * 0.35)
    if R['selle'] > 0:                                                                    # bande blanche autour du flanc (selle)
        band = sstep(0.12, 0.02, np.abs(Y - 0.05) - 0.1 + 0.12 * (fbm(p * 2.0, sd + 9, 2) - 0.5)); plaque = plaque * (1 - band * R['selle'])
    wob = fbm(p * 3.0, sd + 13, 2)
    # pattes blanches, jusqu'au genou/jarret selon le patron
    hauteur_blanc = 0.62 + 0.18 * (wob - 0.5)
    pattes = sstep(hauteur_blanc + 0.04, hauteur_blanc - 0.05, Z) * (np.abs(X) > 0.0)
    plaque = plaque * (1 - pattes * R['jambes'])
    # dessous blanc (ventre, pis)
    vent = sstep(0.84 + 0.10 * (wob - 0.5), 0.60, Z) * sstep(-1.0, -0.2, Y + 0.0) * (Y < 0.55)
    plaque = plaque * (1 - vent * R['ventre'])
    # queue : tout le toupillon blanc, partie haute selon la robe
    queue = (np.abs(X) < 0.07) & (Y < -0.90) & (Z < 1.18); touffe = sstep(0.62, 0.52, Z) * queue
    plaque = np.where(queue, np.where(Z < 0.62, 1 - R['queue'] * 1.0 * 0 + (1 - touffe), plaque), plaque) if False else plaque * (1 - touffe * R['queue'])
    # tête
    tete = (Y > 0.99) & (Z < 1.42) & (np.abs(X) < 0.16); cote = np.abs(X)
    ligne_axe = sstep(0.050 + 0.02 * (wob - 0.5), 0.030, cote) * (Y > 1.04)
    oeil = sstep(0.075, 0.035, np.sqrt((cote - 0.098) ** 2 + (Y - 1.145) ** 2 + (Z - 1.255) ** 2))
    oreille = (np.abs(X) > 0.085) & (Y > 0.80) & (Y < 1.20) & (Z > 1.18)
    mode = R['tete']
    if mode in ('liste', 'rouge_liste'): ptete = np.clip(1 - ligne_axe, 0, 1) * (0.92 + 0.0 * f)
    elif mode == 'noire': ptete = np.ones(N) * 0.97
    elif mode == 'blanche': ptete = np.clip(oeil * 0.85 + 0.0, 0, 1)
    else: ptete = np.clip(oeil * 0.9 + 0.12 * sstep(0.5, 0.7, fbm(p * 7.0, sd + 21, 2)), 0, 1)   # montbéliarde : tête blanche, quelques mouchetures, tour des yeux coloré
    plaque = np.where(tete, ptete, plaque)
    # oreilles : couleur de la robe d'un seul tenant (aucune couture blanche entre le crâne et l'oreille) ; blanches seulement pour les robes très claires
    oreille_plein = 0.97 if mode in ('liste', 'noire', 'rouge_liste', 'blanche', 'montbeliarde') else 0.9
    ent = sstep(0.080, 0.095, np.abs(X)); plaque = np.where(oreille, plaque * (1 - ent) + oreille_plein * ent, plaque)
    plaque = np.clip(plaque, 0, 1)
    if force is not None: plaque = np.full(N, float(force))
    p_out = plaque.copy()
    base = R['base']; blanc = BLANC * (0.98 + 0.03 * vnoise(p * 20, sd + 2))[:, None]
    pq = plaque
    if R.get('rouan'):               # vrai rouan : mélange fin et uniforme de poils blancs et roux (teinte intermédiaire quasi constante), plus coloré à la tête et au cou, plus clair aux pattes et au ventre
        kk = ROUAN['m'] + 0.10 * (f - 0.5) * 2.0 + ROUAN['a'] * (vnoise(p * ROUAN['s'], sd + 31) - 0.5) + 0.08 * (vnoise(p * 90.0, sd + 37) - 0.5) + 0.30 * sstep(0.95, 1.2, Y) + 0.12 * sstep(0.2, 0.6, Y) - 0.30 * sstep(0.62, 0.36, Z) - 0.15 * sstep(0.9, 0.7, Z)
        pq = np.clip(kk, 0.30, 1.0)
    alb = blanc * (1 - pq[:, None]) + base[None, :] * pq[:, None] * (0.94 + 0.12 * fine[:, None])
    # roux léger au bord des plaques noires (poil décoloré)
    if base[0] < 0.1:
        bord = sstep(0.0, 0.05, np.abs(f - thr)) ; alb = alb + (1 - bord)[:, None] * plaque[:, None] * np.array([0.03, 0.014, 0.004]) * 0.5
    # mufle, pis, trayons, sabots, boue
    mufle = (Y > 1.355) & (Z < 1.05)
    mclair = (mode in ('blanche', 'montbeliarde')) or (plaque < 0.5)
    mcol = np.where((plaque[:, None] > 0.5), MUFLE_N[None, :], ROSE[None, :])
    if R.get('mufle_clair'): mcol = np.broadcast_to(ROSE[None, :] * 0.95, mcol.shape)
    if R.get('mufle_noir'): mcol = np.broadcast_to(MUFLE_N[None, :], mcol.shape)
    alb = np.where(mufle[:, None], mcol * (0.9 + 0.2 * vnoise(p * 80, sd + 3))[:, None], alb)
    pis = (Z < 0.80) & (Y < -0.18) & (Y > -0.92) & (np.abs(X) < 0.28) & (Z > 0.40)
    alb = np.where(pis[:, None], alb * 0.35 + ROSE[None, :] * 0.65 * (0.85 + 0.3 * vnoise(p * 40, sd + 4))[:, None], alb)
    tray = (Z < 0.60) & (Z > 0.42) & (np.abs(X) < 0.13) & (Y < -0.45) & (Y > -0.75)
    alb = np.where(tray[:, None], ROSE[None, :] * 0.8, alb)
    pat = (np.abs(Z) < 0.105) & (np.abs(X) > 0.10)
    alb = np.where(pat[:, None], SABOT[None, :] * (0.9 + 0.2 * fine[:, None]), alb)
    # boue sur les pattes et le bas du corps
    k = R['boue'] * sstep(0.55, 0.05, Z) * (0.35 + 0.65 * fbm(p * 9.0, sd + 31, 3)) ; alb = alb * (1 - k[:, None] * 0.75) + BOUE[None, :] * (k[:, None] * 0.75)
    # grain de poil
    alb = alb * (0.97 + 0.06 * vnoise(p * 40.0, sd + 6))[:, None]
    alb = np.clip(alb, 0.012, 0.88)
    return (alb, p_out) if ret_p else alb


def lisser_sommets(val, F, iters=2, f=0.5):
    """Lissage de Laplace d'un attribut par sommet (N, k) sur le maillage : fond les bords de taches à l'échelle du maillage."""
    n = len(val); ea = []; eb = []
    for p in F:
        m = len(p)
        for i in range(m): ea.append(p[i]); eb.append(p[(i + 1) % m])
    ea = np.array(ea); eb = np.array(eb); ia = np.concatenate([ea, eb]); ib = np.concatenate([eb, ea]); deg = np.bincount(ia, minlength=n).astype(np.float64)
    for _ in range(iters):
        acc = np.zeros_like(val, dtype=np.float64); np.add.at(acc, ia, val[ib]); mean = acc / np.maximum(deg, 1)[:, None]
        val = np.where((deg > 0)[:, None], val * (1 - f) + mean * f, val)
    return val


def albedo_sommets(R, rv, F, name=''):
    """Attributs par sommet d'une pièce « robe » : D (couleur où la plaque est pleine), L (couleur où la plaque est vide), p (champ de plaque 0..1, rampe large : le shader le raidit),
    et (rugosité, reflet, sheen) selon la région (mufle humide, sabots luisants, pis, poil)."""
    X, Y, Z = rv[:, 0].astype(float), rv[:, 1].astype(float), rv[:, 2].astype(float)
    _, pl = albedo_robe(R, X, Y, Z, ret_p=True)
    D = albedo_robe(R, X, Y, Z, force=1.0); L = albedo_robe(R, X, Y, Z, force=0.0)
    n = len(X); mat = np.zeros((n, 3)); mat[:, 0] = 0.82; mat[:, 1] = 0.06; mat[:, 2] = 0.26
    # variation de teinte par zone : plaques de pelage plus claires/foncées, dos plus sombre, flancs/ventre plus clairs, jarrets et chanfrein plus sombres
    pp = np.column_stack([X, Y, Z]); sdr = R['seed']
    n1 = vnoise(pp * 4.0 + sdr * 1.7, sdr + 61) - 0.5; n2 = vnoise(pp * 9.0 + sdr * 2.3, sdr + 67) - 0.5
    val = 1.0 + ZT['n1'] * n1 + ZT['n2'] * n2 - 0.07 * sstep(1.28, 1.48, Z) + 0.06 * sstep(1.0, 0.7, Z) - 0.05 * sstep(0.40, 0.10, Z) * (np.abs(X) > 0.0)
    teinte = np.column_stack([1.0 + ZT['t'] * n1, np.ones(len(X)), 1.0 - ZT['t'] * n1])
    zt = (val[:, None] * teinte)
    D = D * zt; L = L * np.clip(0.5 + 0.5 * zt, 0.9, 1.1)
    # v7 : creux orbitaire (peau plus sombre autour de l'oeil) et bord de paupière
    for sd_ in (1, -1):
        de = np.sqrt((X - sd_ * 0.128) ** 2 + (Y - 1.150) ** 2 + ((Z - 1.262) * 1.15) ** 2); ke = (0.30 * np.exp(-(de / 0.058) ** 2))[:, None]
        D = D * (1 - ke); L = L * (1 - ke)
    sss = np.full(len(X), 0.06)
    if name.startswith('oreille'): sss[:] = 0.40
    sss[(Y > 1.355) & (Z < 1.05)] = 0.30
    coat = np.full(len(X), 0.0); coat[(Y > 1.36) & (Z < 1.03)] = 0.40; coat[(np.abs(Z) < 0.10) & (np.abs(X) > 0.10)] = 0.35      # mufle humide, sabots luisants
    sss[(Z < 0.80) & (Y < -0.18) & (Y > -0.92) & (np.abs(X) < 0.28) & (Z > 0.40)] = 0.30
    mufle = (Y > 1.355) & (Z < 1.05); mat[mufle] = (0.34, 0.50, 0.0)
    sabot = (np.abs(Z) < 0.10) & (np.abs(X) > 0.10); mat[sabot] = (0.30, 0.60, 0.0)
    pis = (Z < 0.80) & (Y < -0.18) & (Y > -0.92) & (np.abs(X) < 0.28) & (Z > 0.40); mat[pis] = (0.50, 0.35, 0.10)
    if len(F) > 5000: mat = lisser_sommets(mat, F, iters=1, f=0.5); pl = lisser_sommets(pl[:, None], F, iters=1, f=0.35)[:, 0]
    sc_ = np.column_stack([sss, coat, sss])
    if len(F) > 5000: sc_ = lisser_sommets(sc_, F, iters=1, f=0.5)
    return D, L, pl, mat, sc_


def srgb_enc(x):
    x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def tone(rgb, gam=0.93, contraste=1.10, sat=1.12):
    """Léger éclaircissement + contraste + saturation (v1 était plus sombre que les aplats vectoriels du jeu)."""
    g = np.power(np.clip(rgb, 0, 1), gam); lum = (g * np.array([0.30, 0.59, 0.11])).sum(-1, keepdims=True); g = lum + (g - lum) * sat
    return np.clip((g - 0.46) * contraste + 0.47, 0, 1)


def _reparer_bords(idx, P, aa, shape, seuil=0.09):
    """Aux contours entre deux surfaces (tête devant le cou, patte devant le flanc) la coordonnée de repos lissée par l'anticrénelage est une moyenne sans sens : le motif de robe y donne des liserés blancs.
    On repère ces pixels (saut de position > `seuil` m par rapport à un voisin) et on leur donne la position du voisin « sain » le plus proche en position."""
    H_, W_ = shape; img = np.full((H_ + 2, W_ + 2, 3), np.nan, np.float32); img[idx[0] + 1, idx[1] + 1] = P
    c = img[1:-1, 1:-1]; sh = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)]
    nb = [img[1 + dy:H_ + 1 + dy, 1 + dx:W_ + 1 + dx] for dy, dx in sh]
    D = np.zeros((H_, W_), np.float32)
    for q in nb:
        d = np.linalg.norm(q - c, axis=2); d = np.where(np.isnan(d), 0, d); D = np.maximum(D, d)
    Dp = np.full((H_ + 2, W_ + 2), 9.0, np.float32); Dp[1:-1, 1:-1] = np.where(np.isnan(c[..., 0]), 9.0, D)
    mauvais = D > seuil; mauvais &= ~np.isnan(c[..., 0])
    if not mauvais.any(): return P
    best = np.full((H_, W_), 1e9, np.float32); out = c.copy()
    for (dy, dx), q in zip(sh, nb):
        Dq = Dp[1 + dy:H_ + 1 + dy, 1 + dx:W_ + 1 + dx]; ok = mauvais & (Dq <= seuil) & ~np.isnan(q[..., 0])
        dist = np.where(ok, np.linalg.norm(q - c, axis=2), 1e9); better = dist < best
        out = np.where(better[..., None], q, out); best = np.where(better, dist, best)
    return out[idx[0], idx[1]]


DEBRUIT = dict(actif=True, base=True, r=4, ss=2.2, sr=0.045, passes=1, seuil=0.10)      # v61 : débruitage bilatéral des aplats (zones à faible gradient), sans toucher aux contours ni aux détails (oeil, narines, paupières)


def debruite(img, alpha, cfg=None):
    """Filtre bilatéral numpy (sRGB 0..1, alpha 0..1) : lisse le grain/bruit de pelage dans les zones peu contrastées ; les arêtes fortes (iris, narines, bords de taches, contour) ont un poids ~0 donc restent nettes.
    Seuls les voisins pleinement opaques comptent (pas de bavure sur le contour). La correction n'est appliquée que là où le gradient local est faible (masque `seuil`)."""
    cfg = cfg or DEBRUIT
    if not cfg.get('actif', True): return img
    H, W_ = alpha.shape; r = cfg['r']; ss = cfg['ss']; sr = cfg['sr']; out = img.astype(np.float32)
    op = (alpha > 0.985).astype(np.float32)
    for _ in range(cfg['passes']):
        lum = out @ np.array([0.3, 0.59, 0.11], np.float32)
        num = np.zeros_like(out); den = np.zeros((H, W_), np.float32)
        pad = lambda a: np.pad(a, ((r, r), (r, r)) + ((0, 0),) * (a.ndim - 2), mode='edge')
        P = pad(out); PL = pad(lum); PO = pad(op)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if d2 > r * r: continue
                nb = P[r + dy:r + dy + H, r + dx:r + dx + W_]; nl = PL[r + dy:r + dy + H, r + dx:r + dx + W_]; no = PO[r + dy:r + dy + H, r + dx:r + dx + W_]
                w = np.exp(-d2 / (2 * ss * ss)) * np.exp(-((nl - lum) ** 2) / (2 * sr * sr)) * no
                num += nb * w[..., None]; den += w
        sm = num / np.maximum(den, 1e-6)[..., None]
        # masque : seulement dans les zones douces (gradient de luminance lissé faible) et opaques
        gy, gx = np.gradient(lum); g = np.hypot(gx, gy)
        gp = np.pad(g, 2, mode='edge'); gm = np.zeros_like(g)
        for dy in range(-2, 3):
            for dx in range(-2, 3): gm = np.maximum(gm, gp[2 + dy:2 + dy + H, 2 + dx:2 + dx + W_])
        k = np.clip(1.0 - (gm / cfg['seuil']), 0, 1) * op
        out = out * (1 - k[..., None]) + sm * k[..., None]
    return out


def compose(L, R=None, cow_lo=None, cow_hi=None, fixe_alb=None):
    """v4 : rendu direct (calque W = rendu complet, linéaire prémultiplié) -> sRGB droit + retouche de ton ; l'éventuel calque 'WH' (acteur humain rendu à part) est ajouté."""
    W_ = L['W']; a = W_[..., 3]; out = np.zeros(W_.shape, np.float32); m = a > 0.004
    out[m, :3] = tone(srgb_enc(W_[m][:, :3] / np.maximum(a[m][:, None], 1e-4))); out[..., 3] = a
    out[..., :3] = debruite(out[..., :3], a)
    if 'WH' in L:       # acteur humain à matériaux fixes, rendu à part (la bête était « trou » à sa place et inversement : les deux alphas sont disjoints, somme exacte)
        h = compose_fixe(dict(W=L['WH'])).astype(np.float32) / 255.0; ah = h[..., 3:4]; ac = out[..., 3:4]; tot = ac + ah
        out = np.concatenate([(out[..., :3] * ac + h[..., :3] * ah) / np.maximum(tot, 1e-4), np.minimum(tot, 1.0)], axis=2)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def compose_fixe(L):
    """Acteur à matériaux fixes (humain) : le calque W suffit (premultiplié linéaire -> sRGB droit)."""
    W_ = L['W']; a = W_[..., 3]; out = np.zeros(W_.shape, np.float32); m = a > 0.004
    out[m, :3] = srgb_enc(W_[m][:, :3] / np.maximum(a[m][:, None], 1e-4)); out[..., 3] = a
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Accessoires dynamiques : foin, langue, griffe de traite (en repère bête, parentés à l'os voulu)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def ex_tube(nom, pts_local, r, kind, bone, rad_end=None, sub=3, sides=7):
    """Accessoire tubulaire fixé à l'os `bone` ('head'|'jaw'|'pelvis'|'chest'|'root'), chemin donné dans le repère de repos (non mis à l'échelle)."""
    def fn(c, M, L, Mj):
        Mt = Mj if bone == 'jaw' else M[bone]; A = c.A
        pts = np.asarray(pts_local, float) * A; n = len(pts)
        rr = np.linspace(r, rad_end if rad_end is not None else r, n) * A[0]
        V, F = loft_path(pts, rr, rr, sides=sides, up=(0, 0, 1) if True else (0, 1, 0), caps=(0.0, r * 1.2), sub=sub)
        c.add_extra(nom, apply4(Mt, V), F, kind)
    return fn


def ex_hay(seed, n=5, bone='jaw', base=(0, 1.40, 0.975), longueur=0.16):
    def fn(c, M, L, Mj):
        rnd = random.Random(seed); A = c.A; Mt = Mj if bone == 'jaw' else M[bone]
        for k in range(n):
            x0 = (rnd.random() - 0.5) * 0.09; a0 = np.array([x0, base[1] + rnd.random() * 0.02, base[2] - 0.0 + (rnd.random() - 0.5) * 0.02]) * A
            ln = longueur * (0.6 + 0.8 * rnd.random()) * A[2]; d = nrm(np.array([(rnd.random() - 0.5) * 0.7, 0.35 * rnd.random() + 0.1, -1.0])); pts = []
            for q in range(5):
                u = q / 4; pts.append(a0 + d * ln * u + np.array([0, 0.03 * math.sin(3 * u + k), -0.04 * u * u]) * A)
            pts = np.array(pts); rr = np.full(5, 0.0042 * A[0]); V, F = loft_path(pts, rr, rr, sides=5, up=(0, 1, 0), caps=(0.0, 0.003), sub=1)
            c.add_extra('foin', apply4(Mt, V), F, 'fixe_foin')
    return fn


def ex_langue(long=0.12, lateral=0.0, bone='jaw', vers_haut=0.0):
    def fn(c, M, L, Mj):
        A = c.A; Mt = Mj
        pts = np.array([(0, 1.33, 0.99), (0.5 * lateral, 1.40, 0.975 + 0.3 * vers_haut), (lateral, 1.46 + long * 0.6, 0.95 + vers_haut * 0.6), (lateral * 1.5, 1.46 + long, 0.935 + vers_haut)]) * A
        V, F = loft_path(pts, [0.030 * A[0]] * 2 + [0.028 * A[0], 0.020 * A[0]], [0.013 * A[0]] * 4, sides=8, up=(0, 0, 1), caps=(0.0, 0.014), sub=3)
        c.add_extra('langue', apply4(Mt, V), F, 'fixe_langue')
    return fn


def ex_bol(u, cote=1.0, bone='neck'):
    """Bol alimentaire de la rumination : renflement qui monte / descend le long du cou (côté gauche), u = 0 (poitrail) .. 1 (gorge)."""
    def fn(c, M, L, Mj):
        A = c.A; p0 = np.array([0.0, 0.40 + 0.55 * u, 1.24 + 0.085 * u]); ry = 0.075 - 0.02 * u; ctr = p0 + np.array([cote * (0.15 - 0.06 * u), 0.0, -0.05 - 0.04 * u])
        V, F = ellipsoid_mesh(ctr, (0.055, 0.085, 0.060), 7, 12); Vr = np.asarray(V, float) * A
        c.add_extra('bol', apply4(M['neck'], Vr), F, 'robe', rest_v=Vr / A)
    return fn


def ex_gouttes(k, n=4):
    """Gouttes d'eau qui perlent du museau (la vache boit) ; k = phase."""
    def fn(c, M, L, Mj):
        A = c.A; rnd = random.Random(7 + k)
        for q in range(n):
            u = ((k * 0.37 + q / n) % 1.0); x = (rnd.random() - 0.5) * 0.12; ctr = np.array([x, 1.46 - 0.02 * rnd.random(), 0.90 - 0.30 * u * u]) * A
            V, F = ellipsoid_mesh(ctr, (0.011, 0.011, 0.016), 5, 8); c.add_extra('goutte', apply4(M['head'], V), F, 'fixe_verre')
    return fn


def ex_griffe(c, M, L, Mj):
    """Faisceau de traite : 4 gobelets inox sur les trayons, griffe, 4 courts tuyaux, long tuyau de lait vers l'arrière."""
    A = c.A; Mp = M['pelvis']; cups = [(0.075, -0.52), (-0.075, -0.52), (0.07, -0.67), (-0.07, -0.67)]; claw = np.array([0.0, -0.595, 0.285])
    def add(nm, pts, r, kind, caps=(0.0, 0.0), sides=8, rad2=None, up=(0, 1, 0), sub=2):
        pts = np.asarray(pts, float) * A; rr = np.linspace(r, rad2 if rad2 is not None else r, len(pts)) * A[0]
        V, F = loft_path(pts, rr, rr, sides=sides, up=up, caps=caps, sub=sub); c.add_extra(nm, apply4(Mp, V), F, kind)
    for (x, y) in cups:
        add('gobelet', [(x, y, 0.575), (x, y, 0.50), (x, y, 0.44)], 0.030, 'fixe_inox', sides=10, rad2=0.026, sub=1)
        add('manchon', [(x, y, 0.585), (x, y, 0.565)], 0.034, 'fixe_noir', sides=10, sub=1)
        add('tuyau_court', [(x, y, 0.435), (x * 0.7, y * 0.5 + claw[1] * 0.5, 0.36), (x * 0.25, claw[1] + (y - claw[1]) * 0.15, claw[2] + 0.03)], 0.011, 'fixe_noir', sides=6)
    add('griffe', [claw + (0, 0, 0.03), claw + (0, 0, -0.03)], 0.050, 'fixe_verre', caps=(0.012, 0.012), sides=14, sub=1)
    add('tuyau_lait', [claw + (0, 0, -0.03), (0, -0.66, 0.20), (0, -0.95, 0.12), (0, -1.25, 0.05), (0, -1.50, 0.025)], 0.016, 'fixe_noir', sides=8, sub=3)
    add('tuyau_pulsation', [claw + (0.03, 0, 0.0), (0.12, -0.72, 0.24), (0.18, -1.05, 0.12), (0.20, -1.30, 0.05), (0.21, -1.45, 0.02)], 0.008, 'fixe_bleu', sides=6, sub=3)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Poses de la vache (unités « vache adulte », mises à l'échelle par la bête) ; chaque pose : f(i, n, ctx) -> P
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def rest_feet():
    out = {}
    for k, lg in LEGS.items():
        p = LEG_PTS['f' if lg['front'] else 'h'][3]; out[k] = [p[0] * lg['side'], p[1], p[2], 0.0]
    return out


def gait_foot(u, S, lift, duty, y0, flex_swing=(-34.0, 12.0)):
    """Phase u in [0,1[ : appui (u < duty) le pied recule de +S/2 à -S/2 par rapport à son point de repos y0, puis envol avec arc (progression quasi linéaire : aucun saut d'une frame à l'autre)."""
    if u < duty:
        k = u / duty; y = y0 + S / 2 - S * k
        flex = (flex_swing[1] * max(0.0, 1 - k / 0.2)) - 14.0 * sm((k - 0.8) / 0.2)       # talon qui se lève en fin d'appui
        z = 0.012 * sm((k - 0.85) / 0.15)
    else:
        k = (u - duty) / (1 - duty); e = 0.72 * k + 0.28 * sm(k); y = y0 - S / 2 + S * e; z = lift * (math.sin(math.pi * k) ** 0.6) + 0.012 * (1 - k); flex = flex_swing[0] * (1 - sm(k * 1.15)) + flex_swing[1] * sm(k)
    return y, z, flex


def pose_debout(i, n, ctx=None):
    ctx = ctx or {}; ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    P = dict(feet=rest_feet(), bones={}, scale={}, ears={})
    P['root'] = dict(t=(0.004 * s, 0, 0.003 * s), r=(0.3 * s, 0.6 * c_, 0))
    P['bones'] = dict(neck=(7 + 2.0 * s, 0, 4.0 + 1.5 * c_), head=(3 - 1.5 * s, 0, -2.5 - 1.5 * c_), chest=(0, 0, 1.2 + 0.8 * s))      # tête qui pend naturellement de l'encolure
    P['scale'] = dict(chest=1 + 0.014 * s, spine=1 + 0.016 * s)
    P['ears'] = dict(ear_g=(0, 0, -4 + 5 * s), ear_d=(0, 0, 4 - 3 * c_) if i % 2 == 0 else (0, 0, 4 - 14 * s))
    P['tail'] = dict(ax=14, ay=6, ph=2 * math.pi * ph, lift=0)
    P['jaw'] = (0, 0)
    return P


def pose_mange(i, n, ctx=None):
    """La tête plonge dans l'auge, prend le fourrage, remonte en mâchant (mâchoire bien ouverte), puis replonge : amplitude du museau ~ 0,5 m."""
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    d = [1.0, 0.55, 0.0, 0.55][i % 4]                         # 1 = museau dans l'auge, 0 = tête relevée
    P['bones'] = dict(neck=(-18 - 30 * d, 0, 1.5 * s), head=(2 - 6 * d, 0, 0), chest=(1.5 + 2.5 * d, 0, 0))
    P['root'] = dict(t=(0, 0.01 + 0.02 * d, -0.005 * d), r=(-1.5 - 2.0 * d, 0, 0))
    f = P['feet']; f['fl'][1] += 0.08; f['fr'][1] -= 0.04
    P['jaw'] = ([3.0, 13.0, 8.0, 15.0][i % 4], [0, 3, 6, -5][i % 4])
    P['ears'] = dict(ear_g=(0, 0, 8 + 8 * c_), ear_d=(0, 0, -6 + 8 * s))
    ex = [ex_hay(5 + i, 7, 'jaw', longueur=0.22)]
    if i % 4 in (1, 3): ex.append(ex_langue(0.10, 0.0))
    P['extras'] = ex; P['tail']['ax'] = 22; P['tail']['ph'] = 2 * math.pi * ph * 2
    return P


def pose_boit(i, n, ctx=None):
    """La vache boit : la tête plonge au ras de l'eau (mâchoire qui lape), remonte (gouttes, gorge qui avale), replonge ; 6 frames, grand débattement de la tête et du cou. Jamais de foin."""
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); k = i % 6
    r = [0.0, 0.12, 0.55, 1.0, 0.62, 0.15][k]                     # 0 = museau dans l'eau, 1 = tête relevée
    g = [0.15, 0.0, 0.45, 1.0, 0.7, 0.2][k]                       # gorge qui avale pendant la remontée
    P['bones'] = dict(neck=(-62 + 30 * r, 0, 0), head=(-6 + 8 * r, 0, 0), chest=(3.5 - 2.0 * r, 0, 0))
    P['scale'] = dict(chest=1 + 0.014 * s, spine=1 + 0.016 * s, neck=(1.0 + 0.22 * g, 1.0, 1.0 + 0.22 * g))
    P['root'] = dict(t=(0, 0.03 - 0.015 * r, -0.012), r=(-3.5 + 2.0 * r, 0, 0)); f = P['feet']; f['fl'][1] += 0.10; f['fr'][1] += 0.02; f['hl'][1] -= 0.04
    P['jaw'] = ([9.0, 3.0, 0.5, 2.0, 6.0, 10.0][k], 0); P['ears'] = dict(ear_g=(0, 0, 6 + 8 * r), ear_d=(0, 0, -6 - 8 * r + 4 * s))
    ex = [ex_gouttes(i, 6 if r > 0.4 else 2)]
    if k in (0, 5): ex.append(ex_langue(0.07 + 0.03 * (k == 5), 0.0))
    P['extras'] = ex; P['tail']['ax'] = 18; P['tail']['ph'] = 2 * math.pi * ph * 2
    return P


def pose_rumine(i, n, ctx=None):
    """Rumination : tête haute, mâchoire qui broie d'un côté puis de l'autre (grand débattement), léger hochement, bol qui remonte puis redescend le long du cou (déglutition)."""
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    k = i % 4
    P['bones'] = dict(neck=(1 + [5, 0, -3, 3][k], 0, 3 * [0, 1, -1, 0][k]), head=(8 + [3, -2, -5, 2][k], 0, 2 * [0, 1, -1, 0][k]), chest=(0, 0, 0))
    P['jaw'] = ([4.0, 12.0, 12.0, 3.0][k], [0.0, 10.0, -10.0, 0.0][k]); P['ears'] = dict(ear_g=(0, 0, -8 + 10 * s), ear_d=(0, 0, 8 - 10 * c_))
    P['extras'] = [ex_bol(0.50)] if k == 0 else ([ex_bol(0.18)] if k == 3 else [])
    return P


def pose_traite(i, n, ctx=None):
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    f = P['feet']; f['hl'][0] += 0.07; f['hr'][0] -= 0.07; f['hl'][1] -= 0.06; f['hr'][1] -= 0.06
    P['bones'] = dict(neck=(-4 + 1.5 * s, 0, 3), head=(0 - 1 * c_, 0, 2), chest=(0, 0, 0))
    P['jaw'] = ([3.0, 0.5][i % 2], [0, 3.5][i % 2]); P['tail']['lift'] = 38; P['tail']['ax'] = 10; P['ears'] = dict(ear_g=(0, 0, 8), ear_d=(0, 0, -8))
    P['extras'] = [ex_griffe]; return P


def pose_leche(i, n, ctx=None):
    """Se lèche le flanc : la tête balaie le flanc gauche, langue longue bien visible."""
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph); k = [0.0, 0.55, 1.0][i % 3]
    P['bones'] = dict(neck=(-14 + 6 * k, 0, 40 + 22 * k), head=(-10, 0, 14 + 18 * k), chest=(0, 0, 7), spine=(0, 0, 4))
    P['root'] = dict(t=(0, 0, 0), r=(0, 0, 0)); P['jaw'] = (9 * (0.5 + 0.5 * k), 0)
    P['tail'] = dict(ax=48, ay=24, ph=2 * math.pi * ph + 1.0, lift=18); P['ears'] = dict(ear_g=(0, 0, 14 - 8 * k), ear_d=(0, 0, -12 + 6 * s))
    P['extras'] = [ex_langue(0.17 + 0.11 * k, -0.02, vers_haut=0.03)]; return P


def pose_couchee(i, n, ctx=None):
    """Couchée qui rumine : la respiration soulève et abaisse le flanc (~ 8 cm), oreille et queue bougent, mâchoire qui broie."""
    ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph); b = 0.5 - 0.5 * c_          # b : 0 expiré .. 1 inspiré
    P = dict(feet={}, bones={}, scale={}, ears={})
    P['root'] = dict(t=(0, -0.02, -0.405 + 0.010 * b), r=(0.2 * b, 0, 0))
    P['feet'] = dict(fl=[0.20, 0.30, 0.07, 10.0], fr=[-0.20, 0.90, 0.06, 30.0], hl=[0.34, -0.12, 0.07, 10.0], hr=[-0.30, -0.30, 0.07, 10.0])
    P['bones'] = dict(neck=(5 + 3.0 * s, 0, -6), head=(8 - 3.0 * s, 0, 4), chest=(-2, 0, 0), pelvis=(-1, 0, 0))
    P['scale'] = dict(chest=(1.0, 1.0, 1 + 0.042 * b), spine=(1.0, 1.0, 1 + 0.048 * b), pelvis=(1.0, 1.0, 1 + 0.028 * b)); P['jaw'] = ([9.0, 2.0, 9.0, 1.0][i % 4], [-6.0, 0.0, 6.0, 0.0][i % 4])
    P['ears'] = dict(ear_g=(0, 0, -12 + 22 * s), ear_d=(0, 0, 12 - 22 * c_)); P['tail'] = dict(ax=44, ay=18, ph=2 * math.pi * ph, lift=34); return P


def walk_feet(i, n, S, lift, duty, phases, direction=1, shift=0.0):
    """Pieds d'un cycle de marche : phases = {patte: décalage (0..1)} ; direction -1 = recul (le même cycle remonté dans le temps)."""
    f = rest_feet(); ph = (i / n)
    for k, off in phases.items():
        u = ((direction * ph) + off + shift) % 1.0; y, z, fl = gait_foot(u, S, lift, duty, f[k][1], (-34.0, 12.0) if direction > 0 else (-30.0, 10.0))
        f[k] = [f[k][0], y, z, fl]
    return f


WALK_PHASES = dict(hl=0.0, fl=0.25, hr=0.5, fr=0.75)


def pose_marche(i, n, ctx=None):
    ph = i / n; w = 2 * math.pi * ph; S = 0.85; duty = 0.62
    P = dict(bones={}, scale={}, ears={}); P['feet'] = walk_feet(i, n, S, 0.15, duty, WALK_PHASES)
    P['root'] = dict(t=(0.006 * math.sin(w), 0, 0.012 * math.cos(2 * w)), r=(0.8 * math.cos(2 * w + 0.5), 1.6 * math.sin(w), 0))
    P['bones'] = dict(pelvis=(0, 0, 3.0 * math.sin(w)), spine=(0, 0, -1.0 * math.sin(w)), chest=(0, 0, -3.2 * math.sin(w)), neck=(-9 + 2.2 * math.cos(2 * w + 0.6), 0, 2.5 * math.sin(w + 0.4)), head=(-3 + 1.5 * math.cos(2 * w + 0.9), 0, -1.8 * math.sin(w + 0.4)))
    P['ears'] = dict(ear_g=(0, 0, -3 + 5 * math.sin(2 * w)), ear_d=(0, 0, 3 - 5 * math.sin(2 * w + 1.5))); P['tail'] = dict(ax=24, ay=10, ph=w, lift=0); P['jaw'] = (0, 0)
    return P


def pose_recule(i, n, ctx=None):
    ph = i / n; w = 2 * math.pi * ph; S = 0.62; duty = 0.75
    P = dict(bones={}, scale={}, ears={}); P['feet'] = walk_feet(i, n, S, 0.11, duty, WALK_PHASES, direction=-1, shift=0.125)
    P['root'] = dict(t=(0.004 * math.sin(w), 0, 0.008 * math.cos(2 * w)), r=(-0.6, 1.2 * math.sin(w), 0))
    P['bones'] = dict(pelvis=(0, 0, -2.0 * math.sin(w)), chest=(0, 0, 2.4 * math.sin(w)), neck=(-17 + 2 * math.cos(2 * w), 0, -2 * math.sin(w)), head=(-6, 0, 1.5 * math.sin(w)))
    P['ears'] = dict(ear_g=(0, 0, 14), ear_d=(0, 0, -14)); P['tail'] = dict(ax=16, ay=8, ph=-w, lift=6); P['jaw'] = (0, 0)
    return P


COW_POSES = {   # pose : (frames, fn, dirs, fps, boucle, déplacement par frame en mètres le long de l'axe de la bête : + avance, - recul ; None = sur place)
    'debout': (2, pose_debout, DIRS8, 2, None), 'mange': (4, pose_mange, DIRS6, 4, None), 'rumine': (4, pose_rumine, DIRS6, 4, None), 'couchee': (4, pose_couchee, DIRS6, 2, None),
    'boit': (6, pose_boit, DIRS6, 6, None), 'marche': (12, pose_marche, DIRS8, 8, (0.85 / 0.62) / 12), 'recule': (4, pose_recule, DIRS8, 4, -(0.62 / 0.75) / 4),
    'traite': (2, pose_traite, DIRS4, 2, None), 'leche': (3, pose_leche, DIRS4, 3, None),
}


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Rendu d'une pose : calques bruts mis en cache, composition par robe, ombres, atlas
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def ombre_douce(sh, size, force=0.62, cow=None):
    """Ombre rendue à demi-résolution (alpha du récepteur d'ombre) -> taille de la cellule, adoucie, noire à alpha = force x ombre.
    v5 : `cow` (alpha de la bête, pleine résolution) ajoute une ombre de contact sous les pieds (bas de la silhouette, floutée, un peu décalée vers le bas)."""
    from PIL import Image, ImageFilter
    a_ = Image.fromarray((np.clip(sh, 0, 1) * 255).astype(np.uint8)).resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)); a_ = a_.point(lambda v: int(v * force))
    if cow is not None:
        ca = np.asarray(Image.fromarray((np.clip(cow, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255.0
        ys = np.where((ca > 0.5).any(axis=1))[0]
        if len(ys):
            yb = ys.max(); m = np.zeros_like(ca); m[max(0, yb - 7):yb + 1, :] = 1.0; m = np.where(ca > 0.45, m, 0.0)
            m = np.roll(m, 1, axis=0); mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.6))
            ct = np.asarray(mi).astype(np.float32) * 0.70
            a_ = Image.fromarray(np.maximum(np.asarray(a_).astype(np.float32), ct).clip(0, 255).astype(np.uint8))
    out = Image.new('RGBA', size, (14, 16, 24, 0)); out.putalpha(a_); return out


def reduire_demi(im):
    from PIL import Image
    return im.convert('RGBa').resize((im.width // 2, im.height // 2), Image.LANCZOS).convert('RGBA')


def cache_path(tmp, esp, pose, fi, d):
    return os.path.join(tmp, 'cache_%s_%s_%d_%s.npz' % (esp, pose, fi, d))


def calques(st, cows, esp, pose, fi, d, tmp, samples, ssamples, extra=None, reutiliser=True):
    p = cache_path(tmp, esp, pose, fi, d)
    if False and reutiliser and os.path.exists(p):
        z = np.load(p); return {k: z[k].astype(np.float32) for k in z.files}
    bêtes = [x for x in cows if isinstance(x, Cow)]; hums = [x for x in cows if isinstance(x, ActeurWrap)]
    if bêtes and hums:      # veau + éleveur : chacun est rendu avec l'autre en « trou » (alpha exact sur les contours communs), l'ombre vient de la scène complète
        ob_b = [o for x in bêtes for o in x.objects()]; ob_h = [o for x in hums for o in x.objects()]
        L = st.layers(bêtes, tmp, samples=samples, shadow=False, holdout=ob_h)
        for o in ob_h: o.visible_camera = True
        Lh = st.layers(hums, tmp, samples=samples, shadow=False, holdout=ob_b, passes=('W',)); L['WH'] = Lh['W']
        for o in ob_b: o.visible_camera = True
        # ombre de la scène complète (veau + éleveur)
        L['SH'] = st.layers(bêtes + hums, tmp, samples=1, ssamples=ssamples, passes=())['SH']
    else: L = st.layers(cows, tmp, samples=samples, ssamples=ssamples)
    return L


def apercu(espece, pose, dirs=None, frames=None, robe=0, samples=14, out=None, fond=(196, 200, 190), shadow=True, ech=6):
    from PIL import Image
    st = Studio(ech=ech, samples=samples); c = Cow(espece, robe=ROBES[robe]); st.actors = [c]
    fns = COW_POSES if espece.startswith('vache') else VEAU_POSES
    nfr, fn, pdirs, fps, dep = fns[pose]; dirs = dirs or pdirs; frames = list(range(nfr)) if frames is None else frames
    tmp = os.path.join(SCRATCH, 'prev'); os.makedirs(tmp, exist_ok=True); W, H = st.W, st.H
    sheet = Image.new('RGBA', (W * len(frames), H * len(dirs)), fond + (255,))
    for fi_, fi in enumerate(frames):
        c.pose(fn(fi, nfr, {}))
        for di, d in enumerate(dirs):
            st.set_dir(c.root, d); L = st.layers([c], tmp, samples=samples, shadow=shadow, ssamples=8)
            cell = Image.fromarray(compose(L, ROBES[robe]), 'RGBA')
            if shadow: sheet.alpha_composite(ombre_douce(L['SH'], (W, H), cow=L['W'][..., 3]), (fi_ * W, di * H))
            sheet.alpha_composite(cell, (fi_ * W, di * H))
    out = out or os.path.join(tmp, '%s_%s.png' % (espece, pose)); sheet.convert('RGB').save(out); return out


VEAU_POSES = {}


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Veau (poses en unités « adulte », la bête est mise à l'échelle par son profil)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def pose_veau_debout(i, n, ctx=None):
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph)
    P['bones'] = dict(neck=(2 + 1.5 * s, 0, 2 * s), head=(-2, 0, 0), chest=(0, 0, 0)); P['tail']['ax'] = 24; P['ears'] = dict(ear_g=(0, 0, 8 * s), ear_d=(0, 0, 10 - 16 * s)); return P


def pose_veau_tete_levee(i, n, ctx=None):
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph)
    P['bones'] = dict(neck=(14 + 2 * s, 0, 5 * s), head=(14, 0, 0), chest=(1, 0, 0)); P['jaw'] = (4 + 3 * s, 0); P['ears'] = dict(ear_g=(0, 0, 22), ear_d=(0, 0, -22))
    P['tail']['ax'] = 36; P['feet']['fl'][1] += 0.06; P['feet']['fr'][1] += 0.04; return P


def pose_veau_tete_biberon(i, n, ctx=None):
    """Le veau tète : la tête butte vers le haut contre la tétine (poussées franches), mâchoire qui s'ouvre, queue qui frétille (grand débattement), oreilles qui battent."""
    P = pose_debout(i, n, ctx); ph = i / n; s = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    push = [0.0, 1.0, 0.35][i % 3]
    P['bones'] = dict(neck=(6 + 50 * push, 0, 5 * s), head=(4 + 33 * push, 0, 0), chest=(2 - 8 * push, 0, 0)); P['jaw'] = ([0.0, 42.0, 10.0][i % 3], [0, 8, -8][i % 3])
    P['ears'] = dict(ear_g=(0, 0, 10 + 24 * push), ear_d=(0, 0, -10 - 24 * push)); P['tail'] = dict(ax=70, ay=24, ph=2 * math.pi * ph + 0.5, lift=30 + 22 * push)
    P['root'] = dict(t=(0, 0.06 * push, 0.010 * push), r=(-4.5 * push, 0, 0)); P['feet']['fl'][1] += 0.07; P['feet']['fr'][1] += 0.07; return P


def pose_veau_marche(i, n, ctx=None):
    ph = i / n; w = 2 * math.pi * ph; S = 1.1; duty = 0.62
    P = dict(bones={}, scale={}, ears={}); P['feet'] = walk_feet(i, n, S, 0.17, duty, WALK_PHASES)
    P['root'] = dict(t=(0.004 * math.sin(w), 0, 0.014 * math.cos(2 * w)), r=(1.2 * math.cos(2 * w + 0.5), 2.0 * math.sin(w), 0))
    P['bones'] = dict(pelvis=(0, 0, 3.5 * math.sin(w)), chest=(0, 0, -3.6 * math.sin(w)), neck=(2 + 2 * math.cos(2 * w + 0.6), 0, 3 * math.sin(w + 0.4)), head=(-2 + 2 * math.cos(2 * w + 0.9), 0, -2 * math.sin(w + 0.4)))
    P['ears'] = dict(ear_g=(0, 0, 6 * math.sin(2 * w)), ear_d=(0, 0, -6 * math.sin(2 * w + 1.5))); P['tail'] = dict(ax=34, ay=14, ph=w, lift=12); P['jaw'] = (0, 0); return P


VEAU_POSES.update({
    'debout': (2, pose_veau_debout, DIRS4, 2, None), 'tete_levee': (2, pose_veau_tete_levee, DIRS4, 2, None), 'tete_biberon': (3, pose_veau_tete_biberon, DIRS4, 5, None),
    'couche': (2, pose_couchee, DIRS4, 1.5, None), 'marche': (12, pose_veau_marche, DIRS8, 10, (1.1 / 0.62) / 12),
})


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Éleveur au biberon / au seau à tétines (acteur humain créé ici : blender_humains.py n'a pas de pose équivalente) et scène « paire » veau + éleveur
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def _humains():
    import blender_humains as BH
    return BH


def prop_biberon(BH, a, kw):
    """Biberon de 2 L : corps translucide gradué, lait, collerette, tétine orange. `c` = point de prise de la main, `dir` = axe du fond vers la tétine."""
    V3 = BH.V3; g = BH.prop_group(a, 'biberon'); c = V3(kw['c']); d = V3(kw['dir']).normalized()
    bot = c - d * 0.15; top = c + d * 0.10; neck = c + d * 0.135; tip = c + d * (0.135 + kw.get('tetine', 0.075))
    BH.path_tube('biberon', [bot, bot + d * 0.02, top - d * 0.02, top], 0.043, BH.M('#e4eae6', 0.2, spec=0.7), g, sides=16)
    BH.path_tube('lait', [bot + d * 0.012, bot + d * 0.03, c + d * 0.04], 0.037, BH.M('#f2efe4', 0.4), g, sides=14)
    BH.path_tube('bague', [top, neck], 0.034, BH.M('#d8cf9a', 0.5), g, sides=14, r_end=0.027)
    BH.path_tube('tetine', [neck, neck + d * 0.03, tip], 0.022, BH.M('#d9822a', 0.4, spec=0.5), g, sides=12, r_end=0.011)
    BH.path_tube('fond', [bot - d * 0.012, bot + d * 0.004], 0.040, BH.M('#c9ccd0', 0.5), g, sides=14)
    return g


def prop_seau_tetines(BH, a, kw):
    """Seau de lait pour veaux : seau rouge de 8 L, 4 tétines orange près du fond, anse métal. Origine du groupe = point de prise (apex de l'anse)."""
    V3 = BH.V3; g = BH.prop_group(a, 'seau_tetines'); g.location = V3(kw['c']); g.rotation_euler = tuple(math.radians(x) for x in kw.get('rot', (0, 0, 0))); rim = -0.17; hb = -0.43
    BH.loft('seau', [(hb, 0.112, 0.112, 0, 0), (rim, 0.150, 0.150, 0, 0)], 'z', 20, BH.M('#c23a2a', 0.45, spec=0.4), step=0.02, parent=g, cap0=0.01)
    BH.ellipsoid('lait', (0, 0, rim - 0.035), (0.139, 0.139, 0.012), BH.M('#f2efe4', 0.4), g, n=3, sides=18)
    BH.path_tube('bord', [V3((0.150 * math.cos(t), 0.150 * math.sin(t), rim)) for t in [i * math.pi / 8 for i in range(17)]], 0.008, BH.M('#a52e22', 0.45), g, sides=6)
    for q in range(4):
        an = math.radians(45 + 90 * q); u = V3((math.cos(an), math.sin(an), 0)); p0 = u * 0.118 + V3((0, 0, hb + 0.07)); p1 = p0 + u * 0.065 + V3((0, 0, -0.018))
        BH.path_tube('tetine', [p0 - u * 0.01, p0 + (p1 - p0) * 0.5, p1], 0.020, BH.M('#d9822a', 0.4, spec=0.5), g, sides=10, r_end=0.010)
    BH.path_tube('anse', [V3((-0.148, 0, rim)), V3((-0.09, 0, rim + 0.12)), V3((0, 0, 0.0)), V3((0.09, 0, rim + 0.12)), V3((0.148, 0, rim))], 0.006, BH.M('#9aa0a8', 0.35, metal=0.7), g)
    return g


def install_humains():
    """Enregistre dans blender_humains : l'acteur `eleveur_biberon`, les accessoires `biberon` / `seau_tetines` et les poses `biberon`, `seau_tetines` (idempotent)."""
    BH = _humains()
    if 'eleveur_biberon' in BH.PERSOS: return BH
    spec = dict(BH.PERSOS['eleveur']); spec['label'] = 'Éleveur au biberon (veaux)'; spec['id'] = 'eleveur_biberon'; spec['poses'] = ['debout', 'marche', 'biberon', 'seau_tetines']; spec['ctx'] = {}
    BH.PERSOS['eleveur_biberon'] = spec; old = BH.build_prop

    def build_prop(a, kind, J, P, **kw):
        if kind == 'biberon': return prop_biberon(BH, a, kw)
        if kind == 'seau_tetines': return prop_seau_tetines(BH, a, kw)
        return old(a, kind, J, P, **kw)
    BH.build_prop = build_prop; V3 = BH.V3

    def pose_biberon(b, i, n, ctx):
        """Éleveur accroupi, penché en avant (tête levée vers le veau), qui tend le biberon à hauteur de la bouche du veau : 3 frames (respiration, poussées du veau, léger déplacement du buste)."""
        k = ctx.get('phase', i / n); sw = math.sin(2 * math.pi * k); push = ctx.get('push', [0.0, 1.0, 0.35][i % 3]); tgt = V3(ctx.get('cible', (0.08, 0.50, 0.72)))
        zq = b.hipZ * (0.60 + 0.012 * sw); P = BH.stand_feet(b, y=0.02, spread=2.3, dy=0.10, yaw=14)
        P['foot_R']['pos'] = (b.hipX * 2.3, 0.10, 0.0); P['foot_L']['pos'] = (-b.hipX * 2.3, -0.02, 0.0)
        P['pelvis_pos'] = (0.006 * sw, -0.12 - 0.02 * push, zq); P['pelvis_rot'] = (-10 - 2 * push, 1.0 * sw, -3 * sw); P['waist'] = (-10 - 4 * push + 2 * sw, 0, 2 * sw); P['chest'] = (-4 - 2 * push, 0, 0)
        P['head'] = (14 + 3 * push, 0, math.degrees(math.atan2(-tgt.x, max(tgt.y, 0.2))) * 0.3)      # tête relevée : regarde le veau, pas ses pieds
        P['pole_leg'] = (0.0, 1.0, 0.10)
        ref = V3((0.12, 0.38, zq + 0.28)); d = (tgt - ref).normalized(); c = tgt - d * 0.215 + d * (0.025 * push)
        P['hand_R'] = dict(pos=tuple(c), f=tuple(d), n=(-1, 0, 0.25), grip=0.9, pole=(0.9, -0.3, -0.5))
        P['hand_L'] = dict(pos=tuple(c - d * 0.10 + V3((-0.07, 0.0, -0.01))), f=tuple(d), n=(1, 0, 0.3), grip=0.65, pole=(-0.9, -0.3, -0.5))
        return P, [('biberon', dict(c=tuple(c), dir=tuple(d)))]

    def pose_seau(b, i, n, ctx):
        """Porte le seau à tétines : transfert de poids d'un pied sur l'autre, seau qui se balance au bout du bras, regard qui cherche les veaux (3 frames)."""
        k = i / n; sw = math.sin(2 * math.pi * k); cw = math.cos(2 * math.pi * k); hz = b.shZ - 0.60 + 0.012 * cw; hx = b.shX + 0.10 + 0.02 * sw
        P = BH.stand_feet(b, spread=1.7, dy=0.05 + 0.03 * sw, yaw=8)
        P['pelvis_pos'] = (-0.012 + 0.020 * sw, 0.0, b.hipZ * (0.975 - 0.010 * abs(sw))); P['pelvis_rot'] = (2, 4 * sw, -5 * sw); P['waist'] = (6, -3 * sw, 5 * sw); P['chest'] = (2, 0, -3 * sw); P['head'] = (6, 0, 12 * sw)
        P['hand_R'] = dict(pos=(hx, 0.10 + 0.06 * sw, hz), f=(0, 0.1, -1), n=(-1, 0.1, 0), grip=0.95, pole=(0.9, -0.5, -0.2))
        P['hand_L'] = dict(pos=(-(b.shX + 0.07), 0.05 - 0.03 * sw, b.shZ - 0.54), grip=0.3, n=(1, 0.2, 0))
        return P, [('seau_tetines', dict(c=(hx, 0.10 + 0.06 * sw, hz + 0.02), rot=(10 * sw, 6 * cw, 0)))]
    BH.POSES['biberon'] = (3, pose_biberon); BH.POSES['seau_tetines'] = (3, pose_seau)
    return BH


class ActeurWrap:
    """Fait entrer un acteur humain (blender_humains.Actor) dans la chaîne de calques : mêmes passes W/B/POS/SH que la bête (matériaux fixes)."""
    def __init__(w, actor): w.a = actor; w._look = 'W'
    def objects(w): return [o for o in w.a.all_objects() if o.type != 'EMPTY']
    def set_look(w, mode): pass


MUSEAU_REPOS = np.array([0.0, 1.415, 0.975]); MACHOIRE_REPOS = np.array([0.0, 1.340, 0.935])


def _pt_tete(c, p):
    poll = np.array(PIV['head'], float); hs = c.prof['tete']; return (poll + (np.asarray(p, float) - poll) * hs * head_k(c.prof)) * c.A


def bouche_monde(c):
    """Position (repère de la bête) du bout du museau, d'après la pose courante."""
    M = c.state['M']; return apply4(M['head'], _pt_tete(c, MUSEAU_REPOS)[None])[0]


def machoire_monde(c):
    """Bout de la mâchoire inférieure (suit l'ouverture de la bouche)."""
    return apply4(c.state['Mj'], _pt_tete(c, MACHOIRE_REPOS)[None])[0]


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Livraison : atlas par pose et par robe, ombres séparées, index.json
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
ESPECES = {
    'vache': dict(label=PROFILS['vache']['label'], longueur_m=2.4, hauteur_garrot_m=1.45, poses=COW_POSES),
    'veau': dict(label=PROFILS['veau']['label'], longueur_m=1.1, hauteur_garrot_m=0.87, poses=VEAU_POSES),
}
FPS = {}


def _project_pts(st, root, pts):
    M = root.matrix_world; return [list(map(lambda v: round(v, 2), st.project(M @ Vector(tuple(p))))) for p in pts]


def poser_scene(esp, st, cows, fn, fi, nfr, extra=None):
    P = fn(fi, nfr, {}); cows[0].pose(P); return P


def rendre_entree(st, tmp, esp, pose, nfr, dirs, poser, acteurs, samples, ssamples, mesures):
    """Rend toutes les (frame, direction) d'une entrée ; renvoie (calques {(fi, d): L}, mesures {(fi,d): dict})."""
    out = {}
    for fi in range(nfr):
        poser(fi)
        for d in dirs:
            for a_ in acteurs:
                if a_['root'] is not None: st.set_dir(a_['root'], d)
            for a_ in acteurs:
                if a_.get('dir_hook'): a_['dir_hook'](d)
            bpy.context.view_layer.update()      # matrices à jour même si les calques viennent du cache (mesures des pieds / de la bouche)
            L = calques(st, [a_['obj'] for a_ in acteurs], esp, pose, fi, d, tmp, samples, ssamples)
            out[(fi, d)] = L; mesures[(fi, d)] = {}
            for a_ in acteurs:
                if a_.get('mesure'): mesures[(fi, d)].update(a_['mesure'](st))
    return out


def ecrire_atlas(sortie, base, W, H, nfr, dirs, cells, shadow_cells=None, robes=None, entrees_index=None):
    from PIL import Image
    files = {}
    if robes:
        for R in robes:
            at = Image.new('RGBA', (W * nfr, H * len(dirs)), (0, 0, 0, 0))
            for (fi, d), arr in cells[R['id']].items(): at.paste(Image.fromarray(arr, 'RGBA'), (fi * W, dirs.index(d) * H))
            n4 = '%s_%s@4x.png' % (base, R['id']); at.save(os.path.join(sortie, n4), optimize=True)
            a2 = reduire_demi(at); n2 = '%s_%s@2x.png' % (base, R['id']); a2.save(os.path.join(sortie, n2), optimize=True)
            n1 = '%s_%s@1x.png' % (base, R['id']); reduire_demi(a2).save(os.path.join(sortie, n1), optimize=True); files[R['id']] = (n2, n1)
    return files


GABARITS = ['g1', 'g2', 'g3', 'g4']


def _index_neuf(st, W, H):
    return dict(version=7, genere_par='tools/factory_ai/blender_vaches_v7.py', camera=dict(type='orthographique', rotation_deg=[60, 0, 45], elevation_deg=30, pente_dalle=0.5, source='tools/factory_ai/blender_iso_gabarit.py'),
                echelle=dict(ppc_2x=PPC_BASE * ECH, px_par_m_sol_2x=round(st.ppm, 3), px_par_m_vertical_2x=round(st.ppm_v, 3), px_par_m_sol_1x=round(st.ppm / 2, 3), px_par_m_vertical_1x=round(st.ppm_v / 2, 3),
                             vache_24m_px_2x=round(2.4 * st.ppm, 1), vache_24m_px_1x=round(2.4 * st.ppm / 2, 1), humain_175_px_2x=round(1.75 * st.ppm_v, 1),
                             note='memes echelles que humains_v2 : 1 m au sol = 56,0 px @2x (28,0 @1x) ; une vache standard de 2,4 m dans le sens E-O = 134 px @2x / 67 px @1x'),
                cellule_4x=[W * 2, H * 2], cellule_2x=[W, H], cellule_1x=[W // 2, H // 2], rendu_natif='@4x : le sprite est rendu en 576 x 448 par cellule (une vache de 2,4 m = 269 px) ; @2x et @1x sont des reductions (jamais des agrandissements) ; l ombre est fournie en @2x et @1x (douce, sans perte a l agrandissement)', ancrage_pieds_2x=[ANCRE[0], ANCRE[1]], ancrage_pieds_1x=[ANCRE[0] / 2, ANCRE[1] / 2], directions8=DIRS8, directions4=DIRS4,
                gabarits={g: dict(label=PROFILS['vache_' + g]['label'], echelle=[PROFILS['vache_' + g][k] for k in ('sx', 'sy', 'sz')]) for g in GABARITS},
                robes=[dict(id=R['id'], label=R['label'], couleur_base='noir' if R['base'][0] < 0.1 else 'rouge', gabarit=R['gab']) for R in ROBES],
                disposition='un fichier par (espece, gabarit, pose, robe) : colonnes = frames, lignes = directions dans l ordre de `directions` de l entree ; chaque robe appartient a un gabarit de vache (silhouette) ; l ombre _ombre est le calque d ombre separe du gabarit (noir, alpha) ; veau et eleveur : gabarit `std`',
                especes={k: dict(label=v['label'], longueur_m=v['longueur_m'], hauteur_garrot_m=v['hauteur_garrot_m']) for k, v in ESPECES.items()}, entrees=[])


def livrer(especes=None, poses_sel=None, robes_sel=None, sortie=SORTIE, samples=14, ssamples=8, tmp=os.path.join(SCRATCH, 'liv7'), refaire=False, ss=1, gabarits=None):
    from PIL import Image
    os.makedirs(sortie, exist_ok=True); os.makedirs(tmp, exist_ok=True)
    idx_path = os.path.join(sortie, 'index.json'); robes = [R for R in ROBES if not robes_sel or R['id'] in robes_sel]
    especes_arg = especes; especes = especes or ['vache', 'veau', 'paire', 'eleveur']
    complet = refaire and not poses_sel and not especes_arg      # --refaire seul : tout est regénéré ; avec --pose / --espece : seules ces entrées le sont (l'index et le reste sont gardés)
    index = json.load(open(idx_path)) if (os.path.exists(idx_path) and not complet) else None
    jobs = []
    for groupe in especes:
        if groupe == 'vache': jobs += [(groupe, R['id']) for R in robes if not gabarits or R['gab'] in gabarits]
        elif groupe in ('veau', 'paire'): jobs += [(groupe, R['id']) for R in robes if R['id'] in ROBES_VEAU]       # veau : une entrée par robe (rendu direct), 6 robes
        else: jobs.append((groupe, 'std'))
    for groupe, gid in jobs:
        anc = ANCRE; PR = groupe in ('vache', 'veau', 'paire'); rg = [R for R in robes if R['id'] == gid] if PR else [ROBES[0]]; gab = rg[0]['gab'] if groupe == 'vache' else 'std'
        if groupe == 'vache':
            rang = [q['id'] for q in ROBES if q['gab'] == gab].index(gid); st = Studio(cell=CELL, anc=ANCRE, samples=samples, ss=ss); c = Cow(profil_robe(rg[0], rang), robe=rg[0], poil=False); st.actors = [c]; table = ESPECES['vache']['poses']
            acteurs = [dict(obj=c, root=c.root, mesure=lambda st_, c=c: mesure_bete(st_, c))]
        elif groupe == 'veau':
            st = Studio(cell=CELL, anc=ANCRE, samples=samples, ss=ss); c = Cow('veau', robe=rg[0], poil=False); st.actors = [c]; table = ESPECES['veau']['poses']
            acteurs = [dict(obj=c, root=c.root, mesure=lambda st_, c=c: mesure_bete(st_, c))]
        elif groupe == 'paire':
            BH = install_humains(); st = Studio(cell=CELL, anc=ANCRE, samples=samples, ss=ss); BH._MATS.clear(); c = Cow('veau', robe=rg[0], poil=False); st.actors = [c]
            hum = BH.Actor(BH.PERSOS['eleveur_biberon']); hum.root.parent = c.root; table = PAIRE_POSES
            acteurs = [dict(obj=c, root=c.root, mesure=lambda st_, c=c: mesure_bete(st_, c), dir_hook=lambda d, c=c, hum=hum, st=st: placer_eleveur(c, hum, st, d)), dict(obj=ActeurWrap(hum), root=None)]
        elif groupe == 'eleveur':
            BH = install_humains(); anc = BH.ANCRE; st = Studio(cell=BH.CELL, anc=BH.ANCRE, samples=samples, ss=ss); BH._MATS.clear()
            hum = BH.Actor(BH.PERSOS['eleveur_biberon']); st.actors = [hum]; table = HUMAIN_POSES
            acteurs = [dict(obj=ActeurWrap(hum), root=hum.root)]
        W4, H4 = st.W, st.H; W, H = W4 // 2, H4 // 2      # W, H : cellule @2x de l'index ; le rendu natif est @4x
        if index is None: index = _index_neuf(st, W, H)
        nom = {'vache': 'vache', 'veau': 'veau', 'paire': 'paire_biberon', 'eleveur': 'eleveur_biberon'}[groupe]
        for pose, spec in table.items():
            if poses_sel and pose not in poses_sel: continue
            nfr, fn, dirs, fps, dep = spec[:5]
            base = '%s_%s' % (nom, pose); obase = base + '_' + gid if PR else base      # vache : une entrée par robe (son propre corps), atlas <base>_<robe>, ombre <base>_<robe>_ombre
            if not refaire and any(e['espece'] == nom and e['pose'] == pose and e.get('gabarit') == gab and (e['robes'] == [gid] if PR else True) for e in index['entrees']) and os.path.exists(os.path.join(sortie, obase + '_ombre@2x.png')): print('deja fait', base); continue
            t0 = time.time(); mesures = {}
            if refaire:
                for f_ in os.listdir(tmp):
                    if f_.startswith('cache_%s_%s_%s_' % (nom, gid, pose)): os.remove(os.path.join(tmp, f_))
            if groupe == 'paire': poser = lambda fi, fn=fn, nfr=nfr, c=c, hum=hum: fn(fi, nfr, c, hum, st)
            elif groupe == 'eleveur': poser = lambda fi, fn=fn, nfr=nfr, hum=hum: fn(fi, nfr, hum)
            else: poser = lambda fi, fn=fn, nfr=nfr, c=c: c.pose(fn(fi, nfr, {}))
            Ls = rendre_entree(st, tmp, '%s_%s' % (nom, gid), pose, nfr, dirs, poser, acteurs, samples, ssamples, mesures)
            rg_ = rg
            cellsets = {R['id']: {} for R in rg_}; shadow = {}; bbs = {}
            for (fi, d), L in Ls.items():
                for R in rg_: cellsets[R['id']][(fi, d)] = compose_fixe(L) if groupe == 'eleveur' else compose(L, R)
                shadow[(fi, d)] = ombre_douce(L['SH'], (W, H), cow=L['W'][..., 3]); a_ = ((L['W'][..., 3] + (L['WH'][..., 3] if 'WH' in L else 0)) * 255) > 20; ys, xs = np.where(a_)
                bbs['%d_%s' % (fi, d)] = [int(xs.min()) // 2, int(ys.min()) // 2, (int(xs.max()) + 2) // 2, (int(ys.max()) + 2) // 2] if len(xs) else None
            om = Image.new('RGBA', (W * nfr, H * len(dirs)), (0, 0, 0, 0))
            for (fi, d), im in shadow.items(): om.paste(im, (fi * W, dirs.index(d) * H))
            om.save(os.path.join(sortie, obase + '_ombre@2x.png'), optimize=True); reduire_demi(om).save(os.path.join(sortie, obase + '_ombre@1x.png'), optimize=True)
            if groupe == 'eleveur':
                at = Image.new('RGBA', (W4 * nfr, H4 * len(dirs)), (0, 0, 0, 0))
                for (fi, d), arr in cellsets[ROBES[0]['id']].items(): at.paste(Image.fromarray(arr, 'RGBA'), (fi * W4, dirs.index(d) * H4))
                at.save(os.path.join(sortie, base + '@4x.png'), optimize=True); a2 = reduire_demi(at); a2.save(os.path.join(sortie, base + '@2x.png'), optimize=True); reduire_demi(a2).save(os.path.join(sortie, base + '@1x.png'), optimize=True)
                fichiers = dict(fichier_4x=base + '@4x.png', fichier_2x=base + '@2x.png', fichier_1x=base + '@1x.png')
            else:
                ecrire_atlas(sortie, base, W4, H4, nfr, dirs, cellsets, robes=rg_)
                fichiers = dict(fichier_4x=base + '_{robe}@4x.png', fichier_2x=base + '_{robe}@2x.png', fichier_1x=base + '_{robe}@1x.png')
            ent = dict(espece=nom, gabarit=gab, pose=pose, frames=nfr, fps=fps, boucle=True, directions=dirs, ombre_2x=obase + '_ombre@2x.png', ombre_1x=obase + '_ombre@1x.png', cellule_2x=[W, H], cellule_4x=[W4, H4], ancrage_pieds_2x=[anc[0], anc[1]],
                       ancrage_note='origine = point du sol sous le centre du corps (entre les pattes), identique dans toutes les directions et toutes les frames', bbox_alpha_2x=bbs,
                       robes=[R['id'] for R in rg_] if groupe != 'eleveur' else None, **fichiers)
            prof = c.prof if groupe in ('vache', 'veau') else None
            if dep is not None: ent['avance_par_frame_m'] = round(dep * (prof['sy'] if prof else 1.0), 4); ent['avance_note'] = 'deplacement du corps par frame le long de son axe (m) : positif = avance (marche), negatif = recule ; les pieds d appui ne glissent pas si le sprite avance de cette valeur'
            if any(mesures.values()):
                for k_, kk in (('pieds', 'pieds_px_2x'), ('bouche', 'bouche_px_2x'), ('machoire', 'machoire_px_2x')):
                    if any(k_ in v for v in mesures.values()): ent[kk] = {'%d_%s' % k: v[k_] for k, v in mesures.items() if k_ in v}
            index['entrees'] = [e for e in index['entrees'] if not (e['espece'] == nom and e['pose'] == pose and e.get('gabarit') == gab and e.get('robes') == ent['robes'])]; index['entrees'].append(ent)
            json.dump(index, open(idx_path, 'w'), ensure_ascii=False, indent=1)
            print('livre', base, '%.0fs' % (time.time() - t0), flush=True)
    return index


def mesure_bete(st, c):
    """Positions écran (px @2x) des 4 sabots (x, y, hauteur au sol en m), du bout du museau et du bout de la mâchoire inférieure, pour la pose courante."""
    L = c.state['L']; pieds = []; M = c.root.matrix_world
    for key in ('fl', 'fr', 'hl', 'hr'):
        J = L[key + '_pts'][3]; x, y = st.project(M @ Vector(tuple(J))); pieds.append([round(x, 2), round(y, 2), round(float(J[2]), 4)])
    bm = bouche_monde(c); bx, by = st.project(M @ Vector(tuple(bm))); jm = machoire_monde(c); jx, jy = st.project(M @ Vector(tuple(jm)))
    return dict(pieds=pieds, bouche=[round(bx, 2), round(by, 2), round(float(bm[2]), 3)], machoire=[round(jx, 2), round(jy, 2), round(float(jm[2]), 3)])


# --- scène paire : le veau lève la tête vers le biberon, l'éleveur le tient. L'éleveur se tient près de la tête du veau, du côté éloigné de la caméra (choisi pour chaque direction) pour ne jamais cacher la tête ni le biberon.
HUM_AVANT, HUM_COTE = 0.32, 0.62      # position de l'éleveur par rapport au museau (m) : en avant / sur le côté


def pose_paire(base_pose):
    def fn(fi, nfr, c, hum, st):
        BH = install_humains(); P = VEAU_POSES[base_pose][1](fi, nfr, {}); c.pose(P)
        mb = bouche_monde(c); push = [0.0, 1.0, 0.35][fi % 3] if base_pose == 'tete_biberon' else 0.0
        c._paire = dict(mb=mb, push=push, fi=fi, nfr=nfr)
        BH.show_pose(hum, 'biberon', fi % 3, dict(cible=(0.08, 0.50, float(mb[2]) / hum.body.k), phase=fi / nfr, push=push))
        bpy.context.view_layer.update()
    return fn


def placer_eleveur(c, hum, st, d):
    """Place l'éleveur pour la direction d : côté de la caméra opposé à la tête du veau (le plus loin de l'écran), face au museau."""
    mb = c._paire['mb']; meilleur = None
    for side in (1, -1):
        f = np.array([-HUM_COTE * side, -HUM_AVANT]); f /= np.linalg.norm(f); r = np.array([f[1], -f[0]])
        root = mb[:2] - f * 0.50 - r * 0.08; hum.root.location = (float(root[0]), float(root[1]), 0.0); hum.root.rotation_euler = (0, 0, math.atan2(-f[0], f[1]))
        bpy.context.view_layer.update(); x, y = st.project(hum.root.matrix_world.translation)
        if meilleur is None or y < meilleur[0]: meilleur = (y, root, f)
    y, root, f = meilleur; hum.root.location = (float(root[0]), float(root[1]), 0.0); hum.root.rotation_euler = (0, 0, math.atan2(-f[0], f[1])); bpy.context.view_layer.update()


PAIRE_POSES = {'tete_levee': (3, pose_paire('tete_levee'), DIRS4, 3, None), 'tete_biberon': (3, pose_paire('tete_biberon'), DIRS4, 5, None)}


def pose_humain(nom):
    def fn(fi, nfr, hum):
        BH = install_humains(); BH.show_pose(hum, nom, fi, {}); bpy.context.view_layer.update()
    return fn


HUMAIN_POSES = {'biberon': (3, pose_humain('biberon'), DIRS8, 3, None), 'seau_tetines': (3, pose_humain('seau_tetines'), DIRS8, 3, None)}


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Contrôles chiffrés sur les atlas livrés (sans Blender) et planches de contrôle à 100 %
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def _alpha_atlas(sortie, e, sc=2):
    from PIL import Image
    r = (e['robes'] or [None])[0]; f = e['fichier_%dx' % sc].replace('{robe}', r) if r else e['fichier_%dx' % sc]
    return np.asarray(Image.open(os.path.join(sortie, f)).convert('RGBA'))[..., 3]


def contour_haut(a):
    """Ligne la plus haute de chaque colonne (np.nan si colonne vide)."""
    m = a > 40; top = np.where(m.any(0), m.argmax(0), np.nan).astype(float); return top


def amplitude_vie(sortie, e, mode='max'):
    """Plus grand déplacement vertical du contour haut entre deux frames (px @2x), pour chaque direction ; mode 'dos' : moyenne sur le tiers central des colonnes du corps."""
    W, H = e['cellule_2x']; at = _alpha_atlas(sortie, e); res = []
    for di in range(len(e['directions'])):
        tops = [contour_haut(at[di * H:(di + 1) * H, fi * W:(fi + 1) * W]) for fi in range(e['frames'])]; best = 0.0
        for i in range(len(tops)):
            for j in range(i + 1, len(tops)):
                both = ~np.isnan(tops[i]) & ~np.isnan(tops[j])
                if both.sum() < 10: continue
                d = np.abs(tops[i] - tops[j])[both]
                if mode == 'dos':
                    cols = np.where(both)[0]; c0, c1 = cols[0] + (cols[-1] - cols[0]) * 0.33, cols[-1] - (cols[-1] - cols[0]) * 0.33; sel = (cols >= c0) & (cols <= c1); v = float(np.abs(tops[i] - tops[j])[cols[sel]].mean()) if sel.any() else 0.0
                else: v = float(d.max())
                best = max(best, v)
        res.append(best)
    return max(res), res


SEUILS_VIE = {('vache', 'mange'): (6.0, 'max', None), ('vache', 'boit'): (6.0, 'max', None), ('vache', 'rumine'): (2.0, 'max', None), ('vache', 'leche'): (3.0, 'max', None), ('vache', 'couchee'): (0.7, 'dos', 2.0),
              ('veau', 'tete_biberon'): (2.5, 'max', None), ('paire_biberon', 'tete_biberon'): (2.5, 'max', None)}      # (mini, mode, maxi) en px @1x ; couchée : respiration du dos 4-6 cm = 1-1,5 px @1x


def part_pixels_changes(sortie, e):
    """Part (0..1) des pixels de la silhouette qui changent nettement (> 24/255) entre deux frames voisines, pire cas des paires, moyennée sur les directions."""
    from PIL import Image
    r = (e['robes'] or [None])[0]; W, H = e['cellule_2x']; im = np.asarray(Image.open(os.path.join(sortie, e['fichier_2x'].replace('{robe}', r) if r else e['fichier_2x'])).convert('RGBA')).astype(np.int16); res = []; n = e['frames']
    for di in range(len(e['directions'])):
        cells = [im[di * H:(di + 1) * H, f * W:(f + 1) * W] for f in range(n)]; best = 0.0
        for f in range(n):
            a, b = cells[f], cells[(f + 1) % n]; u = (a[..., 3] > 40) | (b[..., 3] > 40)
            if u.sum() < 50: continue
            ch = (np.abs(a - b).max(axis=2) > 24) & u; best = max(best, float(ch.sum() / u.sum()))
        res.append(best)
    return float(np.mean(res))


def ecart_machoire_min_dir(e):
    """Pire direction : plus grand écart (px @1x) du bout de la mâchoire entre deux frames, minimum sur les directions."""
    m = e.get('machoire_px_2x') or {}; pire = 1e9
    for d in e['directions']:
        pts = [np.array(m['%d_%s' % (f, d)][:2]) for f in range(e['frames']) if '%d_%s' % (f, d) in m]
        pire = min(pire, max(float(np.linalg.norm(pts[i] - pts[j])) / 2 for i in range(len(pts)) for j in range(i + 1, len(pts))))
    return pire


def ecart_machoire_px1x(e):
    """Plus grand écart (px @1x) du bout de la mâchoire entre deux frames, toutes directions : mouvement de la bouche + de la tête."""
    best = 0.0; m = e.get('machoire_px_2x') or {}
    for d in e['directions']:
        pts = [np.array(m['%d_%s' % (f, d)][:2]) for f in range(e['frames']) if '%d_%s' % (f, d) in m]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)): best = max(best, float(np.linalg.norm(pts[i] - pts[j])) / 2)
    return best


def verifier(sortie=SORTIE):
    """Contrôles sans exclusion : caméra/échelle, fichiers et dimensions, cellules non découpées, bas de silhouette sur l'ancre (toutes poses, couchée comprise), longueur de la vache, 12 robes sur 4 silhouettes distinctes, boucle de marche, appui sans patinage, saut de patte d'une frame à l'autre, amplitude de vie à 1x. Code 1 si un contrôle échoue."""
    from PIL import Image
    ko = 0; idx = json.load(open(os.path.join(sortie, 'index.json'))); E = idx['echelle']; W, H = idx['cellule_2x']; ax, ay = idx['ancrage_pieds_2x']
    ok, m = GAB.verifier_sans_blender((1, 1), PPC_BASE * ECH)
    print('caméra (gabarit, ppc %d) :' % (PPC_BASE * ECH), 'OK' if ok else 'ECHEC', 'pente %.4f' % m['pente_gauche_bas'], 'm vertical %.3f px' % m['px_par_m_vertical']); ko += (not ok)
    print('vache standard 2,4 m = %.1f px @2x / %.1f px @1x (sens E-O) ; humain 1,75 m = %.1f px @2x' % (E['vache_24m_px_2x'], E['vache_24m_px_1x'], E['humain_175_px_2x']))
    print('robes : %d patrons sur %d gabarits' % (len(idx['robes']), len(set(r['gabarit'] for r in idx['robes'])))); ko += len(idx['robes']) < 12 or len(set(r['gabarit'] for r in idx['robes'])) < 3
    manque = []; dim = []; coupes = []; pieds_ko = []; longs = []; n = 0
    for e in idx['entrees']:
        W_, H_ = e['cellule_2x']; nfr = e['frames']; nd = len(e['directions'])
        fich = [e['ombre_2x'], e['ombre_1x']]
        if e.get('robes'):
            for r in e['robes']: fich += [e['fichier_4x'].replace('{robe}', r), e['fichier_2x'].replace('{robe}', r), e['fichier_1x'].replace('{robe}', r)]
        else: fich += [e['fichier_4x'], e['fichier_2x'], e['fichier_1x']]
        for f in fich:
            p = os.path.join(sortie, f)
            if not os.path.exists(p): manque.append(f); continue
            with Image.open(p) as im:
                fac = 0.5 if '@1x' in f else (2 if '@4x' in f else 1)
                if im.size != (int(W_ * fac) * nfr, int(H_ * fac) * nd): dim.append('%s %s' % (f, im.size))
        for k, bb in e['bbox_alpha_2x'].items():
            n += 1
            if bb is None: coupes.append((e['espece'], e['pose'], k, 'vide')); continue
            x0, y0, x1, y1 = bb; d = k.split('_', 1)[1]
            if x0 <= 0 or y0 <= 0 or x1 >= W_ or y1 >= H_: coupes.append((e['espece'], e['pose'], k, bb))
            haut = 50 if e['espece'] == 'paire_biberon' else 42           # l'éleveur de la paire se tient 0,5 m devant le museau
            if not (ay - 14 <= y1 <= ay + haut): pieds_ko.append((e['espece'], e['pose'], k, y1 - ay))
            if e['espece'] == 'vache' and e['pose'] in ('debout', 'marche') and d in ('E', 'O'): longs.append((e['gabarit'], x1 - x0))
    print('cellules contrôlées : %d ; fichiers manquants : %d ; dimensions fausses : %d ; cellules découpées au bord : %d ; bas de silhouette hors [ancre-14 ; ancre+42] px (toutes poses, couchée comprise) : %d' % (n, len(manque), len(dim), len(coupes), len(pieds_ko)))
    for lst, nom in ((manque, 'manque'), (dim, 'dimension'), (coupes, 'coupée'), (pieds_ko, 'pieds')):
        for q in lst[:6]: print('  ', nom, q)
    ko += bool(manque) + bool(dim) + bool(coupes) + bool(pieds_ko)
    # résolution native : longueur de la vache debout / marche (E/O) mesurée dans le fichier @4x NATIF (aucun agrandissement : le @4x est le rendu direct)
    nat = []
    for e in idx['entrees']:
        if e['espece'] == 'vache' and e['pose'] == 'debout':
            a4 = _alpha_atlas(sortie, e, 4); W4_, H4_ = e['cellule_4x']
            for d in ('E', 'O'):
                di = e['directions'].index(d); m4 = a4[di * H4_:(di + 1) * H4_, 0:W4_] > 40; xs = np.where(m4.any(0))[0]; nat.append(int(xs.max() - xs.min() + 1))
    if nat:
        print('résolution native (@4x, sans agrandissement) : vache debout E/O de %d à %d px de long (exigence >= 96 px @2x équivalent = 192 px @4x natif) ; @2x %d-%d px' % (min(nat), max(nat), min(nat) // 2, max(nat) // 2)); ko += min(nat) < 192
    if longs:
        mn = min(l for _, l in longs); print('longueur de la vache (E/O, debout et marche, 4 gabarits) : mini %d px @2x = %.1f px @1x (exigence >= 60 px @1x)' % (mn, mn / 2)); ko += (mn / 2 < 60)
    # silhouettes : IoU entre gabarits (debout E frame 0) < 0.97 deux à deux
    sil = {}
    for e in idx['entrees']:
        if e['espece'] == 'vache' and e['pose'] == 'debout': sil[e['robes'][0]] = (e['gabarit'], _alpha_atlas(sortie, e)[e['directions'].index('E') * H:(e['directions'].index('E') + 1) * H, 0:W] > 40)
    def iou(a, b): return float((a & b).sum() / max(1, (a | b).sum()))
    ious = []; intra = []; par_gab = {}
    for r_, (g_, m_) in sil.items(): par_gab.setdefault(g_, []).append((r_, m_))
    gs = sorted(par_gab)
    for i_ in range(len(gs)):
        for j_ in range(i_ + 1, len(gs)): ious.append((gs[i_], gs[j_], iou(par_gab[gs[i_]][0][1], par_gab[gs[j_]][0][1])))
    for g_, lst in par_gab.items():
        for i_ in range(len(lst)):
            for j_ in range(i_ + 1, len(lst)): intra.append((lst[i_][0], lst[j_][0], iou(lst[i_][1], lst[j_][1])))
    print('silhouettes entre gabarits (IoU debout E) :', ' '.join('%s/%s %.3f' % q for q in ious), '(clones si 1,000 ; exigence < 0,97)'); ko += (not ious) or any(q[2] >= 0.97 for q in ious)
    print('silhouettes entre robes d un même gabarit (IoU debout E) :', ' '.join('%s/%s %.3f' % q for q in intra), '(clones si 1,000 ; exigence < 0,985 pour chaque paire)'); ko += (not intra) or any(q[2] >= 0.985 for q in intra)
    # marche / recule : appui sans patinage, saut de patte, boucle
    for e in idx['entrees']:
        if e['pose'] not in ('marche', 'recule') or 'pieds_px_2x' not in e: continue
        nfr = e['frames']; adv = e.get('avance_par_frame_m', 0); worst = 0.0; nst = 0; saut = 0.0; ppm = E['px_par_m_sol_2x']; cont = 0.0; nsw = 99; part2 = 0.0
        for d in e['directions']:
            vx, vy = DIR_VEC[d]; nx, ny = vx / math.hypot(vx, vy), vy / math.hypot(vx, vy); ex = (nx + ny) / math.sqrt(2) * ppm; ey = (nx - ny) / math.sqrt(2) * ppm * 0.5
            suite = {k_: [] for k_ in range(4)}
            for f in range(nfr):
                a = e['pieds_px_2x']['%d_%s' % (f, d)]; b = e['pieds_px_2x']['%d_%s' % ((f + 1) % nfr, d)]
                for k_, (p_, q) in enumerate(zip(a, b)):
                    suite[k_].append(math.hypot(q[0] - p_[0] + adv * ex, q[1] - p_[1] + adv * ey))
                for p_, q in zip(a, b):
                    rel = math.hypot(q[0] - p_[0] + adv * ex, q[1] - p_[1] + adv * ey)      # déplacement du sabot par rapport au corps, d'une frame à la suivante
                    saut = max(saut, rel)
                    if p_[2] < 0.02 and q[2] < 0.02: worst = max(worst, rel); nst += 1
            for k_, v_ in suite.items():      # continuité de l'envol : plusieurs frames de mouvement (pas un saut suivi d'un gel) ; max / moyenne des frames en mouvement <= 1,8
                mv = [x for x in v_ if x > 3.0]; mw = [x for x in v_ if x > 2.0]
                if mv: cont = max(cont, max(mv) / (sum(mv) / len(mv))); nsw = min(nsw, len(mw)); part2 = max(part2, sum(sorted(mw)[-2:]) / max(sum(mw), 1e-6))
        lim = 24.0 if e['pose'] == 'marche' else 40.0
        if e['pose'] == 'marche': ko += (nsw < 4 or part2 > 0.65)
        print('%s %s %s : appui sans patinage, écart max d\'un sabot posé %.2f px @2x sur %d paires (tolérance 1,5) ; plus grand saut d\'un sabot par rapport au corps %.1f px @2x en 1 frame (limite %d) ; envol en %d frames (>= 4 exigé), les 2 plus grandes frames portent %.0f %% du balancement (<= 65 %%), crête / moyenne %.2f (<= 1,8)' % (e['espece'], (e['robes'] or [''])[0], e['pose'], worst, nst, saut, lim, nsw, 100 * part2, cont)); ko += (worst > 1.5 or nst == 0 or saut > lim or (e['pose'] == 'marche' and cont > 1.8))
        r0 = (e['robes'] or [None])[0]; f2 = os.path.join(sortie, e['fichier_2x'].replace('{robe}', r0) if r0 else e['fichier_2x']); im = np.asarray(Image.open(f2).convert('RGBA')).astype(np.float32); Wc, Hc = e['cellule_2x']
        def cell(fi, di): return im[di * Hc:(di + 1) * Hc, fi * Wc:(fi + 1) * Wc]
        for di, d in enumerate(e['directions'][:1]):
            dif = [np.abs(cell(fi, di) - cell((fi + 1) % nfr, di)).mean() for fi in range(nfr)]
            print('   %s boucle : écart moyen entre frames voisines %s ; dernier -> premier %.2f (doit être du même ordre)' % (d, ' '.join('%.2f' % x for x in dif[:-1]), dif[-1])); ko += dif[-1] > 2.2 * max(dif[:-1])
    # vie à 1x : amplitude du contour entre frames
    for e in idx['entrees']:
        k = (e['espece'], e['pose'])
        if k not in SEUILS_VIE: continue
        seuil, mode, maxi = SEUILS_VIE[k]; amp, par_dir = amplitude_vie(sortie, e, mode)
        print('vie %s %s %s %s : amplitude du contour %.1f px @1x (seuil %.1f%s)' % (e['espece'], e.get('gabarit'), (e['robes'] or [''])[0], e['pose'], amp / 2, seuil, '' if maxi is None else ', maxi %.1f' % maxi)); ko += (amp / 2 < seuil) or (maxi is not None and amp / 2 > maxi)
    pb = {}
    for e in idx['entrees']:
        if e['espece'] == 'vache' and e['pose'] in ('boit', 'mange', 'rumine', 'leche'): pb.setdefault(e['pose'], []).append(part_pixels_changes(sortie, e))
    for po, v in pb.items(): print('vie vache %s : part des pixels qui changent entre frames voisines : mini %.1f %%, moyenne %.1f %% (boit exigé >= 8 %%)' % (po, 100 * min(v), 100 * float(np.mean(v)))); ko += (po == 'boit' and min(v) < 0.08)
    for e in idx['entrees']:
        if e['espece'] in ('veau', 'paire_biberon') and e['pose'] == 'tete_biberon':
            ec = ecart_machoire_min_dir(e); print('tétée %s %s : écart du bout de la mâchoire, PIRE direction (NE/SE/SO/NO) %.1f px @1x (exigé >= 5 dans chaque direction)' % (e['espece'], e['robes'][0], ec)); ko += ec < 5
    # têtes blanches : r07 (tête blanche) doit avoir la tête aussi claire que r03
    gx, gy, gz = np.meshgrid(np.linspace(-0.08, 0.08, 5), np.linspace(1.10, 1.40, 7), np.linspace(1.0, 1.30, 5)); Xs, Ys, Zs = gx.ravel(), gy.ravel(), gz.ravel(); lum = {}
    for R in ROBES: lum[R['id']] = float(np.mean(albedo_robe(R, Xs, Ys, Zs)))
    # robes : distinction à 100 % (@2x, vache debout E image 0, écart moyen de couleur 0-255 sur l'union des silhouettes, composé sur gris) ; paires jugées proches par l'audit v4 >= 45
    cols = {}
    for e in idx['entrees']:
        if e['espece'] == 'vache' and e['pose'] == 'debout':
            r = e['robes'][0]; im = Image.open(os.path.join(sortie, e['fichier_2x'].replace('{robe}', r))).convert('RGBA'); di = e['directions'].index('E'); c_ = im.crop((0, di * H, W, (di + 1) * H)); bgc = Image.new('RGBA', c_.size, (60, 64, 72, 255)); bgc.alpha_composite(c_); cols[r] = (np.asarray(bgc.convert('RGB')).astype(np.float32), np.asarray(c_)[..., 3] > 40)
    dmin = (1e9, None); faibles = []
    for a_, b_ in ((x, y) for x in sorted(cols) for y in sorted(cols) if x < y):
        u = cols[a_][1] | cols[b_][1]; dd = float(np.abs(cols[a_][0] - cols[b_][0])[u].mean())
        if dd < dmin[0]: dmin = (dd, (a_, b_))
        if dd < 40: faibles.append('%s/%s %.0f' % (a_, b_, dd))
    print('robes : écart de couleur minimal entre deux robes %.1f (%s) ; paires < 40 : %s ; robes noir-et-blanc : %d' % (dmin[0], dmin[1], ' '.join(faibles) or 'aucune', sum(1 for R in ROBES if R['base'][0] < 0.09 and R['cov'] < 1.2))); ko += dmin[0] < 30 or sum(1 for R in ROBES if R['base'][0] < 0.09 and R['cov'] < 1.2) > 4
    # frames d'éleveur : jamais identiques
    for e in idx['entrees']:
        if e['espece'] != 'eleveur_biberon' and e['espece'] != 'paire_biberon': continue
        at = np.asarray(Image.open(os.path.join(sortie, e['fichier_2x'].replace('{robe}', (e['robes'] or [''])[0]))).convert('RGBA')).astype(np.float32); Wc, Hc = e['cellule_2x']
        dmin = min(np.abs(at[di * Hc:(di + 1) * Hc, 0:Wc] - at[di * Hc:(di + 1) * Hc, Wc:2 * Wc]).mean() for di in range(len(e['directions'])))
        print('%s %s : écart moyen minimal entre frame 0 et 1 (toutes directions) %.2f (> 0,3 : pas figé)' % (e['espece'], e['pose'], dmin)); ko += dmin <= 0.3
    return 1 if ko else 0


def entree_de(idx, espece, pose, robe=None):
    for e in idx['entrees']:
        if e['espece'] == espece and e['pose'] == pose and (robe is None or not e.get('robes') or robe in e['robes']): return e
    return None


def planches(sortie=SORTIE, apercus=APERCUS):
    """Planches à 100 % (@2x pixel pour pixel) : une par pose/gabarit (frames x directions, première robe du gabarit), globale @1x (poses x 12 robes), marche et recule @1x, vie @1x (frames des poses animées), gabarits @1x, comparatif avec les vaches actuelles."""
    from PIL import Image, ImageDraw
    os.makedirs(apercus, exist_ok=True); idx = json.load(open(os.path.join(sortie, 'index.json'))); fond = (60, 64, 72)
    def charge(e, robe, sc):
        f = (e['fichier_%dx' % sc]).replace('{robe}', robe) if robe else e['fichier_%dx' % sc]; return Image.open(os.path.join(sortie, f)).convert('RGBA'), Image.open(os.path.join(sortie, e['ombre_%dx' % sc])).convert('RGBA')
    rang0 = {}
    for R in idx['robes']: rang0.setdefault(R['gabarit'], R['id'])
    for e in idx['entrees']:
        if e['espece'] == 'vache' and (e['robes'][0] != rang0[e['gabarit']] or e['gabarit'] != 'g2'): continue      # planche par pose pour le gabarit standard g2 (les 4 gabarits sont sur planche_gabarits et planche_300_robes)      # une planche par pose et par gabarit (première robe) ; les 12 robes sont sur les planches globales
        W, H = e['cellule_2x']; nfr = e['frames']; ds = e['directions']; robe = e['robes'][0] if e.get('robes') else None
        col, om = charge(e, robe, 2); sheet = Image.new('RGBA', (W * nfr, H * len(ds)), fond + (255,)); dr = ImageDraw.Draw(sheet)
        for di, d in enumerate(ds):
            for fi in range(nfr):
                box_ = (fi * W, di * H, (fi + 1) * W, (di + 1) * H); sheet.alpha_composite(om.crop(box_), (fi * W, di * H)); sheet.alpha_composite(col.crop(box_), (fi * W, di * H)); dr.text((fi * W + 4, di * H + 3), '%s %s %s %s f%d' % (e['espece'], e.get('gabarit', ''), e['pose'], d, fi), fill=(30, 30, 30, 255))
        sheet.convert('RGB').save(os.path.join(apercus, 'planche_%s_%s_%s.png' % (e['espece'], e.get('gabarit', 'std'), e['pose'])))
    W1, H1 = idx['cellule_1x']; rows = sorted({(e['espece'], e['pose']) for e in idx['entrees'] if e['espece'] in ('vache', 'veau')}, key=lambda q: (q[0] != 'vache', q[1]))
    sheet = Image.new('RGBA', (W1 * 12, H1 * len(rows)), fond + (255,))
    for ri, (esp, pose) in enumerate(rows):
        for qi, R in enumerate(idx['robes']):
            e = entree_de(idx, esp, pose, R['id'])
            if e is None: continue
            di = e['directions'].index('E') if 'E' in e['directions'] else e['directions'].index('SE')
            col, om = charge(e, R['id'], 1); box_ = (0, di * H1, W1, (di + 1) * H1); sheet.alpha_composite(om.crop(box_), (qi * W1, ri * H1)); sheet.alpha_composite(col.crop(box_), (qi * W1, ri * H1))
    sheet.convert('RGB').save(os.path.join(apercus, 'planche_globale_1x.png'))
    for nom in ('marche', 'recule'):
        e = entree_de(idx, 'vache', nom, 'r01')
        if not e: continue
        col, om = charge(e, 'r01', 1); sheet = Image.new('RGBA', (W1 * e['frames'], H1 * 8), fond + (255,))
        for di in range(8):
            for fi in range(e['frames']):
                box_ = (fi * W1, di * H1, (fi + 1) * W1, (di + 1) * H1); sheet.alpha_composite(om.crop(box_), (fi * W1, di * H1)); sheet.alpha_composite(col.crop(box_), (fi * W1, di * H1))
        sheet.convert('RGB').save(os.path.join(apercus, 'planche_%s_1x.png' % nom))
    # vie : toutes les frames de chaque pose animée, en vue SE puis de profil (E quand elle existe), @1x
    poses = [('vache', 'mange'), ('vache', 'boit'), ('vache', 'rumine'), ('vache', 'leche'), ('vache', 'couchee'), ('veau', 'tete_biberon'), ('paire_biberon', 'tete_biberon')]
    for nomv, dpref in (('vie_1x', 'SE'), ('vie_profil_1x', 'E')):
        sheet = Image.new('RGBA', (W1 * 6, H1 * len(poses)), fond + (255,))
        for ri, (esp, pose) in enumerate(poses):
            e = entree_de(idx, esp, pose, 'r01'); col, om = charge(e, (e['robes'] or [None])[0], 1); di = e['directions'].index(dpref if dpref in e['directions'] else 'SE')
            for fi in range(e['frames']):
                box_ = (fi * W1, di * H1, (fi + 1) * W1, (di + 1) * H1); sheet.alpha_composite(om.crop(box_), (fi * W1, ri * H1)); sheet.alpha_composite(col.crop(box_), (fi * W1, ri * H1))
        sheet.convert('RGB').save(os.path.join(apercus, 'planche_%s.png' % nomv))
    # gabarits : 4 silhouettes debout E, une robe par gabarit
    sheet = Image.new('RGBA', (W1 * 6, H1 * 2), fond + (255,))
    for gi, R in enumerate(idx['robes']):
        e = [q for q in idx['entrees'] if q['espece'] == 'vache' and q['pose'] == 'debout' and q['robes'][0] == R['id']][0]; col, om = charge(e, R['id'], 1); di = e['directions'].index('E'); box_ = (0, di * H1, W1, (di + 1) * H1)
        sheet.alpha_composite(om.crop(box_), ((gi % 6) * W1, (gi // 6) * H1)); sheet.alpha_composite(col.crop(box_), ((gi % 6) * W1, (gi // 6) * H1))
    sheet.convert('RGB').save(os.path.join(apercus, 'planche_gabarits_1x.png'))
    planches_300(sortie, apercus, idx)
    print('planches ->', apercus)


def planches_300(sortie, apercus, idx, fond=(60, 64, 72)):
    """Planches à 300 % de l'échelle @2x : le rendu natif @4x est agrandi 1,5 fois seulement (jamais plus), l'ombre douce @2x est étirée sous le sprite ; recadrage sur la silhouette."""
    from PIL import Image, ImageDraw
    def cellule(e, robe, fi, di, zoom=1.5):
        W4, H4 = e['cellule_4x']; W2, H2 = e['cellule_2x']
        f4 = e['fichier_4x'].replace('{robe}', robe) if robe else e['fichier_4x']; a4 = Image.open(os.path.join(sortie, f4)).convert('RGBA').crop((fi * W4, di * H4, (fi + 1) * W4, (di + 1) * H4))
        om = Image.open(os.path.join(sortie, e['ombre_2x'])).convert('RGBA').crop((fi * W2, di * H2, (fi + 1) * W2, (di + 1) * H2)).resize((W4, H4), Image.BICUBIC)
        c = Image.new('RGBA', (W4, H4), fond + (255,)); c.alpha_composite(om); c.alpha_composite(a4); return c.resize((int(W4 * zoom), int(H4 * zoom)), Image.LANCZOS)
    def recadre(c, box): return c.crop(box)
    def planche(nom, items, cols, box=(140, 170, 880, 640)):
        """items = [(entree, robe, frame, direction, légende)]"""
        bw, bh = box[2] - box[0], box[3] - box[1]; rows = (len(items) + cols - 1) // cols; sh = Image.new('RGB', (bw * cols, bh * rows), fond); dr = ImageDraw.Draw(sh)
        for i, (e, robe, fi, d, lg) in enumerate(items):
            if d not in e['directions']: d = [x for x in ('E', 'SE', 'NE', 'O', 'SO', 'NO', 'S', 'N') if x in e['directions']][0]; lg += ' [%s]' % d
            c = cellule(e, robe, fi, e['directions'].index(d)); sh.paste(recadre(c, box).convert('RGB'), ((i % cols) * bw, (i // cols) * bh)); dr.text(((i % cols) * bw + 6, (i // cols) * bh + 4), lg, fill=(230, 230, 230))
        sh.save(os.path.join(apercus, nom))
    V = lambda pose, robe='r01': entree_de(idx, 'vache', pose, robe)
    planche('planche_300_robes.png', [(V('debout', R['id']), R['id'], 0, 'E', '%s %s' % (R['id'], R['label'])) for R in idx['robes']], 3)
    planche('planche_300_robes_SE.png', [(V('debout', R['id']), R['id'], 0, 'SE', '%s SE' % R['id']) for R in idx['robes']], 3)
    planche('planche_300_directions.png', [(V('debout'), 'r01', 0, d, 'r01 debout %s' % d) for d in V('debout')['directions']], 3)
    planche('planche_300_poses.png', [(V('mange'), 'r01', 2, 'E', 'mange f2 E'), (V('boit'), 'r01', 3, 'SE', 'boit f3 SE'), (V('rumine'), 'r01', 1, 'E', 'rumine f1 E'), (V('couchee'), 'r01', 0, 'E', 'couchee f0 E'),
                                       (V('couchee'), 'r01', 2, 'SE', 'couchee f2 SE'), (V('traite'), 'r01', 0, 'E', 'traite f0 E'), (V('leche'), 'r01', 1, 'SE', 'leche f1 SE'), (V('recule'), 'r01', 1, 'E', 'recule f1 E'), (V('marche'), 'r01', 0, 'SE', 'marche f0 SE')], 3)
    mv = V('marche'); planche('planche_300_marche_E.png', [(mv, 'r01', fi, 'E', 'marche E f%d' % fi) for fi in range(mv['frames'])], 4, box=(140, 170, 880, 640))
    vx = lambda pose, robe='r01': entree_de(idx, 'veau', pose, robe); px_ = lambda pose, robe='r01': entree_de(idx, 'paire_biberon', pose, robe)
    items = [(vx('debout'), 'r01', 0, 'E', 'veau debout E'), (vx('tete_levee'), 'r01', 1, 'SE', 'veau tete levee SE'), (vx('tete_biberon'), 'r01', 1, 'E', 'veau tete biberon E'), (vx('marche'), 'r01', 3, 'E', 'veau marche E f3'),
             (px_('tete_biberon'), 'r01', 1, 'SE', 'paire tete_biberon SE'), (px_('tete_biberon'), 'r01', 2, 'NO', 'paire tete_biberon NO'), (px_('tete_levee'), 'r04', 1, 'SO', 'paire tete_levee SO r04'), (px_('tete_biberon'), 'r09', 0, 'NE', 'paire NE r09')]
    items = [q for q in items if q[0] is not None and q[3] in q[0]['directions']]
    planche('planche_300_veau_paire.png', items, 3, box=(140, 110, 880, 640))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--apercu', nargs=2, metavar=('ESPECE', 'POSE')); ap.add_argument('--livrer', action='store_true'); ap.add_argument('--verifier', action='store_true'); ap.add_argument('--planches', action='store_true')
    ap.add_argument('--espece', action='append', help='vache | veau | paire | eleveur (répétable)'); ap.add_argument('--pose', action='append'); ap.add_argument('--robe', type=int, default=0); ap.add_argument('--robes', help='ids de robes séparés par des virgules')
    ap.add_argument('--samples', type=int, default=14); ap.add_argument('--ssamples', type=int, default=8); ap.add_argument('--dirs'); ap.add_argument('--ech', type=int, default=ECH_RENDU); ap.add_argument('--sortie', default=SORTIE)
    ap.add_argument('--refaire', action='store_true'); ap.add_argument('--ss', type=int, default=1); ap.add_argument('--gabarit', action='append', help='g1 | g2 | g3 | g4 (répétable)')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    a = ap.parse_args(argv)
    if a.verifier: sys.exit(verifier(a.sortie))
    if a.planches: planches(a.sortie); return
    if a.livrer:
        livrer(a.espece, a.pose, a.robes.split(',') if a.robes else None, a.sortie, samples=a.samples, ssamples=a.ssamples, refaire=a.refaire, ss=a.ss, gabarits=a.gabarit); return
    if a.apercu:
        print(apercu(a.apercu[0], a.apercu[1], dirs=a.dirs.split(',') if a.dirs else None, robe=a.robe, samples=a.samples, ech=a.ech))


if __name__ == '__main__':
    main()
