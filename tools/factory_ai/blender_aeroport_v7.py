#!/usr/bin/env python3
"""Version 7 : le hangar de maintenance tourne ses grandes portes vers la piste ; seule la couche « avant » diffère de blender_aeroport.py.
Aéroport de la ville (6×4 cases) en 3D : sol, aérogare, tour, hangar, passerelles, avions par cap. Même caméra, soleil et étalonnage que les usines v5.
  python3 tools/factory_ai/blender_aeroport_v7.py --quoi sol,aerogare,avant,pont_mis,pont_rentre --ppc 320 --samples 40 --out DOSSIER
  python3 tools/factory_ai/blender_aeroport_v7.py --quoi avion0,avion1 --caps 48 --ppc 396 --samples 32 --out DOSSIER
Repère du jeu : u vers la droite-bas (0..6), v vers la gauche-bas (0..4), en cases de 16 m ; ici X = (u-3)·16 et Y = (2-v)·16. Les cotes reprennent AIR_L, AIR_ST… de game.template.html :
les trajectoires des avions, les places de parking et les vitrines de la façade doivent tomber juste. Aucun texte ni logo : les enseignes sont posées par le jeu."""
import math, os, sys, argparse, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
import blender_bat_gen as G
import blender_usines_v5 as U
from blender_bat_lib import Bt, face_moins_y as FY, face_plus_x as FX, boite_f, arbre, buisson, sol_plat
CASE = 16.0
X = lambda u: (u - 3) * CASE
Y = lambda v: (2 - v) * CASE
RW, TX, LN, ST, SU, VB, TR, UT, TL = 0.52, 1.07, 2.95, (1.7, 2.6), 1.95, 2.62, 0.35, 0.275, 0.3


def mats():
    M = U.matieres(); S = C.mat_simple
    M.piste = U.mat_sol('piste', (0.105, 0.108, 0.114), 0.35, 0.8); M.taxi = U.mat_sol('taxi', (0.165, 0.168, 0.172), 0.45, 0.8); M.aire = U.mat_sol('aire', (0.50, 0.49, 0.465), 0.5, 0.4, 5.0)
    M.herbe = C.mat_gazon('herbe_aero', (0.20, 0.27, 0.09), (0.27, 0.33, 0.13)); M.gomme = S('gomme', (0.045, 0.045, 0.048), 0.9, alpha=0.45, bevel=0)
    M.toit_a = U.mat_tole('toit_aero', (0.43, 0.45, 0.465), pas=0.8, rug=0.38, metal=0.35, salete=0.18, axe_y=True, panneau=4.0); M.sous = S('sous_face', (0.60, 0.50, 0.37), 0.6)
    M.vitr = L.mat_verre_facade('verre_aero', (0.05, 0.10, 0.13)); M.chaud = L.mat_verre_v('verre_chaud', (0.42, 0.32, 0.19), 0.12, emission=((1.0, 0.72, 0.42), 0.35))
    M.blanc_a = S('blanc_aero', (0.80, 0.80, 0.78), 0.35); M.feu_b = S('feu_piste', (1, 0.9, 0.7), 0.5, emission=((1.0, 0.82, 0.5), 3.0), bevel=0)
    return M


def rect(B, m, u0, u1, v0, v1, z): sol_plat(B, m, X(u0), X(u1), Y(v1), Y(v0), z)


def trace(B, m, pts, w=0.22, z=0.05):
    """Ruban peint le long d'une polyligne (u, v)."""
    P = [V((X(a), Y(b), z)) for a, b in pts]; R = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = V((-d.y, d.x, 0)) * w / 2; R.append((p + n, p - n))
    for (a, b), (c, d) in zip(R, R[1:]): B.qo(m, [a, b, d, c], (0, 0, 1))


def arc(cu, cv, r, a0, a1, n=20): return [(cu + r * math.cos(a0 + (a1 - a0) * i / n), cv + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def sol(B, M, rng):
    P = math.pi
    rect(B, M.herbe, 0, 6, 0, 3.5, 0.0)
    # piste, accotements, marques
    rect(B, M.taxi, 0.04, 5.96, 0.10, 0.95, 0.008); rect(B, M.piste, 0.1, 5.9, 0.15, 0.9, 0.016)
    for v in (0.175, 0.865): rect(B, M.pb, 0.1, 5.9, v, v + 0.012, 0.024)
    s = 0.75
    while s < 5.2: rect(B, M.pb, s, s + 0.24, RW - 0.011, RW + 0.011, 0.024); s += 0.42
    for u0 in (0.16, 5.58):
        for k in range(8): v = 0.215 + k * 0.080 + (0.0 if k < 4 else 0.02); rect(B, M.pb, u0, u0 + 0.26, v, v + 0.038, 0.024)
    for u0 in (1.15, 4.6):
        for v in (0.33, 0.655): rect(B, M.pb, u0, u0 + 0.22, v, v + 0.055, 0.024)
    for i in range(16): u = rng.uniform(0.7, 2.3); v = RW + rng.choice((-1, 1)) * rng.uniform(0.02, 0.075); rect(B, M.gomme, u, u + rng.uniform(0.3, 0.9), v, v + 0.012, 0.030 + i * 0.0006)
    for i in range(24):
        for v in (0.125, 0.925): x, y = X(0.12 + i * 5.76 / 23), Y(v); B.cyl(M.gris_f, x, y, 0, 0.16, 0.10, 8); B.cyl(M.feu_b, x, y, 0.16, 0.26, 0.07, 8)
    # voie de circulation, bretelles, aire
    rect(B, M.taxi, 0.7, 4.72, 0.95, 1.2, 0.010)
    for a, b in ((1.55, 2.4), (3.85, 4.72)): rect(B, M.taxi, a, b, 0.88, 0.97, 0.0145)
    rect(B, M.aire, 1.35, 3.38, 1.2, 3.47, 0.012); rect(B, M.beton, 1.35, 3.42, 3.44, 3.48, 0.02)
    trace(B, M.pj, [(0.8, TX), (4.1, TX)]); trace(B, M.pj, [(4.1, RW)] + arc(4.1, RW + UT, UT, -P / 2, P / 2))
    trace(B, M.pj, arc(LN + TR, TX + TR, TR, -P / 2, -P) + [(LN, VB)] + arc((LN + SU) / 2, VB, (LN - SU) / 2, 0, P) + [(SU, RW + TL)] + arc(SU + TL, RW + TL, TL, P, 1.5 * P), z=0.055)
    for sv in ST:
        vn = sv - 0.43; rect(B, M.pj, SU - 0.15, SU + 0.15, vn - 0.012, vn + 0.012, 0.06)
        for du in (-0.40, 0.40): rect(B, M.pr if hasattr(M, 'pr') else M.rouge, SU + du - 0.006, SU + du + 0.006, sv - 0.42, sv + 0.42, 0.05)
        for dv in (-0.43, 0.43): rect(B, M.rouge, SU - 0.40, SU + 0.40, sv + dv - 0.006, sv + dv + 0.006, 0.05)
        rect(B, M.gomme, SU - 0.09, SU + 0.10, sv - 0.05, sv + 0.12, 0.035)
    for v in (1.22, 3.42): rect(B, M.rouge, 1.38, 3.34, v, v + 0.012, 0.04)
    # parking : allée, places, trottoirs plantés
    rect(B, M.enrobe, 3.45, 5.93, 1.75, 3.45, 0.010); K = M.bordure
    for (a, b, c, d) in ((3.40, 5.96, 1.70, 1.745), (3.40, 3.445, 1.745, 3.5), (5.92, 5.965, 1.745, 3.5), (3.445, 5.55, 3.42, 3.5)): B.cub(K, X(a), X(b), Y(d), Y(c), 0, 0.16, 'z')
    for (b0, b1, back) in ((1.82, 2.22, 1.82), (2.72, 3.12, 3.12)):
        for i in range(9): u = 3.47 + i * 0.26; rect(B, M.pb, u - 0.005, u + 0.005, b0, b1, 0.022)
        rect(B, M.pb, 3.47, 3.47 + 8 * 0.26, back - 0.005, back + 0.005, 0.0225)
    for u, w in ((3.9, 1), (4.6, 1), (5.2, 1)):   # flèches de l'allée
        x, y = X(u), Y(2.47); B.qo(M.pb, [(x - 1.6, y - 0.09, 0.023), (x + 0.4, y - 0.09, 0.023), (x + 0.4, y + 0.09, 0.023), (x - 1.6, y + 0.09, 0.023)], (0, 0, 1)); B.qo(M.pb, [(x + 0.4, y - 0.38, 0.023), (x + 1.5, y, 0.023), (x + 0.4, y + 0.38, 0.023)], (0, 0, 1))
    B.cub(M.gazon, X(3.46), X(5.54), Y(3.41), Y(3.15), 0, 0.17, 'z')
    B.cub(M.gazon, X(3.46), X(5.90), Y(1.815), Y(1.75), 0, 0.17, 'z')
    for i in range(20): buisson(B, M, X(3.52 + i * 0.122), Y(1.782), 0.5, rng)
    # parvis : dalles, arbres en fosse, bancs, bateau d'entrée du parking
    B.cub(M.trot, X(0), X(5.55), Y(4), Y(3.5), 0, 0.14, 'z'); B.cub(M.trot, X(5.9), X(6), Y(4), Y(3.5), 0, 0.14, 'z'); rect(B, M.enrobe, 5.55, 5.9, 3.40, 4.0, 0.03)
    B.cub(K, X(0), X(5.55), Y(4), Y(3.965), 0, 0.17, 'z')
    for i in range(6): u = 5.57 + i * 0.056; rect(B, M.pb, u, u + 0.03, 3.62, 3.80, 0.04)
    B.cub(M.trot, X(0), X(0.25), Y(3.5), Y(1.3), 0, 0.14, 'z'); B.cub(M.trot, X(0.25), X(1.40), Y(3.5), Y(3.38), 0, 0.14, 'z')
    for k in range(4): v = 1.55 + k * 0.5; arbre(B, M, X(0.11), Y(v), 4.4 + rng.uniform(-0.3, 0.4), 1.25, rng)
    # bord de piste : manche à air, panneaux jaunes, balises, buissons rares
    x, y = X(3.25), Y(1.33); 
    for i in range(7): u, v = rng.uniform(3.5, 4.5), rng.uniform(1.26, 1.44); buisson(B, M, X(u), Y(v), rng.uniform(0.4, 0.7), rng)
    for u, v in ((4.84, 1.03), (0.62, 1.03), (2.5, 1.0)): B.cub(M.jaune, X(u) - 0.55, X(u) + 0.55, Y(v) - 0.1, Y(v) + 0.1, 0.15, 0.62)
    # engins de piste (hors des trajectoires)
    for (u, v, r) in ((1.47, 1.98, 1), (1.47, 2.92, 1)): chariots(B, M, rng, X(u), Y(v), r)
    U.camion(B, M, X(3.56), Y(1.45), 0, M.blanc, M.blanc, 7.0, 'citerne') if False else citerne(B, M, X(3.80), Y(1.60))
    rect(B, M.taxi, 3.38, 4.70, 1.50, 1.69, 0.011)
    x, y = X(4.45), Y(1.28); B.barre(M.rouge, (x, y, 0), (x, y, 4.2), 0.14); B.qo(M.jaune, [(x, y, 4.2), (x + 1.7, y + 0.2, 3.85), (x + 1.7, y + 0.2, 3.6), (x, y, 3.5)], (0, -1, 0)); B.qo(M.jaune, [(x, y, 4.2), (x + 1.7, y + 0.2, 3.85), (x + 1.7, y + 0.2, 3.6), (x, y, 3.5)], (0, 1, 0))


def chariots(B, M, rng, x, y, r):
    """Tracteur à bagages et deux chariots chargés, en file."""
    q = U.Loc(B, x, y, r); q.box(M.jaune, 1.0, 2.7, -0.55, 0.55, 0.28, 0.85); q.box(M.gris_f, 1.0, 1.5, -0.5, 0.5, 0.85, 1.15); q.box(M.noir, 1.7, 1.95, -0.4, 0.4, 0.85, 1.2)
    for a in (1.3, 2.35):
        for b in (-0.56, 0.56): q.roue(M.noir, a, b, 0.26, 0.16)
    for k in range(2):
        a = -0.95 - k * 2.0; q.box(M.gris_f, a - 0.8, a + 0.8, -0.55, 0.55, 0.32, 0.42); q.box(M.gris_f, a + 0.8, a + 1.2, -0.05, 0.05, 0.34, 0.40)
        for c in (-0.5, 0.5):
            for b in (-0.5, 0.5): q.roue(M.noir, a + c, b, 0.2, 0.12)
        for i in range(3):
            for j in range(2): u, w = a - 0.52 + i * 0.52, -0.27 + j * 0.54; q.box(rng.choice((M.caisses[3], M.caisses[4], M.caisses[1], M.carton, M.caisses[6])), u - 0.22, u + 0.22, w - 0.23, w + 0.23, 0.42, 0.42 + rng.uniform(0.4, 0.75))


def citerne(B, M, x, y):
    q = U.Loc(B, x, y, 0); q.box(M.gris_f, -3.4, 3.2, -0.95, 0.95, 0.55, 0.8); q.box(M.blanc_a, 1.7, 3.3, -1.05, 1.05, 0.7, 2.35); q.box(M.v_sombre, 2.6, 3.33, -0.95, 0.95, 1.45, 2.15); U.cylh(B, M.inox, q.p(-3.3, 0, 1.65), q.p(1.45, 0, 1.65), 0.98, 20)
    q.box(M.jaune, -3.35, 1.4, -1.0, 1.0, 1.02, 1.10)
    for a in (-2.6, -1.7, 2.4):
        for b in (-0.95, 0.95): q.roue(M.noir, a, b, 0.48, 0.3)


# ------------------------------------------------------------------------------------------------ aérogare et tour
T0, T1, Tv0, Tv1 = 0.25, 1.35, 1.30, 3.40
HMUR = 7.4


def zt(t):   # hauteur du toit (sous-face) selon t = 0 (côté ville, fond) .. 1 (côté pistes) : grande aile
    return 7.4 + 3.0 * math.sin(math.pi * (0.10 + 0.80 * t) ** 1.15) + 0.6 * t


def aerogare(B, M, rng):
    x0, x1, y0, y1 = X(T0), X(T1), Y(Tv1), Y(Tv0); W = x1 - x0; D = y1 - y0; n = 28
    # volume : soubassement de pierre, façades de verre jusqu'à l'aile du toit
    B.cub(M.pierre5, x0, x1, y0, y1, 0, 0.45, 'z'); B.cub(M.enduit, x0 + 0.1, x0 + 0.4, y0 + 0.1, y1 - 0.1, 0.45, zt(0), 'z')
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for (yy, s) in ((y0 + 0.12, -1), (y1 - 0.12, 1)): B.qo(M.vitr, [(x0 + a * W, yy, 0.45), (x0 + b * W, yy, 0.45), (x0 + b * W, yy, zt(b)), (x0 + a * W, yy, zt(a))], (0, s, 0))
    B.qo(M.vitr, [(x1 - 0.12, y0 + 0.12, 0.45), (x1 - 0.12, y1 - 0.12, 0.45), (x1 - 0.12, y1 - 0.12, zt(1)), (x1 - 0.12, y0 + 0.12, zt(1))], (1, 0, 0))
    # ossature : montants fins, planchers, poteaux arborescents
    for i in range(12): t = i / 11; x = x0 + 0.1 + t * (W - 0.2); B.cub(M.blanc_a, x - 0.055, x + 0.055, y0 + 0.02, y0 + 0.14, 0.45, zt(t))
    for i in range(22): y = y0 + 0.1 + i / 21 * (D - 0.2); B.cub(M.blanc_a, x1 - 0.14, x1 - 0.02, y - 0.05, y + 0.05, 3.75, zt(1))
    for z in (3.62, 5.9): B.cub(M.blanc_a, x0 + 0.1, x1 - 0.04, y0 + 0.04, y0 + 0.16, z - 0.10, z + 0.10); B.cub(M.blanc_a, x1 - 0.16, x1 - 0.04, y0 + 0.1, y1 - 0.1, z - 0.10, z + 0.10)
    # rangée de cinq boutiques côté pistes : vitrines éclairées entre piles de pierre, bandeau (l'enseigne est posée par le jeu)
    v0, sw = Tv0 + 0.12, (Tv1 - Tv0 - 0.24) / 5; F = FX(x1, y0)
    U_ = lambda v: Y(v) - y0
    boite_f(B, M.gris_f, F, 0.2, D - 0.2, 2.62, 3.52, -0.10, 0.05)
    for i in range(5):
        a, b = U_(v0 + (i + 1) * sw - 0.02), U_(v0 + i * sw + 0.02)
        boite_f(B, M.chaud, F, a + 0.1, b - 0.1, 0.35, 2.60, -0.06, 0.05)
        for k in range(5): u = a + 0.1 + (b - a - 0.2) * k / 4; boite_f(B, M.gris_f, F, u - 0.035, u + 0.035, 0.30, 2.62, -0.11, 0)
        for k in range(6): u = a + 0.45 + (b - a - 0.9) * k / 5; boite_f(B, rng.choice(M.caisses + M.fruits), F, u - 0.24, u + 0.24, 0.45, rng.uniform(0.9, 1.8), -0.075, 0)
    for i in range(6): u = U_(v0 + i * sw); boite_f(B, M.pierre5, F, u - 0.24, u + 0.24, 0, 2.66, -0.14, 0.05)
    # toit en aile : dessus zingué, sous-face de bois clair, rive blanche ; débord de 1,6 m
    dy, dx = 1.5, 1.7; e = 0.38; m = 36; xs = [x0 - 0.9 + (W + 0.9 + dx) * i / m for i in range(m + 1)]; z = lambda x: zt(max(-0.05, min(1.1, (x - x0) / W))) + 0.02
    ya, yb = y0 - dy, y1 + 0.9
    for a, b in zip(xs, xs[1:]):
        B.qo(M.toit_a, [(a, ya, z(a) + e), (b, ya, z(b) + e), (b, yb, z(b) + e), (a, yb, z(a) + e)], (0, 0, 1), True); B.qo(M.sous, [(a, ya, z(a)), (b, ya, z(b)), (b, yb, z(b)), (a, yb, z(a))], (0, 0, -1))
        for yy, s in ((ya, -1), (yb, 1)): B.qo(M.blanc_a, [(a, yy, z(a) - 0.05), (b, yy, z(b) - 0.05), (b, yy, z(b) + e + 0.05), (a, yy, z(a) + e + 0.05)], (0, s, 0))
    for xx, s in ((xs[0], -1), (xs[-1], 1)): B.qo(M.blanc_a, [(xx, ya, z(xx) - 0.05), (xx, yb, z(xx) - 0.05), (xx, yb, z(xx) + e + 0.05), (xx, ya, z(xx) + e + 0.05)], (s, 0, 0))
    # verrières transversales et locaux techniques au creux du toit
    for k in range(4):
        yy = y0 + D * (0.14 + 0.24 * k)
        for i in range(8):
            a, b = x0 + W * (0.22 + 0.075 * i), x0 + W * (0.22 + 0.075 * (i + 1)) - 0.07
            B.qo(M.sky, [(a, yy - 1.0, z(a) + e + 0.12), (b, yy - 1.0, z(b) + e + 0.12), (b, yy + 1.0, z(b) + e + 0.12), (a, yy + 1.0, z(a) + e + 0.12)], (0, 0, 1))
        for i in range(8):
            a, b = x0 + W * (0.215 + 0.075 * i), x0 + W * (0.215 + 0.075 * (i + 1))
            for (c, s) in ((yy - 1.06, -1), (yy + 1.06, 1)): B.qo(M.blanc_a, [(a, c, z(a) + e - 0.02), (b, c, z(b) + e - 0.02), (b, c, z(b) + e + 0.18), (a, c, z(a) + e + 0.18)], (0, s, 0)); B.qo(M.blanc_a, [(a, c, z(a) + e + 0.18), (b, c, z(b) + e + 0.18), (b, c - s * 0.12, z(b) + e + 0.18), (a, c - s * 0.12, z(a) + e + 0.18)], (0, 0, 1))
    for k in range(3): yy = y0 + D * (0.26 + 0.24 * k); xx = x0 + W * 0.12; U.cta(B, M, xx + 0.6, yy, z(xx + 1.4) + e - 0.15, 2.4, 1.4, 1.3, 1)
    # entrée côté ville : marquise, portes, bornes, poteaux inclinés
    A = FY(y0, x0); u0, u1 = 2.0, W - 1.8
    for u in (W * 0.30, W * 0.62): boite_f(B, M.gris_f, A, u - 1.75, u + 1.75, 0.14, 3.1, -0.16, 0.1); boite_f(B, M.chaud, A, u - 1.6, u - 0.06, 0.2, 2.95, -0.20, 0.1); boite_f(B, M.chaud, A, u + 0.06, u + 1.6, 0.2, 2.95, -0.20, 0.1)
    boite_f(B, M.blanc_a, A, u0 - 0.6, u1 + 0.6, 3.45, 3.72, -2.5, 0); boite_f(B, M.sous, A, u0 - 0.5, u1 + 0.5, 3.40, 3.46, -2.4, 0)
    for u in (u0, (u0 + u1) / 2, u1): a = A.p(u, 0.1, -2.1); b = A.p(u, 3.45, -1.5); B.barre(M.blanc_a, a, b, 0.17)
    for k in range(5): u = 1.0 + k * (W - 2.0) / 4; q = A.p(u, 0, -3.6); B.cyl(M.inox, q.x, q.y, 0.1, 0.95, 0.09, 10)
    for t in (0.06, 0.94): x = x0 + W * t; B.barre(M.blanc_a, (x, y0 - 1.1, 0.1), (x, y0 - 1.1, zt(t)), 0.24)
    for k in range(5): y = y0 + D * (0.04 + 0.23 * k); B.barre(M.blanc_a, (x1 + 1.05, y, 3.62), (x1 - 0.05, y, zt(1) - 0.05), 0.16) if False else None
    tour(B, M, rng)


def tour(B, M, rng):
    x, y = X(0.24), Y(1.10); h = 15.5
    B.cub(M.beton_c, x - 2.0, x + 2.0, y - 1.9, y + 1.9, 0, 3.2, 'zZ'); U.plat(B, M, M.beton_c, x - 2.0, x + 2.0, y - 1.9, y + 1.9, 3.2, 0.35); U.bandeau_fen(B, M, FY(y - 1.9, x - 2.0), 0.5, 3.5, 1.1, 2.3, rng, 1.0)
    B.frustum(M.beton_c, x, y, 3.2, h - 1.6, 1.25, 1.05, 24, 1, 1, True, True)
    for k in range(6): z = 4.6 + k * 1.55; a = math.radians(-62); r = 1.2; B.cub(M.v_sombre, x + r * math.cos(a) - 0.18, x + r * math.cos(a) + 0.18, y + r * math.sin(a) - 0.12, y + r * math.sin(a) + 0.12, z, z + 0.8)
    B.frustum(M.blanc_a, x, y, h - 1.6, h - 0.3, 1.05, 2.25, 24, 1, 1, True, True); B.cyl(M.blanc_a, x, y, h - 0.3, h, 2.5, 24)
    U.garde(B, M.gris_f, x - 1.9, x + 1.9, y - 1.9, y + 1.9, h, 0.7, False) if False else None
    B.frustum(M.vitr, x, y, h, h + 2.0, 1.85, 2.25, 12, 1, 1, False, True)
    for k in range(12): a = 2 * math.pi * k / 12; B.barre(M.blanc_a, (x + 1.87 * math.cos(a), y + 1.87 * math.sin(a), h), (x + 2.27 * math.cos(a), y + 2.27 * math.sin(a), h + 2.0), 0.10)
    B.cyl(M.blanc_a, x, y, h + 2.0, h + 2.35, 2.6, 24); B.cyl(M.gris_f, x, y, h + 2.35, h + 2.9, 1.2, 20); B.barre(M.gris_f, (x, y, h + 2.9), (x, y, h + 4.6), 0.12); B.cub(M.blanc_a, x - 0.95, x + 0.95, y - 0.12, y + 0.12, h + 3.3, h + 3.6)
    for s in (-0.8, 0.8): B.barre(M.gris_f, (x + s, y + 0.5, h + 2.35), (x + s, y + 0.5, h + 4.0), 0.07)


def avant(B, M, rng):
    """Ce qui passe devant les avions et les voitures : hangar de maintenance, lampadaires du parking, arbres du terre-plein et du parvis."""
    x0, x1, y0, y1 = X(4.72), X(5.90), Y(1.66), Y(1.16); W, D = x1 - x0, y1 - y0; h = 4.4; n = 20; z = lambda t: h + 1.5 * math.sin(math.pi * t)
    B.cub(M.t_clair, x0, x1, y0, y1, 0, h, 'zZ'); B.cub(M.beton, x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0, 0.5, 'z')
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for yy, s in ((y0, -1), (y1, 1)): B.qo(M.t_clair, [(x0 + a * W, yy, h), (x0 + b * W, yy, h), (x0 + b * W, yy, z(b)), (x0 + a * W, yy, z(a))], (0, s, 0))
        B.qo(M.toit_a, [(x0 - 0.3 + a * (W + 0.6), y0 - 0.35, z(a) + 0.14), (x0 - 0.3 + b * (W + 0.6), y0 - 0.35, z(b) + 0.14), (x0 - 0.3 + b * (W + 0.6), y1 + 0.3, z(b) + 0.14), (x0 - 0.3 + a * (W + 0.6), y1 + 0.3, z(a) + 0.14)], (0, 0, 1), True)
        B.qo(M.gris_f, [(x0 - 0.3 + a * (W + 0.6), y0 - 0.35, z(a) - 0.08), (x0 - 0.3 + b * (W + 0.6), y0 - 0.35, z(b) - 0.08), (x0 - 0.3 + b * (W + 0.6), y0 - 0.35, z(b) + 0.16), (x0 - 0.3 + a * (W + 0.6), y0 - 0.35, z(a) + 0.16)], (0, -1, 0))
    # façade côté parking : l'arrière du hangar (les grandes portes ouvrent côté piste) ; mur bardé, bandeau vitré, porte de service, locaux techniques
    F = FY(y0, x0); N_ = Bt('vide'); U.bandeau_fen(N_, M, F, 14.2, 17.8, 2.9, 3.8, rng, 1.2)   # même tirage au sort que l'original : arbres et buissons inchangés
    g = random.Random(5); boite_f(B, M.gris_f, F, 0.9, 13.1, 2.72, 3.88, -0.07, 0); U.bandeau_fen(B, M, F, 1.0, 13.0, 2.8, 3.8, g, 1.2)
    for a, l in ((1.5, 1.9), (4.1, 1.9)):   # deux locaux techniques : portes doubles à ventelles
        boite_f(B, M.gris_f, F, a - 0.09, a + l + 0.09, 0.02, 2.24, -0.09, 0)
        for k in range(2):
            u0, u1 = a + k * l / 2 + 0.02, a + (k + 1) * l / 2 - 0.02; boite_f(B, M.t_gris, F, u0, u1, 0.06, 2.16, -0.13, 0)
            for z0, z1 in ((0.30, 0.85), (1.35, 1.95)): boite_f(B, M.v_sombre, F, u0 + 0.12, u1 - 0.12, z0, z1, -0.14, 0); [boite_f(B, M.t_gris, F, u0 + 0.12, u1 - 0.12, z0 + 0.03 + 0.11 * q, z0 + 0.08 + 0.11 * q, -0.17, 0) for q in range(int((z1 - z0) / 0.11))]
    for a in (7.2, 9.0):   # deux groupes de ventilation sur plots
        p = F.p(a, 0, -0.56); X0, Y0 = p.x, p.y; B.cub(M.beton, X0 - 0.08, X0 + 1.38, Y0 - 0.04, Y0 + 0.50, 0, 0.16); B.cub(M.blanc_a, X0, X0 + 1.3, Y0, Y0 + 0.46, 0.16, 1.16)
        for q in range(2): c = F.p(a + 0.36 + 0.58 * q, 0.66, -0.57); U.cylh(B, M.v_sombre, (c.x, c.y - 0.012, c.z), (c.x, c.y + 0.01, c.z), 0.24, 18); U.cylh(B, M.gris_f, (c.x, c.y - 0.02, c.z), (c.x, c.y, c.z), 0.07, 10)
        B.barre(M.galva, F.p(a + 1.1, 1.0, -0.12), F.p(a + 1.1, 1.0, 0.0), 0.09)
    B.cub(M.gris_f, *sorted((F.p(11.2, 0, 0).x, F.p(12.0, 0, 0).x)), y0 - 0.24, y0, 0.75, 1.85); boite_f(B, M.jaune, F, 11.52, 11.68, 1.4, 1.56, -0.26, -0.24)   # armoire électrique
    U.porte(B, M, F, 14.9, 1.0, 2.2); boite_f(B, M.gris_f, F, 16.45, 17.95, 1.05, 2.25, -0.05, 0); boite_f(B, M.vitr, F, 16.53, 17.87, 1.13, 2.17, -0.07, 0); boite_f(B, M.gris_f, F, 17.17, 17.23, 1.13, 2.17, -0.09, 0); boite_f(B, M.lampe, F, 15.25, 15.55, 2.95, 3.07, -0.16, 0)
    for u in (0.45, 13.75, 18.5): B.barre(M.gris_f, F.p(u, 0.1, -0.09), F.p(u, 4.3, -0.09), 0.11)   # descentes d'eau pluviale
    U.bandeau_fen(B, M, FX(x1, y0), 1.0, D - 1.0, 2.3, 3.4, rng, 1.3)
    U.lanterneaux(B, M, x0 + W * 0.42, x0 + W * 0.58, y0 + 0.8, y1 - 0.8, h + 1.6, 1, 2, 2.0, 1.2)
    for u in (3.56, 4.50, 5.48):
        x, y = X(u), Y(3.24); B.cyl(M.gris_f, x, y, 0.1, 6.4, 0.08, 10); B.barre(M.gris_f, (x, y - 1.0, 6.4), (x, y + 1.0, 6.4), 0.09)
        for s in (-1.0, 1.0): B.cub(M.gris_f, x - 0.18, x + 0.18, y + s - 0.42, y + s + 0.42, 6.35, 6.50); B.cub(M.lampe, x - 0.13, x + 0.13, y + s - 0.36, y + s + 0.36, 6.31, 6.36)
    for u in (3.80, 4.10, 4.80, 5.12): arbre(B, M, X(u), Y(3.29), 4.2 + rng.uniform(-0.4, 0.4), 1.15, rng)
    for i in range(11): buisson(B, M, X(3.52 + i * 0.19), Y(3.36), 0.45, rng)
    for u in (1.75, 2.35, 2.95): arbre(B, M, X(u), Y(3.62), 4.6 + rng.uniform(-0.3, 0.5), 1.3, rng); B.cub(M.gris_f, X(u) - 0.75, X(u) + 0.75, Y(3.62) - 0.75, Y(3.62) + 0.75, 0.14, 0.17)
    for i in range(10): u = 1.45 + i * 0.205; B.cub(M.galva, X(u) - 0.04, X(u) + 0.04, Y(3.50) - 0.04, Y(3.50) + 0.04, 0.1, 2.1)
    B.qo(M.grille, [(X(1.42), Y(3.50), 0.15), (X(3.42), Y(3.50), 0.15), (X(3.42), Y(3.50), 2.05), (X(1.42), Y(3.50), 2.05)], (0, -1, 0)); B.barre(M.galva, (X(1.42), Y(3.50), 2.08), (X(3.42), Y(3.50), 2.08), 0.06)
    for u in (3.7, 4.4, 5.1): x, y = X(u), Y(3.66); B.cub(M.lames5, x - 0.95, x + 0.95, y - 0.24, y + 0.24, 0.50, 0.58); B.cub(M.gris_f, x - 0.8, x - 0.68, y - 0.2, y + 0.2, 0.14, 0.5); B.cub(M.gris_f, x + 0.68, x + 0.8, y - 0.2, y + 0.2, 0.14, 0.5)


def pont(B, M, rng, mis):
    """Passerelle d'embarquement : rotonde contre la façade, tunnel vitré, tête d'accostage sur roues. Origine : (T1, sv) ; portion de v fixe, porte à v = sv - 0.23."""
    x0 = X(T1); y = Y(2 + -0.23) ; l = (SU - T1) * CASE - (0.95 if mis else 5.4); z0, z1 = 2.05, 3.75
    x1 = x0 + l
    B.cub(M.blanc_a, x0 - 0.05, x1, y - 0.62, y + 0.62, z0, z1); B.cub(M.toit_f, x0 - 0.05, x1, y - 0.68, y + 0.68, z1, z1 + 0.1)
    n = max(2, int(l / 0.75))
    for i in range(n): a = x0 + 0.15 + (l - 0.5) * i / n; b = x0 + 0.15 + (l - 0.5) * (i + 1) / n - 0.10; B.cub(M.vitr, a, b, y - 0.66, y - 0.60, z0 + 0.45, z1 - 0.3)
    B.cub(M.gris_f, x1 - 1.0, x1 + 0.28, y - 0.80, y + 0.80, z0 - 0.08, z1 + 0.16); B.cub(M.noir, x1 + 0.28, x1 + 0.42, y - 0.62, y + 0.62, z0, z1 + 0.05)
    xp = x1 - 1.15; B.cub(M.galva, xp - 0.16, xp + 0.16, y - 0.5, y + 0.5, 0.45, z0); 
    for s in (-0.55, 0.55): U.cylh(B, M.noir, (xp, y + s - 0.14, 0.36), (xp, y + s + 0.14, 0.36), 0.36, 14)
    B.cub(M.jaune, xp - 0.28, xp + 0.28, y - 0.6, y + 0.6, 0.62, 0.78)


# ------------------------------------------------------------------------------------------------ avion
def avion(B, M, cap, teinte):
    """Biréacteur court-courrier, nez vers le cap (repère du jeu : cap h, direction (cos h, sin h) en (u, v)). Longueur 0,80 case."""
    S = C.mat_simple; bl = S('av_blanc', (0.62, 0.62, 0.61), 0.28, 0.05, bevel=0); gr = S('av_gris', (0.42, 0.44, 0.46), 0.4, 0.2, bevel=0); co = S('av_teinte', teinte, 0.3, 0.05, bevel=0); vt = S('av_vitre', (0.015, 0.02, 0.03), 0.08, 0.2, bevel=0)
    al = S('av_alu', (0.44, 0.46, 0.48), 0.35, 0.45, bevel=0); nr = S('av_noir', (0.02, 0.02, 0.022), 0.6, bevel=0)
    a = -cap; c, s = math.cos(a), math.sin(a); P = lambda x, y, z: (x * c - y * s, x * s + y * c, z); R = 0.86; Z = 1.62
    # fuselage : (x, rayon, hauteur de l'axe)
    pr = [(6.50, 0.03, -0.20), (6.42, 0.20, -0.19), (6.22, 0.38, -0.15), (5.95, 0.54, -0.10), (5.62, 0.68, -0.05), (5.30, 0.77, -0.02), (4.85, 0.84, 0), (4.2, R, 0), (2.0, R, 0), (0.0, R, 0), (-2.0, R, 0), (-3.0, R, 0), (-3.6, 0.84, 0.02), (-4.4, 0.75, 0.10), (-5.2, 0.58, 0.24), (-5.9, 0.38, 0.40), (-6.35, 0.20, 0.52), (-6.55, 0.05, 0.56)]
    N = 28; ring = [[P(x, r * math.sin(2 * math.pi * k / N), Z + dz + r * math.cos(2 * math.pi * k / N)) for k in range(N)] for x, r, dz in pr]
    lots = {}
    for i in range(len(pr) - 1):
        xm = (pr[i][0] + pr[i + 1][0]) / 2
        for k in range(N):
            th = abs(((k + 0.5) / N * 360 + 180) % 360 - 180)   # 0 = dessus, 180 = ventre
            m = vt if 5.30 < xm < 5.95 and th < 62 and th > 3 else gr if th > 128 else co if xm < -4.4 else bl
            lots.setdefault(m, []).append((i, k))
    for m, F in lots.items():
        vs, fs, ix = [], [], {}
        def id_(i, k):
            if (i, k) not in ix: ix[(i, k)] = len(vs); vs.append(ring[i][k])
            return ix[(i, k)]
        for i, k in F: k2 = (k + 1) % N; fs.append((id_(i, k), id_(i, k2), id_(i + 1, k2), id_(i + 1, k)))
        B.add(m, vs, fs, True)
    def pan(m, pts, out): B.qo(m, [P(*p) for p in pts], (out[0] * c - out[1] * s, out[0] * s + out[1] * c, out[2]))
    for sg in (-1, 1):   # hublots, portes, filet de couleur
        for i in range(17):
            x = 4.15 - i * 0.44
            if abs(x - 0.4) < 0.12: continue
            q = [(x - 0.085, 0.30), (x + 0.085, 0.30), (x + 0.085, 0.07), (x - 0.085, 0.07)]; pan(vt, [(u, sg * (math.sqrt(R * R - w * w) + 0.012), Z + w) for u, w in q], (0, sg, 0))
        for x in (4.62, -3.45):
            for (u0, u1, w0, w1) in ((x - 0.20, x - 0.17, -0.42, 0.42), (x + 0.17, x + 0.20, -0.42, 0.42), (x - 0.2, x + 0.2, 0.40, 0.43)): pan(gr, [(u, sg * (math.sqrt(R * R - w * w) * 0.985 + 0.012), Z + w) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))], (0, sg, 0))
        # aile en flèche avec dièdre, bord d'attaque alu, volets, ailette
        def aile(m, prof, ep):   # prof : [(x bord d'attaque, x bord de fuite, y, z)]
            for (a0, b0, y0, z0), (a1, b1, y1, z1), e0, e1 in zip(prof, prof[1:], ep, ep[1:]):
                xm0, xm1 = a0 + (b0 - a0) * 0.35, a1 + (b1 - a1) * 0.35
                for up in (1, -1):
                    pan(m, [(a0, sg * y0, z0), (xm0, sg * y0, z0 + up * e0), (xm1, sg * y1, z1 + up * e1), (a1, sg * y1, z1)], (0, 0, up)); pan(m, [(xm0, sg * y0, z0 + up * e0), (b0, sg * y0, z0), (b1, sg * y1, z1), (xm1, sg * y1, z1 + up * e1)], (0, 0, up))
        zl = Z - 0.42
        aile(al, [(2.35, -1.55, 0.55, zl), (1.05, -1.45, 2.1, zl + 0.13), (-0.95, -1.95, 5.65, zl + 0.45)], (0.24, 0.17, 0.06))
        pan(co, [(-1.0, sg * 5.65, zl + 0.45), (-1.92, sg * 5.65, zl + 0.45), (-2.25, sg * 5.88, zl + 1.45), (-1.75, sg * 5.88, zl + 1.45)], (0, sg, 0)); pan(co, [(-1.0, sg * 5.64, zl + 0.45), (-1.92, sg * 5.64, zl + 0.45), (-2.25, sg * 5.87, zl + 1.45), (-1.75, sg * 5.87, zl + 1.45)], (0, -sg, 0))
        for (x0_, x1_, y0_, y1_, z0_, z1_) in ((-1.05, -1.42, 0.95, 2.1, zl + 0.13, zl + 0.19), (-1.05, -1.62, 2.2, 3.7, zl + 0.20, zl + 0.33)): pan(gr, [(x0_, sg * y0_, z0_ + 0.03), (x0_ + 0.05, sg * y0_, z0_ + 0.03), (x1_ + 0.32, sg * y1_, z1_ + 0.05), (x1_ + 0.27, sg * y1_, z1_ + 0.05)], (0, 0, 1))
        aile(bl, [(-4.75, -5.95, 0.30, Z + 0.42), (-5.65, -6.30, 2.35, Z + 0.62)], (0.09, 0.03))
        # réacteur
        ye, ze = 2.05, zl - 0.36; pf = [(2.05, 0.40), (2.10, 0.46), (1.85, 0.53), (1.2, 0.56), (0.4, 0.50), (0.0, 0.40), (-0.35, 0.22)]; K = 18
        rg = [[P(x, sg * ye + r * math.sin(2 * math.pi * k / K), ze + r * math.cos(2 * math.pi * k / K)) for k in range(K)] for x, r in pf]
        for i in range(len(pf) - 1): B.add(al if i < 1 else bl if i < 4 else gr, rg[i] + rg[i + 1], [(k, (k + 1) % K, K + (k + 1) % K, K + k) for k in range(K)], True)
        B.add(nr, [P(1.90, sg * ye + 0.42 * math.sin(2 * math.pi * k / K), ze + 0.42 * math.cos(2 * math.pi * k / K)) for k in range(K)], [tuple(range(K))]); B.qo(gr, [P(1.92, sg * ye - 0.10, ze - 0.10), P(1.92, sg * ye + 0.10, ze - 0.10), P(1.92, sg * ye + 0.10, ze + 0.10), P(1.92, sg * ye - 0.10, ze + 0.10)], (c, s, 0))
        for yy in (sg * ye - 0.05, sg * ye + 0.05): pan(bl, [(1.5, yy, ze + 0.45), (0.0, yy, ze + 0.35), (-0.3, yy, zl + 0.12), (1.0, yy, zl + 0.2)], (0, 1 if yy > sg * ye else -1, 0))
        # train principal
        B.barre(gr, P(-0.75, sg * 1.15, 0.3), P(-0.65, sg * 1.05, zl), 0.13)
        for dy in (-0.16, 0.16): U.cylh(B, nr, P(-0.75, sg * 1.15 + dy - 0.07, 0.30), P(-0.75, sg * 1.15 + dy + 0.07, 0.30), 0.30, 14)
    B.barre(gr, P(4.6, 0, 0.24), P(4.55, 0, Z - 0.7), 0.11)
    for dy in (-0.13, 0.13): U.cylh(B, nr, P(4.6, dy - 0.055, 0.23), P(4.6, dy + 0.055, 0.23), 0.23, 12)
    # dérive colorée
    zb = Z + 0.62
    for sg in (-1, 1):
        pan(co, [(-3.55, 0.0, zb + 0.10), (-4.35, sg * 0.10, zb + 0.35), (-5.55, sg * 0.12, zb + 2.95), (-5.35, 0.0, zb + 3.0)], (0, sg, 0)); pan(co, [(-4.35, sg * 0.10, zb + 0.35), (-4.4, sg * 0.10, zb - 0.1), (-6.15, 0.02 * sg, zb + 0.1), (-6.45, 0.0, zb + 3.0), (-5.55, sg * 0.12, zb + 2.95)], (0, sg, 0))
    pan(co, [(-5.35, -0.03, zb + 3.0), (-5.35, 0.03, zb + 3.0), (-6.45, 0.03, zb + 3.0), (-6.45, -0.03, zb + 3.0)], (0, 0, 1))


TEINTES = ((0.045, 0.14, 0.30), (0.03, 0.24, 0.22))


def entete(ppc, samples, out):
    """Vue rapprochée de l'aérogare avec deux avions au contact (en-tête du panneau de l'aéroport)."""
    cam = C.camera_case(CASE, (6, 4), ppc, 20.5, marge_px=8); sc, co = L.preparer(cam, samples, 5.0, 0.05); M = mats(); C.verifier_camera(sc, co, cam, CASE, (6, 4), ppc)
    for k, fn in (('sol', sol), ('aerogare', aerogare), ('avant', avant)): B = Bt(k); B.fum = []; fn(B, M, random.Random(11 + len(k))); B.finish(sc.collection, recalc=False)
    for i, sv in enumerate(ST):
        d = 'av%d' % i; av = set(sc.collection.all_objects); B = Bt(d); avion(B, M, -math.pi / 2, TEINTES[i]); B.finish(sc.collection, recalc=False)
        for o in set(sc.collection.all_objects) - av: o.location.x += X(SU); o.location.y += Y(sv)
        av = set(sc.collection.all_objects); B = Bt('p%d' % i); pont(B, M, random.Random(3), True); B.finish(sc.collection, recalc=False)
        for o in set(sc.collection.all_objects) - av: o.location.y += Y(sv - 0.055) - Y(2)
    f = os.path.join(out, 'air_entete.png'); C.rendre(sc, f, (0.10, 0.36, 0.62, 0.66)); print('OK entete', flush=True)


def rendre(quoi, ppc, samples, out, caps=48, zone=None):
    os.makedirs(out, exist_ok=True); rng = random.Random(7)
    if quoi == 'entete': return entete(ppc, samples, out)
    if quoi.startswith('avion'):
        for i in range(caps):
            f = os.path.join(out, '%s_%02d.png' % (quoi, i))
            if os.path.exists(f): continue
            cam = C.camera_case(CASE, (1, 1), ppc, 5.6, marge_px=6); sc, co = L.preparer(cam, samples, 5.0, 0.05); C.verifier_camera(sc, co, cam, CASE, (1, 1), ppc); M = None; B = Bt('avion'); avion(B, M, 2 * math.pi * i / caps, TEINTES[int(quoi[5])]); B.finish(sc.collection, recalc=False); C.rendre(sc, f); G.post(f); print('OK', quoi, i, cam['res'], flush=True)
        return
    haut = {'sol': 20.5, 'aerogare': 20.5, 'avant': 20.5}.get(quoi, 20.5); cam = C.camera_case(CASE, (6, 4), ppc, haut, marge_px=8); sc, co = L.preparer(cam, samples, 5.0, 0.05); M = mats(); ok, mes = C.verifier_camera(sc, co, cam, CASE, (6, 4), ppc)
    if not ok: raise RuntimeError('caméra : %s' % (mes,))
    couches = {'sol': sol, 'aerogare': aerogare, 'avant': avant}
    if quoi in couches:   # sol : tout est là (ombres portées justes) ; aérogare et avant : le reste masque la lumière mais ne se voit pas
        objs = {}
        for k, fn in couches.items():
            avant_ = set(o.name for o in sc.collection.all_objects); B = Bt(k); B.fum = []; fn(B, M, random.Random(11 + len(k))); B.finish(sc.collection, recalc=False); objs[k] = [o for o in sc.collection.all_objects if o.name not in avant_]
        if quoi != 'sol':
            for k, os_ in objs.items():
                for o in os_:
                    if k != quoi: o.visible_camera = False
    else: B = Bt(quoi); pont(B, M, rng, quoi == 'pont_mis'); B.finish(sc.collection, recalc=False)
    f = os.path.join(out, 'air_%s.png' % quoi); C.rendre(sc, f, zone)
    if not zone: G.post(f)
    json.dump({'res': cam['res'], 'ppc': ppc}, open(f[:-4] + '.json', 'w')); print('OK', quoi, cam['res'], flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--quoi', default='sol'); ap.add_argument('--ppc', type=int, default=320); ap.add_argument('--samples', type=int, default=40); ap.add_argument('--caps', type=int, default=48); ap.add_argument('--out', default='/tmp/air'); ap.add_argument('--zone', default=''); a = ap.parse_args()
    for q in a.quoi.split(','): rendre(q, a.ppc, a.samples, a.out, a.caps, tuple(float(v) for v in a.zone.split(',')) if a.zone else None)
