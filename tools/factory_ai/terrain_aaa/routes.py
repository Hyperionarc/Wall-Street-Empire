"""Tuiles de route / trottoir (champs albédo, rugosité, hauteur en m) : voir champs.py pour les règles d'assemblage sans raccord.
Convention : axes Blender de la grille ; X = vers le bas-droite de l'écran (bit 1 « SE »), -X = « NW » (bit 2), -Y = « SW » (bit 4), +Y = « NE » (bit 8).
Profil de rue (10 m) : chaussée 5,6 m (2 x 2,8 m) abaissée de 15 cm, bordure granit 20 cm, caniveau béton 35 cm, trottoir de dalles 1 m x 1 m (2 m) ;
l'ensemble tombe sur la grille de 1 m de la tuile : les dalles et la bordure se raccordent d'une tuile à l'autre.
"""
import numpy as np
import champs as C
from champs import X, Y, NE, RES, ext, fbm, vnoise, smoothstep, lerp, rgb

HW = 2.2          # demi-largeur de chaussée (m)
CURB = 0.20
DEN = 0.15        # dénivelé chaussée / trottoir
FIL = 2.0         # rayon de raccord des angles de trottoir (m)

# --- palette (sRGB) ---
ASPH = rgb('#515054'); ASPH_HI = rgb('#5d6068'); ASPH_LO = rgb('#383a41')
SLAB = rgb('#b5afa2'); SLAB_WARM = rgb('#baaf9d'); SLAB_COOL = rgb('#adaba4')
GRANITE = rgb('#a9a8a2'); GUTTER = rgb('#8f8c85'); JOINT = rgb('#4b4943')
PAINT = rgb('#e8e6dc'); PAINT_Y = rgb('#e2c04a')


def edt(a):
    """Distance euclidienne (en texels) de chaque pixel vrai au pixel faux le plus proche (équivalent numpy de scipy.ndimage.distance_transform_edt, sans scipy)."""
    n = a.shape[0]; BIG = 1e4
    g = np.where(a, BIG, 0.0).astype(np.float32)
    for i in range(1, n): g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(n - 2, -1, -1): g[i] = np.minimum(g[i], g[i + 1] + 1)
    g2 = g * g; idx = np.arange(n, dtype=np.float32); out = np.empty_like(g2); d2 = (idx[:, None] - idx[None, :]) ** 2   # d2[x, i]
    for r0 in range(0, n, 24):
        blk = g2[r0:r0 + 24]                                    # (b, n) : carré de la distance verticale en colonne i
        out[r0:r0 + 24] = (blk[:, None, :] + d2[None]).min(axis=2)
    return np.sqrt(out)


_RM = {}


def road_mask_region(mask):
    """Chaussée (booléen sur la grille étendue) avec angles raccordés au rayon FIL ; renvoie (inside bool, sd en m : > 0 dans la chaussée). Calculé à demi-résolution puis interpolé (mis en cache par masque)."""
    if mask in _RM: return _RM[mask]
    E, Wn, S, N = [bool(mask & b) for b in (1, 2, 4, 8)]
    n = E + Wn + S + N
    X2, Y2 = X[::2, ::2], Y[::2, ::2]; m = X2.shape[0]
    M = np.zeros((m, m), bool)
    if E: M |= (X2 >= 0) & (np.abs(Y2) <= HW)
    if Wn: M |= (X2 <= 0) & (np.abs(Y2) <= HW)
    if S: M |= (Y2 <= 0) & (np.abs(X2) <= HW)
    if N: M |= (Y2 >= 0) & (np.abs(X2) <= HW)
    if n >= 2 and n != 2 or (n == 2 and not ((E and Wn) or (S and N))):
        M |= (np.abs(X2) <= HW) & (np.abs(Y2) <= HW)
    if n == 1: M |= (X2 * X2 + Y2 * Y2) <= HW * HW
    if n == 0: M |= (X2 * X2 + Y2 * Y2) <= 3.1 ** 2
    r = FIL / (2 * RES)
    D = edt(~M) <= r
    Ec = (edt(D) > r) | M
    sd2 = (edt(Ec) - edt(~Ec)) * (2 * RES)
    sd = np.repeat(np.repeat(sd2, 2, 0), 2, 1)[:NE, :NE]
    if sd.shape[0] < NE: sd = np.pad(sd, [(0, NE - sd.shape[0])] * 2, mode='edge')
    sd = sd.astype(np.float32); ins = sd > 0
    _RM[mask] = (ins, sd); return ins, sd


def arm_coords(mask):
    out = []
    if mask & 1: out.append(('E', X, Y))
    if mask & 2: out.append(('W', -X, -Y))
    if mask & 4: out.append(('S', -Y, X))
    if mask & 8: out.append(('N', Y, -X))
    return out


def road_tile(mask, var):
    """Renvoie dict(alb (NE,NE,3), rou (NE,NE), h (NE,NE) en m)."""
    rng = np.random.default_rng(7000 + 131 * mask + 17 * var)
    ins, sd = road_mask_region(mask)
    deg = bin(mask).count('1')
    em = ext(np.ones((C.NB, C.NB)))  # placeholder pour la forme
    em = C.edge_mask(1.4)
    # --- bruits de fond PARTAGÉS (mêmes graines pour toutes les variantes) ---
    mot = ext(fbm(5, 5, 11)); mot2 = ext(fbm(14, 4, 12)); speck = ext(vnoise(330, 13)); speck2 = ext(vnoise(512, 14))
    strip = ext(fbm(3, 4, 15, aniso=(1, 6)))
    # ---------------- hauteur ----------------
    d = sd                              # > 0 : chaussée ; < 0 : trottoir (d = -distance à la bordure)
    zc = -DEN * smoothstep(-0.012, 0.018, d)           # face de bordure (3 cm de talus)
    zc = zc + 0.0   # trottoir à 0
    # bombé léger de la chaussée et pente du caniveau
    gut = (d > 0.0) & (d < 0.35)
    zc = zc + np.where(d > 0, 0.012 * (1 - smoothstep(0.0, 0.35, d)) , 0.0)
    h = zc.copy()
    # joint bordure / trottoir (à 20 cm de la bordure) et joints de bordure tous les 1 m
    # ---------------- albédo ----------------
    alb = np.zeros((NE, NE, 3), np.float32); rou = np.full((NE, NE), 0.9, np.float32)
    # asphalte
    a = ASPH[None, None, :] * (0.88 + 0.30 * mot[..., None]) * (0.94 + 0.12 * mot2[..., None])
    sp = (speck - 0.5) * 0.30 + (speck2 - 0.5) * 0.18
    a = a * (1.0 + sp[..., None])
    # granulats clairs épars
    gr = (speck2 > 0.86).astype(np.float32)
    a = a + gr[..., None] * 0.045
    # bandes de roulement
    trk = np.zeros((NE, NE), np.float32); oil = np.zeros((NE, NE), np.float32)
    for (nm, s, t) in arm_coords(mask):
        on = smoothstep(HW * (0.5 if deg <= 2 else 1.05), HW * (1.1 if deg <= 2 else 1.5), s)
        for tc in (-HW / 2, HW / 2):
            for off in (-0.6, 0.6):
                trk = np.maximum(trk, on * (1 - smoothstep(0.16, 0.44, np.abs(t - (tc + off)))))
            oil = np.maximum(oil, on * (1 - smoothstep(0.05, 0.22, np.abs(t - tc))))
    trk = trk * (0.6 + 0.4 * strip)
    a = a * (1 - 0.20 * trk[..., None])
    oil = oil * smoothstep(0.52, 0.74, ext(fbm(10, 3, 21, aniso=(1, 1))))
    a = a * (1 - 0.35 * oil[..., None])
    # --- fissures / réparations (variantes, éteints au bord) ---
    detail_dark = np.zeros((NE, NE), np.float32); groove = np.zeros((NE, NE), np.float32); patch = np.zeros((NE, NE), np.float32)
    if var >= 1:
        nc = 2 + var % 3
        for k in range(nc):
            for _ in range(8):
                x0, y0 = rng.uniform(-3.8, 3.8, 2)
                if np.hypot(x0, y0) < 6 and ins[int((y0 + 5) / RES + C.PAD), int((x0 + 5) / RES + C.PAD)]: break
            cm = C.crack(rng, x0, y0, rng.uniform(0, 6.28), rng.uniform(1.2, 3.4), width=rng.uniform(0.008, 0.016))
            groove = np.maximum(groove, cm)
        groove = groove * em
        # réparations : rectangle d'enrobé plus noir, bords scellés
        if var % 2 == 1 or var >= 3:
            for k in range(1 + var // 3):
                for _ in range(8):
                    cx, cy = rng.uniform(-3.5, 3.5, 2)
                    if ins[int((cy + 5) / RES + C.PAD), int((cx + 5) / RES + C.PAD)]: break
                w, hh = rng.uniform(0.7, 1.8), rng.uniform(0.6, 1.4); ang = rng.choice([0, np.pi / 2]) + rng.normal(0, 0.05)
                c_, s_ = np.cos(ang), np.sin(ang); u = (X - cx) * c_ + (Y - cy) * s_; v = -(X - cx) * s_ + (Y - cy) * c_
                rect = (np.abs(u) < w / 2) & (np.abs(v) < hh / 2)
                edge = rect & ((np.abs(u) > w / 2 - 0.035) | (np.abs(v) > hh / 2 - 0.035))
                pm = rect.astype(np.float32) * em * ins
                patch = np.maximum(patch, pm); detail_dark = np.maximum(detail_dark, edge.astype(np.float32) * em * ins)
        # taches d'huile / gomme
        for k in range(1 + var % 2):
            cx, cy = rng.uniform(-3.5, 3.5, 2)
            bm = C.blob(cx, cy, rng.uniform(0.25, 0.6), rng.uniform(0.2, 0.5), rng.uniform(0, 3), 0.7, ext(vnoise(6, int(rng.integers(1e6)))))
            detail_dark = np.maximum(detail_dark, 0.5 * bm * em * ins)
    a = a * (1 - 0.35 * np.clip(groove * 1.0, 0, 1)[..., None])
    a = np.where(patch[..., None] > 0.5, a * 0.62 + np.array([0, 0, 0.004]), a)
    a = a * (1 - 0.45 * detail_dark[..., None])
    h = h - 0.014 * groove + 0.003 * patch
    rou = np.where(patch > 0.5, 0.95, rou)
    # chaussée : rugosité (bandes polies)
    rou = np.where(ins, 0.88 - 0.22 * trk - 0.15 * oil, rou)
    # --- caniveau ---
    gt = smoothstep(0.0, 0.05, d) * (1 - smoothstep(0.30, 0.38, d))
    a = lerp(a, GUTTER[None, None, :] * (0.92 + 0.14 * mot[..., None]), gt[..., None] * 0.92)
    # --- marquages ---
    paint = np.zeros((NE, NE), np.float32); paint_y = np.zeros((NE, NE), np.float32)
    wear = ext(fbm(40, 4, 31)); wear = smoothstep(0.30, 0.62, wear) * (1 - 0.5 * trk)
    for (nm, s, t) in arm_coords(mask):
        if deg <= 2:
            sp_ = np.mod(s, 5.0)
            dash = (sp_ > 1.25) & (sp_ < 3.75) & (s > 0.4) & (np.abs(t) < 0.075) & (s < 5.2)
            paint = np.maximum(paint, dash.astype(np.float32))
            if (deg == 1 or mask not in (3, 12)) and var % 2 == 0:   # coudes et bouts de route : passage piéton sur chaque bras (une variante sur deux)
                zeb = (s > 3.85) & (s < 4.85)
                for k in range(-3, 3):
                    tc = 0.4 + 0.8 * k
                    paint = np.maximum(paint, (zeb & (np.abs(t - tc) < 0.24) & (np.abs(t) < 2.0)).astype(np.float32))
        else:
            zeb = (s > 3.85) & (s < 4.85)
            for k in range(-3, 3):
                tc = 0.4 + 0.8 * k
                paint = np.maximum(paint, (zeb & (np.abs(t - tc) < 0.24)).astype(np.float32))
            sl = (s > 2.9) & (s < 3.0) & False
    if deg == 2 and mask in (3, 12) and var == 3:   # passage piéton au milieu de l'îlot
        for k in range(-3, 3):
            tc = 0.4 + 0.8 * k
            if mask == 3: paint = np.maximum(paint, ((np.abs(X) < 1.0) & (np.abs(Y - tc) < 0.24)).astype(np.float32))
            else: paint = np.maximum(paint, ((np.abs(Y) < 1.0) & (np.abs(X - tc) < 0.24)).astype(np.float32))
    pa = paint * ins * (0.62 + 0.38 * wear) * (1 - 0.25 * (speck2 > 0.8))
    pa = np.clip(pa * (1 - 0.30 * (ext(vnoise(300, 33)) > 0.8)), 0, 1)
    a = lerp(a, PAINT[None, None, :] * (0.9 + 0.1 * mot[..., None]), pa[..., None])
    rou = np.where(pa > 0.3, 0.72, rou)
    # --- trottoir et bordure ---
    dc = -d                                  # distance à la bordure côté trottoir
    side = ~ins
    # dalles 1 m x 1 m, joint 3,6 cm
    dj, cid, col, row, fx, fy = C.slabs(1.0, 1.0, 0.036, 5, off=(0.6, 0.6))
    dj = ext_free(dj, X, Y)
    slabtone = lerp(0.94, 1.04, ext_free(cid, X, Y))
    tint = np.where((ext_free(cid, X, Y) > 0.66)[..., None], SLAB_WARM[None, None, :], np.where((ext_free(cid, X, Y) < 0.28)[..., None], SLAB_COOL[None, None, :], SLAB[None, None, :]))
    # grain de dalle : dégradé interne + bruit
    grain = ext(fbm(9, 5, 41)); fine = ext(vnoise(420, 42))
    s_alb = tint * slabtone[..., None] * (0.90 + 0.18 * grain[..., None]) * (1 + (fine[..., None] - 0.5) * 0.14)
    jt = 1 - smoothstep(0.012, 0.028, dj)
    s_alb = lerp(s_alb, JOINT[None, None, :] * (0.9 + 0.3 * fine[..., None]), np.clip(jt, 0, 1)[..., None] * 0.85)
    moss = np.clip(jt, 0, 1) * smoothstep(0.58, 0.78, ext(fbm(9, 4, 71))) + 0.6 * smoothstep(0.7, 0.9, ext(fbm(14, 3, 72))) * np.clip(jt, 0, 1)   # mousse dans les joints (discrète, par plages)
    s_alb = lerp(s_alb, rgb('#4d6030')[None, None] * (0.85 + 0.3 * fine[..., None]), (0.75 * np.clip(moss, 0, 1))[..., None])
    # arêtes de dalle légèrement claires (épaufrures) juste à côté du joint
    s_alb = s_alb * (1 + 0.05 * smoothstep(0.03, 0.06, dj) * (1 - smoothstep(0.06, 0.10, dj))[...])[..., None]
    # bordure granit : 0 <-> 20 cm du bord
    cb = (dc >= 0) & (dc < CURB)
    cb_j = np.abs(np.mod(np.where(np.abs(X) > np.abs(Y), Y, X) + 0.5, 1.0) - 0.5)   # joints de bordure tous les 1 m (position le long de l'arête, approximation)
    cgr = GRANITE[None, None, :] * (0.92 + 0.16 * ext(fbm(30, 3, 51))[..., None]) * (1 + (fine[..., None] - 0.5) * 0.1)
    # joints de bordure : lorsque la normale à la bordure est selon X, la position le long est Y, et inversement
    gx = np.abs(np.gradient(sd, axis=1)); gy = np.abs(np.gradient(sd, axis=0))
    along = np.where(gx > gy, Y, X)
    cj = np.abs(np.mod(along + 0.5, 1.0) - 0.5) < 0.012
    cgr = np.where(cj[..., None], cgr * 0.55, cgr)
    a_side = np.where(cb[..., None], cgr, s_alb)
    # joint bordure / dalles
    seam = (dc >= CURB - 0.014) & (dc < CURB + 0.014)
    a_side = np.where(seam[..., None], JOINT[None, None, :] * 0.95, a_side)
    # salissure au pied de la bordure et dans les joints (lavée au centre des dalles)
    dirt = np.exp(-np.clip(dc - CURB, 0, 5) / 0.38) * (0.35 + 0.65 * ext(fbm(12, 4, 61)))
    a_side = a_side * (1 - 0.20 * dirt[..., None])
    a = np.where(side[..., None], a_side, a)
    # flaques légères le long du caniveau (variantes 2, 5) : surface lisse qui reflète le ciel
    if var % 3 == 2:
        pud = smoothstep(0.64, 0.72, ext(fbm(7, 4, 81 + var))) * (d > 0.38) * (d < 1.5) * ins * em
        a = a * (1 - 0.30 * pud[..., None]); rou = np.where(pud > 0.4, 0.05, rou); h = h - 0.0015 * pud
    # variantes de trottoir : taches (gomme), fissure dans une dalle, plaque de regard
    sdet = np.zeros((NE, NE), np.float32); sgroove = np.zeros((NE, NE), np.float32)
    for k in range(3 + var):
        for _ in range(10):
            cx, cy = rng.uniform(-4.4, 4.4, 2)
            if not ins[int((cy + 5) / RES + C.PAD), int((cx + 5) / RES + C.PAD)] and (-d[int((cy + 5) / RES + C.PAD), int((cx + 5) / RES + C.PAD)]) > 0.5: break
        else: continue
        sdet = np.maximum(sdet, C.blob(cx, cy, rng.uniform(0.04, 0.1), rng.uniform(0.04, 0.1), 0, 0.5) * 0.7)
    if var >= 1:
        for k in range(var % 3 + 1):
            for _ in range(10):
                cx, cy = rng.uniform(-4.0, 4.0, 2)
                if (-d[int((cy + 5) / RES + C.PAD), int((cx + 5) / RES + C.PAD)]) > 0.9: break
            else: continue
            sgroove = np.maximum(sgroove, C.crack(rng, cx, cy, rng.uniform(0, 6.28), rng.uniform(0.5, 1.1), width=0.009, branch=0.5))
    sg = sgroove * em * (dc > CURB + 0.02)
    a = np.where(side[..., None], a * (1 - 0.5 * sg[..., None]) * (1 - 0.55 * (sdet * em * side)[..., None]), a)
    h = h - 0.012 * (np.where(side & (dc > CURB + 0.02), 1.0, 0.0) * sg)
    # relief : joints en creux, légère « lippage » par dalle, bordure chanfreinée
    lip = (ext_free(cid, X, Y) - 0.5) * 0.007
    side_h = np.where(side & (dc > CURB + 0.014), lip - 0.011 * (1 - smoothstep(0.0, 0.03, dj)) + 0.002 * smoothstep(0.03, 0.12, dj), 0.0)
    seam_h = np.where(seam, -0.010, 0.0)
    cb_h = np.where(cb, 0.004 * smoothstep(0.0, 0.03, dc) * (1 - smoothstep(CURB - 0.04, CURB, dc)) - np.where(cj, 0.006, 0.0), 0.0)
    h = h + np.where(side, side_h + seam_h + cb_h, 0.0)
    # bombement doux de la chaussée (grain) et bruit
    h = h + np.where(ins, 0.0035 * (speck - 0.5) + 0.006 * (mot2 - 0.5), 0.0)
    rou = np.where(side, 0.86 - 0.08 * smoothstep(0.3, 0.7, grain), rou)
    # --- plaque d'égout (chaussée) et grille d'avaloir (caniveau) selon variantes ---
    if var % 2 == 0 and deg >= 1:
        for (nm, s, t) in arm_coords(mask)[:1]:
            # plaque ronde au milieu d'une voie (≈ 1,4 m du centre de la rue)
            ang = {'E': (3.4, 1.1), 'W': (-3.4, -1.1), 'S': (-1.1, -3.4), 'N': (1.1, 3.4)}[nm]
            if deg >= 3: ang = (ang[0] * 0.55, ang[1] * 0.55) if False else ang
            mx, my = ang if nm in ('E', 'W') else ang
            dd = np.hypot(X - mx, Y - my)
            disc = (dd < 0.36) * em
            ring = disc * (dd > 0.31)
            pat = ((np.abs(np.mod((X - mx) * 9 + (Y - my) * 9, 1.0) - 0.5) < 0.22) | (np.abs(np.mod((X - mx) * 9 - (Y - my) * 9, 1.0) - 0.5) < 0.22))
            a = np.where(disc[..., None] > 0.5, np.array([0.17, 0.17, 0.19])[None, None, :] * (0.85 + 0.3 * pat[..., None]) * (0.92 + 0.16 * fine[..., None]), a)
            a = np.where(ring[..., None] > 0.5, a * 0.5, a)
            h = h + 0.006 * disc - 0.01 * ring
            rou = np.where(disc > 0.5, 0.55, rou)
    a = np.clip(a, 0, 1)
    return dict(alb=a.astype(np.float32), rou=rou.astype(np.float32), h=h.astype(np.float32))


def ext_free(a, Xg, Yg):
    """Les dalles sont calculées directement sur la grille étendue (C.slabs utilise X, Y globaux) : identité."""
    return a
