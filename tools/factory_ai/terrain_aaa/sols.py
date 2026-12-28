"""Tuiles de sol : herbe (touffes 3D), terre, gravier, parcelles béton / pavés / asphalte. Voir champs.py pour les règles d'assemblage."""
import numpy as np
import champs as C
from champs import X, Y, NE, RES, ext, fbm, vnoise, voronoi, smoothstep, lerp, rgb

NB = C.NB


# ---------------------------------------------------------------- touffes d'herbe 3D
def tufts(positions, rng, scale=1.0, hue=None, segs=5, nbl=(8, 14), dry=0.0):
    """Touffes de lames (rubans courbes) : positions = [(x, y, taille)] ; renvoie (V, F, couleurs par sommet)."""
    V = []; F = []; COL = []
    base_lush = rgb('#34471f'); tip_lush = rgb('#93a955')
    for (px, py, sz) in positions:
        n = int(rng.integers(nbl[0], nbl[1] + 1))
        tone = rng.uniform(0.85, 1.15); yel = np.clip(rng.normal(0.25, 0.25), 0, 1) + dry
        tip = lerp(tip_lush, rgb('#c3b45a'), np.clip(yel, 0, 1) * 0.8) * tone
        bas = lerp(base_lush, rgb('#6a6a2c'), np.clip(yel, 0, 1) * 0.6) * (0.9 + 0.2 * rng.random())
        for b in range(n):
            a = rng.uniform(0, 2 * np.pi); lean = rng.uniform(0.25, 0.85)
            L = sz * scale * rng.uniform(0.55, 1.0); w0 = rng.uniform(0.016, 0.026) * (0.5 + 0.5 * sz / 0.2)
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


# ---------------------------------------------------------------- herbe
def herbe_tile(var):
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
    lu = (col * np.array([0.3, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
    col = (lu + (col - lu) * 0.72) * 1.07   # désaturation (audit : herbe trop saturée) et remontée de luminosité
    return dict(alb=np.clip(col, 0, 1).astype(np.float32), rou=rou, h=h, tufts=tv)


# ---------------------------------------------------------------- terre
def terre_tile(var):
    rng = np.random.default_rng(400 + var)
    em = C.edge_mask(1.5)
    t1 = ext(fbm(3, 4, 301)); t2 = ext(fbm(11, 4, 302)); t3 = ext(fbm(40, 3, 303)); fine = ext(vnoise(500, 304))
    BASE, LIGHT, DARKC = rgb('#8c6a46'), rgb('#a98860'), rgb('#6a4e32')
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
    PAL = [rgb('#9b9488'), rgb('#b4ad9d'), rgb('#7e7a72'), rgb('#c0b49a'), rgb('#8c8174'), rgb('#a39b8a'), rgb('#6f6c68')]
    acc = np.zeros((NE, NE, 3), np.float32); hh = np.zeros((NE, NE), np.float32)
    cellsets = [(34, 411, 1.0), (64, 412, 0.7), (118, 413, 0.45)]
    base = rgb('#5b564e')[None, None] * np.ones((NE, NE, 3), np.float32)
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
CONC = rgb('#9b988e'); CONC_W = rgb('#a39b8b'); CONC_C = rgb('#95948f'); JNT = rgb('#3d3b37')
ASPHL = rgb('#4f4e51')


def beton_tile(var):
    rng = np.random.default_rng(600 + var)
    em = C.edge_mask(1.2)
    size = [2.5, 2.5, 2.0, 2.5, 1.25, 2.0, 2.5, 1.25, 5.0][var % 9]
    dj, cid, col_i, row_i, fx, fy = C.slabs(size, size, 0.05, 61)
    mot = ext(fbm(6, 5, 611)); fine = ext(vnoise(460, 612)); mid = ext(fbm(48, 3, 613))
    tone = lerp(0.93, 1.05, cid)
    tint = np.where((cid > 0.68)[..., None], CONC_W[None, None], np.where((cid < 0.25)[..., None], CONC_C[None, None], CONC[None, None]))
    a = tint * tone[..., None] * (0.90 + 0.18 * mot[..., None]) * (1 + (fine[..., None] - 0.5) * 0.12) * (1 + (mid[..., None] - 0.5) * 0.10)
    # balayage / dégradé de dalle : bords plus sombres (salissure) et centre lavé
    edge_d = np.minimum(np.minimum(fx, size - fx), np.minimum(fy, size - fy))
    a = a * (1 - 0.14 * np.exp(-edge_d / 0.35)[..., None] * (0.4 + 0.6 * mot[..., None]))
    # granulats
    a = a + ((ext(vnoise(512, 614)) > 0.9)[..., None]) * 0.03
    jt = 1 - smoothstep(0.012, 0.034, dj)
    a = lerp(a, JNT[None, None] * (0.8 + 0.4 * fine[..., None]), (0.82 * jt)[..., None])
    # variantes : fissures, taches, réparation, herbes dans les joints
    groove = np.zeros((NE, NE), np.float32); dark = np.zeros((NE, NE), np.float32)
    ncr = [1, 2, 3, 2, 4, 1, 3, 2, 2][var % 9]
    for k in range(ncr):
        groove = np.maximum(groove, C.crack(rng, rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5), rng.uniform(0, 6.28), rng.uniform(1.0, 2.8), width=rng.uniform(0.007, 0.013)))
    groove *= em
    for k in range(2 + var % 3):
        cx, cy = rng.uniform(-3.8, 3.8, 2)
        dark = np.maximum(dark, 0.55 * C.blob(cx, cy, rng.uniform(0.2, 0.7), rng.uniform(0.2, 0.5), rng.uniform(0, 3), 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    if var % 9 in (3, 6):   # plaque de regard carrée
        cx, cy = rng.uniform(-2.5, 2.5, 2)
        sq = (np.abs(X - cx) < 0.3) & (np.abs(Y - cy) < 0.3)
        a = np.where(sq[..., None], np.array([0.20, 0.20, 0.22])[None, None] * (0.8 + 0.4 * fine[..., None]), a)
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
    pw, ph = [(0.20, 0.10), (0.24, 0.12), (0.20, 0.10), (0.30, 0.15), (0.20, 0.20), (0.25, 0.125), (0.20, 0.10), (0.40, 0.20), (0.20, 0.10)][var % 9]
    dj, cid, ci, ri, fx, fy = C.slabs(pw, ph, 0.014, 71, bond=(var % 9 != 4))
    # pavés : distance au joint -> arrondi
    PAL = [rgb('#928c83'), rgb('#9f978a'), rgb('#88827a'), rgb('#a89f8f'), rgb('#948a7e'), rgb('#8d8f8e')] if var % 2 == 0 else [rgb('#988676'), rgb('#a39280'), rgb('#8b7d6e'), rgb('#a89887'), rgb('#857c72'), rgb('#9a8d80')]
    pal = np.stack(PAL)
    pc = pal[np.clip((cid * len(PAL)).astype(int), 0, len(PAL) - 1)]
    mot = ext(fbm(7, 5, 711)); fine = ext(vnoise(480, 712)); mid = ext(fbm(60, 3, 713))
    a = pc * lerp(0.93, 1.06, ((cid * 977) % 1.0))[..., None] * (0.92 + 0.16 * mot[..., None]) * (1 + (fine[..., None] - 0.5) * 0.18) * (1 + (mid[..., None] - 0.5) * 0.12)
    # bandes d'ornement : deux rangs de pavés sombres tous les 2,5 m
    band = (np.abs(np.mod(Y + 5.0, 5.0)) < ph * 1.0) if var % 3 != 2 else (np.abs(np.mod(X + 5.0, 5.0)) < ph * 1.0)
    a = np.where(band[..., None], a * np.array([0.84, 0.83, 0.83])[None, None], a)
    # bord de pavé plus clair (arête usée), centre légèrement salé
    a = a * (1 + 0.10 * smoothstep(0.01, 0.025, dj) * (1 - smoothstep(0.025, 0.05, dj)))[..., None]
    jt = 1 - smoothstep(0.003, 0.016, dj)
    sand = rgb('#7b6f5c')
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
    a = ASPHL[None, None] * (0.86 + 0.34 * mot[..., None]) * (0.94 + 0.12 * mot2[..., None]) * (1 + ((speck - 0.5) * 0.30 + (speck2 - 0.5) * 0.18)[..., None])
    a = a + (speck2 > 0.86)[..., None] * 0.045
    # taches d'huile là où se garent les voitures
    paint = np.zeros((NE, NE), np.float32); groove = np.zeros((NE, NE), np.float32); dark = np.zeros((NE, NE), np.float32); patch = np.zeros((NE, NE), np.float32)
    wear = ext(fbm(40, 4, 31)); wear = smoothstep(0.30, 0.62, wear)
    if var in (0, 1):   # places de stationnement : rangée de 4 places de 2,5 m x 5 m, sur la moitié de la tuile
        yb = -4.5 if var == 0 else 0.0
        for i in range(-2, 3):
            xl = i * 2.5
            paint = np.maximum(paint, ((np.abs(X - xl) < 0.055) & (Y > yb) & (Y < yb + 4.5) & (np.abs(X) < 4.99)).astype(np.float32))
        paint = np.maximum(paint, ((np.abs(Y - (yb + 4.5)) < 0.055) & (np.abs(X) < 4.99)).astype(np.float32))
        for i in range(-2, 2):
            if rng.random() < 0.6:
                cx = i * 2.5 + 1.25 + rng.normal(0, 0.1); cy = yb + 2.2
                dark = np.maximum(dark, 0.55 * C.blob(cx, cy, 0.45, 0.35, 0, 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    elif var == 3:   # places perpendiculaires, sens X
        xb = -4.5 if True else 0
        for i in range(-2, 3):
            yl = i * 2.5
            paint = np.maximum(paint, ((np.abs(Y - yl) < 0.055) & (X > 0.0) & (X < 4.5) & (np.abs(Y) < 4.99)).astype(np.float32))
        paint = np.maximum(paint, ((np.abs(X - 4.5) < 0.055) & (np.abs(Y) < 4.99)).astype(np.float32))
        for i in range(-2, 2):
            if rng.random() < 0.6: dark = np.maximum(dark, 0.55 * C.blob(2.2, i * 2.5 + 1.25, 0.4, 0.45, 0, 0.7, ext(vnoise(6, int(rng.integers(1e6))))) * em)
    elif var == 2:   # cour de service : hachures jaunes et flèche d'allée
        for k in range(-4, 4):
            x0 = k * 0.9
            hatch = (np.abs((X - x0) - (Y - 1.0) * 0.9 + 0.0) < 0.12) & (np.abs(Y - 1.0) < 1.2) & (np.abs(X) < 3.5)
            paint = np.maximum(paint, hatch.astype(np.float32))
    for k in range(2 + var % 4):
        groove = np.maximum(groove, C.crack(rng, rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5), rng.uniform(0, 6.28), rng.uniform(1.0, 3.0), width=rng.uniform(0.008, 0.015)))
    if var >= 4:   # rustine d'enrobé
        cx, cy = rng.uniform(-2.5, 2.5, 2); rect = (np.abs(X - cx) < rng.uniform(0.7, 1.5)) & (np.abs(Y - cy) < rng.uniform(0.6, 1.2)); patch = rect.astype(np.float32) * em
    groove *= em
    pa = paint * em * (0.6 + 0.4 * wear) * (1 - 0.25 * (speck2 > 0.8))
    pc = rgb('#e6e4da') if var != 2 else rgb('#dcb840')
    a = a * (1 - 0.35 * np.clip(groove, 0, 1)[..., None]) * (1 - 0.45 * dark[..., None])
    a = np.where(patch[..., None] > 0.5, a * 0.80, a)
    a = lerp(a, pc[None, None] * (0.9 + 0.1 * mot[..., None]), pa[..., None])
    h = -0.012 * groove + 0.0035 * (speck - 0.5) + 0.006 * (mot2 - 0.5)
    rou = np.where(pa > 0.3, 0.72, 0.88).astype(np.float32)
    return dict(alb=np.clip(a, 0, 1).astype(np.float32), rou=rou, h=h.astype(np.float32), tufts=None)
