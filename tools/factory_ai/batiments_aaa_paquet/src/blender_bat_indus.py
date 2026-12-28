"""Industrie et énergie, v4 (audit « ville entière » : « usines monochromes sans fumée, centrale nucléaire en blobs lisses ») : halls à teintes de matériaux différentes, conduits, tuyauteries sur
poutres, cuves, colonnes, passerelles à garde-corps, cheminées à panaches de fumée/vapeur translucides, tours aéroréfrigérantes à nervures et entrée d'air, réacteur à contreforts, transformateurs.
Même repère, même caméra et même étalonnage que blender_bat_equip2.py (le panache dérive vers +Y : vers le haut-droite de l'écran, derrière le bâtiment).
Recettes enregistrées dans EQ2.RECETTES (moteur 'eq2' de blender_bat_gen.py) : ind_usine (taille 1/2/3/4/0 fonderie, pal 'b'/'c'), ind_nucleaire, ind_thermique."""
import math, random
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import face_moins_y, face_plus_x, boite_f, arbre, sol_plat
import blender_bat_equip2 as E2
from blender_bat_equip import parcelle_n, masse, auvent

S = C.mat_simple
PAL = {'b': [(0.80, 0.76, 0.62), (0.34, 0.47, 0.40), (0.56, 0.30, 0.22)], 'c': [(0.68, 0.71, 0.74), (0.20, 0.34, 0.54), (0.82, 0.58, 0.16)], 'd': [(0.74, 0.58, 0.40), (0.42, 0.18, 0.14), (0.30, 0.40, 0.30)]}


def mat_i(M, p):
    pal = PAL[p.get('pal', 'b')]
    M.tc = [S('tc%d' % i, c, 0.55, 0.25, bevel=0.004) for i, c in enumerate(pal)]
    M.fum = [S('fum%d' % i, (0.93 - 0.05 * i, 0.93 - 0.05 * i, 0.94 - 0.04 * i), 0.95, 0.0, bevel=0.0, alpha=a, emission=((0.95, 0.95, 0.97), 0.55)) for i, a in enumerate((0.55, 0.42, 0.32, 0.22, 0.14))]
    M.fum_n = [S('fumn%d' % i, (0.30 + 0.05 * i, 0.30 + 0.05 * i, 0.31 + 0.05 * i), 0.95, 0.0, bevel=0.0, alpha=a) for i, a in enumerate((0.62, 0.48, 0.36, 0.25, 0.16))]
    M.beton_cl = L.mat_enduit('beton_cl', (0.80, 0.79, 0.75), (0.74, 0.73, 0.69), rug=0.9, salete=0.55, grain=0.8)
    M.beton_f = L.mat_enduit('beton_f', (0.58, 0.58, 0.56), (0.52, 0.52, 0.50), rug=0.95, salete=0.6, grain=0.9)
    M.tj = S('tj', (0.88, 0.68, 0.10), 0.5, 0.1, bevel=0.004); M.tv = S('tv', (0.20, 0.46, 0.32), 0.5, 0.1, bevel=0.004); M.tg = S('tg', (0.58, 0.60, 0.60), 0.45, 0.5, bevel=0.004); M.tr = S('tr', (0.62, 0.12, 0.08), 0.5, 0.1, bevel=0.004)
    M.rouille = S('rouille', (0.40, 0.22, 0.13), 0.85, 0.2, bevel=0.004); M.charbon = S('charbon', (0.05, 0.05, 0.055), 0.9, 0.0, bevel=0.0)
    M.eau_c = S('eau_c', (0.10, 0.30, 0.38), 0.15, 0.0, bevel=0.0); M.flamme = S('flamme', (1.0, 0.55, 0.15), 0.5, emission=((1.0, 0.5, 0.1), 6.0), bevel=0.0)
    M.braise = S('braise', (1.0, 0.45, 0.1), 0.5, emission=((1.0, 0.4, 0.08), 3.0), bevel=0.0)
    M.cuve_v = S('cuve_v', (0.55, 0.64, 0.58), 0.45, 0.2, bevel=0.004); M.cuve_b = S('cuve_b', (0.88, 0.88, 0.85), 0.45, 0.15, bevel=0.004); M.cuve_r = S('cuve_r', (0.64, 0.30, 0.20), 0.5, 0.15, bevel=0.004)
    M.isolant = S('isolant', (0.75, 0.72, 0.62), 0.4, 0.0, bevel=0.0)


def panache(B, M, rng, x, y, z, n=6, r=0.8, noir=False, dx=0.0, dy=0.0, dz=0.0, gr=0.0):
    """Panache de fumée ou de vapeur : nuage de sphères translucides qui grossissent, s'éclaircissent et se couchent à peine vers +Y (reste dans le cadre du sprite)."""
    mats = M.fum_n if noir else M.fum; N = n * 2
    for k in range(N):
        f = k / (N - 1); rr = r * (0.55 + 1.5 * f)
        B.sphere(mats[min(4, int(f * 5))], x + rng.uniform(-0.2, 0.2) * rr, y + 0.5 * r * f * n * 0.35 + rng.uniform(-0.2, 0.2) * rr, z + f * n * r * 1.05, rr, 12)


def tuyau(B, M, mat, pts, e=0.34):
    for a, b in zip(pts[:-1], pts[1:]): B.barre(mat, a, b, e)
    for q in pts[1:-1]: B.cub(mat, q[0] - e * 0.6, q[0] + e * 0.6, q[1] - e * 0.6, q[1] + e * 0.6, q[2] - e * 0.6, q[2] + e * 0.6)


def rack(B, M, x0, x1, y, z, hs=(0.0,), mats=None, e=0.3):
    """Pont de tuyauterie sur poteaux : n conduites parallèles selon X à hauteur z."""
    mats = mats or [M.tj, M.tg, M.tv]
    for k, dz in enumerate(hs): B.barre(mats[k % len(mats)], (x0, y + 0.45 * k, z + dz), (x1, y + 0.45 * k, z + dz), e)
    n = max(2, int(abs(x1 - x0) / 3.2) + 1)
    for q in range(n):
        x = x0 + (x1 - x0) * q / (n - 1); B.barre(M.acier_p, (x, y - 0.1, 0.0), (x, y - 0.1, z + max(hs) + 0.25), 0.2); B.barre(M.acier_p, (x, y - 0.2, z - 0.35), (x, y + 0.45 * len(hs) + 0.1, z - 0.35), 0.18)


def passerelle(B, M, x0, x1, y0, y1, z, rail=1.0):
    B.cub(M.acier_p, x0, x1, y0, y1, z, z + 0.1)
    for (a, b, c, d) in ((x0, x1, y0, y0), (x0, x1, y1, y1), (x0, x0, y0, y1), (x1, x1, y0, y1)):
        B.barre(M.acier_p, (a, c, z + rail), (b, d, z + rail), 0.07)
        L_ = max(abs(b - a), abs(d - c)); n = max(1, int(L_ / 1.4))
        for k in range(n + 1):
            t = k / n; B.barre(M.acier_p, (a + (b - a) * t, c + (d - c) * t, z + 0.1), (a + (b - a) * t, c + (d - c) * t, z + rail), 0.06)


def cuve(B, M, x, y, h, r, mat, toit=True, anneaux=True):
    B.cyl(mat, x, y, 0, h, r, 20)
    if toit: B.frustum(mat, x, y, h, h + r * 0.28, r, r * 0.18, 20, caps=True)
    if anneaux:
        for k in range(1, 3): z = h * k / 3; B.frustum(M.acier_p, x, y, z, z + 0.12, r + 0.05, r + 0.05, 20, caps=False)
    B.barre(M.acier_p, (x + r * 0.78, y - r * 0.62, 0.0), (x + r * 0.78, y - r * 0.62, h), 0.1)


def colonne(B, M, x, y, h, r=0.9):
    B.cyl(M.cuve_b, x, y, 0, h, r, 18); B.sphere(M.cuve_b, x, y, h, r, 10, 1, 1, 0.55)
    for k in range(1, int(h / 3.2)): z = k * 3.2; B.frustum(M.acier_p, x, y, z, z + 0.16, r + 0.08, r + 0.08, 18, caps=False); B.barre(M.acier_p, (x + r + 0.2, y - 0.4, z), (x + r + 0.2, y + 0.4, z), 0.1)
    B.barre(M.acier_p, (x + r * 0.9, y - r * 0.4, 0.0), (x + r * 0.9, y - r * 0.4, h), 0.1)
    tuyau(B, M, M.tg, [(x, y, h + r * 0.5), (x, y, h + r * 1.9), (x + 1.8, y, h + r * 1.9)], 0.22)


def cheminee_p(B, M, rng, x, y, h, r=0.7, fumee=True, noir=False, bandes=True, n=6):
    E2.cheminee_i(B, M, x, y, h, r, bandes)
    if fumee: panache(B, M, rng, x, y, h + 0.4, n, r * 1.1, noir)


def hall2(B, M, rng, x0, x1, y0, y1, h, mur, shed=3, sock=1.0, portes=2, extr=True, bande=None, pil=True):
    m = E2.hall_i(B, M, rng, x0, x1, y0, y1, h, shed, mur, sock, portes)
    Fy = face_moins_y(y0, x0); W = x1 - x0; top = m['_top']
    if pil:
        for k in range(int(W / 2.6) + 1): u = 0.3 + k * 2.6; boite_f(B, M.beton_cl, Fy, u, u + 0.28, sock, h, -0.18, 0.0) if u + 0.28 < W else None
    boite_f(B, M.beton_cl, Fy, 0, W, h - 0.28, h + 0.05, -0.25, 0.0)
    if bande: boite_f(B, bande, Fy, 0, W, h - 1.1, h - 0.5, -0.2, 0.0)
    if extr:
        for k in range(max(1, int(W / 4.5))):
            u = x0 + 1.6 + k * 4.5
            if u < x1 - 1.0: B.cyl(M.alu_c, u, (y0 + y1) / 2, top, top + 0.7, 0.42, 12); B.cyl(M.acier_p, u, (y0 + y1) / 2, top + 0.7, top + 0.8, 0.6, 12)
    return m


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------ tours aéroréfrigérantes
def tour_ref2(B, M, rng, x, y, h=21.0, r=4.2, vapeur=True, n=5):
    t = lambda k: k / 12.0
    prof = []
    for k in range(13):
        z = h * t(k); rr = r * (1.0 - 0.27 * math.sin(math.pi * min(1.0, t(k) / 0.78)) ** 1.15) if t(k) < 0.78 else r * (0.73 + 0.13 * (t(k) - 0.78) / 0.22)
        prof.append((rr, z))
    B.lathe(M.beton_cl, x, y, prof, 36, True)
    for (rr, z) in prof[1:-1:2]: B.frustum(M.beton_f, x, y, z - 0.08, z + 0.1, rr + 0.07, rr + 0.07, 36, caps=False)          # joints de coffrage
    for k in range(18):                                                                                                    # nervures verticales (ombres fines)
        a = math.pi * 2 * k / 18 + 0.1; rr0 = prof[1][0]; rr1 = prof[2][0]
    B.frustum(M.v_sombre, x, y, 0.0, 2.6, r * 1.005, r * 0.985, 36, caps=False)                                            # entrée d'air
    for k in range(12):
        a = math.pi * 2 * k / 12; B.barre(M.beton_f, (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, 0.0), (x + math.cos(a) * r * 0.97, y + math.sin(a) * r * 0.97, 2.7), 0.35)
    B.frustum(M.beton_f, x, y, h - 0.05, h + 0.25, prof[-1][0] + 0.12, prof[-1][0] + 0.12, 36, caps=True)
    if vapeur: panache(B, M, rng, x + 0.3, y + 0.3, h + 0.5, n, r * 0.55, False, 0.3, 0.7, 1.0, 1.22)


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------ recettes
def r_ind_usine(B, M, rng, p):
    mat_i(M, p); n = p['taille']; c1, c2, c3 = M.tc; cx, cy = {1: (1, 1), 2: (2, 1), 3: (2, 2), 4: (3, 3), 0: (1, 1)}[n]
    parcelle_n(B, M, cx, cy, mat_sol=M.sol_i)
    if n == 1:
        hall2(B, M, rng, -4.0, 2.6, -2.6, 3.4, 7.0, c1, 3, 1.0, 2, True, c3)
        B.cub(M.beton, -4.0, 2.6, -4.0, -2.6, 0.0, 0.45); boite = lambda x, y, c: B.cub(M.cont[c], x, x + 1.4, y, y + 1.0, 0.45, 2.4)
        boite(-3.5, -3.8, 2); boite(-1.9, -3.8, 1); boite(-0.3, -3.8, 4)
        cuve(B, M, 3.3, -1.2, 5.0, 0.95, M.cuve_b); tuyau(B, M, M.tj, [(3.3, -1.2, 4.2), (2.9, -1.2, 4.2), (2.9, -1.2, 6.2), (2.6, 0.0, 6.2)], 0.2)
        E2.cheminee_i(B, M, 3.3, 2.8, 15.0, 0.6); panache(B, M, rng, 3.3, 2.8, 15.5, 6, 0.7)
        B.cub(M.tg, -2.8, -1.4, -0.4, 0.8, 7.9, 8.5)
    elif n == 2:
        hall2(B, M, rng, -9.4, 2.4, -3.2, 3.6, 7.4, c1, 5, 1.0, 3, True, c3); hall2(B, M, rng, 2.4, 8.8, -1.0, 3.6, 10.0, c3, 2, 0.0, 1, True, c2)
        cuve(B, M, 4.2, -3.6, 7.0, 1.0, M.cuve_b); cuve(B, M, 6.6, -3.6, 7.0, 1.0, M.cuve_v)
        rack(B, M, -9.0, 2.0, 4.4, 8.4, (0.0, 0.5, 1.0)); passerelle(B, M, 3.0, 8.0, -1.0, 0.1, 6.0)
        E2.cheminee_i(B, M, 7.7, 2.3, 21.0, 0.85); panache(B, M, rng, 7.7, 2.3, 21.5, 7, 0.85, True)
        for k in range(2): B.cyl(M.acier_p, -6.5 + k * 4.0, 0.2, 7.4 + 1.6, 7.4 + 2.6, 0.7, 14); B.cyl(M.alu_c, -6.5 + k * 4.0, 0.2, 7.4 + 2.6, 7.4 + 2.7, 0.8, 14)
        B.cub(M.cont[3], -8.0, -6.6, -4.9, -3.6, 0.0, 2.4); B.cub(M.cont[0], -6.4, -5.0, -4.9, -3.6, 0.0, 2.4)
    elif n == 3:
        hall2(B, M, rng, -9.4, -0.2, -8.2, -1.0, 7.4, c1, 4, 1.0, 2, True, c3); hall2(B, M, rng, -0.2, 9.0, -8.2, -1.0, 9.0, c2, 4, 1.2, 2, True, c3); hall2(B, M, rng, -9.4, 1.4, 1.2, 8.6, 10.0, c3, 5, 0.0, 0, True, c1)
        colonne(B, M, 4.6, 3.4, 15.0, 1.0); colonne(B, M, 7.0, 3.4, 12.0, 0.9)
        cuve(B, M, 4.0, 7.6, 5.0, 1.5, M.cuve_v); B.sphere(M.cuve_b, 8.2, 7.2, 3.1, 2.2, 14)
        for k in range(3): B.barre(M.acier_p, (7.0 + (k % 2) * 2.4 - 1.2, 7.2 + (k // 2) * 1.2 - 0.6, 0.0), (8.2 + (k - 1) * 1.1, 7.2, 1.2), 0.18)
        rack(B, M, 1.6, 9.0, 0.2, 6.0, (0.0, 0.5, 1.0)); passerelle(B, M, 3.6, 8.2, 2.0, 2.8, 8.0)
        E2.cheminee_i(B, M, 1.8, 8.0, 22.0, 0.9); panache(B, M, rng, 1.8, 8.0, 22.5, 7, 0.9, True)
        B.cyl(M.acier_p, 9.0, 0.2, 0.0, 14.0, 0.14, 8); B.sphere(M.flamme, 9.0, 0.2, 14.4, 0.42, 8, 1, 1, 1.5)
    elif n == 4:
        hall2(B, M, rng, -14.0, -2.0, -12.5, -3.5, 9.0, c1, 6, 1.0, 3, True, c3); hall2(B, M, rng, -2.0, 11.0, -12.5, -3.5, 11.0, c2, 6, 1.2, 3, True, c3); hall2(B, M, rng, -14.0, 1.0, 0.5, 8.4, 12.0, c3, 6, 0.0, 0, True, c1)
        for k in range(4): cuve(B, M, 4.0 + k * 2.9, 12.0, 8.0 - (k % 2) * 1.8, 1.25, (M.cuve_b, M.cuve_v, M.cuve_r, M.cuve_b)[k])
        for k in range(3): colonne(B, M, 3.0 + k * 3.0, 5.4, 20.0 - k * 3.5, 1.0)
        rack(B, M, -1.5, 13.0, 2.0, 7.0, (0.0, 0.5, 1.0, 1.5)); rack(B, M, -1.5, 13.0, -1.6, 6.0, (0.0, 0.5))
        B.sphere(M.cuve_b, 12.2, 8.5, 3.6, 2.6, 14); B.sphere(M.cuve_b, 12.2, 3.0, 3.6, 0.01, 6) if False else None
        passerelle(B, M, 3.0, 12.0, 3.2, 4.0, 9.0)
        for k in range(3): E2.cheminee_i(B, M, 6.0 + k * 2.6, 13.4 - k * 0.0, 26.0 + k * 3.0, 0.9); panache(B, M, rng, 6.0 + k * 2.6, 13.4, 26.5 + k * 3.0, 6, 0.9, k == 0)
        B.cyl(M.acier_p, 14.0, -2.0, 0.0, 22.0, 0.17, 8); B.sphere(M.flamme, 14.0, -2.0, 22.5, 0.5, 8, 1, 1, 1.6); panache(B, M, rng, 14.0, -2.0, 23.8, 3, 0.45, True, 0.2, 0.6, 1.0, 1.25) if False else None
    else:   # fonderie : halle de brique, four à arc, cheminée, lingots et pont roulant
        hall2(B, M, rng, -4.0, 2.4, -2.6, 3.4, 6.4, M.brique_i, 2, 0.0, 1, True, c3, False)
        B.cub(M.brique_i, 2.4, 4.0, 0.2, 3.2, 0.0, 9.0); B.cub(M.rouille, 2.5, 3.9, 0.3, 3.1, 9.0, 9.4); B.cyl(M.tv if False else M.acier_p, 3.2, 1.7, 9.4, 10.6, 0.7, 12)
        E2.cheminee_i(B, M, -2.6, 3.0, 18.0, 0.6, True); panache(B, M, rng, -2.6, 3.0, 18.5, 7, 0.7, True)
        for k in range(5): B.cub(M.dore if k % 2 else M.acier_p, -3.8 + k * 1.1, -3.1 + k * 1.1, -3.9, -3.0, 0.0, 0.5)
        B.cub(M.braise, -3.6, -2.2, -3.3, -2.9, 0.5, 0.62); B.cub(M.cont[5], 0.2, 2.2, -3.9, -2.9, 0.0, 1.2); B.cub(M.braise, 0.4, 2.0, -3.7, -3.1, 1.2, 1.3)
        B.cub(M.rouille, 2.2, 4.0, -3.5, -1.0, 0.0, 1.8); B.cub(M.tr, 2.3, 3.9, -3.4, -1.1, 1.8, 1.95)
        B.barre(M.acier2, (-4.0, -3.7, 5.2), (2.4, -3.7, 5.2), 0.3)
        for xx in (-3.9, 2.3): B.barre(M.acier2, (xx, -3.7, 0.0), (xx, -3.7, 5.2), 0.3)
        B.cub(M.rouge_p, -1.0, 0.4, -4.0, -3.4, 4.2, 5.2)
    p['_top'] = 24.0


def r_ind_nucleaire(B, M, rng, p):
    """Centrale nucléaire 3×3 : bâtiment réacteur à contreforts et dôme, bâtiment combustible, salle des machines, cheminée de ventilation, canal de refroidissement, transformateurs, 2 tours à panache."""
    mat_i(M, p); parcelle_n(B, M, 3, 3, mat_sol=M.sol_i); c1, c2, c3 = M.tc
    rx, ry = -5.0, -4.0                                                                                         # réacteur
    B.cyl(M.beton_cl, rx, ry, 0.0, 13.0, 4.3, 32)
    for k in range(1, 4): B.frustum(M.beton_f, rx, ry, 3.2 * k - 0.1, 3.2 * k + 0.1, 4.38, 4.38, 32, caps=False)
    for k in range(10):
        a = math.pi * 2 * k / 10; B.barre(M.beton_f, (rx + math.cos(a) * 4.3, ry + math.sin(a) * 4.3, 0.0), (rx + math.cos(a) * 4.3, ry + math.sin(a) * 4.3, 12.5), 0.34)
    B.sphere(M.beton_cl, rx, ry, 13.0, 4.3, 24, 1, 1, 0.62); B.cyl(M.acier_p, rx, ry, 17.0, 17.6, 0.5, 10)
    B.cub(M.beton_cl, -11.0, -8.6, -7.0, 0.5, 0.0, 6.5); B.cub(c1, -11.2, -8.4, -7.2, 0.7, 6.5, 6.9)                # bâtiment auxiliaire
    B.cub(c1, -2.0, 4.0, -8.5, -4.0, 0.0, 6.0); B.cub(M.membrane, -2.1, 4.1, -8.6, -3.9, 6.0, 6.2); B.cyl(M.cuve_b, 1.2, -6.2, 6.2, 7.4, 0.9, 12)       # bâtiment combustible
    m = E2.hall_i(B, M, rng, -13.5, 3.0, 2.0, 9.4, 11.0, 3, c2, 0.0, 2); h = m['_top']                         # salle des machines
    Fy = face_moins_y(2.0, -13.5)
    for k in range(7): u = 0.4 + k * 2.3; boite_f(B, M.beton_cl, Fy, u, u + 0.3, 0.0, 11.0, -0.2, 0.0)
    boite_f(B, M.rouge_p, Fy, 0.0, 16.5, 9.0, 9.5, -0.22, 0.0)
    for k in range(4): B.cyl(M.alu_c, -11.0 + k * 3.8, 5.8, h, h + 0.8, 0.5, 12)
    E2.cheminee_i(B, M, -9.0, -1.4, 21.0, 0.5, True); panache(B, M, rng, -9.0, -1.4, 21.4, 3, 0.45, False, 0.3, 0.7, 1.0, 1.15)    # cheminée de ventilation
    tuyau(B, M, M.tg, [(3.0, 4.5, 3.0), (6.5, 4.5, 3.0), (6.5, 6.0, 3.0)], 0.9); tuyau(B, M, M.tg, [(3.0, 7.0, 2.2), (7.0, 7.0, 2.2), (7.0, 8.5, 2.2)], 0.9)
    tour_ref2(B, M, rng, 10.0, 7.5, 22.0, 4.2); tour_ref2(B, M, rng, 10.0, -3.0, 20.0, 4.0)
    B.cub(M.eau_c, -14.0, 13.0, -13.6, -11.2, 0.0, 0.07); B.cub(M.beton, -14.4, 13.4, -14.0, -13.6, 0.0, 0.35); B.cub(M.beton, -14.4, 13.4, -11.2, -10.8, 0.0, 0.35)     # canal d'eau de refroidissement
    B.cub(c3, 3.0, 7.0, -11.0, -9.0, 0.0, 2.4)                                                                 # station de pompage
    for k in range(3):                                                                                           # transformateurs
        x = -13.0 + k * 2.2; B.cub(M.tg, x, x + 1.8, -10.0, -8.2, 0.4, 3.0); B.cub(M.acier_p, x - 0.1, x + 1.9, -10.1, -8.1, 0.0, 0.4)
        for q in range(3): B.cyl(M.isolant, x + 0.35 + 0.55 * q, -9.1, 3.0, 4.0, 0.14, 8)
    p['_top'] = 26.0


def r_ind_thermique(B, M, rng, p):
    """Centrale thermique 2×1 : chaufferie de brique à gaines de fumées, salle des machines, convoyeur à charbon incliné, tas de charbon, cheminée, tour aéroréfrigérante."""
    mat_i(M, p); parcelle_n(B, M, 2, 1, mat_sol=M.sol_i); c1, c2, c3 = M.tc
    E2.hall_i(B, M, rng, -9.2, -1.2, -3.4, 3.6, 9.0, 4, c2, 0.0, 2)
    B.cub(M.brique_i, -1.2, 4.2, -3.0, 3.2, 0.0, 15.0); B.cub(M.alu_c, -1.3, 4.3, -3.1, 3.3, 15.0, 15.25)
    Fy = face_moins_y(-3.0, -1.2); Fx = face_plus_x(4.2, -3.0)
    for k in range(3): boite_f(B, M.v_sombre, Fy, 0.5 + k * 1.7, 1.3 + k * 1.7, 2.0, 12.5, -0.03, 0.0)
    for k in range(3): boite_f(B, M.v_sombre, Fx, 0.8 + k * 1.8, 1.6 + k * 1.8, 2.0, 12.5, -0.03, 0.0)
    tuyau(B, M, M.tg, [(0.0, -3.4, 11.5), (0.0, -3.4, 14.0), (-1.2, -3.4, 14.0)], 0.5); tuyau(B, M, M.tj, [(1.5, -3.4, 2.5), (1.5, -3.4, 9.0)], 0.3)
    B.cub(M.beton_f, 4.2, 6.6, -2.2, 2.4, 0.0, 6.0); tuyau(B, M, M.rouille, [(4.2, 0.0, 12.0), (5.4, 0.0, 12.0), (5.4, 0.5, 6.0)], 0.9)           # électrofiltre + conduit de fumées
    E2.cheminee_i(B, M, 7.0, 3.6, 27.0, 0.9); panache(B, M, rng, 7.0, 3.6, 27.5, 7, 0.9, True)
    tour_ref2(B, M, rng, 6.8, -1.0, 14.0, 2.9, True, 4)
    B.barre(M.acier_p, (-9.0, -4.4, 0.6), (-1.2, -3.0, 13.0), 0.9); B.barre(M.acier_p, (-9.0, -3.6, 0.6), (-1.2, -2.2, 13.0), 0.9)                    # convoyeur incliné
    for k in range(4): t = k / 3; xx = -9.0 + t * 7.8; zz = 0.6 + t * 12.4; B.barre(M.acier_p, (xx, -3.9 + t * 1.3, 0.0), (xx, -3.9 + t * 1.3, zz), 0.18)
    for (x, y, r) in ((-8.5, -4.5, 1.7), (-6.6, -4.8, 1.3), (-7.4, -3.7, 1.1)): B.sphere(M.charbon, x, y, 0.0, r, 8, 1.3, 1.0, 0.7)
    for k in range(2): E2.silo(B, M, 4.8 + k * 1.9, -3.8, 8.0, 0.9, M.cuve_b)
    p['_top'] = 27.0


E2.RECETTES['ind_usine'] = r_ind_usine; E2.RECETTES['ind_nucleaire'] = r_ind_nucleaire; E2.RECETTES['ind_thermique'] = r_ind_thermique


def r_gymnase(B, M, rng, p):
    """Gymnase / complexe sportif 2×2 : halle à toit VOÛTÉ nervuré (bac acier), bandeau vitré, pignon vitré, hall d'entrée à auvent et enseigne, terrain de jeu en plein air (peint, lignes, paniers), gradins, mâts d'éclairage, parking."""
    mat_i(M, p); parcelle_n(B, M, 2, 2, mat_sol=M.sol_i if False else None); c1, c2, c3 = M.tc
    x0, x1, y0, y1 = -0.5, 9.0, -4.8, 4.2; hw = (y1 - y0) / 2; ym = (y0 + y1) / 2; hz = 6.2; rise = 3.6
    m = dict(x0=x0, x1=x1, y0=y0, y1=y1, nf=1, hf=hz, hr=hz, style='bande', mur=M.beton_cl, toit='aucun', rez_plein=True, bandeaux=False, corniche=False, chainage=False, sock=0.0)
    Fy, Fx = masse(B, M, rng, m); zt = m['_zt']
    boite_f(B, M.tg, Fy, 0.4, x1 - x0 - 0.4, 3.6, 5.4, -0.06, 0.0); boite_f(B, M.v_sombre, Fy, 0.6, x1 - x0 - 0.6, 3.8, 5.2, -0.1, -0.05)
    for k in range(int((x1 - x0) / 2.4) + 1): u = 0.2 + k * 2.4; boite_f(B, c2, Fy, u, u + 0.35, 0.0, zt, -0.22, 0.0) if u + 0.35 < x1 - x0 else None
    N = 14
    for i in range(N):
        a0 = -math.pi / 2 * 0 + math.pi * i / N; a1 = math.pi * (i + 1) / N
        ya, za = ym - hw * math.cos(a0), zt + rise * math.sin(a0); yb, zb = ym - hw * math.cos(a1), zt + rise * math.sin(a1)
        am = (a0 + a1) / 2; out = (0.0, -math.cos(am) * rise, math.sin(am) * hw)
        B.qo(M.tc[1] if False else c2, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], out)
    for k in range(int((x1 - x0) / 1.6) + 1):                       # joints debout du bac acier
        x = x0 + k * 1.6
        if x > x1: break
        for i in range(N): a0 = math.pi * i / N; a1 = math.pi * (i + 1) / N; B.barre(M.alu_c, (x, ym - hw * math.cos(a0), zt + rise * math.sin(a0) + 0.04), (x, ym - hw * math.cos(a1), zt + rise * math.sin(a1) + 0.04), 0.1)
    pts = [(ym - hw * math.cos(math.pi * i / N), zt + rise * math.sin(math.pi * i / N)) for i in range(N + 1)]
    for xe, nrm in ((x1, (1, 0, 0)), (x0, (-1, 0, 0))):             # pignons sous la voûte
        for i in range(N): B.qo(M.beton_cl, [(xe, pts[i][0], zt), (xe, pts[i + 1][0], zt), (xe, pts[i + 1][0], pts[i + 1][1]), (xe, pts[i][0], pts[i][1])], nrm)
    for i in range(1, N - 1, 1):                                    # verrière du pignon
        if i % 2: B.qo(M.verre_f, [(x1 + 0.04, pts[i][0] + 0.1, zt + 0.3), (x1 + 0.04, pts[i + 1][0] - 0.1, zt + 0.3), (x1 + 0.04, pts[i + 1][0] - 0.1, pts[i + 1][1] - 0.3), (x1 + 0.04, pts[i][0] + 0.1, pts[i][1] - 0.3)], (1, 0, 0))
    # hall d'entrée et enseigne (en façade de la halle)
    ent = dict(x0=2.0, x1=7.4, y0=-8.6, y1=-4.8, nf=1, hf=4.4, hr=4.4, style='rideau', toit='plat', corniche=False, mur=None)
    Fe, _ = masse(B, M, rng, ent); auvent(B, M, Fe, 0.4, 5.0, 3.3, 2.6, 0.2, c3)
    boite_f(B, c3, Fe, -0.1, 5.5, 4.5, 5.7, -0.35, 0.0); boite_f(B, M.blanc_p, Fe, 0.5, 4.9, 4.7, 5.5, -0.4, -0.35)
    # terrain extérieur peint : surface, lignes, paniers, gradins, projecteurs
    sol_plat(B, M.cont[3], -9.4, -1.6, -8.0, 3.8, 0.04)
    for (a, b, c, d) in ((-9.2, -9.1, -7.8, 3.6), (-1.9, -1.8, -7.8, 3.6), (-9.2, -1.8, -7.8, -7.7), (-9.2, -1.8, 3.5, 3.6), (-9.2, -1.8, -2.15, -2.05)): B.cub(M.blanc, a, b, c, d, 0.05, 0.065, sans='z')
    B.cyl(M.blanc, -5.5, -2.1, 0.05, 0.07, 1.5, 24)
    for yy, sg in ((-7.8, 1), (3.6, -1)): B.barre(M.acier_p, (-5.5, yy, 0), (-5.5, yy, 3.4), 0.14); B.barre(M.acier_p, (-5.5, yy, 3.4), (-5.5, yy + sg * 0.9, 3.4), 0.1); B.cub(M.rouge_p, -5.8, -5.2, yy + sg * 0.9 - 0.05, yy + sg * 0.9 + 0.05, 3.0, 3.6)
    B.cub(M.beton, -1.5, -0.9, -6.0, 2.4, 0.0, 0.5); B.cub(M.beton, -0.9, -0.55, -6.0, 2.4, 0.0, 1.0)
    for (xx, yy) in ((-9.6, -8.2), (-9.6, 3.8), (-1.2, 3.9)): B.barre(M.acier_p, (xx, yy, 0.0), (xx, yy, 9.0), 0.16); B.cub(M.lampe, xx - 0.4, xx + 0.4, yy - 0.4, yy + 0.4, 9.0, 9.3)
    p['_top'] = zt + rise


E2.RECETTES['gymnase'] = r_gymnase
