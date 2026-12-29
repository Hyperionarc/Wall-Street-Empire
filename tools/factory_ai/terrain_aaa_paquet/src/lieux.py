"""Sols dédiés de lieux singuliers (même règles d'assemblage que les parcelles : joints alignés sur la grille de 1 m, détails de variante éteints près du bord).
  * esplanade : parvis du Mall (grandes dalles de granit clair poli, massifs et jardinières, regard) ; posée par le jeu sur les lots proches du bloc du mall.
  * hopital  : abords de l'hôpital (dalles de béton clair très propres, places de stationnement tracées, zone d'ambulances hachurée) ; posée sur l'anneau de 2 cases autour de l'emprise.
Aucun texte, aucun symbole protégé (ni croix, ni lettre, ni pictogramme).
"""
import numpy as np
import champs as C
from champs import X, Y, NE, RES, ext, fbm, vnoise, voronoi, smoothstep, lerp, rgb

GRAN = [rgb('#c3baa8'), rgb('#bbb2a1'), rgb('#c9c1b0'), rgb('#b3ab9c'), rgb('#c0b6a3')]
GJNT = rgb('#6d665a')


def _tv(P, seed, pal, nbl=(10, 18), dry=0.0):
    import sols
    return sols.tufts(P, np.random.default_rng(seed), scale=1.0, dry=dry, nbl=nbl, pal=pal)


def esplanade_tile(var):
    rng = np.random.default_rng(1700 + var)
    em = C.edge_mask(1.3)
    sx, sy = [(2.5, 2.5), (1.25, 2.5), (5.0, 2.5), (2.5, 2.5), (2.5, 2.5), (2.5, 1.25)][var % 6]
    dj, cid, ci, ri, fx, fy = C.slabs(sx, sy, 0.02, 171, bond=(var % 6 in (1, 5)))
    mot = ext(fbm(5, 5, 1711)); fine = ext(vnoise(480, 1712)); mid = ext(fbm(44, 3, 1713)); fl = ext(vnoise(300, 1714)); fl2 = ext(vnoise(160, 1715))
    pal = np.stack(GRAN); pc = pal[np.clip((cid * len(GRAN)).astype(int), 0, len(GRAN) - 1)]
    a = pc * lerp(0.97, 1.03, ((cid * 733) % 1.0))[..., None] * (0.93 + 0.12 * mot[..., None]) * (1 + (mid[..., None] - 0.5) * 0.10)
    a = a * (1 + ((fl > 0.80) * 0.10 - (fl2 < 0.12) * 0.12)[..., None]) * (1 + (fine[..., None] - 0.5) * 0.06)   # grains de granit : points clairs et sombres
    jt = 1 - smoothstep(0.006, 0.022, dj)
    a = lerp(a, GJNT[None, None] * (0.85 + 0.3 * fine[..., None]), (0.75 * jt)[..., None])
    # salissures douces (passage), très discrètes
    dark = np.zeros((NE, NE), np.float32)
    for k in range(2 + var % 2):
        cx, cy = rng.uniform(-3.8, 3.8, 2)
        dark = np.maximum(dark, 0.3 * C.blob(cx, cy, rng.uniform(0.4, 1.0), rng.uniform(0.3, 0.7), rng.uniform(0, 3), 0.8, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    a = a * (1 - 0.18 * dark[..., None])
    h = -0.006 * jt + 0.002 * (cid - 0.5) + 0.0015 * (fine - 0.5)
    rou = np.full((NE, NE), 0.52, np.float32) + 0.12 * (fine - 0.5)   # granit poli : reflet doux
    tv = None
    if var == 3 or var == 4:   # jardinière : bac de granit surélevé, haie basse et massif
        r_out, r_in = (1.55, 1.30) if var == 3 else (1.0, 0.78)
        if var == 3: d_o = np.maximum(np.abs(X), np.abs(Y)); sq = lambda r: d_o < r
        else: d_o = np.hypot(X, Y); sq = lambda r: d_o < r
        wall = sq(r_out); inner = sq(r_in)
        a = np.where(wall[..., None], lerp(np.array([0.74, 0.70, 0.63], np.float32)[None, None], a, 0.4) * (0.95 + 0.1 * fine[..., None]), a)
        a = np.where(inner[..., None], rgb('#4b3b28')[None, None] * (0.85 + 0.3 * mid[..., None]), a)
        h = np.where(wall, 0.30, h)
        h = np.where(inner, 0.22 + 0.01 * (fine - 0.5), h)
        rng2 = np.random.default_rng(1750 + var); P = []
        n = 70 if var == 3 else 34
        for _ in range(n):
            if var == 3: x, y = rng2.uniform(-1.25, 1.25, 2)
            else:
                t = rng2.uniform(0, 6.283); r = 0.75 * np.sqrt(rng2.random()); x, y = r * np.cos(t), r * np.sin(t)
            P.append((x, y, rng2.uniform(0.18, 0.32)))
        tv = _tv([(x, y, s) for (x, y, s) in P], 1760 + var, ('#24401a', '#5e8f3a'), nbl=(10, 16))
        V = tv[0].copy(); V[:, 2] += 0.22; tv = (V, tv[1], tv[2])
        rou = np.where(inner, 0.95, rou).astype(np.float32)
    if var == 5:   # regard de fonte rond
        cx, cy = 1.7, -1.4; d = np.hypot(X - cx, Y - cy)
        a = np.where((d < 0.34)[..., None], np.array([0.20, 0.20, 0.21], np.float32)[None, None] * (0.85 + 0.3 * fine[..., None]), a)
        a = np.where(((d >= 0.34) & (d < 0.38))[..., None], a * 0.55, a)
        h = np.where(d < 0.34, -0.010 + 0.004 * np.sin(d * 90), h)
        rou = np.where(d < 0.34, 0.45, rou).astype(np.float32)
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou.astype(np.float32), h=h.astype(np.float32), tufts=tv, trans=0.12 if tv is not None else 0.0)


def hopital_tile(var):
    rng = np.random.default_rng(1800 + var)
    em = C.edge_mask(1.3)
    clean = var in (0, 1)
    sx = [5.0, 2.5, 2.5, 2.5, 2.5][var % 5]
    dj, cid, ci, ri, fx, fy = C.slabs(sx, sx, 0.025, 181)
    mot = ext(fbm(5, 5, 1811)); fine = ext(vnoise(460, 1812)); mid = ext(fbm(50, 3, 1813))
    if clean:
        base = rgb('#a09d95'); tint = np.where((cid > 0.6)[..., None], rgb('#a8a398')[None, None], base[None, None])   # v3 : béton proche du ton de l'enrobé voisin (plus de plage claire à bord franc)
    else:
        base = rgb('#8a8783'); tint = np.where((cid > 0.6)[..., None], rgb('#908c86')[None, None], base[None, None])   # enrobé clair propre
    a = tint * lerp(0.96, 1.04, ((cid * 977) % 1.0))[..., None] * (0.95 + 0.08 * mot[..., None]) * (1 + (fine[..., None] - 0.5) * 0.08) * (1 + (mid[..., None] - 0.5) * 0.06)
    jt = 1 - smoothstep(0.008, 0.026, dj)
    a = lerp(a, (rgb('#7b776e') if clean else rgb('#5e5c5a'))[None, None] * (0.85 + 0.3 * fine[..., None]), (0.55 * jt)[..., None])
    paint = np.zeros((NE, NE), np.float32); pcol = rgb('#eceae0')
    if var in (2, 3):
        yb = -4.5 if var == 2 else 0.0
        for i in range(-2, 3):
            xl = i * 2.5
            if var == 2: paint = np.maximum(paint, ((np.abs(X - xl) < 0.08) & (Y > yb) & (Y < yb + 4.5) & (np.abs(X) < 4.99)).astype(np.float32))
            else: paint = np.maximum(paint, ((np.abs(Y - xl) < 0.08) & (X > yb) & (X < yb + 4.5) & (np.abs(Y) < 4.99)).astype(np.float32))
        if var == 2: paint = np.maximum(paint, ((np.abs(Y - (yb + 4.5)) < 0.05) & (np.abs(X) < 4.99)).astype(np.float32))
        else: paint = np.maximum(paint, ((np.abs(X - (yb + 4.5)) < 0.05) & (np.abs(Y) < 4.99)).astype(np.float32))
        # une place réservée : aplat bleu (sans pictogramme)
        bx = 2 * 2.5 + 1.25 if var == 2 else 0.0
        if var == 2: rect = (np.abs(X - (-3.75)) < 1.15) & (Y > yb + 0.1) & (Y < yb + 4.4) & (X < 0)
        else: rect = (np.abs(Y - 1.25) < 1.2) & (X > yb + 0.1) & (X < yb + 4.4)
        a = np.where(rect[..., None] & (em[..., None] > 0.5), lerp(a, rgb('#44689c')[None, None], 0.55), a)
    elif var == 4:   # zone d'ambulances : hachures jaunes entre deux lignes
        for k in range(-5, 6):
            hatch = (np.abs((X - k * 0.9) - (Y - 0.0) * 0.9) < 0.13) & (np.abs(Y) < 2.2) & (np.abs(X) < 4.99)
            paint = np.maximum(paint, hatch.astype(np.float32))
        paint = np.maximum(paint, ((np.abs(np.abs(Y) - 2.3) < 0.07) & (np.abs(X) < 4.99)).astype(np.float32))
        pcol = rgb('#e6c23a')
    wear = smoothstep(0.30, 0.62, ext(fbm(40, 4, 1831)))
    pa = paint * (0.75 + 0.25 * wear) * (1 - 0.15 * (ext(vnoise(512, 1832)) > 0.8))
    a = lerp(a, pcol[None, None] * (0.93 + 0.07 * mot[..., None]), (0.92 * pa)[..., None])
    h = -0.005 * jt + 0.002 * (cid - 0.5) + 0.002 * (fine - 0.5)
    rou = np.where(pa > 0.3, 0.7, 0.85 if clean else 0.9).astype(np.float32)
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou, h=h.astype(np.float32), tufts=None)
