"""Tuiles de sol : herbe (touffes 3D), terre, gravier, parcelles béton / pavés / asphalte. Voir champs.py pour les règles d'assemblage."""
import numpy as np
import champs as C
from champs import X, Y, NE, RES, ext, fbm, vnoise, voronoi, smoothstep, lerp, rgb

NB = C.NB


# ---------------------------------------------------------------- touffes d'herbe 3D
def tufts(positions, rng, scale=1.0, hue=None, segs=5, nbl=(8, 14), dry=0.0, pal=None, wmul=1.0):
    """Touffes de lames (rubans courbes) : positions = [(x, y, taille)] ; renvoie (V, F, couleurs par sommet)."""
    V = []; F = []; COL = []
    base_lush = rgb('#34471f'); tip_lush = rgb('#93a955')
    if pal: base_lush, tip_lush = rgb(pal[0]), rgb(pal[1])
    for (px, py, sz) in positions:
        n = int(rng.integers(nbl[0], nbl[1] + 1))
        tone = rng.uniform(0.85, 1.15); yel = np.clip(rng.normal(0.25, 0.25), 0, 1) + dry
        tip = lerp(tip_lush, rgb('#c3b45a'), np.clip(yel, 0, 1) * 0.8) * tone
        bas = lerp(base_lush, rgb('#6a6a2c'), np.clip(yel, 0, 1) * 0.6) * (0.9 + 0.2 * rng.random())
        for b in range(n):
            a = rng.uniform(0, 2 * np.pi); lean = rng.uniform(0.25, 0.85)
            L = sz * scale * rng.uniform(0.55, 1.0); w0 = rng.uniform(0.016, 0.026) * (0.5 + 0.5 * sz / 0.2) * wmul
            r0 = rng.uniform(0.0, 0.035)
            x0, y0 = px + np.cos(a) * r0, py + np.sin(a) * r0
            dx, dy = np.cos(a), np.sin(a); tx, ty = -dy, dx
            pts = []
            for k in range(segs + 1):
                t = k / segs
                out = lean * L * (t ** 1.6) * 0.9
                z = L * (1 - 0.45 * lean * t * t) * t
                pts.append((x0 + dx * out, y0 + dy * out, z, w0 * (1 - 0.92 * t ** 1.3), t))
            o = len(V)
            for (x, y, z, w, t) in pts:
                V.append((x - tx * w, y - ty * w, z)); V.append((x + tx * w, y + ty * w, z))
                c = lerp(bas, tip, t ** 0.8); COL.append(c); COL.append(c)
            for k in range(segs):
                i = o + 2 * k
                F.append((i, i + 1, i + 3, i + 2))
    if not V: return np.zeros((0, 3)), np.zeros((0, 4), int), np.zeros((0, 4))
    col = np.array(COL, np.float32); col = np.concatenate([np.clip(col, 0, 1) ** 2.2, np.ones((len(col), 1), np.float32)], 1)   # couleur d'attribut linéaire
    return np.array(V, np.float32), np.array(F, np.int32), col


def poisson_wrap(n, seed, margin=0.0, mind=0.0):
    """n points aléatoires périodiques sur la tuile + copies sur les bords (touffes qui débordent). Renvoie [(x, y)]."""
    r = np.random.default_rng(seed); pts = []
    tries = 0
    while len(pts) < n and tries < n * 30:
        tries += 1
        p = r.uniform(-5 + margin, 5 - margin, 2)
        if mind and any(np.hypot(*(p - q)) < mind for q in pts): continue
        pts.append(p)
    out = []
    for p in pts:
        for ox in (-10, 0, 10):
            for oy in (-10, 0, 10):
                q = (p[0] + ox, p[1] + oy)
                if abs(q[0]) < 5.6 and abs(q[1]) < 5.6: out.append(q)
    return out


# ---------------------------------------------------------------- herbe (v1 conservée pour mémoire ; la v2 est dans herbe.py)
def herbe_tile_v1(var):
    rng = np.random.default_rng(300 + var)
    em = C.edge_mask(1.5)
    t1 = ext(fbm(3, 4, 201)); t2 = ext(fbm(9, 4, 202)); t3 = ext(fbm(26, 3, 203))
    LUSH, MID, YEL, DARK, DRY = rgb('#5a7536'), rgb('#6f8843'), rgb('#98974c'), rgb('#44592f'), rgb('#a39556')
    col = lerp(LUSH[None, None], MID[None, None], smoothstep(0.30, 0.55, t1)[..., None])
    col = lerp(col, YEL[None, None], (0.55 * smoothstep(0.55, 0.85, t1))[..., None])
    col = lerp(col, DARK[None, None], (0.55 * smoothstep(0.55, 0.30, t2))[..., None] * 0.6)
    col = col * (0.82 + 0.34 * t3[..., None])
    # lames : traits fins orientés (2 directions), luminance
    s1 = ext(vnoise(150, 211, aniso=(1.0, 0.20))); s2 = ext(vnoise(64, 212, aniso=(1.0, 0.26))); s3 = ext(vnoise(480, 213))
    col = col * (1 + (s1 - 0.5) * 0.62 + (s2 - 0.5) * 0.50 + (s3 - 0.5) * 0.22)[..., None]
    col = lerp(col, YEL[None, None] * 1.02, (0.34 * smoothstep(0.58, 0.82, s2) * smoothstep(0.4, 0.7, t1))[..., None])
    # trèfle : taches claires et rondes
    f1, f2, idn = voronoi(26, 221); fc = ext(f1); ic = ext(idn)
    clover = (ic > 0.72) * smoothstep(0.55, 0.15, fc) * smoothstep(0.45, 0.70, t2)
    col = lerp(col, rgb('#79b04a')[None, None] * (0.9 + 0.2 * s3[..., None]), (0.55 * clover)[..., None])
    # fleurettes (marguerites, boutons d'or) : points très épars
    g1, g2, gid = voronoi(70, 231); gf = ext(g1); gi = ext(gid)
    fl_w = (gi > 0.965) * (gf < 0.13); fl_y = (gi > 0.93) * (gi <= 0.965) * (gf < 0.12)
    col = np.where(fl_w[..., None], rgb('#f3f1e4')[None, None], col); col = np.where(fl_y[..., None], rgb('#e8c43a')[None, None], col)
    # --- détails de variante (intérieur) ---
    dry = np.zeros((NE, NE), np.float32); bare = np.zeros((NE, NE), np.float32); leaves = np.zeros((NE, NE), np.float32)
    if var >= 1:
        for k in range(1 + var % 3):
            cx, cy = rng.uniform(-3.2, 3.2, 2)
            m = C.blob(cx, cy, rng.uniform(0.7, 1.7), rng.uniform(0.6, 1.4), rng.uniform(0, 3), 0.8, ext(vnoise(5, int(rng.integers(1e6)))))
            dry = np.maximum(dry, m * em)
    if var % 3 == 2:
        cx, cy = rng.uniform(-3, 3, 2)
        bare = C.blob(cx, cy, rng.uniform(0.3, 0.6), rng.uniform(0.25, 0.5), rng.uniform(0, 3), 0.6, ext(vnoise(8, int(rng.integers(1e6))))) * em
    if var >= 3:
        lf = ext(voronoi(40, 100 + var)[2]) ; lf1 = ext(voronoi(40, 100 + var)[0])
        cx, cy = rng.uniform(-2.5, 2.5, 2)
        leaves = (lf1 < 0.10) * C.blob(cx, cy, 2.2, 1.6, rng.uniform(0, 3), 0.9) * em
    col = lerp(col, DRY[None, None] * (0.9 + 0.25 * s3[..., None]), (0.6 * dry * smoothstep(0.25, 0.6, ext(vnoise(14, 240 + var))))[..., None])
    col = lerp(col, (rgb('#7a5a38')[None, None]) * (0.85 + 0.3 * s3[..., None]), (bare * smoothstep(0.2, 0.6, ext(vnoise(30, 250 + var))))[..., None])
    lc = np.where(((lf if var >= 3 else 0) > 0.5)[..., None] if var >= 3 else np.zeros((NE, NE, 1), bool), rgb('#b0662c')[None, None], rgb('#c79a3a')[None, None]) if var >= 3 else col
    col = lerp(col, lc, (0.9 * leaves)[..., None]) if var >= 3 else col
    h = (0.05 * (ext(fbm(34, 3, 261)) - 0.5) + 0.012 * (s3 - 0.5) + 0.03 * bare * (ext(vnoise(40, 262)) - 0.5)).astype(np.float32)
    rou = np.full((NE, NE), 0.82, np.float32)
    # --- touffes : partagées (périodiques) + de variante (intérieur) ---
    r = np.random.default_rng(900)
    shared = poisson_wrap(200, 901, mind=0.3)
    P = [(x, y, rng_size) for (x, y), rng_size in zip(shared, r.uniform(0.20, 0.38, len(shared)))]
    inner = poisson_wrap(80 + 10 * var, 950 + var, margin=1.4, mind=0.3)
    inner = [(x, y) for (x, y) in inner if abs(x) < 3.7 and abs(y) < 3.7]
    P += [(x, y, s) for (x, y), s in zip(inner, rng.uniform(0.2, 0.40, len(inner)))]
    # grosses touffes isolées (moins nombreuses, hautes) : relief et rythme
    big = poisson_wrap(15, 960, mind=1.0)
    P += [(x, y, s) for (x, y), s in zip(big, r.uniform(0.42, 0.62, len(big)))]
    tv = tufts(P, np.random.default_rng(970 + var), scale=1.0, dry=0.0)
    fin = poisson_wrap(420, 980, mind=0.2) + [(x, y) for (x, y) in poisson_wrap(90, 990 + var, margin=1.4, mind=0.2) if abs(x) < 3.7 and abs(y) < 3.7]   # couche fine : micro-relief visible aux forts zooms (x4)
    tf = tufts([(x, y, s) for (x, y), s in zip(fin, np.random.default_rng(985 + var).uniform(0.10, 0.18, len(fin)))], np.random.default_rng(986 + var), segs=3, nbl=(4, 7))
    tv = (np.concatenate([tv[0], tf[0]]), np.concatenate([tv[1], tf[1] + len(tv[0])]), np.concatenate([tv[2], tf[2]]))
    lu = (col * np.array([0.3, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
    col = (lu + (col - lu) * 0.72) * 1.07   # désaturation (audit : herbe trop saturée) et remontée de luminosité
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=h, tufts=tv)


def herbe_tile(var):
    import herbe
    return herbe.herbe_tile(var)


# ---------------------------------------------------------------- terre
def terre_tile(var):
    rng = np.random.default_rng(400 + var)
    em = C.edge_mask(1.5)
    t1 = ext(fbm(3, 4, 301)); t2 = ext(fbm(11, 4, 302)); t3 = ext(fbm(40, 3, 303)); fine = ext(vnoise(500, 304))
    BASE, LIGHT, DARKC = rgb('#917454'), rgb('#ad9370'), rgb('#6f5640')
    col = lerp(BASE[None, None], LIGHT[None, None], smoothstep(0.35, 0.7, t1)[..., None])
    col = lerp(col, DARKC[None, None], (0.55 * smoothstep(0.6, 0.3, t2))[..., None])
    col = col * (0.86 + 0.28 * t3[..., None]) * (1 + (fine[..., None] - 0.5) * 0.30)
    # cailloux : cellules de Voronoï (relief + teintes)
    f1, f2, idn = voronoi(78, 311); F1 = ext(f1); IDN = ext(idn)
    peb = (IDN > 0.7) * smoothstep(0.40, 0.18, F1)
    pc = lerp(rgb('#6f6152')[None, None], rgb('#a39478')[None, None], IDN[..., None])
    col = lerp(col, pc * (0.7 + 0.5 * peb[..., None]), (0.85 * peb)[..., None])
    # craquelures de séchage
    c1, c2, cid = voronoi(7, 321); crk = ext(smoothstep(0.07, 0.0, (c2 - c1))) * smoothstep(0.55, 0.75, ext(vnoise(8, 322)))
    col = col * (1 - 0.22 * crk[..., None])
    # variantes : ornière + flaque séchée + herbes
    rut = np.zeros((NE, NE), np.float32)
    if var >= 1:
        ang = rng.uniform(-0.3, 0.3) + (np.pi / 2 if var % 2 else 0)
        c_, s_ = np.cos(ang), np.sin(ang); v = -X * s_ + Y * c_
        for off in (-0.85, 0.85):
            rut = np.maximum(rut, 1 - smoothstep(0.12, 0.34, np.abs(v - off - 0.4 * np.sin(X * c_ * 0.5 + Y * s_ * 0.5 + var))))
        rut = rut * em * (0.6 + 0.4 * ext(vnoise(14, 330 + var)))
        col = col * (1 - 0.22 * rut[..., None])
    cx, cy = rng.uniform(-2.5, 2.5, 2)
    pud = C.blob(cx, cy, rng.uniform(0.5, 1.0), rng.uniform(0.4, 0.8), rng.uniform(0, 3), 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em * (0.0 if var == 0 else 1.0)
    col = lerp(col, rgb('#b09a78')[None, None] * (0.9 + 0.2 * fine[..., None]), (0.7 * pud)[..., None])
    h = (0.03 * peb + 0.045 * (ext(fbm(20, 3, 341)) - 0.5) - 0.025 * rut + 0.006 * (fine - 0.5) - 0.012 * crk + 0.004 * pud).astype(np.float32)
    rou = np.full((NE, NE), 0.93, np.float32)
    P = [(x, y, s) for (x, y), s in zip(poisson_wrap(22, 905, mind=0.8), np.random.default_rng(906).uniform(0.08, 0.2, 99))]
    inner = poisson_wrap(8 + 5 * var, 990 + var, margin=1.4, mind=0.8)
    P += [(x, y, s) for (x, y), s in zip(inner, rng.uniform(0.1, 0.22, len(inner)))]
    tv = tufts(P, np.random.default_rng(980 + var), dry=0.65, nbl=(3, 6))
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=h, tufts=tv)


# ---------------------------------------------------------------- gravier
def gravier_tile(var):
    rng = np.random.default_rng(500 + var)
    em = C.edge_mask(1.5)
    tone = ext(fbm(4, 4, 401)); fine = ext(vnoise(500, 402))
    col = np.zeros((NE, NE, 3), np.float32); h = np.zeros((NE, NE), np.float32)
    PAL = [rgb('#a8a093'), rgb('#c0b8a4'), rgb('#8a857a'), rgb('#cdbfa3'), rgb('#988c7c'), rgb('#b2a994'), rgb('#7c7873')]
    acc = np.zeros((NE, NE, 3), np.float32); hh = np.zeros((NE, NE), np.float32)
    cellsets = [(34, 411, 1.0), (64, 412, 0.7), (118, 413, 0.45)]
    base = rgb('#69635a')[None, None] * np.ones((NE, NE, 3), np.float32)
    col = base.copy()
    for (cells, seed, hw) in cellsets:
        f1, f2, idn = voronoi(cells, seed); F1 = ext(f1); IDN = ext(idn)
        # grain : arrondi (dôme), taille variable
        k = (IDN > 0.18)
        dome = np.clip(1 - (F1 / (0.5 + 0.25 * IDN)) ** 2, 0, 1) * k
        pal = np.stack([PAL[int(i * len(PAL)) % len(PAL)] for i in np.linspace(0, 0.999, 64)])
        pc = pal[np.clip((IDN * 64).astype(int), 0, 63)]
        shade = 0.55 + 0.6 * np.sqrt(dome)
        col = np.where((dome > 0.02)[..., None], pc * shade[..., None] * (0.92 + 0.2 * tone[..., None]), col) if True else col
        hh = np.maximum(hh, dome * 0.030 * hw)
    col = col * (1 + (fine[..., None] - 0.5) * 0.16)
    # variantes : zone de sable / terre mélangée, mauvaises herbes dans les creux
    sand = np.zeros((NE, NE), np.float32)
    if var >= 1:
        for k in range(var):
            cx, cy = rng.uniform(-3, 3, 2)
            sand = np.maximum(sand, C.blob(cx, cy, rng.uniform(0.7, 1.6), rng.uniform(0.6, 1.2), rng.uniform(0, 3), 0.8, ext(vnoise(5, int(rng.integers(1e6))))) * em)
    col = lerp(col, rgb('#a58e6c')[None, None] * (0.9 + 0.2 * fine[..., None]), (0.45 * sand)[..., None])
    rou = np.full((NE, NE), 0.78, np.float32)
    P = [(x, y, s) for (x, y), s in zip(poisson_wrap(20, 907, mind=0.9), np.random.default_rng(908).uniform(0.08, 0.2, 99))]
    inner = poisson_wrap(6 + 4 * var, 995 + var, margin=1.4, mind=0.9)
    P += [(x, y, s) for (x, y), s in zip(inner, rng.uniform(0.1, 0.2, len(inner)))]
    tv = tufts(P, np.random.default_rng(985 + var), dry=0.5, nbl=(3, 6))
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=hh.astype(np.float32), tufts=tv)


# ---------------------------------------------------------------- parcelles
CONC = rgb('#b2aa98'); CONC_W = rgb('#beb29a'); CONC_C = rgb('#a9a79c'); JNT = rgb('#4a4640')   # v2 : plus clair et plus chaud (la ville était grise et sombre)
ASPHL = rgb('#646160')


def beton_tile(var):
    rng = np.random.default_rng(600 + var)
    em = C.edge_mask(1.2)
    size = [2.5, 2.5, 2.0, 2.5, 1.25, 2.0, 2.5, 1.25, 5.0][var % 9]
    dj, cid, col_i, row_i, fx, fy = C.slabs(size, size, 0.05, 61)
    mot = ext(fbm(6, 5, 611)); fine = ext(vnoise(460, 612)); mid = ext(fbm(48, 3, 613))
    tone = lerp(0.89, 1.08, cid)
    tint = np.where((cid > 0.68)[..., None], CONC_W[None, None], np.where((cid < 0.25)[..., None], CONC_C[None, None], CONC[None, None]))
    a = tint * tone[..., None] * (0.86 + 0.28 * mot[..., None]) * (1 + (fine[..., None] - 0.5) * 0.05) * (1 + (mid[..., None] - 0.5) * 0.20)   # v2 : peu de grain fin (moiré à l'échelle du jeu), plus de variation par plaques de 0,3 à 2 m
    # balayage / dégradé de dalle : bords plus sombres (salissure) et centre lavé
    edge_d = np.minimum(np.minimum(fx, size - fx), np.minimum(fy, size - fy))
    a = a * (1 - 0.24 * np.exp(-edge_d / 0.30)[..., None] * (0.4 + 0.6 * mot[..., None]))   # bords de dalle salis, épaufrures
    # granulats
    jt = 1 - smoothstep(0.016, 0.050, dj)   # v2 : joints de ~7 cm (lisibles à 9 px/m), sombres
    a = lerp(a, JNT[None, None] * (0.8 + 0.4 * fine[..., None]), (0.92 * jt)[..., None])
    chip = smoothstep(0.62, 0.80, ext(vnoise(70, 616))) * (1 - smoothstep(0.0, 0.16, edge_d)) * em   # épaufrures au bord des dalles
    a = a * (1 - 0.30 * chip[..., None])
    # variantes : fissures, taches, réparation, herbes dans les joints
    groove = np.zeros((NE, NE), np.float32); dark = np.zeros((NE, NE), np.float32)
    ncr = [1, 2, 3, 2, 4, 1, 3, 2, 2][var % 9]
    for k in range(ncr):
        groove = np.maximum(groove, C.crack(rng, rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5), rng.uniform(0, 6.28), rng.uniform(1.0, 2.8), width=rng.uniform(0.016, 0.030)))
    groove *= em
    for k in range(2 + var % 3):
        cx, cy = rng.uniform(-3.8, 3.8, 2)
        dark = np.maximum(dark, 0.55 * C.blob(cx, cy, rng.uniform(0.2, 0.7), rng.uniform(0.2, 0.5), rng.uniform(0, 3), 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    if var % 9 in (3, 6):   # v2 : tampon de regard rond en fonte (couvercle, couronne claire, quadrillage) : mobilier lisible à 100 %
        cx, cy = rng.uniform(-2.2, 2.2, 2); rr_ = np.hypot(X - cx, Y - cy)
        cov_ = np.where(rr_ < 0.40, 1.0, 0.0)[..., None]; ring = ((rr_ > 0.36) & (rr_ < 0.46))[..., None]
        grid = (((np.abs(np.mod(X - cx, 0.09)) < 0.015) | (np.abs(np.mod(Y - cy, 0.09)) < 0.015)) & (rr_ < 0.34))[..., None]
        a = np.where(rr_[..., None] < 0.46, np.where(cov_ > 0, np.array([0.23, 0.23, 0.25])[None, None] * (1.0 + 0.35 * grid) * (0.85 + 0.3 * fine[..., None]), a * 0.55), a)
        a = np.where(ring & (rr_[..., None] > 0.40), np.array([0.36, 0.35, 0.34])[None, None], a)
    a = a * (1 - 0.5 * np.clip(groove, 0, 1)[..., None]) * (1 - 0.45 * dark[..., None])
    # mousse / saleté dans les joints
    moss = jt * smoothstep(0.55, 0.8, ext(vnoise(22, 615))) * em
    a = lerp(a, rgb('#4a6a2a')[None, None], (0.45 * moss)[..., None])
    lip = (cid - 0.5) * 0.008
    h = lip - 0.014 * jt - 0.013 * groove + 0.004 * smoothstep(0.03, 0.2, dj) + 0.003 * (fine - 0.5)
    rou = np.full((NE, NE), 0.88, np.float32)
    P = []
    # mauvaises herbes aux croisements de joints (sur la grille, périodique)
    nx = int(round(10 / size)); rr = np.random.default_rng(920 + var)
    for i in range(nx + 1):
        for j in range(nx + 1):
            if rr.random() < 0.22:
                P.append((-5 + i * size + rr.normal(0, 0.05), -5 + j * size + rr.normal(0, 0.05), rr.uniform(0.07, 0.16)))
    tv = tufts(P, np.random.default_rng(930 + var), dry=0.3, nbl=(3, 6))
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou, h=h.astype(np.float32), tufts=tv)


def pave_tile(var):
    rng = np.random.default_rng(700 + var)
    em = C.edge_mask(1.2)
    pw, ph = [(1.00, 0.50), (1.25, 0.625), (0.80, 0.40), (1.00, 0.50), (0.80, 0.80), (1.25, 0.625), (1.00, 0.50), (1.67, 0.833), (0.80, 0.40)][var % 9]   # v3 : briques de 80 cm à 1,67 m (une brique = 7 à 15 px en jeu ; les formats précédents, 2 à 5 px, donnaient le moiré)   # v2 : formats lisibles à l'échelle du jeu (pavé de 20 x 10 cm = 2 px : moiré)
    dj, cid, ci, ri, fx, fy = C.slabs(pw, ph, 0.014, 71, bond=(var % 9 != 4))
    # pavés : distance au joint -> arrondi
    PAL = [rgb('#aba392'), rgb('#b6ab98'), rgb('#9f978a'), rgb('#bcb19d'), rgb('#ab9f8e'), rgb('#a6a198')]   # v4 : une seule palette (plus de plaques gris-bleu / beige de tons trop différents)
    pal = np.stack(PAL)
    pc = pal[np.clip((cid * len(PAL)).astype(int), 0, len(PAL) - 1)]
    mot = ext(fbm(7, 5, 711)); fine = ext(vnoise(480, 712)); mid = ext(fbm(60, 3, 713))
    a = pc * lerp(0.90, 1.08, ((cid * 977) % 1.0))[..., None] * (0.90 + 0.20 * mot[..., None]) * (1 + (fine[..., None] - 0.5) * 0.04) * (1 + (mid[..., None] - 0.5) * 0.16)
    # bandes d'ornement : deux rangs de pavés sombres tous les 2,5 m
    band = (np.abs(np.mod(Y + 5.0, 5.0)) < ph * 1.0) if var % 3 != 2 else (np.abs(np.mod(X + 5.0, 5.0)) < ph * 1.0)
    a = np.where(band[..., None], a * np.array([0.90, 0.90, 0.90])[None, None], a)
    # bord de pavé plus clair (arête usée), centre légèrement salé
    a = a * (1 + 0.10 * smoothstep(0.01, 0.025, dj) * (1 - smoothstep(0.025, 0.05, dj)))[..., None]
    a = a * (1 + 0.13 * (((fx < 0.035) | (fy < 0.035)).astype(np.float32)))[..., None] * (1 - 0.14 * (((pw - fx < 0.035) | (ph - fy < 0.035)).astype(np.float32)))[..., None]   # v4 : arêtes de pavé (lumière NO, ombre SE) : pavés nets, plus flous
    jt = 1 - smoothstep(0.010, 0.034, dj)   # v3 : joints de sable ~4 cm, plus sombres
    sand = rgb('#6f6353')
    a = lerp(a, sand[None, None] * (0.8 + 0.4 * fine[..., None]), (0.95 * jt)[..., None])
    moss = jt * smoothstep(0.5, 0.8, ext(vnoise(26, 715))) * em
    a = lerp(a, rgb('#4c6b2b')[None, None], (0.5 * moss)[..., None])
    dark = np.zeros((NE, NE), np.float32)
    for k in range(2 + var % 3):
        cx, cy = rng.uniform(-3.8, 3.8, 2)
        dark = np.maximum(dark, 0.5 * C.blob(cx, cy, rng.uniform(0.3, 0.8), rng.uniform(0.25, 0.6), rng.uniform(0, 3), 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    a = a * (1 - 0.35 * dark[..., None])
    # affaissement : creux doux
    sag = (ext(fbm(4, 3, 716)) - 0.5) * 0.02 * em
    dome = np.clip(1 - ((dj - 0.0) / 0.03), 0, 1) ** 0.5
    h = -0.012 * jt - 0.006 * (1 - smoothstep(0.0, 0.03, dj)) + (cid - 0.5) * 0.004 + sag
    rou = np.full((NE, NE), 0.85, np.float32)
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou, h=h.astype(np.float32), tufts=None)


def asphalte_tile(var):
    rng = np.random.default_rng(800 + var)
    em = C.edge_mask(1.4)
    mot = ext(fbm(5, 5, 11)); mot2 = ext(fbm(14, 4, 12)); speck = ext(vnoise(330, 13)); speck2 = ext(vnoise(512, 14))
    a = ASPHL[None, None] * (0.80 + 0.46 * mot[..., None]) * (0.90 + 0.20 * mot2[..., None]) * (1 + ((speck - 0.5) * 0.12 + (speck2 - 0.5) * 0.05)[..., None])   # v2 : grain fin réduit (moiré), plaques de 0,5 à 2 m plus marquées
    # taches d'huile là où se garent les voitures
    paint = np.zeros((NE, NE), np.float32); groove = np.zeros((NE, NE), np.float32); dark = np.zeros((NE, NE), np.float32); patch = np.zeros((NE, NE), np.float32)
    wear = ext(fbm(40, 4, 31)); wear = smoothstep(0.30, 0.62, wear)
    if var in (0, 1):   # places de stationnement : rangée de 4 places de 2,5 m x 5 m, sur la moitié de la tuile
        yb = -4.5 if var == 0 else 0.0
        for i in range(-2, 3):
            xl = i * 2.5
            paint = np.maximum(paint, ((np.abs(X - xl) < 0.085) & (Y > yb) & (Y < yb + 4.5) & (np.abs(X) < 4.99)).astype(np.float32))
        paint = np.maximum(paint, ((np.abs(Y - (yb + 4.5)) < 0.085) & (np.abs(X) < 4.99)).astype(np.float32))
        for i in range(-2, 2):
            if rng.random() < 0.6:
                cx = i * 2.5 + 1.25 + rng.normal(0, 0.1); cy = yb + 2.2
                dark = np.maximum(dark, 0.55 * C.blob(cx, cy, 0.45, 0.35, 0, 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    elif var == 3:   # places perpendiculaires, sens X
        xb = -4.5 if True else 0
        for i in range(-2, 3):
            yl = i * 2.5
            paint = np.maximum(paint, ((np.abs(Y - yl) < 0.085) & (X > 0.0) & (X < 4.5) & (np.abs(Y) < 4.99)).astype(np.float32))
        paint = np.maximum(paint, ((np.abs(X - 4.5) < 0.085) & (np.abs(Y) < 4.99)).astype(np.float32))
        for i in range(-2, 2):
            if rng.random() < 0.6: dark = np.maximum(dark, 0.55 * C.blob(2.2, i * 2.5 + 1.25, 0.4, 0.45, 0, 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    elif var == 2:   # cour de service : hachures jaunes et flèche d'allée
        for k in range(-4, 4):
            x0 = k * 0.9
            hatch = (np.abs((X - x0) - (Y - 1.0) * 0.9 + 0.0) < 0.12) & (np.abs(Y - 1.0) < 1.2) & (np.abs(X) < 3.5)
            paint = np.maximum(paint, hatch.astype(np.float32))
    for k in range(2 + var % 4):
        groove = np.maximum(groove, C.crack(rng, rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5), rng.uniform(0, 6.28), rng.uniform(1.0, 3.0), width=rng.uniform(0.018, 0.034)))
    if var >= 4:   # rustine d'enrobé
        cx, cy = rng.uniform(-2.5, 2.5, 2); rect = (np.abs(X - cx) < rng.uniform(0.7, 1.5)) & (np.abs(Y - cy) < rng.uniform(0.6, 1.2)); patch = rect.astype(np.float32) * em
    groove *= em
    pa = paint * em * (0.6 + 0.4 * wear) * (1 - 0.25 * (speck2 > 0.8))
    pc = rgb('#e6e4da') if var != 2 else rgb('#dcb840')
    a = a * (1 - 0.35 * np.clip(groove, 0, 1)[..., None]) * (1 - 0.45 * dark[..., None])
    a = np.where(patch[..., None] > 0.5, a * 0.80, a)
    if var in (2, 4, 5):   # v2 : bouche d'égout ronde (couvercle de fonte, couronne claire, quadrillage) et grille d'avaloir : mobilier lisible à 100 %
        r3 = np.random.default_rng(850 + var); mx, my = r3.uniform(-2.5, 2.5, 2); rm = np.hypot(X - mx, Y - my)
        grid = (((np.abs(np.mod(X - mx, 0.09)) < 0.015) | (np.abs(np.mod(Y - my, 0.09)) < 0.015)) & (rm < 0.33))[..., None]
        a = np.where((rm < 0.40)[..., None], np.array([0.20, 0.20, 0.22])[None, None] * (1.0 + 0.4 * grid), a)
        a = np.where(((rm >= 0.36) & (rm < 0.46))[..., None], np.array([0.33, 0.32, 0.31])[None, None], a)
        gx, gy = mx + 2.0, my - 1.6
        gr = ((np.abs(X - gx) < 0.42) & (np.abs(Y - gy) < 0.20))[..., None]; bars = (np.abs(np.mod(X - gx, 0.07)) < 0.02)[..., None]
        a = np.where(gr, np.array([0.17, 0.17, 0.19])[None, None] * (1.0 + 0.8 * bars), a)
    a = lerp(a, pc[None, None] * (0.9 + 0.1 * mot[..., None]), pa[..., None])
    h = -0.012 * groove + 0.0035 * (speck - 0.5) + 0.006 * (mot2 - 0.5)
    rou = np.where(pa > 0.3, 0.72, 0.88).astype(np.float32)
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou, h=h.astype(np.float32), tufts=None)


# ---------------------------------------------------------------- rochers (gisements)
def rochers(pos, rng, pal, nr=6, ns=9):
    """Blocs facettés : sphère bruitée écrasée, une face = 4 sommets propres (arêtes vives). pos = [(x, y, rayon, hauteur relative)]. Renvoie (V, F, couleurs)."""
    V = []; F = []; COL = []
    for (px, py, r, hr, *zz) in pos:
        z0 = zz[0] if zz else 0.0
        ph = rng.uniform(0, 6.28, 3); a1 = rng.uniform(0.7, 1.35); rot = rng.uniform(0, 6.28)
        base = pal[int(rng.integers(len(pal)))] * rng.uniform(0.82, 1.15)
        def pt(i, j):
            th = np.pi * (0.12 + 0.88 * i / nr) * 0.5 + 0.0; ph_ = 2 * np.pi * j / ns
            d = 1 + 0.30 * np.sin(2 * ph_ + ph[0] + i) + 0.20 * np.sin(3 * ph_ + ph[1]) + 0.12 * np.sin(5 * ph_ + ph[2] + 2 * i)
            rr = r * d * np.sin(th + 0.25) * (1.0 if i > 0 else 0.0)
            x = rr * np.cos(ph_ + rot); y = rr * a1 * np.sin(ph_ + rot); z = z0 + r * hr * np.cos(th) * (0.85 + 0.25 * np.sin(ph_ * 2 + ph[0])) - 0.04
            return (px + x, py + y, z)
        for i in range(nr):
            for j in range(ns):
                q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
                o = len(V); V += q; F.append((o, o + 1, o + 2, o + 3))
                tone = (0.78 + 0.34 * (i / nr)) * rng.uniform(0.9, 1.08)   # sommet plus clair, flancs plus sombres, facettes irrégulières
                c = np.clip(base * tone, 0, 1); COL += [c] * 4
    if not V: return np.zeros((0, 3)), np.zeros((0, 4), int), np.zeros((0, 4))
    col = np.array(COL, np.float32); col = np.concatenate([np.clip(col, 0, 1) ** 2.2, np.ones((len(col), 1), np.float32)], 1)
    return np.array(V, np.float32), np.array(F, np.int32), col


def _merge(a, b):
    return (np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1] + len(a[0])]), np.concatenate([a[2], b[2]]))


GIS = {   # famille : (sol de fond sombre, clair, teinte des blocs, éclats, densité, hauteur)
    'houille': ('#2c2b2d', '#46444a', ['#202024', '#2e2d33', '#3b3a42', '#17171a'], 1.0, 1.0),
    'roche': ('#8a857a', '#aaa496', ['#a8a396', '#bdb8a8', '#8f8a7e', '#cdc7b4', '#9b9588'], 1.0, 0.9),
    'rouille': ('#6b4634', '#8d5f47', ['#7a4a35', '#93573b', '#a66a48', '#5e3a2b', '#b07850'], 1.0, 0.9),
    'cuivre': ('#5b625a', '#7b8479', ['#6f8d7e', '#5d7d70', '#86a392', '#4d6a5e', '#9a7a52'], 1.0, 0.9),
    'or': ('#8b7a58', '#aa9870', ['#b79a4e', '#9d8442', '#cfb465', '#85703a', '#a89870'], 0.8, 0.8),
    'sable': ('#bfa878', '#d6c294', [], 0.0, 0.0),
    'petrole': ('#26232a', '#3c3841', ['#1b1920', '#2a2730'], 0.35, 0.5),
}


def gisement_tile(fam, var):
    rng = np.random.default_rng(1200 + 17 * hash(fam) % 997 + var) if False else np.random.default_rng(1200 + sum(map(ord, fam)) * 7 + var)
    dark, light, pal, dens, hh = GIS[fam]; dark, light = rgb(dark), rgb(light); em = C.edge_mask(1.2)
    t1 = ext(fbm(3, 4, 1301)); t2 = ext(fbm(12, 4, 1302)); fine = ext(vnoise(500, 1304))
    col = lerp(dark[None, None], light[None, None], smoothstep(0.30, 0.75, t1)[..., None]) * (0.86 + 0.28 * ext(fbm(40, 3, 1303))[..., None]) * (1 + (fine[..., None] - 0.5) * 0.3)
    f1, f2, idn = voronoi(110, 1311 + var); F1 = ext(f1); IDN = ext(idn)   # cailloux fins
    peb = smoothstep(0.34, 0.14, F1) * (IDN > 0.3)
    if pal:
        pc = np.stack([rgb(c) for c in pal]); pcol = pc[np.clip((IDN * len(pal)).astype(int), 0, len(pal) - 1)]
        col = lerp(col, pcol * (0.65 + 0.6 * peb[..., None]), (0.8 * peb)[..., None])
    mound = np.exp(-((X / 3.0) ** 2 + (Y / 2.6) ** 2)) * (0.0 if fam in ('sable', 'petrole') else 0.30)   # le gisement forme une butte au centre
    h = (0.025 * peb + 0.05 * (ext(fbm(18, 3, 1341)) - 0.5) + 0.006 * (fine - 0.5) + mound).astype(np.float32)
    rou = np.full((NE, NE), 0.88, np.float32)
    if fam == 'sable':   # rides de vent
        rip = np.sin((X * 0.9 + Y * 0.5) * 2 * np.pi / 0.55 + 2.2 * (ext(fbm(5, 3, 1351)) - 0.5) * 6) * 0.5 + 0.5
        col = col * (0.9 + 0.2 * rip[..., None]); h = h + (0.02 * rip).astype(np.float32); rou[:] = 0.95
    if fam == 'petrole':   # nappe huileuse : taches lisses et brillantes
        cx, cy = rng.uniform(-1.5, 1.5, 2)
        nap = C.blob(cx, cy, 2.6, 1.9, rng.uniform(0, 3), 0.55, ext(vnoise(5, int(rng.integers(1e6))))) * em
        col = lerp(col, rgb('#100f14')[None, None], (0.92 * nap)[..., None]); rou = np.where(nap > 0.5, 0.16, rou).astype(np.float32); h = h * (1 - 0.8 * nap)
    P = []
    if dens > 0:
        n = int((18 + 6 * var) * dens)
        P0 = [p for p in poisson_wrap(n * 3, 1400 + var, margin=1.0, mind=0.75) if np.hypot(p[0], p[1]) < 3.6 and abs(p[0]) + abs(p[1]) < 4.6][:n]
        for (x, y) in P0:
            big = rng.random() < 0.22
            P.append((x, y, rng.uniform(0.6, 1.0) if big else rng.uniform(0.22, 0.5), hh * rng.uniform(0.9, 1.4), 0.30 * np.exp(-((x / 3.0) ** 2 + (y / 2.6) ** 2))))
        # éclats / gravats au pied
        P += [(x + rng.normal(0, 0.6), y + rng.normal(0, 0.6), rng.uniform(0.07, 0.14), 0.7, 0.3 * np.exp(-(((x) / 3.0) ** 2 + ((y) / 2.6) ** 2))) for (x, y, *_) in P[:n // 2]]
    rocks = rochers(P, rng, [rgb(c) for c in pal]) if P else None
    tv = tufts([(x, y, s) for (x, y), s in zip(poisson_wrap(10, 1450 + var, margin=1.4, mind=1.2), np.random.default_rng(1451).uniform(0.08, 0.16, 99))], np.random.default_rng(1452 + var), dry=0.8, nbl=(3, 5)) if fam in ('roche', 'rouille', 'cuivre', 'or') else None
    if rocks is not None: tv = rocks if tv is None else _merge(rocks, tv)
    lu = (col * np.array([0.3, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
    col = lu + (col - lu) * 0.9
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=h, tufts=tv)


# ---------------------------------------------------------------- champs cultivés (rangs alignés sur X : continus d'une tuile à l'autre)
CHAMPS = {   # famille : (couleur du rang (base, pointe), couleur du sol, pas des rangs (m), hauteur des plants, densité 0..1, largeur des lames)
    'nu': (None, '#6a4a32', 0.75, 0, 0),
    'ble_vert': (('#3e5a24', '#8fb04a'), '#6a4a32', 0.25, 0.30, 1.0),
    'ble_mur': (('#8a6c2c', '#e0be5c'), '#6a4a32', 0.25, 0.42, 1.0),
    'mais': (('#3d5a22', '#86a845'), '#6a4a32', 0.75, 0.75, 0.8),
    'colza': (('#4a6a28', '#e6d23a'), '#6a4a32', 0.4, 0.38, 1.0),
    'plantation': (('#34552a', '#7fa650'), '#6a4a32', 0.9, 0.5, 0.9),
    'vigne': (('#4a5a2a', '#8c9a3e'), '#6a4a32', 1.25, 0.55, 0.9),
}


def champ_tile(fam, var):
    rng = np.random.default_rng(1700 + sum(map(ord, fam)) * 5 + var)
    pal, soil, pitch, hp, dens = CHAMPS[fam]; em = C.edge_mask(1.0); sd = rgb(soil)
    t1 = ext(fbm(3, 4, 1701)); fine = ext(vnoise(500, 1704)); t3 = ext(fbm(40, 3, 1703))
    col = lerp(sd[None, None] * 0.82, sd[None, None] * 1.22, smoothstep(0.3, 0.7, t1)[..., None]) * (0.88 + 0.24 * t3[..., None]) * (1 + (fine[..., None] - 0.5) * 0.32)
    pit = 10.0 / round(10.0 / pitch)   # pas ajusté pour tomber juste sur 10 m : les rangs se raccordent d'une tuile à l'autre
    ph = (Y / pit) % 1.0; fur = 0.5 - 0.5 * np.cos(2 * np.pi * ph)   # 0 = sillon, 1 = butte
    h = (0.12 * (fur - 0.5) * min(1.0, pit / 0.5) + 0.02 * (ext(fbm(20, 3, 1741)) - 0.5) + 0.006 * (fine - 0.5)).astype(np.float32)
    col = col * (0.78 + 0.34 * fur[..., None])
    rou = np.full((NE, NE), 0.92, np.float32)
    f1, f2, idn = voronoi(70, 1711 + var); peb = smoothstep(0.30, 0.12, ext(f1)) * (ext(idn) > 0.7)
    col = lerp(col, rgb('#8a7a64')[None, None], (0.5 * peb)[..., None])
    tv = None
    if pal:
        nrow = int(round(10.0 / pit)); rowsy = [(-5 + pit * (k + 0.5)) for k in range(nrow)]
        step = 0.5 if hp < 0.4 else 0.6
        P = []
        for ry in rowsy:
            for x in np.arange(-5 + step / 2, 5, step):
                if rng.random() < dens: P.append((x + rng.normal(0, 0.05), ry + rng.normal(0, 0.03), hp * rng.uniform(0.8, 1.15)))
        P = [p for p in P if abs(p[0]) < 4.95]
        wide = 1.0 if hp < 0.4 else 2.3
        tv = tufts(P, np.random.default_rng(1760 + var), segs=4, nbl=(5, 8) if hp < 0.4 else (5, 7), pal=pal, wmul=wide)
        # lisière des rangs : pas de plant dans les 2 premiers cm du bord (raccord) : positions déjà à 0,25 m du bord
        if fam == 'colza':
            fl = [(p[0], p[1], 0.07) for p in P[::2]]
            tv = _merge(tv, rochers([(x, y, 0.07, 0.8) for (x, y, _) in fl], np.random.default_rng(1770), [rgb('#f0dc3c'), rgb('#e8cc30')], nr=2, ns=5))
        col = lerp(col, (rgb(pal[0]) * 0.8)[None, None], (0.55 * (1 - smoothstep(0.1, 0.35, np.abs(ph - 0.5))))[..., None])
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=h, tufts=tv)
