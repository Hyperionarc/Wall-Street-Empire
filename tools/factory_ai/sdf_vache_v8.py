#!/usr/bin/env python3
"""sdf_vache_v8.py : sculpture procédurale d'une vache / d'un veau par CHAMPS DE DISTANCE (SDF) à union douce, puis maillage par marching cubes.

Pourquoi pas des tubes + remaillage voxel lissé (v1-v7) : l'union voxel + 95 passes de lissage efface toute anatomie (tube, boîte).
Ici chaque masse anatomique (côtes, épaule, cuisse, jarret, canon, boulet, onglons, mufle, arcade...) est un volume distinct qui fusionne avec ses voisins par un min doux
dont le rayon de raccord est choisi masse par masse ; les creux (pli du flanc, sillon des côtes, orbite, narines, fente de la bouche) sont des soustractions douces.

Repère « adulte au repos » (unités de la v7, avant mise à l'échelle par le profil) : x latéral (gauche +), y vers l'avant, z vers le haut ; sol z = 0.
Ce module ne dépend que de numpy ; scikit-image n'est requis que pour mailler (interpréteur du venv /root/imggen/venv). Les modules bpy l'appellent par sous-processus et mettent le résultat en cache.
Mesures de référence (voir RECHERCHE_VACHES_V8.md) : hauteur au garrot 140-145 cm, largeur de hanches ~51-53 cm, poids 590-700 kg ; veau de 3 mois : garrot 91-96 cm, ~110-130 kg.
"""
import math, sys, json, os, hashlib
import numpy as np

# ---------------------------------------------------------------------------------------------------------------------------------------------------------
#  Constantes d'ancrage partagées avec le module bpy (squelette, poses, robes)
# ---------------------------------------------------------------------------------------------------------------------------------------------------------
PIV = dict(pelvis=(0, -0.70, 1.10), spine=(0, -0.15, 1.05), chest=(0, 0.30, 1.05), neck=(0, 0.58, 1.20), head=(0, 1.01, 1.31), jaw=(0, 1.09, 1.215))
LEG_PTS = {   # hanche/épaule, genou ou jarret, boulet, bout du sabot (sol)
    'f': [(0.19, 0.46, 1.08), (0.175, 0.52, 0.50), (0.175, 0.535, 0.130), (0.175, 0.625, 0.0)],
    'h': [(0.23, -0.60, 1.18), (0.19, -0.92, 0.58), (0.17, -0.81, 0.130), (0.17, -0.72, 0.0)],
}
POLL = np.array([0.0, 1.10, 1.345])                       # sommet du crâne (derrière les boutons de cornes)
_PITCH = math.radians(37.0)
EY = np.array([0.0, math.cos(_PITCH), -math.sin(_PITCH)])   # axe de la face (du crâne vers le mufle)
EZ = np.array([0.0, math.sin(_PITCH), math.cos(_PITCH)])    # normale du front (vers l'avant-haut)
EX = np.array([1.0, 0.0, 0.0])


def head_pt(x, l, u, hs=1.0):
    """Point du repère de tête (x latéral, l le long de la face depuis le crâne, u hors du plan du front) -> repère de repos adulte. hs : échelle de tête autour du crâne."""
    return POLL + (EX * x + EY * l + EZ * u) * hs


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
#  Champ
# ---------------------------------------------------------------------------------------------------------------------------------------------------------
def smin(a, b, k):
    if k <= 1e-9: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def _rot_cols(ax_y, lat=(1.0, 0.0, 0.0)):
    """Repère local d'une ellipsoïde inclinée : y' = axe long (ax_y), x' = latéral (le plus proche de `lat`), z' = perpendiculaire dans le plan. Demi-axes à donner dans l'ordre (latéral, long, perpendiculaire)."""
    y = np.asarray(ax_y, float); y = y / np.linalg.norm(y)
    x = np.asarray(lat, float); x = x - y * (x @ y); x = x / np.linalg.norm(x); z = np.cross(x, y); return np.column_stack([x, y, z])


class Champ:
    def __init__(s, lo, hi, h, sym=True):
        """lo, hi : boîte ; sym=True : x de 0 à hi[0] (demi-espace droit, la symétrie est appliquée à la fin)."""
        s.sym = sym; s.h = h; s.lo = np.array(lo, float); n = np.ceil((np.array(hi, float) - s.lo) / h).astype(int) + 1; s.n = n
        s.ax = [s.lo[i] + h * np.arange(n[i]) for i in range(3)]
        s.f = np.full(tuple(n), 1.0, np.float32)

    def _box(s, blo, bhi, m):
        sl = []
        for i in range(3):
            a = int(math.floor((blo[i] - m - s.lo[i]) / s.h)); b = int(math.ceil((bhi[i] + m - s.lo[i]) / s.h)) + 1
            a = max(a, 0); b = min(b, s.n[i])
            if a >= b: return None
            sl.append(slice(a, b))
        return tuple(sl)

    def _coords(s, sl):
        return (s.ax[0][sl[0]][:, None, None], s.ax[1][sl[1]][None, :, None], s.ax[2][sl[2]][None, None, :])

    def union(s, prim, k=0.03, pair=False):
        """prim : objet avec .bbox() et .d(X, Y, Z). pair : la primitive est dupliquée par symétrie x -> -x."""
        blo, bhi = prim.bbox(); m = k + 2 * s.h
        sl = s._box(blo, bhi, m) if not pair else s._box(blo, bhi, m)
        slm = None
        if pair:                     # le miroir peut entrer dans le demi-espace droit s'il passe près du plan x = 0
            mlo = np.array([-bhi[0], blo[1], blo[2]]); mhi = np.array([-blo[0], bhi[1], bhi[2]]); slm = s._box(mlo, mhi, m)
        for slx, mirror in ((sl, False), (slm, True)):
            if slx is None: continue
            X, Y, Z = s._coords(slx); d = prim.d(-X if mirror else X, Y, Z) if mirror else prim.d(X, Y, Z)
            cur = s.f[slx]; s.f[slx] = smin(cur, d.astype(np.float32), k)
        return s

    def carve(s, prim, k=0.02, pair=False):
        blo, bhi = prim.bbox(); m = k + 2 * s.h
        for mirror in ((False, True) if pair else (False,)):
            if mirror: lo_ = np.array([-bhi[0], blo[1], blo[2]]); hi_ = np.array([-blo[0], bhi[1], bhi[2]])
            else: lo_, hi_ = blo, bhi
            sl = s._box(lo_, hi_, m)
            if sl is None: continue
            X, Y, Z = s._coords(sl); d = prim.d(-X, Y, Z) if mirror else prim.d(X, Y, Z)
            cur = s.f[sl]; s.f[sl] = smax(cur, -d.astype(np.float32), k)
        return s

    def maille(s):
        """Marching cubes sur le champ symétrisé. Renvoie (V, F) en mètres (repère de repos)."""
        from skimage import measure
        f = s.f; full = np.concatenate([f[:0:-1], f], axis=0) if s.sym else f      # x de -hi à +hi
        x0 = -s.ax[0][-1] if s.sym else s.lo[0]
        V, F, _, _ = measure.marching_cubes(full, level=0.0, spacing=(s.h, s.h, s.h), allow_degenerate=False)
        V = V + np.array([x0, s.lo[1], s.lo[2]]); return V.astype(np.float64), F.astype(np.int64)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
#  Primitives
# ---------------------------------------------------------------------------------------------------------------------------------------------------------
class Ell:
    """Ellipsoïde de centre c, demi-axes r (dans le repère local), orientation R (colonnes = axes locaux) ou None."""
    def __init__(s, c, r, R=None):
        s.c = np.asarray(c, float); s.r = np.asarray(r, float); s.R = None if R is None else np.asarray(R, float)
    def bbox(s):
        m = float(s.r.max()) * 1.0; return s.c - m, s.c + m
    def d(s, X, Y, Z):
        qx, qy, qz = X - s.c[0], Y - s.c[1], Z - s.c[2]
        if s.R is not None:
            R = s.R; lx = qx * R[0, 0] + qy * R[1, 0] + qz * R[2, 0]; ly = qx * R[0, 1] + qy * R[1, 1] + qz * R[2, 1]; lz = qx * R[0, 2] + qy * R[1, 2] + qz * R[2, 2]
        else: lx, ly, lz = qx, qy, qz
        rx, ry, rz = s.r
        k0 = np.sqrt((lx / rx) ** 2 + (ly / ry) ** 2 + (lz / rz) ** 2) + 1e-9
        k1 = np.sqrt((lx / (rx * rx)) ** 2 + (ly / (ry * ry)) ** 2 + (lz / (rz * rz)) ** 2) + 1e-9
        return k0 * (k0 - 1.0) / k1


class Cone:
    """Cône arrondi (capsule effilée) de a à b, rayons r1 -> r2 ; ax, ay : étirement des sections selon x et y du monde (sections elliptiques : pattes)."""
    def __init__(s, a, b, r1, r2, ax=1.0, ay=1.0):
        s.a = np.asarray(a, float); s.b = np.asarray(b, float); s.r1 = r1; s.r2 = r2; s.ax = ax; s.ay = ay
    def bbox(s):
        m = max(s.r1, s.r2) * max(s.ax, s.ay, 1.0); lo = np.minimum(s.a, s.b) - m; hi = np.maximum(s.a, s.b) + m; return lo, hi
    def d(s, X, Y, Z):
        sc = np.array([s.ax, s.ay, 1.0]); a = s.a * sc; b = s.b * sc
        px = X * sc[0] - a[0]; py = Y * sc[1] - a[1]; pz = Z - a[2]
        ba = b - a; l2 = float(ba @ ba); rr = s.r1 - s.r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
        yy = px * ba[0] + py * ba[1] + pz * ba[2]; zz = yy - l2
        vx = px * l2 - ba[0] * yy; vy = py * l2 - ba[1] * yy; vz = pz * l2 - ba[2] * yy; x2 = vx * vx + vy * vy + vz * vz
        y2 = yy * yy * l2; z2 = zz * zz * l2; kk = np.sign(rr) * rr * rr * x2
        c1 = np.sqrt(x2 + z2) * il2 - s.r2; c2 = np.sqrt(x2 + y2) * il2 - s.r1; c3 = (np.sqrt(x2 * a2 * il2) + yy * rr) * il2 - s.r1
        d = np.where(np.sign(zz) * a2 * z2 > kk, c1, np.where(np.sign(yy) * a2 * y2 < kk, c2, c3))
        return d * min(1.0, s.ax, s.ay) if min(s.ax, s.ay) < 1.0 else d


class Plan:
    """Demi-espace : d = (n . p) - o (négatif du côté -n) ; utile pour aplatir (semelle des sabots) ou creuser un sillon fin avec Tranche."""
    def __init__(s, n, o, lo, hi): s.n = np.asarray(n, float) / np.linalg.norm(n); s.o = o; s.lo = np.asarray(lo, float); s.hi = np.asarray(hi, float)
    def bbox(s): return s.lo, s.hi
    def d(s, X, Y, Z): return X * s.n[0] + Y * s.n[1] + Z * s.n[2] - s.o


class Tronc:
    """Tronc par sections : à chaque station y, une section en « poire » de demi-largeur w, de haut zt, de bas zb, la plus large à zw (exposants nt dessus, nb dessous). Le champ est interpolé en y
    (table lissée) puis f = (|x|/w)^n + (|z-zw|/h)^n - 1 ; d = f / |grad f| (estimation de distance au premier ordre)."""
    def __init__(s, stations, lissage=0.10, pas=0.005):
        st = np.array(stations, float); ys = np.arange(st[0, 0], st[-1, 0] + pas, pas)
        s.ys = ys; s.t = {}
        names = ['zt', 'zb', 'zw', 'w', 'nt', 'nb']
        for i, nm in enumerate(names):
            v = np.interp(ys, st[:, 0], st[:, 1 + i]); k = max(1, int(lissage / pas)); ker = np.hanning(2 * k + 1); ker /= ker.sum()
            vp = np.pad(v, (k, k), mode='edge'); s.t[nm] = np.convolve(vp, ker, mode='valid')
        s.y0, s.y1 = float(ys[0]), float(ys[-1])
    def bbox(s):
        return np.array([0.0, s.y0 - 0.1, 0.0]), np.array([float(s.t['w'].max()) + 0.05, s.y1 + 0.1, float(s.t['zt'].max()) + 0.05])
    def d(s, X, Y, Z):
        yv = Y.reshape(-1)
        P = {nm: np.interp(yv, s.ys, s.t[nm]).reshape(1, -1, 1).astype(np.float32) for nm in s.t}
        qz = Z - P['zw']; up = qz >= 0
        hh = np.where(up, P['zt'] - P['zw'], P['zw'] - P['zb']); n = np.where(up, P['nt'], P['nb']); w = P['w']
        ax_ = np.abs(X) / w; az = np.abs(qz) / hh
        f = ax_ ** n + az ** n - 1.0
        gx = n * (ax_ ** (n - 1.0)) / w; gz = n * (az ** (n - 1.0)) / hh; g = np.sqrt(gx * gx + gz * gz) + 1e-6
        d = f / g * 0.92
        dy = np.maximum(s.y0 - Y, Y - s.y1)
        return np.where(dy > 0, np.sqrt(np.maximum(d, 0) ** 2 + dy ** 2) + np.minimum(d, 0) * 0 + 0, d) if False else _ext(d, dy)


def _ext(d, dy):
    """Extrusion bornée en y : combine la distance de section d et l'excès en y (dy > 0 hors de [y0, y1])."""
    a = d; b = dy
    return np.minimum(np.maximum(a, b), 0.0) + np.sqrt(np.maximum(a, 0.0) ** 2 + np.maximum(b, 0.0) ** 2)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
#  Anatomie
# ---------------------------------------------------------------------------------------------------------------------------------------------------------
HR = np.column_stack([EX, EY, EZ])          # repère de la tête (colonnes : latéral, le long de la face, normale du front)


def corps(p):
    """Maillage « corps » : tronc, cou, tête (sans mâchoire inférieure ni oreilles), pattes jusqu'aux onglons, pis, trayons. p : emb, cou, relief, pis, tete, calf, voxel."""
    h = p.get('voxel', 0.012); E = p.get('emb', 1.0); C = p.get('cou', 1.0); rel = (p.get('relief', 1.22) - 1.0) / 0.22; PS = p.get('pis', 1.0); hs = p.get('tete', 1.0); calf = p.get('calf', False)
    ch = Champ((0.0, -1.16, -0.03), (0.40, 1.58, 1.62), h)
    # ---- tronc (tonneau + croupe) ----
    st = [(-1.09, 1.300, 1.190, 1.24, 0.030, 2.0, 2.0), (-1.03, 1.372, 1.140, 1.26, 0.100, 2.0, 2.0), (-0.93, 1.410, 1.070, 1.28, 0.172, 1.9, 2.0), (-0.80, 1.434, 1.000, 1.25, 0.226, 1.9, 2.0),
          (-0.60, 1.452 + 0.004 * rel, 0.900, 1.20, 0.250, 1.9, 2.0), (-0.40, 1.438, 0.770, 1.10, 0.292, 1.9, 2.0), (-0.18, 1.424 - 0.004 * rel, 0.665, 1.00, 0.322 * E, 1.95, 2.0),
          (0.05, 1.420 - 0.004 * rel, 0.636, 0.98, 0.330 * E, 1.95, 2.0), (0.28, 1.440, 0.640, 1.00, 0.300, 1.9, 2.0), (0.46, 1.462 + 0.006 * rel, 0.672, 1.04, 0.250, 1.8, 2.0),
          (0.62, 1.445, 0.770, 1.10, 0.200, 1.9, 2.0), (0.78, 1.380, 0.960, 1.19, 0.115, 2.0, 2.0), (0.86, 1.300, 1.090, 1.20, 0.040, 2.0, 2.0)]
    ch.union(Tronc(st), 0.0)
    ch.union(Cone((0, 0.50, 1.424), (0, -0.55, 1.403), 0.024, 0.022), 0.11)                                                              # ligne des vertèbres
    ch.union(Cone((0, -0.55, 1.403), (0, -1.02, 1.330), 0.022, 0.030), 0.10)
    ch.union(Ell((0.228, -0.56, 1.385 + 0.005 * rel), (0.034 + 0.005 * rel, 0.085, 0.028)), 0.10, pair=True)                             # pointes de hanche
    ch.union(Ell((0.083, -1.015, 1.262), (0.038, 0.055, 0.045)), 0.04, pair=True)                                                       # ischions
    ch.union(Ell((0.0, -1.035, 1.325), (0.028, 0.05, 0.04)), 0.03)                                                                      # naissance de la queue
    # ---- épaule, poitrail, coude ----
    Rsc = _rot_cols((0, 0.21, -0.41))
    ch.union(Ell((0.165, 0.53, 1.19), (0.045, 0.28, 0.13), Rsc), 0.12, pair=True)                                                       # muscle de l'omoplate
    ch.union(Ell((0.180, 0.58, 0.97), (0.070, 0.11, 0.14)), 0.08, pair=True)                                                            # pointe de l'épaule
    ch.union(Ell((0.0, 0.52, 0.79), (0.13, 0.18, 0.13)), 0.10)                                                                          # poitrail
    ch.union(Ell((0.200, 0.31, 0.78), (0.066, 0.082, 0.072)), 0.05, pair=True)                                                          # coude
    # ---- cou ----
    for (y, z, r) in ((0.46, 1.20, (0.150, 0.20, 0.265)), (0.68, 1.235, (0.122, 0.22, 0.205)), (0.90, 1.285, (0.098, 0.20, 0.155)), (1.06, 1.312, (0.088, 0.13, 0.115))):
        ch.union(Ell((0, y, z), (r[0] * C, r[1], r[2] * (0.6 + 0.4 * C))), 0.10)
    ch.union(Ell((0.0, 0.76, 1.05), (0.040, 0.18, 0.045)), 0.07)                                                                        # fanon
    ch.union(Ell((0.105, 0.80, 1.17), (0.040, 0.30, 0.085), _rot_cols((0, 1, 0.0))), 0.06, pair=True)                                   # bourrelet latéral du cou
    # ---- pattes avant ----
    fx = LEG_PTS['f'][1][0]; jc = 1.22 if calf else 1.0
    ch.union(Cone((0.20, 0.33, 0.77), (0.178, 0.51, 0.52), 0.080, 0.054, 0.92, 1.0), 0.05, pair=True)                                    # avant-bras
    ch.union(Ell((0.192, 0.42, 0.66), (0.054, 0.082, 0.125)), 0.04, pair=True)
    ch.union(Ell((fx, 0.525, 0.505), (0.058 * jc, 0.066 * jc, 0.068 * jc)), 0.03, pair=True)                                                           # genou
    ch.union(Cone((fx, 0.525, 0.47), (fx, 0.538, 0.135), 0.035, 0.039, 0.85, 0.78), 0.02, pair=True)                                    # canon
    ch.union(Ell((fx, 0.50, 0.30), (0.022, 0.022, 0.14)), 0.03, pair=True)                                                              # tendons
    ch.union(Ell((fx, 0.540, 0.128), (0.044 * jc, 0.052 * jc, 0.047 * jc)), 0.02, pair=True)                                                           # boulet
    ch.union(Ell((fx, 0.50, 0.080), (0.016, 0.018, 0.020)), 0.01, pair=True)                                                            # ergot
    ch.union(Cone((fx, 0.545, 0.12), (fx, 0.595, 0.062), 0.037, 0.041, 0.90, 1.0), 0.02, pair=True)                                      # paturon
    _sabot(ch, fx, 0.628, 1.0)
    # ---- pattes arrière ----
    hx = LEG_PTS['h'][1][0]
    ch.union(Ell((0.150, -0.905, 1.00), (0.100, 0.32, 0.150), _rot_cols((0, -0.10, -1.0))), 0.08, pair=True)                           # fesse (semi-tendineux / biceps)
    ch.union(Ell((0.215, -0.60, 1.03), (0.088, 0.27, 0.165), _rot_cols((0, 0.12, -1.0))), 0.08, pair=True)                             # quadriceps
    ch.union(Ell((0.205, -0.60, 0.835), (0.075, 0.11, 0.105)), 0.05, pair=True)                                                         # grasset
    ch.union(Cone((0.175, -0.86, 0.86), (0.168, -0.955, 0.605), 0.095, 0.052, 0.90, 0.78), 0.06, pair=True)                             # jambe (gastrocnémien)
    ch.union(Cone((0.176, -0.995, 0.80), (0.172, -0.972, 0.60), 0.024, 0.032), 0.03, pair=True)                                         # tendon d'Achille
    ch.union(Ell((0.176, -0.960, 0.596), (0.050 * jc, 0.064 * jc, 0.076 * jc)), 0.03, pair=True)                                                       # jarret
    ch.union(Cone((0.177, -0.992, 0.665), (0.177, -0.985, 0.56), 0.029, 0.032), 0.02, pair=True)                                        # pointe du jarret
    ch.union(Cone((hx, -0.925, 0.57), (hx, -0.812, 0.135), 0.035, 0.040, 0.85, 0.78), 0.02, pair=True)                                  # canon
    ch.union(Ell((hx, -0.808, 0.128), (0.044 * jc, 0.052 * jc, 0.047 * jc)), 0.02, pair=True)                                                          # boulet
    ch.union(Cone((hx, -0.808, 0.12), (hx, -0.762, 0.062), 0.037, 0.041, 0.90, 1.0), 0.02, pair=True)
    _sabot(ch, hx, -0.715, 0.95)
    # ---- pis ----
    ps = PS if not calf else 0.0
    if ps > 0:
        ch.union(Ell((0.088, -0.44, 0.665), (0.098, 0.125, 0.135 * ps)), 0.05, pair=True); ch.union(Ell((0.095, -0.665, 0.715), (0.108, 0.140, 0.165 * ps)), 0.05, pair=True)
        ch.union(Ell((0.0, -0.56, 0.80), (0.13, 0.26, 0.10)), 0.07)
        ch.carve(Ell((0.0, -0.57, 0.47), (0.008, 0.30, 0.22)), 0.02)                                                                     # sillon médian
        for (x, y, z0) in ((0.075, -0.435, 0.545), (0.080, -0.665, 0.555)):
            ch.union(Cone((x, y, z0), (x, y, z0 - 0.075), 0.018, 0.0135), 0.018, pair=True)
    # ---- creux : pli du flanc ----
    ch.carve(Ell((0.30, -0.47, 0.99), (0.075, 0.20, 0.05), _rot_cols((0, 0.35, -1.0))), 0.05, pair=True)
    for i_ in range(9):                                                                                                                  # sillons des côtes (vache laitière : côtes visibles)
        y = 0.36 - 0.085 * i_; xs = 0.322 * E + 0.001 * i_
        ch.carve(Ell((xs + 0.016, y, 1.00), (0.016 + 0.002 * rel, 0.011, 0.20), _rot_cols((0, -0.30, -1.0))), 0.018, pair=True)
    _tete(ch, hs, calf)
    return ch


def _sabot(ch, x, ytip, sc):
    """Onglons : deux coques jointives (fente médiane), semelle plane à z = 0."""
    for sd in (-1, 1):
        cx = x + sd * 0.0215 * sc
        ch.union(Ell((cx, ytip - 0.050, 0.036), (0.0265 * sc, 0.060 * sc, 0.042 * sc), _rot_cols((0, 1, -0.40))), 0.012)
    ch.carve(Plan((0, 0, 1), 0.0, (-1, -2, -0.2), (1, 2, 0.002)), 0.004)


def _tete(ch, hs, calf):
    P = lambda x, l, u: head_pt(x, l, u, hs)
    def E(c, r, k, pair=False): ch.union(Ell(c, np.array(r) * hs, HR), k, pair=pair)
    E(P(0, 0.07, -0.078), (0.100, 0.110, 0.098), 0.04)                      # crâne
    E(P(0, 0.035, -0.020), (0.082, 0.05, 0.040), 0.03)                      # front bombé entre les bourgeons de cornes
    ch.union(Cone(P(0, 0.10, -0.064), P(0, 0.44, -0.070), 0.050 * hs, 0.058 * hs, 0.78), 0.03)       # chanfrein
    E(P(0.052, 0.240, -0.115), (0.036, 0.125, 0.066), 0.05, pair=True)       # joues / maxillaire
    E(P(0.078, 0.085, -0.140), (0.038, 0.072, 0.092), 0.05, pair=True)       # masséter
    E(P(0, 0.468, -0.066), (0.094, 0.060, 0.054), 0.04)                     # mufle
    E(P(0, 0.484, -0.100), (0.078, 0.044, 0.026), 0.03)                     # lèvre supérieure
    E(P(0.094, 0.162, -0.034), (0.026, 0.040, 0.024), 0.03, pair=True)       # arcade sourcilière
    E(P(0.070, -0.022, -0.022), (0.010, 0.010, 0.010), 0.010, pair=True)     # bourgeons de cornes
    ch.carve(Ell(P(0.096, 0.152, -0.048), np.array((0.024, 0.030, 0.027)) * hs, HR), 0.012, pair=True)   # orbite
    ch.carve(Ell(P(0.040, 0.528, -0.080), np.array((0.016, 0.026, 0.021)) * hs, HR), 0.010, pair=True)    # narines


def machoire(p):
    """Mâchoire inférieure (pièce rigide articulée au condyle) : branches de la mandibule, menton, lèvre inférieure."""
    h = p.get('voxel', 0.012) * 0.8; hs = p.get('tete', 1.0)
    ch = Champ((0.0, 0.92, 0.78), (0.16, 1.52, 1.30), h)
    P = lambda x, l, u: head_pt(x, l, u, hs)
    ch.union(Cone(P(0.062, 0.085, -0.125), P(0.056, 0.20, -0.168), 0.034 * hs, 0.030 * hs, 0.85), 0.03, pair=True)
    ch.union(Cone(P(0.056, 0.20, -0.168), P(0.046, 0.43, -0.148), 0.030 * hs, 0.026 * hs, 0.85), 0.03, pair=True)
    ch.union(Ell(P(0, 0.462, -0.132), np.array((0.066, 0.046, 0.030)) * hs, HR), 0.03)
    ch.union(Ell(P(0, 0.235, -0.168), np.array((0.050, 0.15, 0.030)) * hs, HR), 0.04)
    return ch


def oreille(p, sd=1):
    """Oreille gauche (sd=+1) ou droite (-1) en coordonnées de repos : feuille ovale concave, base épaisse ; l'articulation est au point `ear_base`."""
    h = p.get('voxel', 0.012) * 0.6; hs = p.get('tete', 1.0); es = p.get('oreille', 1.0)
    b = ear_base(hs)
    ch = Champ((b[0] - 0.02, b[1] - 0.16, b[2] - 0.12), (b[0] + 0.34, b[1] + 0.16, b[2] + 0.12), h, sym=False)
    L = 0.115 * es * hs ** 0.5
    ax = np.array([1.0, -0.28, -0.70]); ax /= np.linalg.norm(ax); R = _rot_cols(ax, (0, 1, 0)); R = np.column_stack([R[:, 1] * 0 + R[:, 1], R[:, 0], R[:, 2]]) if False else _rot_cols(ax, (0, 1, 0))
    c = b + ax * (0.020 + L)
    ch.union(Ell(c, (0.058 * es, L, 0.0085), R), 0.010)                                         # lame : (fore-aft, long, épaisseur) dans le repère _rot_cols(ax)
    ch.union(Ell(b + ax * 0.030, (0.026, 0.040, 0.020), R), 0.012)                               # base charnue
    ch.carve(Ell(c + np.array([0, 0.002, 0.014]), (0.036 * es, L * 0.78, 0.010), R), 0.010)       # conque
    V, F = ch.maille()
    if sd < 0: V = V * np.array([-1, 1, 1]); F = F[:, ::-1]
    return V, F


def ear_base(hs=1.0):
    return head_pt(0.092, 0.018, -0.040, hs)


def maille_parties(p):
    out = {}
    out['corps'] = corps(p).maille()
    out['machoire'] = machoire(p).maille()
    out['oreille_g'] = oreille(p, 1); out['oreille_d'] = oreille(p, -1)
    return out


def main():
    import time
    t = time.time(); p = json.load(open(sys.argv[1])); out = maille_parties(p)
    np.savez_compressed(sys.argv[2], **{k + '_V': v[0] for k, v in out.items()}, **{k + '_F': v[1] for k, v in out.items()})
    print('ok', {k: (len(v[0]), len(v[1])) for k, v in out.items()}, '%.1f s' % (time.time() - t))


if __name__ == '__main__': main()
