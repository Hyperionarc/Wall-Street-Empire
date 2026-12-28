"""Bibliothèque de champs 2D PÉRIODIQUES (numpy) pour les tuiles de terrain AAA (?terrain=aaa).

Une tuile = 10 m x 10 m (une case du jeu), NB = 1024 texels (≈ 1 cm). Tous les bruits sont périodiques sur la tuile : deux tuiles voisines partagent le même
fond. Les détails propres à une variante (fissures, réparations, taches, plaques) sont multipliés par un masque qui s'éteint près du bord, et les dalles / joints
sont alignés sur la grille de la tuile (joint centré sur le bord) : l'assemblage ne montre aucun raccord.
Les champs sont calculés sur une grille étendue d'une marge PAD (rendu légèrement plus grand que le losange : le jeu rogne au losange).
Procédural pur : aucune texture téléchargée, aucune licence à reprendre.
"""
import numpy as np

NB = 1024            # texels par tuile (10 m)
PAD = 24             # marge de chaque côté (texels)
NE = NB + 2 * PAD    # taille de la grille étendue
RES = 10.0 / NB      # m par texel
# coordonnées monde (m) de la grille étendue : X (colonnes), Y (lignes) ; origine au centre de la tuile
AX = (np.arange(NE) - PAD + 0.5) * RES - 5.0
X, Y = np.meshgrid(AX, AX)


def ext(a):
    """Étend un champ périodique NB x NB à la grille étendue (enroulement)."""
    return np.pad(a, [(PAD, PAD), (PAD, PAD)] + [(0, 0)] * (a.ndim - 2), mode='wrap')


def _smooth(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def vnoise(cells, seed, aniso=(1, 1), n=NB):
    """Bruit de valeur périodique (cells x cells mailles, éventuellement différent selon X et Y), valeurs dans [0, 1]."""
    cx, cy = max(1, int(cells * aniso[0])), max(1, int(cells * aniso[1]))
    r = np.random.default_rng(seed); g = r.random((cy, cx))
    u = (np.arange(n) + 0.5) / n
    fx = u * cx; fy = u * cy
    ix = np.floor(fx).astype(int); iy = np.floor(fy).astype(int)
    tx = _smooth(fx - ix)[None, :]; ty = _smooth(fy - iy)[:, None]
    ix1 = (ix + 1) % cx; iy1 = (iy + 1) % cy
    a = g[iy][:, ix]; b = g[iy][:, ix1]; c = g[iy1][:, ix]; d = g[iy1][:, ix1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(cells, octs, seed, gain=0.5, aniso=(1, 1)):
    tot = np.zeros((NB, NB)); amp = 1.0; s = 0.0
    for o in range(octs):
        tot += amp * vnoise(cells * 2 ** o, seed + 101 * o, aniso); s += amp; amp *= gain
    return tot / s


def voronoi(cells, seed, n=NB):
    """Cellulaire périodique : (F1, F2, id aléatoire [0,1[) ; distances en unités de maille."""
    r = np.random.default_rng(seed)
    pts = r.random((cells, cells, 2)); ids = r.random((cells, cells))
    u = (np.arange(n) + 0.5) / n * cells
    gx, gy = np.meshgrid(u, u)
    ix = np.floor(gx).astype(int); iy = np.floor(gy).astype(int)
    f1 = np.full((n, n), 9.0); f2 = np.full((n, n), 9.0); idn = np.zeros((n, n))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            jx = (ix + dx) % cells; jy = (iy + dy) % cells
            px = ix + dx + pts[jy, jx, 0]; py = iy + dy + pts[jy, jx, 1]
            d = np.hypot(gx - px, gy - py)
            m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); idn = np.where(m, ids[jy, jx], idn); f1 = np.where(m, d, f1)
    return f1, f2, idn


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def edge_mask(marge=1.3):
    """1 à l'intérieur, 0 sur le bord de la tuile (sur la grille étendue) : les détails de variante s'y éteignent."""
    d = 5.0 - np.maximum(np.abs(X), np.abs(Y))
    return smoothstep(0.0, marge, d)


def hash2(ix, iy, seed=0):
    """Aléa déterministe [0,1[ par cellule entière (tableaux)."""
    h = (ix * 374761393 + iy * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / float(0x1000000)


def slabs(sx, sy, joint, seed, off=(0.0, 0.0), bond=False):
    """Grille de dalles sx x sy (m) alignée sur le bord de la tuile (joints en 0, ±sx, ...). Renvoie (distance au joint en m [0 au centre du joint], id de dalle [0,1[, indices)."""
    px = (X + 5.0 + off[0]); py = (Y + 5.0 + off[1])
    row = np.floor(py / sy)
    if bond:   # appareil à joints décalés d'une rangée sur deux
        px = px + (row % 2) * sx / 2
    col = np.floor(px / sx)
    fx = px - col * sx; fy = py - row * sy
    dj = np.minimum(np.minimum(fx, sx - fx), np.minimum(fy, sy - fy))
    # indices enroulés sur la tuile pour que les tuiles voisines restent cohérentes
    nx = int(round(10 / sx)); ny = int(round(10 / sy))
    cid = hash2(col.astype(np.int64) % max(nx, 1) if not bond else col.astype(np.int64) % (nx + 1), row.astype(np.int64) % max(ny, 1), seed)
    return dj, cid, col, row, fx, fy


def blob(cx, cy, rx, ry, rot=0.0, soft=0.3, wob=None):
    """Masque elliptique doux (taches, flaques) sur la grille étendue."""
    c, s = np.cos(rot), np.sin(rot)
    dx = X - cx; dy = Y - cy
    u = (dx * c + dy * s) / rx; v = (-dx * s + dy * c) / ry
    d = np.sqrt(u * u + v * v)
    if wob is not None: d = d * (0.85 + 0.3 * wob)
    return 1.0 - smoothstep(1.0 - soft, 1.0, d)


def crack(rng, x0, y0, ang, length, width=0.012, branch=0.35, step=0.04, wob=0.35):
    """Fissure : marche aléatoire ; renvoie un masque (1 sur la fissure) sur la grille étendue (largeur en m)."""
    m = np.zeros((NE, NE), np.float32)
    pts = [(x0, y0, ang)]
    out = []
    def walk(x, y, a, L, w, depth):
        n = int(L / step)
        for _ in range(n):
            a += rng.normal(0, wob * 0.35)
            x += np.cos(a) * step; y += np.sin(a) * step
            out.append((x, y, w))
            w = max(w * 0.992, width * 0.25)
            if depth < 2 and rng.random() < branch * step / 0.3:
                walk(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), L * rng.uniform(0.25, 0.5), w * 0.7, depth + 1)
    walk(x0, y0, ang, length, width, 0)
    for (x, y, w) in out:
        ix = int((x + 5.0) / RES + PAD); iy = int((y + 5.0) / RES + PAD)
        r = max(1, int(w / RES))
        y1, y2 = max(0, iy - r), min(NE, iy + r + 1); x1, x2 = max(0, ix - r), min(NE, ix + r + 1)
        if y2 <= y1 or x2 <= x1: continue
        yy, xx = np.mgrid[y1:y2, x1:x2]
        m[y1:y2, x1:x2] = np.maximum(m[y1:y2, x1:x2], np.clip(1.0 - np.hypot(yy - iy, xx - ix) / (r + 0.5), 0, 1))
    return m


def blur(a, r):
    """Flou séparable (boîte x3 ≈ gaussien), r en texels."""
    if r < 0.5: return a
    k = int(r); out = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(out, [(k + 1, k) if i == ax else (0, 0) for i in range(2)], mode='edge'), axis=ax)
            sl = [slice(None)] * 2
            sl_hi = list(sl); sl_lo = list(sl); sl_hi[ax] = slice(2 * k + 1, None); sl_lo[ax] = slice(0, -(2 * k + 1))
            out = (c[tuple(sl_hi)] - c[tuple(sl_lo)]) / (2 * k + 1)
    return out


def lerp(a, b, t):
    return a + (b - a) * t


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0


def srgb_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
