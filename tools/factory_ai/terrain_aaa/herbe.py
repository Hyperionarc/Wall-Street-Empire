"""Herbe AAA v2 : prairie dense, sans bande, faite de touffes à trois échelles (grandes, moyennes, petites) + gazon ras (poils), trèfle, fleurs sauvages discrètes, sol nu par endroits.

Principes (suite à l'audit : « herbe rayée, touffes en plaques ») :
  * AUCUN bruit anisotrope : les anciennes « lames » en bruit étiré (1 x 0,2) faisaient des rayures. Le grain vient maintenant de TRAITS (brins) lancés depuis des touffes,
    orientés vers l'extérieur de chaque touffe (rosettes), donc sans direction dominante.
  * Variation lente = bruit déformé (domain warp), d'amplitude modérée, éteint près du bord de la tuile ; la grande échelle (taches de plusieurs cases) vient du jeu (monde).
  * Raccord sans couture entre variantes : chaque famille de touffes existe en deux jeux de points, « partagé » (identique dans toutes les tuiles, périodique) et « de variante » ;
    un poids q(d) (1 sur le bord, 0 à 1,7 m du bord) éclaircit l'un pendant que l'autre apparaît : la densité reste constante, aucune couture. Les champs continus sont fondus à
    variance conservée (a S + sqrt(1 - a^2) V), pas par fondu enchaîné simple (qui creuserait le contraste au raccord).
  * 3D : brins (rubans courbes, 2 à 4 segments) en grand nombre ; ombres et occlusion réelles par Cycles. Relief du sol : bosses de 3 cm, sol nu un peu plus bas.
Tout est procédural (numpy), déterministe (graines fixes), périodique sur la tuile de 10 m.
"""
import os
import numpy as np
import champs as C
from champs import NB, NE, PAD, RES, ext, fbm, vnoise, smoothstep, lerp, rgb

HALF = 5.0
AXN = (np.arange(NB) + 0.5) * RES - HALF
XN, YN = np.meshgrid(AXN, AXN)


def qpts(x, y):
    """Poids « partagé » d'un point (1 au bord de la tuile, 0 à l'intérieur)."""
    d = HALF - np.maximum(np.abs(x), np.abs(y))
    return 1.0 - smoothstep(0.30, 1.70, d)


QN = qpts(XN, YN).astype(np.float32)


def mix(S, V, q=None):
    """Fondu à variance conservée de deux champs indépendants de même statistique (moyenne conservée)."""
    q = QN if q is None else q
    m = 0.5 * (S.mean() + V.mean())
    return m + q * (S - m) + np.sqrt(np.clip(1 - q * q, 0, 1)) * (V - m)


def pfield(cells, octs, seed, var, gain=0.5, warp=0.0):
    """Champ (S, V) fondu : S commun à toutes les tuiles, V propre à la variante. warp : déformation de domaine (en mailles)."""
    S = fbm(cells, octs, seed, gain); V = fbm(cells, octs, seed + 7919 * (var + 1), gain)
    return mix(S, V)


def samp(a, x, y):
    """Échantillon (plus proche voisin, enroulé) d'un champ NB x NB[xC] aux positions (m)."""
    ix = np.floor((np.asarray(x) + HALF) / RES).astype(int) % NB; iy = np.floor((np.asarray(y) + HALF) / RES).astype(int) % NB
    return a[iy, ix]


def jit_pts(spacing, seed, jit=0.9):
    """Points quasi réguliers (grille jitterée), tuile périodique : coordonnées en m dans [-5, 5)."""
    n = int(round(10.0 / spacing)); r = np.random.default_rng(seed)
    gi, gj = np.meshgrid(np.arange(n), np.arange(n))
    px = (gi + 0.5 + (r.random((n, n)) - 0.5) * jit) / n * 10 - HALF; py = (gj + 0.5 + (r.random((n, n)) - 0.5) * jit) / n * 10 - HALF
    u = r.random((n, n))
    return px.ravel(), py.ravel(), u.ravel()


def pick(spacing, seed, var, keepf=None, jit=0.9, shared_only=False):
    """Jeu de points final = points partagés (poids q) + points de variante (poids 1 - q), puis éclaircissement local par keepf(x, y) -> proba. Renvoie (x, y, aléa)."""
    xs, ys, us = jit_pts(spacing, seed, jit)
    xv, yv, uv = jit_pts(spacing, seed + 100003 * (var + 1), jit)
    qs = qpts(xs, ys); qv = qpts(xv, yv)
    ms = us < qs                                      # le point partagé est gardé avec la proba q
    mv = (uv < (1 - qv)) & (not shared_only)          # le point de variante avec la proba 1 - q
    r = np.random.default_rng(seed + 31 * var + 5)
    x = np.concatenate([xs[ms], xv[mv]]); y = np.concatenate([ys[ms], yv[mv]]); u = np.concatenate([us[ms] / np.maximum(qs[ms], 1e-6), uv[mv] / np.maximum(1 - qv[mv], 1e-6)])
    if keepf is not None:
        k = keepf(x, y); sel = r.random(len(x)) < k; x, y, u = x[sel], y[sel], u[sel]
    return x.astype(np.float64), y.astype(np.float64), u


# ---------------------------------------------------------------- palette (sRGB, avant le gain du pilote 1,10)
GREEN_BASE = rgb('#445f2a'); GREEN_MID = rgb('#6c9a3a'); GREEN_TIP = rgb('#98bd5a'); GREEN_COOL = rgb('#5f9c52')   # v3 : vert moins saturé
YEL_TIP = rgb('#d2c868'); DRY_BASE = rgb('#6d5c30'); DRY_TIP = rgb('#b3a35c')
SOIL = rgb('#5d4a30'); SOIL_LIGHT = rgb('#7a6444')


def stroke_colors(Y, cool, tone, lay):
    """(base, pointe) des brins d'une touffe : Y = jaunissement/sécheresse [0,1], cool = vert froid [0,1], tone = facteur de clarté."""
    tipg = lerp(GREEN_TIP, GREEN_COOL * 1.25, cool[:, None] * 0.7)
    tip = lerp(tipg, lerp(YEL_TIP, DRY_TIP, np.clip(Y[:, None] * 1.4 - 0.4, 0, 1)), np.clip(Y[:, None], 0, 1) * 0.85)
    bas = lerp(lerp(GREEN_BASE, GREEN_MID, 0.25), DRY_BASE, np.clip(Y[:, None] * 1.3 - 0.2, 0, 1) * 0.7)
    return bas * tone[:, None] * 0.85, tip * tone[:, None]


# ---------------------------------------------------------------- traits (albédo)
def splat_strokes(x, y, ang, L, wd, c0, c1, K=9, bend=None, wgt=None):
    """Rasterise N traits courbes sur la grille NB (périodique). Renvoie (poids cumulé NB x NB, couleur pondérée NB x NB x 3)."""
    N = len(x); t = np.linspace(0, 1, K)[None, :]
    px0 = ((x + HALF) / RES)[:, None]; py0 = ((y + HALF) / RES)[:, None]
    dx = np.cos(ang)[:, None]; dy = np.sin(ang)[:, None]; Lt = (L / RES)[:, None]
    bend = np.zeros(N) if bend is None else bend
    px = px0 + dx * Lt * t + (-dy) * (bend[:, None] * Lt * t * t); py = py0 + dy * Lt * t + dx * (bend[:, None] * Lt * t * t)
    w = (1.0 - 0.55 * t) * (wd / RES)[:, None] * 0.9
    if wgt is not None: w = w * wgt[:, None]
    col = c0[:, None, :] + (c1[:, None, :] - c0[:, None, :]) * (t[..., None] ** 0.75)
    acc = np.zeros(NB * NB, np.float32); accc = np.zeros((3, NB * NB), np.float32)
    nx = -dy; ny = dx    # perpendiculaire : épaisseur du trait
    for sgn in (-0.35, 0.35):
        qx = px + nx * sgn * (wd / RES)[:, None]; qy = py + ny * sgn * (wd / RES)[:, None]
        fx = np.floor(qx - 0.5); fy = np.floor(qy - 0.5); ax = qx - 0.5 - fx; ay = qy - 0.5 - fy
        for oy, ox, ww in ((0, 0, (1 - ax) * (1 - ay)), (0, 1, ax * (1 - ay)), (1, 0, (1 - ax) * ay), (1, 1, ax * ay)):
            idx = (((fy + oy).astype(np.int64) % NB) * NB + ((fx + ox).astype(np.int64) % NB)).ravel(); ww = (ww * w).ravel() * 0.5
            acc += np.bincount(idx, ww, NB * NB).astype(np.float32)
            for c in range(3): accc[c] += np.bincount(idx, ww * col[..., c].ravel(), NB * NB).astype(np.float32)
    return acc.reshape(NB, NB), accc.reshape(3, NB, NB).transpose(1, 2, 0)


def splat_discs(x, y, r, colr, wgt=None):
    """Petits disques doux (trèfle, fleurs) : r en m ; mêmes sorties que splat_strokes."""
    N = len(x); off = np.array([[0, 0]] + [[np.cos(a) * s, np.sin(a) * s] for s in (0.5, 0.95) for a in np.linspace(0, 2 * np.pi, 7, endpoint=False) + s])
    acc = np.zeros(NB * NB, np.float32); accc = np.zeros((3, NB * NB), np.float32)
    w0 = np.ones(N) if wgt is None else wgt
    for (ox_, oy_) in off:
        qx = (x + HALF) / RES + ox_ * (r / RES); qy = (y + HALF) / RES + oy_ * (r / RES)
        fx = np.floor(qx - 0.5); fy = np.floor(qy - 0.5); ax = qx - 0.5 - fx; ay = qy - 0.5 - fy
        for oy, ox, ww in ((0, 0, (1 - ax) * (1 - ay)), (0, 1, ax * (1 - ay)), (1, 0, (1 - ax) * ay), (1, 1, ax * ay)):
            idx = ((fy + oy).astype(np.int64) % NB) * NB + ((fx + ox).astype(np.int64) % NB); ww = ww * w0 * 0.55
            acc += np.bincount(idx, ww, NB * NB).astype(np.float32)
            for c in range(3): accc[c] += np.bincount(idx, ww * colr[:, c], NB * NB).astype(np.float32)
    return acc.reshape(NB, NB), accc.reshape(3, NB, NB).transpose(1, 2, 0)


def over(col, cov, acc, accc, gain=1.0):
    """Pose une couche (poids cumulé, couleur pondérée) sur col ; renvoie (col, cov)."""
    a = np.clip(acc * gain, 0, 1); c = accc / np.maximum(acc, 1e-6)[..., None]
    return col * (1 - a[..., None]) + c * a[..., None], 1 - (1 - cov) * (1 - a)


# ---------------------------------------------------------------- brins 3D
def blades(bx, by, bz, ang, lean, L, w, c0, c1, K=3):
    """N brins : rubans courbes à K segments, base (bx, by, bz), cap ang, inclinaison lean [0..1], longueur L (m), demi-largeur w (m) ; couleurs base/pointe linéaires. Renvoie (V, F, COL)."""
    N = len(bx); t = np.linspace(0, 1, K + 1)[None, :]
    dx = np.cos(ang)[:, None]; dy = np.sin(ang)[:, None]; Lc = L[:, None]; ln = lean[:, None]
    out = ln * Lc * (t ** 1.7) * 0.95
    z = Lc * (1 - 0.50 * ln * t * t) * t
    px = bx[:, None] + dx * out; py = by[:, None] + dy * out; pz = bz[:, None] + z
    wd = w[:, None] * (1 - 0.93 * t ** 1.25) + 0.0004
    tx, ty = -dy, dx
    Vl = np.stack([px - tx * wd, py - ty * wd, pz], -1); Vr = np.stack([px + tx * wd, py + ty * wd, pz], -1)
    V = np.stack([Vl, Vr], 2).reshape(-1, 3).astype(np.float32)               # (N*(K+1)*2, 3)
    col = c0[:, None, :] + (c1[:, None, :] - c0[:, None, :]) * (t[..., None] ** 0.8)       # (N, K+1, 3)
    col = np.repeat(col[:, :, None, :], 2, 2).reshape(-1, 3)
    o = (np.arange(N) * (K + 1) * 2)[:, None] + 2 * np.arange(K)[None, :]
    F = np.stack([o, o + 1, o + 3, o + 2], -1).reshape(-1, 4).astype(np.int32)
    return V, F, col


def lin(col):
    col = np.clip(col, 0, 1) ** 2.2
    return np.concatenate([col, np.ones((len(col), 1), np.float32)], 1).astype(np.float32)


def herbe_tile(var, gain=1.10):
    rng = np.random.default_rng(7000 + var)
    # ---------- champs continus (fondus à variance conservée)
    # variation lente (déformée) : amplitude modérée, éteinte au bord (la grande échelle vient du jeu)
    slowV = fbm(3, 4, 8110 + var * 17)
    slow = 0.5 + (slowV - 0.5) * (1 - QN)                      # S = constant (0,5) : aucune bande périodique ; V éteint au bord
    midF = pfield(9, 4, 8120, var)                              # patches de ~1 m (jaunissement, vert froid)
    tint = pfield(17, 3, 8130, var)
    fineF = pfield(95, 3, 8140, var)
    Yel = np.clip((midF - 0.40) * 3.4, 0, 1) * (0.35 + 0.65 * smoothstep(0.3, 0.7, slow))     # sécheresse / jaunissement [0,1]
    Yel = np.clip(Yel * 0.85 + 0.10 * (tint - 0.5) * 2 + 0.20 * smoothstep(0.55, 0.72, slowV) * (1 - QN), 0, 1)
    cool = smoothstep(0.45, 0.75, tint)
    # grandes formes (audit v2 : « herbe sans grande forme ») : plaques de 2 à 4 m plus claires / plus sombres, plaques de trèfle (vert franc clair) de 1 à 2 m, plaques de fleurs
    big = smoothstep(0.30, 0.70, pfield(4.5, 3, 8190, var)); big2 = smoothstep(0.35, 0.65, pfield(2.6, 3, 8195, var))
    clov = pfield(6, 3, 8400, var); cmask = smoothstep(0.52, 0.66, clov)
    cool = np.maximum(cool, cmask).astype(np.float32)
    fpatch = smoothstep(0.64, 0.76, pfield(11, 3, 8430, var)); fpc = pfield(5, 2, 8440, var)
    # densité locale (sol visible dans les creux, sol nu dans les zones piétinées)
    thin = pfield(12, 3, 8150, var)
    bare = np.zeros((NB, NB), np.float32)
    if var % 3 == 2 or var >= 4:
        r2 = np.random.default_rng(8200 + var)
        for k in range(1 + (var >= 4)):
            cx, cy = r2.uniform(-2.8, 2.8, 2)
            d = np.hypot(XN - cx, YN - cy) / r2.uniform(0.25, 0.45)
            bare = np.maximum(bare, np.clip(1 - d, 0, 1) * (0.6 + 0.8 * (fbm(14, 3, 8210 + var + k) - 0.5)))
        bare = np.clip(bare * (1 - QN) * 0.7, 0, 1)
    dens = np.clip(0.97 + (thin - 0.5) * 1.6, 0.50, 1.0) * (1 - 0.92 * smoothstep(0.15, 0.55, bare))
    # ---------- sol
    soilc = lerp(lerp(SOIL_LIGHT, DRY_TIP * 0.75, 0.5)[None, None], SOIL[None, None], smoothstep(0.45, 0.8, fineF)[..., None] * 0.5) * (0.85 + 0.25 * pfield(40, 3, 8160, var)[..., None])
    col = soilc.astype(np.float32); cov = np.zeros((NB, NB), np.float32)
    # ---------- traits par touffes, du plus petit au plus grand
    LAY = [  # nom, espacement (m), rayon (m), nb de traits, longueur (x rayon), épaisseur (m), éclaircissement par la densité (exposant)
        ('S', 0.075, (0.030, 0.050), 7, (0.9, 1.5), 0.0075),
        ('M', 0.17, (0.075, 0.115), 15, (0.85, 1.4), 0.0090),
        ('L', 0.36, (0.15, 0.22), 28, (0.8, 1.3), 0.0105),
        ('T', 0.85, (0.24, 0.34), 44, (0.8, 1.2), 0.0125)]
    clumps = {}
    for li, (nm, sp, (r0, r1), ns, (l0, l1), wd) in enumerate(LAY):
        x, y, u = pick(sp, 8300 + li * 11, var, keepf=lambda x, y: np.clip(samp(dens, x, y) * (1.25 if li == 0 else 0.72 if li == 3 else 1.0), 0, 1) ** (1.0 if li < 2 else 0.8))
        n = len(x); R = lerp(r0, r1, rng.random(n)); tone = rng.uniform(0.88, 1.14, n) * (0.96 + 0.08 * samp(big, x, y)) * (0.97 + 0.06 * samp(big2, x, y)) * (1 + 0.10 * samp(cmask, x, y))
        Yc = np.clip(samp(Yel, x, y) + rng.normal(0, 0.10, n), 0, 1); cc = np.clip(samp(cool, x, y) + rng.normal(0, 0.15, n), 0, 1)
        clumps[nm] = dict(x=x, y=y, R=R, tone=tone, Y=Yc, cool=cc)
        # traits : s par touffe
        rep = np.repeat(np.arange(n), ns)
        a_out = rng.uniform(0, 2 * np.pi, n * ns)
        r_in = R[rep] * 0.12 * rng.random(n * ns)
        ox = x[rep] + np.cos(a_out) * r_in; oy = y[rep] + np.sin(a_out) * r_in
        ang = a_out + rng.normal(0, 0.35, n * ns)
        Ls = R[rep] * rng.uniform(l0, l1, n * ns)
        b0, b1 = stroke_colors(Yc[rep] + rng.normal(0, 0.06, n * ns), cc[rep], tone[rep] * rng.uniform(0.92, 1.08, n * ns), li)
        # sans fabrique de gradient : base sombre, pointe claire ; légère variation de clarté par trait
        acc = np.zeros((NB, NB), np.float32); accc = np.zeros((NB, NB, 3), np.float32)
        for s0 in range(0, n * ns, 24000):
            sl = slice(s0, s0 + 24000)
            a_, c_ = splat_strokes(ox[sl], oy[sl], ang[sl], Ls[sl], np.full(len(ox[sl]), wd), b0[sl], b1[sl], K=8, bend=rng.normal(0, 0.28, len(ox[sl])))
            acc += a_; accc += c_
        col, cov = over(col, cov, acc, accc, gain=1.0 if li < 2 else 0.9)
    # ---------- trèfle (disques clairs, en plaques) et fleurs sauvages discrètes
    cx, cy, cu = pick(0.045, 8410, var, keepf=lambda x, y: samp(cmask, x, y) * 0.55)
    if len(cx):
        cc_ = lerp(rgb('#5a9438')[None], rgb('#8ec455')[None], rng.random((len(cx), 1))).astype(np.float32)
        a_, c_ = splat_discs(cx, cy, rng.uniform(0.010, 0.018, len(cx)), cc_ * rng.uniform(0.9, 1.08, (len(cx), 1)), wgt=np.full(len(cx), 0.9))
        col, cov = over(col, cov, a_, c_, gain=1.0)
    fx_, fy_, fu_ = pick(0.30, 8420, var, keepf=lambda x, y: 0.30 + 0.5 * samp(cmask, x, y))
    if len(fx_):
        kind = rng.random(len(fx_))
        fcol = np.where((kind < 0.55)[:, None], rgb('#f6f3e6')[None], np.where((kind < 0.85)[:, None], rgb('#f1cb3c')[None], np.where((kind < 0.95)[:, None], rgb('#c58bc4')[None], rgb('#ecefff')[None]))).astype(np.float32)
        fr = rng.uniform(0.011, 0.019, len(fx_))
        a_, c_ = splat_discs(fx_, fy_, fr, fcol)
        col, cov = over(col, cov, a_, c_, gain=1.4)
        dm = kind < 0.55   # centre jaune des marguerites
        a_, c_ = splat_discs(fx_[dm], fy_[dm], fr[dm] * 0.35, np.tile(rgb('#e8b324')[None], (dm.sum(), 1)).astype(np.float32))
        col, cov = over(col, cov, a_, c_, gain=1.4)
    # ---------- sol nu : cailloux et terre
    if bare.max() > 0.05:
        bm = smoothstep(0.30, 0.7, bare)
        peb = voro_peb(var)
        col = lerp(col, lerp(SOIL[None, None], SOIL_LIGHT[None, None], 0.35 + 0.5 * peb[..., None]) * (0.9 + 0.2 * fineF[..., None]), (0.85 * bm)[..., None])
    # ---------- occlusion cuite : creux plus sombres ; léger gradient de clarté (taches lentes) et de teinte
    col = col * (0.84 + 0.24 * cov[..., None]) * (1 + (slow - 0.5) * 0.7)[..., None]
    col = col * (1 + (fineF[..., None] - 0.5) * 0.10)
    mott = pfield(26, 3, 8170, var); mott2 = pfield(58, 2, 8180, var)   # moucheté de 20 à 60 cm : lisible au zoom du jeu (touffes, creux)
    col = col * (0.90 + 0.20 * smoothstep(0.25, 0.75, mott))[..., None] * (0.95 + 0.10 * mott2)[..., None]   # v3 : moins de contraste propre à la tuile (la variation vient du monde, sinon damier à la période de la tuile)
    # ---------- relief (m)
    hf = pfield(34, 3, 8500, var); hf2 = pfield(130, 2, 8510, var)
    h = 0.032 * (hf - 0.5) + 0.006 * (hf2 - 0.5) - 0.03 * bare
    alb = ext(np.clip(col, 0, 1).astype(np.float32)); hh = ext(h.astype(np.float32))
    rou = np.full((NE, NE), 0.86, np.float32) - 0.05 * ext(Yel.astype(np.float32))
    # ---------- brins 3D (hauteur de sol échantillonnée sur h)
    clumps['_big'] = big; clumps['_fp'] = fpatch; clumps['_fpc'] = fpc
    tv = herbe3d(var, clumps, dens, Yel, cool, h, rng, gain)
    return dict(alb=alb, rou=rou.astype(np.float32), h=hh, tufts=tv, trans=float(os.environ.get("TRANS","0.14")))


def voro_peb(var):
    f1, f2, idn = C.voronoi(60, 8600 + var)
    return (smoothstep(0.35, 0.10, f1) * (idn > 0.5)).astype(np.float32)


def wrap_items(V, F, Cc, nv, band=0.75):
    """Duplique, de l'autre côté de la tuile, les objets (groupes de nv sommets consécutifs) proches d'un bord : la marge PAD du rendu (0,24 m au-delà de la tuile) reçoit alors de vrais brins,
    sans quoi elle ne montre que le sol clair (liseré +25 % de luminance mesuré par l'audit sur le bord de chaque losange)."""
    n = len(V) // nv; fpi = len(F) // n
    cen = V.reshape(n, nv, 3).mean(1); Vo = [V]; Fo = [F]; Co = [Cc]; off = len(V)
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            if sx == 0 and sy == 0: continue
            m = np.ones(n, bool)
            if sx: m &= (cen[:, 0] * sx > HALF - band)
            if sy: m &= (cen[:, 1] * sy > HALF - band)
            idx = np.nonzero(m)[0]
            if len(idx) == 0: continue
            vi = (idx[:, None] * nv + np.arange(nv)[None, :]).ravel(); fi = (idx[:, None] * fpi + np.arange(fpi)[None, :]).ravel()
            Vs = V[vi].copy(); Vs[:, 0] -= sx * 2 * HALF; Vs[:, 1] -= sy * 2 * HALF
            Vo.append(Vs); Fo.append(F[fi] - (idx.repeat(fpi) * nv).astype(np.int32)[:, None] + (off + np.repeat(np.arange(len(idx)), fpi) * nv).astype(np.int32)[:, None]); Co.append(Cc[vi]); off += len(vi)
    return np.concatenate(Vo), np.concatenate(Fo), np.concatenate(Co)


def herbe3d(var, clumps, dens, Yel, cool, h, rng, gain):
    parts = []
    # brins de touffes : grandes (hautes) et moyennes ; petits brins (poils) : gazon ras
    cfg = {'T': (24, (0.20, 0.42), 0.0125, (0.35, 0.9), 4), 'L': (13, (0.14, 0.30), 0.0100, (0.35, 0.85), 4), 'M': (8, (0.07, 0.17), 0.0085, (0.25, 0.8), 3), 'S': (4, (0.035, 0.085), 0.0070, (0.2, 0.7), 2)}
    for nm, (nb, (h0, h1), w, (ln0, ln1), K) in cfg.items():
        c = clumps[nm]; n = len(c['x'])
        if n == 0: continue
        rep = np.repeat(np.arange(n), nb); m = n * nb
        a = rng.uniform(0, 2 * np.pi, m); r_in = c['R'][rep] * 0.18 * np.sqrt(rng.random(m))
        bx = c['x'][rep] + np.cos(a) * r_in; by = c['y'][rep] + np.sin(a) * r_in
        Lb = rng.uniform(h0, h1, m) * (0.8 + 0.4 * c['tone'][rep] - 0.4) * (1.0 - 0.25 * c['Y'][rep])
        bz = samp(h, bx, by) - 0.004
        b0, b1 = stroke_colors(np.clip(c['Y'][rep] + rng.normal(0, 0.07, m), 0, 1), c['cool'][rep], c['tone'][rep] * rng.uniform(0.9, 1.1, m), 1)
        parts.append(wrap_items(*blades(bx, by, bz, a + rng.normal(0, 0.2, m), rng.uniform(ln0, ln1, m), Lb, np.full(m, w) * rng.uniform(0.8, 1.25, m), b0 * 0.55 * gain, b1 * gain * 1.05, K=K), 2 * (K + 1)))
    # poils isolés (gazon ras) : nombreux, courts
    fx, fy, fu = pick(0.045, 8700, var, keepf=lambda x, y: np.clip(samp(dens, x, y), 0, 1))
    m = len(fx)
    if m:
        Yc = np.clip(samp(Yel, fx, fy) + rng.normal(0, 0.08, m), 0, 1); cc = samp(cool, fx, fy)
        b0, b1 = stroke_colors(Yc, cc, rng.uniform(0.9, 1.12, m), 1)
        a = rng.uniform(0, 2 * np.pi, m); bz = samp(h, fx, fy) - 0.003
        parts.append(wrap_items(*blades(fx, fy, bz, a, rng.uniform(0.3, 0.9, m), rng.uniform(0.030, 0.075, m), np.full(m, 0.0055) * rng.uniform(0.8, 1.3, m), b0 * 0.55 * gain, b1 * gain * 1.05, K=2), 6))
    # plaques de fleurs sauvages (lisibles à l'échelle du jeu : une plaque de ~1 m = ~9 px) : fleurs plus grosses, sur tiges hautes, une teinte dominante par plaque
    px_, py_, pu_ = pick(0.075, 8860, var, keepf=lambda x, y: 0.80 * np.clip(samp(clumps['_fp'], x, y), 0, 1))
    if len(px_):
        m = len(px_); pcv = samp(clumps['_fpc'], px_, py_); kind = rng.random(m)
        base = np.where((pcv < 0.38)[:, None], rgb('#fbf8ee')[None], np.where((pcv < 0.70)[:, None], rgb('#f6cf34')[None], rgb('#d28ad0')[None]))
        mixc = np.where((kind < 0.22)[:, None], rgb('#ffffff')[None], base).astype(np.float32)
        hz = rng.uniform(0.09, 0.20, m); bz = samp(h, px_, py_); fr = rng.uniform(0.020, 0.032, m)
        ang = np.linspace(0, 2 * np.pi, 7)[:-1][None, :] + rng.uniform(0, 1, (m, 1))
        ctr = np.stack([px_ + 0.01 * np.cos(rng.uniform(0, 6.28, m)), py_, bz + hz], 1)
        ring = np.stack([ctr[:, None, 0] + np.cos(ang) * fr[:, None], ctr[:, None, 1] + np.sin(ang) * fr[:, None], ctr[:, None, 2] + 0.25 * fr[:, None] * np.sin(ang * 2)], -1)
        Vf = np.concatenate([ctr[:, None, :], ring], 1).reshape(-1, 3).astype(np.float32)
        o = (np.arange(m) * 7)[:, None]; k3 = np.arange(0, 6, 2)[None, :]
        Ff = np.stack([o + 0 * k3, o + 1 + k3, o + 2 + k3, o + 1 + (k3 + 2) % 6], -1).reshape(-1, 4).astype(np.int32)
        Cf = np.repeat(mixc, 7, 0) * 1.05
        Vs, Fs, Cs = blades(px_, py_, bz - 0.002, np.zeros(m), np.zeros(m), hz, np.full(m, 0.0018), np.tile(rgb('#3d5a22'), (m, 1)).astype(np.float32), np.tile(rgb('#5d8a2e'), (m, 1)).astype(np.float32), K=1)
        parts.append(wrap_items(Vf, Ff, Cf, 7)); parts.append(wrap_items(Vs, Fs, Cs, 4))
    # petites fleurs 3D (disques légèrement inclinés au bout d'une courte tige : reflets) -- discrètes
    fx, fy, fu = pick(0.42, 8800, var, keepf=lambda x, y: np.full(len(x), 0.55))
    if len(fx):
        m = len(fx); kind = rng.random(m); hz = rng.uniform(0.045, 0.11, m); bz = samp(h, fx, fy)
        fc = np.where((kind < 0.55)[:, None], rgb('#fbf8ee')[None], np.where((kind < 0.88)[:, None], rgb('#f6cf34')[None], rgb('#cf93cc')[None])).astype(np.float32)
        fr = rng.uniform(0.010, 0.017, m)
        ang = np.linspace(0, 2 * np.pi, 7)[:-1][None, :] + rng.uniform(0, 1, (m, 1))
        ctr = np.stack([fx + 0.01 * np.cos(rng.uniform(0, 6.28, m)), fy, bz + hz], 1)
        ring = np.stack([ctr[:, None, 0] + np.cos(ang) * fr[:, None], ctr[:, None, 1] + np.sin(ang) * fr[:, None], ctr[:, None, 2] + 0.2 * fr[:, None] * np.sin(ang * 2)], -1)   # (m, 6, 3)
        Vf = np.concatenate([ctr[:, None, :], ring], 1).reshape(-1, 3).astype(np.float32)   # (m*7, 3)
        o = (np.arange(m) * 7)[:, None]; k6 = np.arange(6)[None, :]
        k3 = np.arange(0, 6, 2)[None, :]
        Ff = np.stack([o + 0 * k3, o + 1 + k3, o + 2 + k3, o + 1 + (k3 + 2) % 6], -1).reshape(-1, 4).astype(np.int32)   # hexagone = 3 quads
        Cf = np.repeat(fc, 7, 0)
        # tige
        Vs, Fs, Cs = blades(fx, fy, bz - 0.002, np.zeros(m), np.zeros(m), hz, np.full(m, 0.0016), np.tile(rgb('#3d5a22'), (m, 1)).astype(np.float32), np.tile(rgb('#5d8a2e'), (m, 1)).astype(np.float32), K=1)
        parts.append(wrap_items(Vf, Ff, Cf, 7)); parts.append(wrap_items(Vs, Fs, Cs, 4))
    V = []; F = []; Cc = []; off = 0
    for (v, f, c) in parts:
        V.append(v); F.append(f + off); Cc.append(c); off += len(v)
    return np.concatenate(V), np.concatenate(F), lin(np.concatenate(Cc))
