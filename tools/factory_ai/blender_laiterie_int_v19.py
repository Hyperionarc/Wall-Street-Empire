#!/usr/bin/env python3
"""Laiterie « dans l'axe » : INTÉRIEUR en coupe isométrique (mêmes murs et mêmes portes que l'extérieur). Appelé par blender_laiterie_axe.py int (v12 : foin du bon côté, cabine ouverte, collecteur à 3,4 m ; v10 : audit v9 -> flaques translucides, 3 portes est lisibles, tuyau de lait en hauteur, aile laiterie équipée, zones mortes meublées, plus de matière)."""
import math, random
import blender_laiterie_lib as L
import blender_laiterie_foin as FO
from blender_laiterie_lib import *
import scenes_laiterie_axe as SA
from blender_iso_commun import mat_simple
RAILS = []
VEAUX_HOOK = []


_NP = [0]


def plaque(B, mat, pts_uv, z, ep):
    """Plaque posée (flaque / tache) : éventail depuis le centre -> aucun trou même pour un contour concave. pts_uv en (u, v)."""
    pts = [(u, -v) for (u, v) in pts_uv]; n = len(pts); _NP[0] += 1; z = z + 0.0009 * (_NP[0] % 14); ep = min(ep, 0.003)    # hauteur propre à chaque plaque : jamais deux faces coplanaires (sinon ombre noire aux recouvrements)
    cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n
    aire = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if aire < 0: pts = pts[::-1]
    vs = [(cx, cy, z + ep)] + [(x, y, z + ep) for (x, y) in pts] + [(x, y, z) for (x, y) in pts]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    B.add(mat, vs, fs, False)


ZFANT = 1.2          # le mur fantôme commence à 1,2 m : sous cette hauteur la coupe est OUVERTE (les vaches, plus basses que 1,6 m, se voient sans voile) ; au-dessus : mur translucide (fenêtres, linteaux, cadres)


def apron_int(B, M, X):
    """Sol EXTÉRIEUR visible en coupe, devant les portes (mêmes matériaux et mêmes couloirs clôturés que l'extérieur) : plus aucune dalle ne sort du bâtiment dans le vide."""
    S = SA.STAB; u1 = S['u1']; P_ = X.P
    def dalle(u0, v0, u1_, v1_, top=0.04, mat='gravier'):
        box_uv(B, M[mat], u0, v0, u1_, v1_, -0.22, top)                                 # un seul bloc : les flancs ont la même matière que le dessus (plus de flancs noirs)
    ue = 50.0
    dalle(u1, S['v0'], ue, S['v1'], 0.04)                                                 # chaussée gravillonnée continue le long du mur est
    dalle(S['u0'], S['v1'], ue, S['v1'] + 2.4, 0.04)                                # et le long du mur sud
    for lane in (SA.LANE_EST, SA.LANE_P2): box_uv(B, M['beton'], lane[0], lane[1], lane[2], lane[3], 0.0, 0.043)
    # couloirs clôturés : mêmes lisses qu'à l'extérieur
    LE, L2 = SA.LANE_EST, SA.LANE_P2
    X.rail_poly(B, M, [(LE[2], SA.PORTAIL[1]), (LE[2], LE[3])], 1.4, 3, pas=2.5); X.rail_poly(B, M, [(LE[0], LE[3]), (LE[2], LE[3])], 1.4, 3, pas=2.5); X.rail_poly(B, M, [(LE[0], LE[1]), (LE[2], LE[1])], 1.4, 3, pas=2.5)
    X.rail_poly(B, M, [(L2[0], L2[1]), (L2[2], L2[1])], 1.4, 3, pas=2.5); X.rail_poly(B, M, [(L2[0], L2[3]), (L2[2], L2[3])], 1.4, 3, pas=2.5)
    for (a, b, c) in ((SA.PORTAIL[0], SA.PORTAIL[1], SA.PORTAIL[2]), (SA.PORTAIL2[0], SA.PORTAIL2[1], SA.PORTAIL2[2])):          # portails du paddock (vrais montants + battants), côté couloir
        for v in (a, b): cyl(B, M['vert'], P_(c, v, 0), P_(c, v, 1.7), 0.07, 8)
    S1 = SA.OUV_SUD[0]; dalle(S1[2] - 2.0, S['v1'], S1[3] + 2.0, S['v1'] + 2.2, 0.03, 'beton_clair')             # S1 : parvis béton devant la porte du personnel


def tuyau_traite(X, B, M, C, a):
    """Faisceau de traite lisible : du collecteur (sous le pis) un tuyau bleu sort derrière la croupe et monte à la conduite de lait de l'anneau (cow : tête vers l'extérieur, croupe vers le centre)."""
    cu, cv, hp = C['cu'], C['cv'], C['h']; ca, sa = math.cos(a), math.sin(a)
    def pt(r, z): return X.P(cu + r * ca, cv + r * sa, hp + z)
    ring = C['r_in'] + 0.6
    pts = [(2.74, 0.30), (2.30, 0.36), (2.05, 0.60), (1.98, 1.00), (2.08, 1.55), (2.35, 1.82), (ring, 1.90)]
    for (p0, p1) in zip(pts[:-1], pts[1:]): cyl(B, M['tuyau_lait'], pt(*p0), pt(*p1), 0.028, 6)
    cyl(B, M['inox'], pt(ring, 1.90), pt(ring, 1.98), 0.05, 8)                                    # raccord sur la conduite


def construire_int(X, M, rnd, avec_humains=True):
    X.COUPE = True
    S = SA.STAB; IN = SA.IN; BU = SA.BU; EG = S['egout']; t = 0.3
    B = Builder('int'); BH = FO.BuilderSansRecalc('foin'); FO.creer_matieres(M); frng = random.Random(1818); XB = X.box_uv; RAILS.clear(); _NP[0] = 0; rnd2 = random.Random(1010)
    # matières v10 : plus de noir opaque. Humide = film translucide brun-gris à reflet ; fumier plus clair et mat ; galva patiné / rouillé
    M['fumier'] = mat_bruit('fumier10', (0.30, 0.22, 0.13), (0.43, 0.32, 0.19), 2.5, 0.55, 0.5, 30.0, 0.25)
    M['lisier'] = mat_simple('humide', (0.33, 0.29, 0.23), 0.04, 0.0, bevel=0.0, alpha=0.62)
    M['humide'] = mat_simple('humide2', (0.55, 0.57, 0.58), 0.05, 0.0, bevel=0.0, alpha=0.38)
    M['rouille'] = mat_bruit('galva_rouille', (0.55, 0.56, 0.55), (0.50, 0.33, 0.22), 9.0, 0.5, 0.0, 30.0, 0.0, metal=0.5)
    M['vapeur'] = mat_simple('vapeur', (1.0, 1.0, 1.0), 1.0, 0.0, bevel=0.0, alpha=0.10)
    M['carton'] = mat_simple('carton', (0.62, 0.46, 0.28), 0.8, 0.0, bevel=0.01)
    M['bidon'] = mat_simple('bidon', (0.05, 0.22, 0.55), 0.35, 0.0, bevel=0.01)
    M['seau'] = mat_simple('seau', (0.88, 0.88, 0.86), 0.5, 0.0, bevel=0.01)
    M['bac'] = mat_simple('bac', (0.10, 0.45, 0.70), 0.45, 0.0, bevel=0.01)
    M['foin_clair'] = mat_bruit('foin_clair', (0.78, 0.64, 0.24), (0.95, 0.82, 0.36), 12.0, 0.95, 0.8, 80.0, 0.35, detail=2.0)
    M['balle'] = mat_bruit('balle', (0.70, 0.56, 0.28), (0.86, 0.72, 0.40), 40.0, 0.95, 0.9, 120.0, 0.5)
    M['blanc_sol'] = mat_simple('blanc_sol', (0.86, 0.86, 0.82), 0.55, 0.0, bevel=0.0)
    M['sangle'] = mat_simple('sangle', (0.06, 0.06, 0.06), 0.7, 0.0, bevel=0.0)
    # ------------------------------------------------------------------ dalles
    dalle = lambda r, z0=-0.30, z1=0.0, m=None: box_uv(B, m or M['beton_sombre'], r[0], r[1], r[2], r[3], z0, z1)
    dalle((S['u0'], S['v0'], S['u1'], S['v1']), -0.30, -0.001, M['beton_sombre'])
    box_uv(B, M['beton_sombre'], 6.0, 44.0, 20.0, 53.5, -0.30, -0.001)
    for rg in (SA.LANE_P2, SA.LANE_EST): box_uv(B, M['beton_sombre'], rg[0], rg[1], rg[2], rg[3], -0.30, -0.001)
    box_uv(B, M['beton'], S['u0'], S['v0'], S['u1'], S['v1'], -0.001, 0.0)                   # sol de base
    box_uv(B, M['beton_clair'], 6.0, 44.0, 20.0, 53.5, -0.001, 0.0)
    for rg in (SA.LANE_P2, SA.LANE_EST): box_uv(B, M['beton_clair'], rg[0], rg[1], rg[2], rg[3], -0.001, 0.0)
    # bandes : alimentation (béton clair), allées de raclage (rainurées), logettes (litière), passages, allée de bout, salle de traite
    for n in ('F1', 'F2', 'F3'): box_uv(B, M['beton_clair'], BU[n][0], IN['v0'], BU[n][1], SA.BARN_V1, 0.0, 0.010)
    for n in ('A1', 'A2'): box_uv(B, M['beton'], BU[n][0], IN['v0'], BU[n][1], SA.BARN_V1, 0.0, 0.012)
    for (a, b) in SA.CP: box_uv(B, M['beton'], IN['u0'], a, IN['u1'], b, 0.0, 0.014)
    box_uv(B, M['beton'], IN['u0'], SA.ALLEE_BOUT[0], IN['u1'], SA.ALLEE_BOUT[1], 0.0, 0.016)
    box_uv(B, M['beton_clair'], IN['u0'], SA.BARN_V1, IN['u1'], IN['v1'], 0.0, 0.009)
    # rainures des allées (transversales tous les 0,9 m)
    for n in ('A1', 'A2'):
        v = IN['v0'] + 0.4
        while v < SA.BARN_V1: box_uv(B, M['sombre'], BU[n][0] + 0.05, v, BU[n][1] - 0.05, v + 0.04, 0.017, 0.021); v += 0.9
    # joints de dalles du passage / de l'allée de bout
    for (a, b) in list(SA.CP) + [SA.ALLEE_BOUT]:
        u = IN['u0'] + 3.0
        while u < IN['u1']: box_uv(B, M['sombre'], u, a, u + 0.03, b, 0.017, 0.020); u += 3.0
    # salissures : A2 / passage 2 / allée de bout SALES (taches à bords nets) ; A1 / couloirs de traite PROPRES (mouillés)
    def tache(cu, cv, rx, ry, mat=None, z=0.02, n=9):
        pts = [(cu + rx * math.cos(2 * math.pi * k / n) * rnd.uniform(0.7, 1.15), cv + ry * math.sin(2 * math.pi * k / n) * rnd.uniform(0.7, 1.15)) for k in range(n)]
        if mat is None or mat is M['fumier']:                                                                  # v18 : galette modelée (relief, bord irrégulier) au lieu d'une plaque plate
            # v19 : galettes de 0,4 à 1 m, jamais fusionnées, semis irrégulier (amas + isolées + trous), états variés (fraîches sombres / sèches claires)
            if frng.random() < 0.22: return
            nb_ = max(1, min(5, int(round(rx * ry * frng.uniform(1.4, 3.4))))); pl_ = []; amas = frng.random() < 0.55
            ax_, ay_ = cu + frng.uniform(-0.5, 0.5) * rx, cv + frng.uniform(-0.5, 0.5) * ry
            for q_ in range(nb_ * 8):
                if len(pl_) >= nb_: break
                if amas: gx = ax_ + frng.gauss(0, 0.55 * max(rx, 0.3)); gy = ay_ + frng.gauss(0, 0.55 * max(ry, 0.3))
                else: gx = cu + frng.uniform(-1, 1) * max(rx - 0.2, 0.0); gy = cv + frng.uniform(-1, 1) * max(ry - 0.2, 0.0)
                gr = frng.choice((frng.uniform(0.2, 0.34), frng.uniform(0.3, 0.5), frng.uniform(0.4, 0.55))); gq = gr * frng.uniform(0.75, 1.3)
                if all(math.hypot(gx - o[0], gy - o[1]) > (gr + o[2]) * 1.3 + 0.12 for o in pl_): pl_.append((gx, gy, max(gr, gq)))
                else: continue
                FO.galette_fumier(BH, M, frng, gx, gy, gr, gq, h=(0.03 if z < 0.1 else 0.05), seed=int(gx * 13 + gy * 7), zb=(0.04 if z < 0.1 else 0.0))
                if frng.random() < 0.6: FO.brins(BH, M, None, 6, frng, lambda U, V: 0 * U, gx - gr, gy - gq, gx + gr, gy + gq, L=(0.08, 0.22), W=(0.010, 0.02), pal='litiere_s', lever=(0.0, 0.02), pose=0.012, sol=0.05)
            return
        plaque(B, mat or M['fumier'], pts, z, 0.012)
    for k in range(34):
        v = rnd.uniform(IN['v0'] + 1.0, SA.BARN_V1 - 1.0); u = rnd.uniform(BU['A2'][0] + 0.5, BU['A2'][1] - 0.5); tache(u, v, rnd.uniform(0.35, 1.0), rnd.uniform(0.5, 1.6))
    for k in range(10):
        v = rnd.uniform(IN['v0'] + 1.0, SA.BARN_V1 - 1.0); u = rnd.uniform(BU['A1'][0] + 0.5, BU['A1'][1] - 0.5); tache(u, v, rnd.uniform(0.2, 0.5), rnd.uniform(0.3, 0.8), M['lisier'], 0.02)     # flaques d'eau de lavage (brillantes)
    for k in range(12): tache(rnd.uniform(IN['u0'] + 4, IN['u1'] - 4), rnd.uniform(SA.CP[1][0] + 0.4, SA.CP[1][1] - 0.4), rnd.uniform(0.4, 1.1), rnd.uniform(0.3, 0.8))
    for k in range(10): tache(rnd.uniform(IN['u0'] + 2, IN['u1'] - 2), rnd.uniform(SA.ALLEE_BOUT[0] + 0.5, SA.ALLEE_BOUT[1] - 0.5), rnd.uniform(0.4, 1.2), rnd.uniform(0.3, 0.8))
    for k in range(5): tache(rnd.uniform(BU['F1'][0] + 0.5, BU['F3'][1] - 0.5), rnd.uniform(IN['v0'] + 2, SA.BARN_V1 - 2), 0.4, 0.5, M['terre'], 0.02)
    # ------------------------------------------------------------------ murs en coupe
    mur = M['mur']; cap = M['beton_clair']
    box_uv(B, M['beton_sombre'], S['u0'] + t, 44.0, S['u0'] + t + 0.04, S['v1'] - t, 0.0, 0.55) if False else None
    box_uv(B, M['beton_sombre'], S['u0'] + t, S['v0'] + t, S['u0'] + t + 0.03, 44.0, 0.0, 0.5)                          # plinthe béton (mur ouest)
    box_uv(B, M['beton_sombre'], S['u0'] + t, S['v0'] + t, S['u1'] - t, S['v0'] + t + 0.03, 0.0, 0.5)                    # plinthe béton (mur nord)
    for k in range(14):                                                                                                  # éclaboussures de lisier au pied du mur nord / ouest
        uu = rnd2.uniform(S['u0'] + 1.0, S['u1'] - 1.0); box_uv(B, M['fumier'], uu, S['v0'] + t + 0.031, uu + rnd2.uniform(0.3, 1.1), S['v0'] + t + 0.034, 0.0, rnd2.uniform(0.15, 0.45))
    ouv_nord = [(p[0], p[1], 3.6) for p in SA.PORTES_NORD]
    X.mur_ouvert(B, mur, 'u', S['u0'], S['u1'], S['v0'], S['v0'] + t, EG, ouv_nord)                                  # mur nord, haut, portes fourrage
    # (cadres des portes nord, fenêtres hautes nord et ouest : X.portes_nord_ouest)
    box_uv(B, cap, S['u0'], S['v0'] - 0.02, S['u1'], S['v0'] + t + 0.02, EG, EG + 0.05)
    X.mur_ouvert(B, mur, 'v', S['v0'], 44.0, S['u0'], S['u0'] + t, EG, [])                                           # mur ouest haut (étable)
    box_uv(B, cap, S['u0'] - 0.02, S['v0'], S['u0'] + t + 0.02, 44.0, EG, EG + 0.046)      # 4 mm plus bas que le chapeau du mur nord : plus de losange noir au coin (dessus coplanaires)
    X.portes_nord_ouest(B, M)
    # cloison vitrée basse entre la salle du tank et le couloir de retour (v 44..53,5), porte technique à v 50,4..51,8
    for v in (44.0, 53.5): cyl(B, M['galva'], P(S['u0'] + 0.15, v, 0), P(S['u0'] + 0.15, v, 1.3), 0.05, 6)
    box_uv(B, mur, S['u0'], 44.0, S['u0'] + t, 53.5, 0, 0.55)
    B.quad(M['verre'], P(S['u0'] + 0.15, 44.1, 0.55), P(S['u0'] + 0.15, 50.3, 0.55), P(S['u0'] + 0.15, 50.3, 1.3), P(S['u0'] + 0.15, 44.1, 1.3))
    B.quad(M['verre'], P(S['u0'] + 0.15, 51.9, 0.55), P(S['u0'] + 0.15, 53.4, 0.55), P(S['u0'] + 0.15, 53.4, 1.3), P(S['u0'] + 0.15, 51.9, 1.3))
    cyl(B, M['galva'], P(S['u0'] + 0.15, 44.0, 1.3), P(S['u0'] + 0.15, 53.5, 1.3), 0.03, 6)
    for v in (50.3, 51.9): cyl(B, M['galva'], P(S['u0'] + 0.15, v, 0), P(S['u0'] + 0.15, v, 2.1), 0.05, 6)
    cyl(B, M['galva'], P(S['u0'] + 0.15, 50.3, 2.1), P(S['u0'] + 0.15, 51.9, 2.1), 0.05, 6)
    X.mur_ouvert(B, mur, 'v', 53.5, S['v1'], S['u0'], S['u0'] + t, 0.55, [])
    # murs est et sud : coupe = pied de mur béton BAS (0,55 m) + le reste du mur en matière TRANSLUCIDE (mur fantôme) ; mêmes portes, seuils, rampes et fenêtres que l'extérieur (fonctions communes)
    op_est = [(o[2], o[3], 0.0) for o in SA.OUV_EST]
    X.mur_ouvert(B, mur, 'v', S['v0'], S['v1'], S['u1'] - t, S['u1'], 0.55, op_est)
    X.mur_ouvert(B, mur, 'u', S['u0'], S['u1'], S['v1'] - t, S['v1'], 0.55, [(o[2], o[3], 0.0) for o in SA.OUV_SUD])
    Bg = Builder('mur_fantome'); FANT = []
    X.mur_fantome(Bg, M['fantome'], 'v', S['v0'], S['v1'], S['u1'] - t, S['u1'], ZFANT, EG, [(o[2], o[3], o[4]) for o in SA.OUV_EST])
    X.mur_fantome(Bg, M['fantome'], 'u', S['u0'], S['u1'], S['v1'] - t, S['v1'], ZFANT, EG, [(o[2], o[3], o[4]) for o in SA.OUV_SUD])
    FANT += Bg.finish()
    box_uv(B, M['beton_clair'], S['u1'] - t - 0.02, S['v0'], S['u1'] + 0.02, S['v0'] + 0.25, 0.55, EG + 0.05); box_uv(B, M['beton_clair'], S['u1'] - t - 0.02, S['v1'] - 0.25, S['u1'] + 0.02, S['v1'], 0.55, EG + 0.05)    # poteaux d'angle pleins
    for v_ in (15.0, 30.0, 45.0): box_uv(B, M['beton_clair'], S['u1'] - t - 0.02, v_ - 0.15, S['u1'] + 0.02, v_ + 0.15, 0.55, EG)                          # pilastres
    box_uv(B, M['beton_clair'], S['u1'] - t - 0.03, S['v0'], S['u1'] + 0.03, S['v1'], EG, EG + 0.08); box_uv(B, M['beton_clair'], S['u0'], S['v1'] - t - 0.03, S['u1'], S['v1'] + 0.03, EG, EG + 0.076)   # sablière (lisse haute)
    X.portes_est(B, M); X.portes_sud(B, M)
    # aile du tank (haute, 7 m) : mur nord haut ; mur ouest BAS (nurserie derrière) avec le petit couloir du lait ; mur sud bas
    Lw = SA.LAITERIE; NU = SA.NURSERIE; zt = 7.0
    X.mur_ouvert(B, M['mur_blanc'], 'v', Lw['v0'], Lw['v1'], Lw['u0'], Lw['u0'] + t, 0.55, [(SA.PORTE_NURSERIE[1], SA.PORTE_NURSERIE[2], 0.0)])
    X.mur_ouvert(B, M['mur_blanc'], 'u', Lw['u0'], S['u0'], Lw['v0'], Lw['v0'] + t, Lw['egout'], [])
    X.mur_ouvert(B, M['mur_blanc'], 'u', Lw['u0'], S['u0'], Lw['v1'] - t, Lw['v1'], 0.55, [(o[2], o[3], 0.0) for o in SA.OUV_AILE_SUD])
    X.cadre_porte(B, M['cadre'], 'v', Lw['u0'] + t / 2, SA.PORTE_NURSERIE[1], SA.PORTE_NURSERIE[2], 2.1, 0.12, 0.12)                          # porte 0,9 x 2,1 m, vantail plein
    box_uv(B, M['cadre'], Lw['u0'] + t / 2 - 0.04, SA.PORTE_NURSERIE[1], Lw['u0'] + t / 2 + 0.04, SA.PORTE_NURSERIE[2], 0.0, 0.5)
    tz = SA.TRAPPE_LAIT; box_uv(B, M['cadre'], Lw['u0'] - 0.04, tz[1] - 0.28, Lw['u0'] + t + 0.04, tz[1] + 0.28, 0.55, 1.3); box_uv(B, M['sombre'], Lw['u0'] - 0.045, tz[1] - 0.2, Lw['u0'] + t + 0.045, tz[1] + 0.2, 0.8, 1.2)    # trappe de passage du tuyau (en saillie sur le mur coupé)
    # (fenêtres hautes du mur nord de l'aile : X.portes_aile)
    box_uv(B, M['beton_clair'], Lw['u0'] + t, Lw['v0'] + t, S['u0'], Lw['v0'] + t + 0.04, 0, 2.0)                          # carrelage blanc bas, mur nord de l'aile
    # nurserie (petit bâtiment attenant à l'ouest) : murs nord et ouest hauts (3 m), sud bas, sol propre, paille
    box_uv(B, M['beton_sombre'], NU['u0'], NU['v0'], Lw['u0'], NU['v1'], -0.30, -0.001); box_uv(B, M['beton_clair'], NU['u0'], NU['v0'], Lw['u0'], NU['v1'], -0.001, 0.0)
    X.mur_ouvert(B, M['mur_blanc'], 'u', NU['u0'], Lw['u0'], NU['v0'], NU['v0'] + t, NU['egout'], [])
    X.mur_ouvert(B, M['mur_blanc'], 'v', NU['v0'], NU['v1'], NU['u0'], NU['u0'] + t, NU['egout'], [])
    X.mur_ouvert(B, M['mur_blanc'], 'u', NU['u0'], Lw['u0'], NU['v1'] - t, NU['v1'], 0.55, [(o[2], o[3], 0.0) for o in SA.OUV_NURS_SUD])
    Bg2 = Builder('mur_fantome2')
    X.mur_fantome(Bg2, M['fantome_leger'], 'u', Lw['u0'], S['u0'], Lw['v1'] - t, Lw['v1'], ZFANT, Lw['egout'], [(o[2], o[3], o[4]) for o in SA.OUV_AILE_SUD])
    X.mur_fantome(Bg2, M['fantome_leger'], 'u', NU['u0'], Lw['u0'], NU['v1'] - t, NU['v1'], ZFANT, NU['egout'], [(o[2], o[3], o[4]) for o in SA.OUV_NURS_SUD])
    FANT += Bg2.finish()
    X.portes_aile(B, M)
    X.rendre_fantomes(FANT)
    for (a, b) in ((2.2, 3.4), (4.0, 5.2)): box_uv(B, M['vert'], NU['u0'] + t - 0.02, a + 43.4 - 43.4 + 0.0, NU['u0'] + t + 0.05, a + 0.0, 0, 0) if False else None
    for (a, b) in ((46.0, 47.8), (50.0, 51.8)): box_uv(B, M['vert'], NU['u0'] + t - 0.02, a - 0.06, NU['u0'] + t + 0.05, b + 0.06, 1.2, 2.5); box_uv(B, M['verre'], NU['u0'] + t, a, NU['u0'] + t + 0.07, b, 1.3, 2.4)
    apron_int(B, M, X)
    # ------------------------------------------------------------------ logettes
    pailles = []
    for r, (uc, cap_, al) in SA.RANGS.items():
        a, b = BU[r]; sens = 1.0 if cap_ == math.pi else -1.0                      # sens : direction arrière -> allée (+u si la tête est à l'ouest)
        for bi, (v0, nb) in enumerate(SA.BLOCS):
            for i in range(nb):
                if (r, bi, i) in SA.ABREUV_SLOTS: continue
                va = v0 + i * SA.LOG_W
                rnd.uniform(0.07, 0.13)
                if rnd.random() < 0.45:                                            # (tirages conservés : la scène reste identique)
                    rnd.uniform(a + 0.5, b - 0.8); rnd.uniform(-0.2, 0.2); rnd.uniform(0.4, 0.8)
                FO.litiere(BH, M, frng, a, b, va, va + SA.LOG_W, 1 if sens > 0 else -1, seed=len(pailles) + 1); pailles.append(1)
                if rnd.random() < 0.14: tache(uc + rnd.uniform(-0.3, 0.3), va + SA.LOG_W / 2, 0.3, 0.3, M['fumier'], 0.14, 7)
            # bordure arrière (seuil béton) + rails de logettes
            ar = b - 0.12 if sens > 0 else a + 0.12
            for i in range(nb + 1):
                v = v0 + i * SA.LOG_W
                if any(r == q[0] and bi == q[1] and (i - 1 == q[2] or i == q[2] or False) for q in SA.ABREUV_SLOTS) and not (False):
                    # lignes de séparation à l'intérieur / sur le bord d'une alcôve : seulement le mur de l'alcôve (ci-dessous)
                    pass
                dans_alc = any(r == q[0] and bi == q[1] and v0 + q[2] * SA.LOG_W < v < v0 + (q[2] + 1) * SA.LOG_W - 1e-6 for q in SA.ABREUV_SLOTS) or any(r == q[0] and bi == q[1] and abs(v - (v0 + q[2] * SA.LOG_W)) < 1e-6 and False for q in SA.ABREUV_SLOTS)
                alc_adj = [q for q in SA.ABREUV_SLOTS if r == q[0] and bi == q[1] and (abs(v - (v0 + q[2] * SA.LOG_W)) < 1e-6 or abs(v - (v0 + (q[2] + 1) * SA.LOG_W)) < 1e-6)]
                if dans_alc: continue
                if alc_adj and len(alc_adj) == 1 and ((i == nb) or i == 0): continue                                      # bord d'une alcôve côté passage : ouvert
                if alc_adj:                                                                                              # frontière logette / alcôve : petit mur béton
                    box_uv(B, M['beton_clair'], a, v - 0.07, b, v + 0.07, 0.0, 1.1); continue
                zz = (0.95, 0.5)
                for z in zz: cyl(B, M['galva'], P(a + 0.30, v, z), P(b - 0.15, v, z), 0.028, 6)
                cyl(B, M['galva'], P(b - 0.15, v, 0), P(b - 0.15, v, 1.0), 0.04, 6); cyl(B, M['galva'], P(a + 0.30, v, 0), P(a + 0.30, v, 1.0), 0.04, 6)
            box_uv(B, M['beton_clair'], ar - 0.1, v0, ar + 0.1, v0 + nb * SA.LOG_W, 0.0, 0.2) if False else None
    # alcôves d'abreuvoir : sol, auge inox/béton avec eau, flotteur, murs ; la vache boit DANS l'alcôve
    for (al, tr) in zip(SA.ALCOVES, SA.ABREUVOIRS_INT):
        box_uv(B, M['beton_clair'], al[0], al[1], al[2], al[3], 0.0, 0.014)
        cx = (tr[0] + tr[2]) / 2; fond_nord = abs(tr[1] - al[1]) < 1e-6
        box_uv(B, M['beton_clair'], tr[0], tr[1], tr[2], tr[3], 0.0, 0.62); box_uv(B, M['bleu_eau'], tr[0] + 0.07, tr[1] + 0.07, tr[2] - 0.07, tr[3] - 0.07, 0.55, 0.58)
        cyl(B, M['galva'], P(cx, tr[1] + 0.25, 0.6), P(cx, tr[1] + 0.25, 1.3), 0.03, 6); box_uv(B, M['galva'], cx - 0.2, tr[1] + 0.1, cx + 0.2, tr[1] + 0.4, 1.25, 1.35)
    # ------------------------------------------------------------------ cornadis (verts) et fourrage
    for c in SA.CORNADIS:
        for (v0, nb) in SA.BLOCS:
            v1 = v0 + nb * SA.LOG_W
            for z in (1.3, 0.5): cyl(B, M['vert'], P(c, v0, z), P(c, v1, z), 0.04, 6)
            for k in range(int((v1 - v0) / 0.6) + 1): cyl(B, M['vert'], P(c, v0 + 0.6 * k, 0.0), P(c, v0 + 0.6 * k, 1.32), 0.04, 6)
        # murets de table d'alimentation
    foin = random.Random(rnd.random()); VEAUX_HOOK.clear()
    # P1 : TABLE DE FOURRAGE CONTINUE devant chaque cornadis (aucun trou), foin doré / ensilage / ration mélangée, tas qui se mangent ; 1,2 m de large (F2 : 1,0 m pour laisser 1,8 m à la mélangeuse)
    for c, dec in ((SA.CORNADIS[0], -1), (SA.CORNADIS[1], 1), (SA.CORNADIS[2], -1), (SA.CORNADIS[3], 1)):
        sg = dec; wmax = 1.0 if c in (SA.CORNADIS[1], SA.CORNADIS[2]) else 1.25
        for (v0, nb) in SA.BLOCS:
            v = v0 - 0.1; vend = v0 + nb * SA.LOG_W + 0.1
            while v < vend - 0.2:                                                                                       # v18 : tas modelés (relief, brins, mangés côté cornadis), 3 sortes de fourrage
                Lh = min(foin.uniform(2.4, 3.6), vend - v)
                kind = foin.choice(('foin', 'foin', 'foin_vert', 'ensilage', 'ration')); h = foin.uniform(0.50, 0.80); w = wmax * foin.uniform(0.9, 1.0)
                FO.tas_table(BH, M, frng, c, sg, w, v, v + Lh + 0.02, kind, h, seed=int(v * 10 + c))
                v += Lh
            rg_ = {SA.CORNADIS[0]: 'R1', SA.CORNADIS[1]: 'R2', SA.CORNADIS[2]: 'R3', SA.CORNADIS[3]: 'R4'}[c]
            for i_ in range(nb):                                                                                         # v19 : foin tiré / étalé devant certaines vaches
                if (rg_, [q for q, b_ in enumerate(SA.BLOCS) if b_[0] == v0][0], i_) in SA.ABREUV_SLOTS: continue
                if frng.random() < 0.38: FO.foin_etale(BH, M, frng, c, sg, v0 + (i_ + 0.5) * SA.LOG_W)
    # balles rondes (foin) en tas contre le mur nord de F1 et F3 ; autre tas devant la porte nord de F2 : stock visible
    for (uc_, vc_) in ((21.8, 4.3), (21.8, 6.0), (45.0, 4.3), (45.0, 6.0), (45.0, 5.2)):
        zc = 0.0 if (uc_, vc_) != (45.0, 5.2) else 0.9
        FO.balle_ronde(BH, M, frng, uc_, vc_, zc, R=0.62, L=1.2, axe='u', seed=int(uc_ * 3 + vc_), filet=((uc_ + vc_) % 2 > 0.5))
    # mélangeuse automotrice (F2, v 18-23) : cuve verticale + cabine + bande de distribution vers le cornadis est ; ration visible dans la cuve
    mu, mv = 33.4, 20.5
    box_uv(B, M['galva'], mu - 0.55, mv - 2.2, mu + 0.55, mv + 2.2, 0.55, 0.85)
    B.lathe(M['bleu'], mu, -(mv + 0.5), [(0.62, 0.85), (0.68, 1.5), (0.66, 2.35), (0.56, 2.4)], 20, True, closed=False)
    B.lathe(M['foin'], mu, -(mv + 0.5), [(0.54, 2.36), (0.3, 2.42), (0.0, 2.45)], 20, True, closed=False)
    box_uv(B, M['rouge'], mu - 0.5, mv - 2.15, mu + 0.5, mv - 0.95, 0.85, 1.25); box_uv(B, M['verre'], mu - 0.45, mv - 2.17, mu + 0.5, mv - 2.1, 1.25, 2.3)               # CABINE OUVERTE : caisse basse, vitre avant, montants + cadre de toit (le conducteur se voit)
    for (a_, b_) in ((mu - 0.48, mv - 2.13), (mu + 0.48, mv - 2.13), (mu - 0.48, mv - 1.0), (mu + 0.48, mv - 1.0)): cyl(B, M['rouge'], P(a_, b_, 1.25), P(a_, b_, 2.4), 0.04, 6)
    for (a_, b_, c_, d_) in ((mu - 0.48, mv - 2.13, mu + 0.48, mv - 2.13), (mu - 0.48, mv - 1.0, mu + 0.48, mv - 1.0), (mu - 0.48, mv - 2.13, mu - 0.48, mv - 1.0), (mu + 0.48, mv - 2.13, mu + 0.48, mv - 1.0)): cyl(B, M['rouge'], P(a_, b_, 2.4), P(c_, d_, 2.4), 0.04, 6)
    for (du, dv) in ((-0.62, -1.5), (0.62, -1.5), (-0.62, 1.3), (0.62, 1.3)): cyl(B, M['pneu'], P(mu + du - 0.14, mv + dv, 0.55), P(mu + du + 0.14, mv + dv, 0.55), 0.55, 14); cyl(B, M['jante'], P(mu + du - 0.15, mv + dv, 0.55), P(mu + du + 0.15, mv + dv, 0.55), 0.3, 10)
    box_uv(B, M['galva'], mu + 0.4, mv + 0.3, mu + 1.15, mv + 0.9, 1.2, 1.32); box_uv(B, M['pneu'], mu + 0.42, mv + 0.32, mu + 1.2, mv + 0.88, 1.1, 1.2)
    # ------------------------------------------------------------------ caniveaux de raclage (A1 / A2) + racleur automatique + marquage au sol des couloirs
    for n_ in ('A1', 'A2'):                                                                                               # caniveau à GRILLE franchissable, affleurant (1,5 mm) : les vaches marchent dessus
        uc_ = (BU[n_][0] + BU[n_][1]) / 2
        box_uv(B, M['sombre'], uc_ - 0.26, IN['v0'] + 1.6, uc_ + 0.26, SA.BARN_V1 - 0.3, 0.012, 0.0135)
        for k in range(int((SA.BARN_V1 - IN['v0'] - 1.9) / 0.35)): box_uv(B, M['galva'], uc_ - 0.26, IN['v0'] + 1.6 + 0.35 * k, uc_ + 0.26, IN['v0'] + 1.63 + 0.35 * k, 0.0135, 0.015)
        box_uv(B, M['galva'], uc_ - 0.28, IN['v0'] + 1.6, uc_ - 0.26, SA.BARN_V1 - 0.3, 0.012, 0.015); box_uv(B, M['galva'], uc_ + 0.26, IN['v0'] + 1.6, uc_ + 0.28, SA.BARN_V1 - 0.3, 0.012, 0.015)
        ru = uc_; rv = IN['v0'] + 0.75                                                                                     # racleur garé en NICHE au bout nord de l'allée (hors du flux : la 1re logette est à v 3,3 + 1,6)
        box_uv(B, M['beton_clair'], ru - 0.9, IN['v0'] - 0.0, ru + 0.9, IN['v0'] + 1.55, 0.0, 0.03)
        box_uv(B, M['galva'], ru - 0.55, rv - 0.06, ru + 0.55, rv + 0.06, 0.03, 0.3); box_uv(B, M['jaune'], ru - 0.35, rv - 0.45, ru + 0.35, rv + 0.5, 0.3, 0.62); box_uv(B, M['sombre'], ru - 0.3, rv - 0.4, ru + 0.3, rv + 0.45, 0.62, 0.70)
        for du in (-0.9, 0.9): cyl(B, M['jaune'], P(ru + du, IN['v0'] + 0.05, 0), P(ru + du, IN['v0'] + 0.05, 1.1), 0.05, 6); cyl(B, M['jaune'], P(ru + du, IN['v0'] + 1.5, 0), P(ru + du, IN['v0'] + 1.5, 1.1), 0.05, 6)
        cyl(B, M['sombre'], P(ru, rv + 0.5, 0.2), P(ru, IN['v0'] + 1.6, 0.0155), 0.012, 4)
    # ------------------------------------------------------------------ cloison étable / salle de traite et couloirs
    # ------------------------------------------------------------------ cloison étable / salle de traite et couloirs
    Hh = 1.35
    def rp(pts, **kw):
        RAILS.extend(list(zip(pts[:-1], pts[1:]))); X.rail_poly(B, M, pts, Hh, 2, **kw)
    ov = [(20.3, 23.6), BU['A1'], BU['A2']]
    seg_u = [20.3] + [x for o in ov for x in o] + [46.5]
    for (a, b) in ((23.6, 25.8), (29.0, 37.8), (41.0, 46.5)): rp([(a, SA.BARN_V1), (b, SA.BARN_V1)], pas=2.4)
    # rubans d'entrée (deux couloirs de 3,2 m) : bords extérieurs entiers, bords intérieurs jusqu'à l'apex, flancs du goulot
    def LR(axe):
        pl = SA.ruban(axe); n = len(axe); return pl[:n], pl[n:][::-1]
    L1, R1 = LR(SA.A1S); L2, R2 = LR(SA.A2S)
    def coupe(pts, u):
        out = [pts[0]]
        for (p, q) in zip(pts[:-1], pts[1:]):
            if (p[0] - u) * (q[0] - u) <= 0 and q[0] != p[0]:
                t_ = (u - p[0]) / (q[0] - p[0]); out.append((u, p[1] + t_ * (q[1] - p[1]))); return out
            out.append(q)
        return out
    rp(L1, pas=2.2); rp(R2, pas=2.2, mat_p=M['rouille']); rp(coupe(R1, 33.4), pas=2.2); rp(coupe(L2, 33.4), pas=2.2, mat_p=M['rouille'])
    G = SA.GOULOT
    rp([(G[0], L1[-1][1]), (G[0], G[3])], pas=1.0, mat_p=M['rouille']); rp([(G[2], R2[-1][1]), (G[2], G[3])], pas=1.0, mat_p=M['rouille'])
    # portillon d'entrée (bleu) : deux montants + barre pivotante ouverte
    for u in (G[0], G[2]): cyl(B, M['bleu'], P(u, SA.PORTILLON_V, 0), P(u, SA.PORTILLON_V, 1.6), 0.07, 8)
    for z in (1.45, 0.85): cyl(B, M['bleu'], P(G[0], SA.PORTILLON_V, z), P(G[0], SA.PORTILLON_V - 0.9, z), 0.035, 6)                                                              # battant REPLIÉ contre le flanc (rien dans le goulot)
    # couloir ouest : bord est, tri, sortie du carrousel
    CO = SA.COUL_OUEST; EL = SA.EXIT_LANE
    rp([(CO[2], SA.BARN_V1), (CO[2], EL[1])], pas=2.4); rp([(CO[2], EL[3]), (CO[2], SA.COUL_SUD[1])], pas=2.4)
    rp([(EL[0], EL[1]), (EL[2] - 1.0, EL[1])], pas=2.4); rp([(EL[0], EL[3]), (EL[2] - 1.0, EL[3])], pas=2.4)
    rp([(CO[2], SA.COUL_SUD[1]), (SA.IN['u1'], SA.COUL_SUD[1])][:1] + [(38.4, SA.COUL_SUD[1])], pas=2.4); rp([(41.6, SA.COUL_SUD[1]), (46.5, SA.COUL_SUD[1])], pas=2.4)
    # porte de tri (bleue) en travers du bras nord du couloir ouest, battant ouvert vers le sud
    gv = SA.GATE_TRI_V
    for u in (CO[0], CO[2]): cyl(B, M['bleu'], P(u, gv, 0), P(u, gv, 1.6), 0.07, 8)
    for z in (1.45, 0.85): cyl(B, M['bleu'], P(CO[0], gv, z), P(CO[0], gv + 1.6, z), 0.035, 6)                                                                                         # battant replié le long du mur ouest
    # zone matériel (nord-est) et couloir de soins + boxes
    rp([(41.6, SA.BARN_V1), (41.6, 43.6)], pas=2.4); rp([(38.4, 43.6), (41.6, 43.6)], pas=2.4); rp([(38.4, 43.6), (38.4, SA.COUL_SUD[1])], pas=2.4) if False else None
    for r in SA.SOINS:
        rp([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]), (r[0], r[1] + 0.0)], pas=2.4, mat_r=M['galva'], mat_p=M['rouille'])
        FO.litiere(BH, M, frng, r[0] + 0.1, r[2] - 0.1, r[1] + 0.1, r[3] - 0.1, 1, seed=int(r[0] * 7 + r[1]))
        box_uv(B, M['beton_clair'], r[0] + 0.4, r[3] - 0.7, r[0] + 1.6, r[3] - 0.2, 0.0, 0.5); box_uv(B, M['bleu_eau'], r[0] + 0.5, r[3] - 0.6, r[0] + 1.5, r[3] - 0.3, 0.45, 0.48)
    # local vétérinaire (murs bas, coupe) : table, armoire, frigo
    lv = SA.LOCAL_VETO
    for (a_, b_, c_, d_) in ((lv[0], lv[1], lv[2], lv[1] + 0.12), (lv[0], lv[3] - 0.12, lv[2], lv[3]), (lv[0], lv[1], lv[0] + 0.12, lv[3]), (lv[2] - 0.12, lv[1] + 0.4, lv[2], lv[3] - 1.4)):
        box_uv(B, mur, a_, b_, c_, d_, 0, 1.3 if a_ == lv[0] and c_ == lv[0] + 0.12 else 1.1)
    box_uv(B, M['inox'], lv[0] + 0.3, lv[1] + 0.4, lv[0] + 1.9, lv[1] + 1.1, 0.0, 0.9); box_uv(B, M['galva'], lv[0] + 0.3, lv[3] - 0.7, lv[0] + 1.3, lv[3] - 0.15, 0.0, 1.8)
    box_uv(B, M['cab'], lv[2] - 1.3, lv[1] + 0.3, lv[2] - 0.5, lv[1] + 0.9, 0.0, 1.7); box_uv(B, M['bleu'], lv[0] + 1.8, lv[3] - 0.8, lv[0] + 2.8, lv[3] - 0.2, 0.0, 0.5)
    # réserve (îlot entre les deux couloirs d'entrée)
    box_uv(B, M['cab'], 32.6, 38.2, 34.2, 38.8, 0.0, 1.9); box_uv(B, M['galva'], 32.6, 38.78, 34.2, 38.84, 0.2, 1.8)
    # pocket sud-ouest : matériel de lavage
    box_uv(B, M['galva'], 24.0, 51.0, 25.0, 51.9, 0.0, 0.9); cyl(B, M['rouge'], P(26.4, 50.5, 0.05), P(26.4, 50.5, 0.75), 0.2, 10)
    cyl(B, M['sombre'], P(24.3, 49.4, 0.05), P(27.5, 49.4, 0.05), 0.04, 6)
    # ------------------------------------------------------------------ carrousel
    C = SA.CARRE; cu, cv, R, ri, hp = C['cu'], C['cv'], C['R'], C['r_in'], C['h']
    B.lathe(M['beton_clair'], cu, -cv, [(ri, 0.0), (ri, hp), (ri + 0.12, hp)], 64, True, closed=False)
    B.lathe(M['beton_sombre'], cu, -cv, [(ri + 0.12, hp), (R - 0.06, hp), (R, hp - 0.08), (R, 0.0)], 64, True, closed=False)
    B.lathe(M['pont'], cu, -cv, [(ri + 0.12, hp + 0.002), (R - 0.06, hp + 0.002)], 64, False, closed=False)
    for k in range(64):                                                                                    # lames antidérapantes sur la plateforme
        pass
    # fosse (opérateurs) : sol caillebotis + garde-corps intérieur
    box_uv(B, M['galva'], cu - 0.4, cv - 0.4, cu + 0.4, cv + 0.4, 0.0, 0.05) if False else None
    B.frustum(M['inox'], cu, -cv, 0.0, 2.9, 0.45, 0.45, 20)
    B.frustum(M['inox_mat'], cu, -cv, 2.9, 3.1, 0.7, 0.45, 20)
    for k in range(6): a = 2 * math.pi * k / 6; cyl(B, M['galva'], P(cu, cv, 3.0), P(cu + 2.5 * math.cos(a), cv + 2.5 * math.sin(a), hp + 1.9), 0.03, 5)
    ring = SA.CARRE['r_in'] + 0.6; N = 64
    for k in range(N):                                                                                     # conduite de lait en anneau + coffret
        a = 2 * math.pi * k / N; a2 = 2 * math.pi * (k + 1) / N
        cyl(B, M['inox'], P(cu + ring * math.cos(a), cv + ring * math.sin(a), hp + 1.9), P(cu + ring * math.cos(a2), cv + ring * math.sin(a2), hp + 1.9), 0.06, 8)
    # garde-corps extérieur (ouvert à l'entrée nord et à la sortie ouest) + cloisons de postes + auges
    def trou(a):
        a = (a + math.pi) % (2 * math.pi) - math.pi
        return min(abs((a - C['entree'] + math.pi) % (2 * math.pi) - math.pi), abs((a - C['sortie'] + math.pi) % (2 * math.pi) - math.pi)) < math.radians(17)
    r_ = R + 0.12
    for k in range(64):
        a = 2 * math.pi * k / 64; a2 = 2 * math.pi * (k + 1) / 64
        if trou(a) or trou(a2): continue
        for z in (hp + 1.15, hp + 0.6): cyl(B, M['galva'], P(cu + r_ * math.cos(a), cv + r_ * math.sin(a), z), P(cu + r_ * math.cos(a2), cv + r_ * math.sin(a2), z), 0.028, 5)
        if k % 2 == 0: cyl(B, M['galva'], P(cu + r_ * math.cos(a), cv + r_ * math.sin(a), hp), P(cu + r_ * math.cos(a), cv + r_ * math.sin(a), hp + 1.2), 0.035, 5)
    for k in range(16):
        a = C['entree'] + 2 * math.pi * k / 16
        for z in (hp + 1.05, hp + 0.55): cyl(B, M['galva'], P(cu + (ri + 0.2) * math.cos(a), cv + (ri + 0.2) * math.sin(a), z), P(cu + (R - 0.15) * math.cos(a), cv + (R - 0.15) * math.sin(a), z), 0.03, 5)
        cyl(B, M['galva'], P(cu + (R - 0.15) * math.cos(a), cv + (R - 0.15) * math.sin(a), hp), P(cu + (R - 0.15) * math.cos(a), cv + (R - 0.15) * math.sin(a), hp + 1.1), 0.04, 5)
        cyl(B, M['galva'], P(cu + (ri + 0.2) * math.cos(a), cv + (ri + 0.2) * math.sin(a), hp), P(cu + (ri + 0.2) * math.cos(a), cv + (ri + 0.2) * math.sin(a), hp + 1.05), 0.04, 5)
    # coffret de commande + écran au centre
    box_uv(B, M['cab'], cu - 0.9, cv - 0.25, cu - 0.4, cv + 0.25, 0.0, 1.35); box_uv(B, M['ecran'], cu - 0.86, cv - 0.2, cu - 0.82, cv + 0.2, 0.95, 1.3)
    # ------------------------------------------------------------------ salle du tank : cuves inox, tuyauterie, local technique
    TV = SA.TANK_V0; R_ = SA.TANK_R; HT = SA.TANK_L
    for ut in SA.TANKS:                                                                                                   # 3 tanks verticaux inox (Ø3 m, 5,2 m + dôme), jambes, échelle, trou d'homme, agitateur, vanne de vidange
        for k in range(4):
            a_ = math.pi / 4 + k * math.pi / 2; cyl(B, M['inox_mat'], P(ut + 0.8 * R_ * math.cos(a_), TV + 0.8 * R_ * math.sin(a_), 0.0), P(ut + 0.83 * R_ * math.cos(a_), TV + 0.83 * R_ * math.sin(a_), 0.7), 0.1, 8)
        B.lathe(M['inox'], ut, -TV, [(0.1, 0.45), (0.55 * R_, 0.55), (0.97 * R_, 0.66), (R_, 0.7)], 40, True, closed=False)
        B.lathe(M['inox'], ut, -TV, [(R_, 0.7), (R_, 0.7 + HT)], 40, True, closed=False)
        for z in (1.95, 3.25, 4.55): B.lathe(M['inox_mat'], ut, -TV, [(R_ + 0.012, z - 0.04), (R_ + 0.012, z + 0.04)], 40, False, closed=False)
        B.lathe(M['inox'], ut, -TV, [(R_, 0.7 + HT), (R_ - 0.12, 0.7 + HT + 0.26), (R_ - 0.5, 0.7 + HT + 0.45), (0.7, 0.7 + HT + 0.55), (0.12, 0.7 + HT + 0.58)], 40, True, closed=False)
        cyl(B, M['inox_mat'], P(ut - 0.5, TV - 0.4, 0.7 + HT + 0.5), P(ut - 0.5, TV - 0.4, 0.7 + HT + 0.65), 0.3, 14); cyl(B, M['galva'], P(ut, TV, 0.7 + HT + 0.55), P(ut, TV, 0.7 + HT + 1.05), 0.22, 14)      # trou d'homme + moteur d'agitateur
        cyl(B, M['inox'], P(ut + 0.5, TV + 0.3, 0.7 + HT + 0.5), P(ut + 0.5, TV + 0.3, 0.7 + HT + 1.0), 0.07, 8)                                                                                              # évent
        aL = 0.85                                                                                                         # échelle (côté caméra) : 2 montants + barreaux
        for da in (-0.06, 0.06):
            cyl(B, M['galva'], P(ut + (R_ + 0.18) * math.cos(aL + da), TV + (R_ + 0.18) * math.sin(aL + da), 0.7), P(ut + (R_ + 0.18) * math.cos(aL + da), TV + (R_ + 0.18) * math.sin(aL + da), 0.7 + HT + 0.55), 0.025, 5)
        for k in range(int((HT + 0.5) / 0.32)):
            z = 0.9 + 0.32 * k; cyl(B, M['galva'], P(ut + (R_ + 0.18) * math.cos(aL - 0.06), TV + (R_ + 0.18) * math.sin(aL - 0.06), z), P(ut + (R_ + 0.18) * math.cos(aL + 0.06), TV + (R_ + 0.18) * math.sin(aL + 0.06), z), 0.018, 4)
        for z in (2.0, 3.6, 5.2): cyl(B, M['galva'], P(ut + R_ * math.cos(aL), TV + R_ * math.sin(aL), z), P(ut + (R_ + 0.18) * math.cos(aL), TV + (R_ + 0.18) * math.sin(aL), z), 0.02, 4)
        cyl(B, M['verre'], P(ut + (R_ + 0.03) * math.cos(0.15), TV + (R_ + 0.03) * math.sin(0.15), 1.3), P(ut + (R_ + 0.03) * math.cos(0.15), TV + (R_ + 0.03) * math.sin(0.15), 4.6), 0.03, 6)             # niveau
        cyl(B, M['inox'], P(ut, TV + R_ - 0.05, 0.95), P(ut, 48.5, 0.95), 0.08, 8); cyl(B, M['rouge'], P(ut, 48.25, 1.1), P(ut, 48.25, 1.28), 0.12, 10)                                        # vidange + volant de vanne
        box_uv(B, M['cab'], ut + 0.45, TV + R_ - 0.05, ut + 0.95, TV + R_ + 0.04, 1.2, 1.9); box_uv(B, M['ecran'], ut + 0.52, TV + R_ + 0.04, ut + 0.88, TV + R_ + 0.06, 1.45, 1.75)         # coffret
    ZC = 3.4                                                                                                              # collecteur commun à 3,4 m (>= 3 m) : colonnes montantes depuis chaque vidange
    cyl(B, M['inox'], P(SA.TANKS[0] - 1.0, 48.5, ZC), P(SA.TANKS[-1] + 3.0, 48.5, ZC), 0.09, 10)
    for ut in list(SA.TANKS) + [SA.TANKS[0] - 1.0]: cyl(B, M['inox'], P(ut, 48.5, 0.95), P(ut, 48.5, ZC), 0.07, 8)                      # nourrice commune (collecteur)
    for ((cu_, cv_, w, d), h) in zip(SA.CAB_TECH, (1.6, 1.1)): box_uv(B, M['galva'], cu_ - w / 2, cv_ - d / 2, cu_ + w / 2, cv_ + d / 2, 0.0, h); box_uv(B, M['inox'], cu_ - w / 2 + 0.05, cv_ - d / 2 - 0.04, cu_ + w / 2 - 0.05, cv_ - d / 2 + 0.01, 0.3, h - 0.2)
    # conduite de lait : anneau du carrousel -> 4,6 m de haut (>= 3 m), le long du bord sud de la sortie (v 49,0), sur potences + colliers, jamais en diagonale ; descente à la nourrice des tanks
    zp = SA.TUYAU_LAIT_Z; vp = SA.TUYAU_LAIT_V; ar = math.pi - math.asin((vp - cv) / (ring)); up0 = cu + ring * math.cos(ar); ud = SA.TANKS[-1] + 3.1
    pts = [(up0, vp, hp + 1.9), (up0, vp, zp), (ud, vp, zp), (ud, vp, ZC), (ud, 48.5, ZC)]
    for (a_, b_) in zip(pts[:-1], pts[1:]): cyl(B, M['inox'], P(*a_), P(*b_), 0.075, 10)
    for q in pts[1:-1]: ellipsoid(B, M['inox'], P(*q), 0.1, 0.1, 0.1, 5, 8)
    for u_ in (28.6, 25.0):                                                                                              # potences : poteau galva + bras + collier
        cyl(B, M['galva'], P(u_, vp + 0.5, 0), P(u_, vp + 0.5, zp + 0.45), 0.06, 6); cyl(B, M['galva'], P(u_, vp + 0.5, zp + 0.4), P(u_, vp, zp + 0.4), 0.04, 6)
        cyl(B, M['galva'], P(u_, vp, zp + 0.4), P(u_, vp, zp + 0.06), 0.022, 5); cyl(B, M['sombre'], P(u_, vp, zp - 0.04), P(u_, vp, zp + 0.04), 0.1, 10)
        cyl(B, M['galva'], P(u_, vp + 0.5, zp - 1.4), P(u_, vp, zp - 0.1), 0.03, 5)
    cyl(B, M['galva'], P(S['u0'] + 0.15, vp, 0), P(S['u0'] + 0.15, vp, zp + 0.45), 0.07, 6); cyl(B, M['galva'], P(S['u0'] + 0.15, vp, zp + 0.4), P(S['u0'] - 0.1, vp, zp + 0.4), 0.04, 6); cyl(B, M['sombre'], P(S['u0'] + 0.15, vp, zp - 0.04), P(S['u0'] + 0.15, vp, zp + 0.04), 0.1, 10)
    # petit couloir du lait vers la nurserie : robinet de soutirage, tuyau inox 4 m, vers la table de préparation
    rb = SA.ROBINET_TANK; pn = [(SA.TANKS[0] - 1.0, 48.5, 0.95), (rb[0], rb[1], 0.95), (rb[0] - 0.4, SA.TRAPPE_LAIT[1], 1.0), (5.3, SA.TRAPPE_LAIT[1], 1.0), (5.3, 50.3, 1.0), (5.45, 50.55, 0.98)]
    for (a_, b_) in zip(pn[:-1], pn[1:]): cyl(B, M['inox'], P(*a_), P(*b_), 0.045, 8)
    cyl(B, M['rouge'], P(rb[0] + 0.1, rb[1], 1.0), P(rb[0] + 0.1, rb[1], 1.22), 0.1, 10)
    # ------------------------------------------------------------------ nurserie : 6 cases à veaux, table de préparation du lait
    for k, r in enumerate(SA.VEAUX_PENS):
        FO.litiere(BH, M, frng, r[0] + 0.05, r[2] - 0.05, r[1] + 0.05, r[3] - 0.05, 1, seed=int(r[0] * 5 + r[1] * 3))
        for (a_, b_, c_, d_) in ((r[0], r[1], r[2], r[1]), (r[0], r[3], r[2], r[3])):                              # cloisons de case (barreaux galva)
            for z in (0.4, 0.8): cyl(B, M['galva'], P(a_, b_, z), P(c_, d_, z), 0.022, 6)
            for uu in (a_ + 0.05, c_): cyl(B, M['galva'], P(uu, b_, 0), P(uu, b_, 0.95), 0.03, 6)
        for z in (0.35, 0.75): cyl(B, M['galva'], P(r[2], r[1], z), P(r[2], r[3], z), 0.022, 6) if k != 1 else None            # porte-bacs devant (la case 2 reçoit le biberon : ouverte en haut)
        cyl(B, M['galva'], P(r[2], r[1], 0), P(r[2], r[1], 0.95), 0.03, 6)
        cyl(B, M['seau'], P(r[2] + 0.12, r[3] - 0.25, 0.0), P(r[2] + 0.12, r[3] - 0.25, 0.26), 0.14, 12) if k % 2 == 0 else cyl(B, M['bac'], P(r[2] + 0.12, r[3] - 0.25, 0.0), P(r[2] + 0.12, r[3] - 0.25, 0.22), 0.14, 12)
        FO.tas_table(BH, M, frng, r[0] + 0.12, 1, 0.45, r[1] + 0.12, r[1] + 0.62, 'foin', 0.2, seed=k + 40)
        VEAUX_HOOK.append(((r[0] + r[2]) / 2 + 0.05, (r[1] + r[3]) / 2, 0.0 if k != 3 else math.pi, 'veau_couche' if k in (2, 4) else 'paire' if (k == 1 and X.backend_vaches() in ('lib', '3d')) else 'veau', 0.0))
    pr = SA.PREP_VEAUX; box_uv(B, M['inox'], pr[0], pr[1], pr[2], pr[3], 0.84, 0.88)
    for (a_, b_) in ((pr[0] + 0.05, pr[1] + 0.05), (pr[2] - 0.05, pr[1] + 0.05), (pr[0] + 0.05, pr[3] - 0.05), (pr[2] - 0.05, pr[3] - 0.05)): cyl(B, M['inox'], P(a_, b_, 0), P(a_, b_, 0.84), 0.025, 6)
    box_uv(B, M['inox_mat'], pr[0] + 0.05, pr[1] + 0.05, pr[2] - 0.05, pr[3] - 0.05, 0.25, 0.28)
    box_uv(B, M['cab'], pr[0] + 0.1, pr[1] + 0.15, pr[0] + 0.62, pr[1] + 0.62, 0.88, 1.32); box_uv(B, M['ecran'], pr[0] + 0.1, pr[1] + 0.62, pr[0] + 0.62, pr[1] + 0.64, 1.1, 1.28)            # chauffe-lait
    for k in range(3): cyl(B, M['seau'], P(pr[0] + 0.95 + 0.30 * k, pr[1] + 0.3, 0.88), P(pr[0] + 0.95 + 0.30 * k, pr[1] + 0.3, 1.1), 0.13, 12); cyl(B, M['jaune'], P(pr[0] + 0.95 + 0.30 * k, pr[1] + 0.3, 1.08), P(pr[0] + 0.95 + 0.30 * k, pr[1] + 0.3, 1.1), 0.135, 12)
    for k in range(5): cyl(B, M['etiquette'], P(pr[0] + 0.15 + 0.13 * k, pr[3] - 0.18, 0.88), P(pr[0] + 0.15 + 0.13 * k, pr[3] - 0.18, 1.12), 0.04, 8); cyl(B, M['jaune'], P(pr[0] + 0.15 + 0.13 * k, pr[3] - 0.18, 1.12), P(pr[0] + 0.15 + 0.13 * k, pr[3] - 0.18, 1.18), 0.025, 6)     # biberons
    box_uv(B, M['galva'], 5.4, 52.6, 5.9, 53.3, 0.0, 0.9); cyl(B, M['vert'], P(5.65, 53.0, 0.9), P(5.65, 53.0, 1.0), 0.2, 10)                    # lave-mains / poste d'eau
    # ------------------------------------------------------------------ aile laiterie : équipement (table de nettoyage, bacs, armoire, laveuse, lavabo, enrouleur de tuyau, avaloir)
    box_uv(B, M['inox'], 7.2, 51.0, 9.4, 51.9, 0.0, 0.05); box_uv(B, M['inox'], 7.2, 51.0, 9.4, 51.9, 0.86, 0.9)
    for (a_, b_) in ((7.25, 51.05), (9.3, 51.05), (7.25, 51.85), (9.3, 51.85)): cyl(B, M['inox'], P(a_, b_, 0), P(a_, b_, 0.88), 0.03, 6)
    box_uv(B, M['inox'], 7.2, 51.0, 9.4, 51.06, 0.9, 1.0); box_uv(B, M['bac'], 7.5, 51.2, 8.2, 51.7, 0.9, 1.12); box_uv(B, M['seau'], 8.5, 51.3, 8.9, 51.7, 0.9, 1.1)   # table + bac bleu + seau
    for k in range(3): box_uv(B, M['bac'], 9.9, 52.4 - 0.02 * k, 10.5, 52.8 - 0.02 * k, 0.0 + 0.3 * k, 0.28 + 0.3 * k)                      # pile de bacs bleus
    for k in range(2): box_uv(B, M['seau'], 10.7 + 0.45 * k, 52.5, 11.1 + 0.45 * k, 52.9, 0.0, 0.3)
    box_uv(B, M['cab'], 11.4, 51.3, 12.8, 52.3, 0.0, 1.15); box_uv(B, M['inox'], 11.45, 51.25, 12.75, 51.32, 0.3, 1.0); box_uv(B, M['ecran'], 11.6, 51.22, 12.0, 51.25, 0.85, 1.05)  # laveuse de matériel de traite
    box_uv(B, M['galva'], 6.3, 49.8, 7.0, 51.0, 0.0, 2.0); box_uv(B, M['vert'], 6.3, 49.8, 7.0, 51.0, 1.0, 1.02)                         # armoire produits (nettoyage)
    box_uv(B, M['inox'], 13.4, 52.3, 14.6, 53.2, 0.0, 0.85); box_uv(B, M['inox_mat'], 13.7, 52.55, 14.3, 52.95, 0.85, 0.88); cyl(B, M['inox'], P(14.0, 53.1, 0.88), P(14.0, 53.1, 1.2), 0.025, 6)   # lavabo
    cyl(B, M['vert'], P(6.4, 52.0, 1.5), P(6.4, 52.0, 1.7), 0.35, 14); cyl(B, M['vert'], P(6.4, 52.0, 1.6), P(6.4, 52.0, 1.72), 0.12, 10)
    for k in range(4): cyl(B, M['vert'], P(6.34, 52.0, 1.6), P(6.34, 52.0, 1.7), 0.33 - 0.04 * k, 14) if False else None
    box_uv(B, M['sombre'], 9.9, 50.2, 10.9, 50.7, 0.0, 0.012)                                                                              # avaloir
    for k in range(5): box_uv(B, M['galva'], 9.9 + 0.2 * k, 50.2, 9.93 + 0.2 * k, 50.7, 0.012, 0.016)
    # ------------------------------------------------------------------ zone NE (u 41,6-46,5 / v 38,1-43,5) : stockage de paille, cage de parage, bidons et seaux (plus de cubes blancs)
    for (c0, c1) in ((44.4, 45.2), (45.3, 46.1)):
        for j, vv in enumerate((38.5, 39.75, 41.0)):
            nl = 3 if (c0 < 45 and j != 1) else 2 if j != 2 else 1
            for l in range(nl):
                for q_ in (0, 1):
                    FO.balle_carree(BH, M, frng, c0 + 0.4 * q_, vv + 0.02 * l, 0.45 * l, 0.4, 0.9, 0.43, 'v', seed=j * 7 + q_ + l, ficelle='ficelle' if (j + l) % 2 else 'ficelle_b')
                    FO.brins_surface_balle(BH, M, frng, c0 + 0.4 * q_, vv + 0.02 * l, 0.45 * l, 0.4, 0.9, 0.43, 'v', n=180)
    for k in range(10): box_uv(B, M['paille'], rnd2.uniform(43.6, 44.3), rnd2.uniform(38.4, 42.4), 44.0 + rnd2.uniform(0.0, 0.5), 38.45 + rnd2.uniform(0, 4.0) , 0.0, 0.02) if False else None
    cg = (42.0, 39.0, 43.4, 41.8)                                                                                            # cage de parage des onglons (cadre galva + licol + sangle)
    for (uu, vv) in ((cg[0], cg[1]), (cg[2], cg[1]), (cg[0], cg[3]), (cg[2], cg[3])): cyl(B, M['galva'], P(uu, vv, 0), P(uu, vv, 1.7), 0.05, 6)
    for z in (0.5, 1.1, 1.7):
        for (a_, b_) in (((cg[0], cg[1]), (cg[2], cg[1])), ((cg[0], cg[3]), (cg[2], cg[3])), ((cg[0], cg[1]), (cg[0], cg[3])), ((cg[2], cg[1]), (cg[2], cg[3]))): cyl(B, M['galva'], P(a_[0], a_[1], z), P(b_[0], b_[1], z), 0.03, 6)
    box_uv(B, M['bleu'], cg[0] + 0.05, cg[1] + 0.9, cg[2] - 0.05, cg[1] + 1.05, 0.6, 0.65); box_uv(B, M['jaune'], cg[0] - 0.2, cg[3] + 0.15, cg[0] + 0.05, cg[3] + 0.4, 0.0, 0.5)       # sangle de ventre + bac à onglons
    box_uv(B, M['rouge'], 41.7, 42.3, 42.5, 42.9, 0.1, 0.8); cyl(B, M['sombre'], P(42.1, 42.6, 0.8), P(42.1, 42.6, 1.0), 0.03, 6)                  # servante d'outils
    for (uu, vv) in ((43.0, 42.6), (43.6, 42.7)): cyl(B, M['bidon'], P(uu, vv, 0.0), P(uu, vv, 0.9), 0.27, 14); cyl(B, M['sombre'], P(uu, vv, 0.9), P(uu, vv, 0.93), 0.27, 14); cyl(B, M['etiquette'], P(uu, vv, 0.35), P(uu, vv, 0.6), 0.275, 14)   # bidons 200 L étiquetés
    box_uv(B, M['galva'], 44.2, 42.2, 45.8, 43.3, 0.0, 0.14)                                                                 # palette + cartons (produits de soin)
    for (a_, b_, hh) in ((44.3, 42.3, 0.3), (44.95, 42.3, 0.3), (44.3, 42.8, 0.3), (44.95, 42.8, 0.3), (44.6, 42.5, 0.58)):
        box_uv(B, M['carton'], a_, b_, a_ + 0.6, b_ + 0.45, 0.14 + (0.3 if hh > 0.5 else 0), 0.14 + (0.3 if hh > 0.5 else 0) + 0.28 if hh < 0.5 else 0.14 + 0.58); box_uv(B, M['etiquette'], a_ + 0.1, b_ - 0.005, a_ + 0.42, b_, 0.22, 0.34)
    for (uu, vv) in ((41.9, 38.5), (42.35, 38.55)): cyl(B, M['seau'], P(uu, vv, 0), P(uu, vv, 0.3), 0.17, 12); cyl(B, M['jaune'], P(uu, vv, 0.3), P(uu, vv, 0.33), 0.18, 12)
    # ------------------------------------------------------------------ poche de lavage (u 23,6-30 / v 48,8-52,1) : bac à sabots, laveuse haute pression, seaux, porte-bottes
    box_uv(B, M['bac'], 27.2, 49.7, 29.0, 50.3, 0.0, 0.12); box_uv(B, M['bleu_eau'], 27.25, 49.75, 28.95, 50.25, 0.1, 0.115)                    # bac à sabots (désinfectant)
    box_uv(B, M['cab'], 28.9, 51.0, 29.7, 51.8, 0.0, 0.9); box_uv(B, M['rouge'], 28.9, 51.0, 29.7, 51.05, 0.5, 0.75); cyl(B, M['sombre'], P(28.9, 51.4, 0.8), P(27.0, 51.2, 0.05), 0.02, 5)
    for (uu, vv) in ((26.9, 51.5), (27.4, 51.6), (27.15, 51.05)): cyl(B, M['seau'], P(uu, vv, 0), P(uu, vv, 0.3), 0.16, 12)
    for k in range(4): cyl(B, M['galva'], P(25.3 + 0.35 * k, 51.95, 0.9), P(25.3 + 0.35 * k, 51.95, 1.1), 0.02, 5); cyl(B, M['vert'], P(25.3 + 0.35 * k, 51.9, 1.12), P(25.3 + 0.35 * k, 51.9, 1.45), 0.07, 8)     # bottes sur le rack
    # ------------------------------------------------------------------ matière : paille éparpillée, traînées d'humidité brillantes, bord de dalle usé
    for k in range(70):
        uu, vv = rnd2.uniform(BU['F1'][1], BU['F3'][0]), rnd2.uniform(IN['v0'] + 0.5, SA.BARN_V1 - 0.5)
        rnd2.uniform(0.15, 0.5); rnd2.uniform(0.03, 0.08)
        FO.brins(BH, M, None, 9, frng, lambda U, V: 0 * U, uu, vv, uu + 0.5, vv + 0.35, L=(0.10, 0.30), W=(0.010, 0.020), pal='paille', lever=(0.0, 0.02), pose=0.012, sol=0.04)
    def film(cu_, cv_, rx, ry, n=10, z=0.026):
        pts_ = [(cu_ + rx * math.cos(2 * math.pi * k / n) * rnd2.uniform(0.75, 1.1), cv_ + ry * math.sin(2 * math.pi * k / n) * rnd2.uniform(0.75, 1.1)) for k in range(n)]
        plaque(B, M['humide'], pts_, z, 0.004)
    for k in range(9): film(rnd2.uniform(BU['A1'][0] + 0.8, BU['A1'][1] - 0.8), rnd2.uniform(IN['v0'] + 2, SA.BARN_V1 - 2), rnd2.uniform(0.6, 1.0), rnd2.uniform(1.0, 2.6))
    for (cx_, cy_, rx_, ry_) in ((26.5, 47.2, 1.6, 0.9), (24.8, 44.0, 0.9, 1.4), (31.0, 41.3, 1.3, 0.9), (36.0, 41.0, 1.2, 0.8), (22.0, 47.0, 0.8, 1.5), (30.0, 53.7, 1.8, 0.8), (14.0, 49.8, 1.8, 0.9)): film(cx_, cy_, rx_, ry_)
    # ------------------------------------------------------------------ pastilles de repère : plaque d'identification des portes
    # marquage au sol : chevrons blancs dans le sens du flux (couloirs, allées) + biberon de la nurserie
    def chevrons(pts, pas=3.2, col='blanc_sol'):
        for (a_, b_) in zip(pts[:-1], pts[1:]):
            ln = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); dx, dy = (b_[0] - a_[0]) / ln, (b_[1] - a_[1]) / ln; n = max(1, int(ln / pas))
            for k in range(n):
                cx_, cy_ = a_[0] + dx * (k + 0.5) * ln / n, a_[1] + dy * (k + 0.5) * ln / n
                for loc in ([(-0.5, -0.45), (0.0, 0.2), (0.0, 0.5), (-0.5, -0.2)], [(0.0, 0.2), (0.5, -0.45), (0.5, -0.2), (0.0, 0.5)]):
                    plaque(B, M[col], [(cx_ + x_ * (-dy) + y_ * dx, cy_ + x_ * dx + y_ * dy) for (x_, y_) in loc], 0.0185, 0.002)
    chevrons([(27.4, 8.0), (27.4, 35.5)], 4.5); chevrons([(39.4, 8.0), (39.4, 35.5)], 4.5)
    chevrons([(27.4, 38.2), (27.4, 38.9), (33.4, 41.3)], 2.4); chevrons([(39.4, 38.2), (39.4, 38.9), (33.4, 41.3)], 2.4); chevrons([(33.4, 41.6), (33.4, 43.0)], 1.0)
    chevrons([(29.0, 47.2), (24.2, 47.2)], 2.2); chevrons([(22.0, 46.2), (22.0, 38.8)], 3.0); chevrons([(22.0, 49.0), (22.0, 52.0)], 2.0); chevrons([(24.0, 53.7), (44.0, 53.7)], 4.0)
    if X.backend_vaches() not in ('lib', '3d'): cyl(B, M['etiquette'], P(3.0, 46.75, 0.78), P(2.66, 46.75, 0.58), 0.045, 8); cyl(B, M['jaune'], P(2.66, 46.75, 0.58), P(2.58, 46.75, 0.54), 0.02, 6)        # biberon tenu au veau de la case 2
    B.finish(); BH.finish()
    # ------------------------------------------------------------------ vaches + humains
    peupler(X, M, rnd, avec_humains)


def peupler(X, M, rnd, avec_humains):
    """Les vaches passent par X.placer_vache(...) (bibliothèque d'acteurs vaches_v1 quand elle existe) ; poses : mange | rumine | couchee | marche | recule | traite | boit | veau | veau_couche."""
    S = SA.STAB; BU = SA.BU; vc = X.placer_vache
    LIBRES = {('R1', 0, 4): (26.6, 8.7, math.pi), ('R2', 1, 2): (28.4, 17.9, 0.0), ('R3', 2, 2): (38.4, 29.5, math.pi), ('R4', 0, 3): (40.2, 7.5, 0.0)}      # logettes que la vache quitte EN RECULANT
    for l in SA.logettes():
        uc, cap, al = SA.RANGS[l['rang']]; etat = rnd.random(); bi = [k for k, (v0, nb) in enumerate(SA.BLOCS) if v0 <= l['v'] <= v0 + nb * SA.LOG_W][0]; i = int((l['v'] - SA.BLOCS[bi][0]) / SA.LOG_W)
        if (l['rang'], bi, i) in LIBRES or etat < 0.25: continue
        pose = "couchee" if etat < 0.46 else "mange" if etat < 0.84 else "rumine"
        vc(M, rnd, uc, l['v'] + rnd.uniform(-0.08, 0.08), math.pi if cap == math.pi else 0.0, pose)
    for (u, v, th) in LIBRES.values(): vc(M, rnd, u, v, th, 'recule')
    for (al, tr) in zip(SA.ALCOVES, SA.ABREUVOIRS_INT):
        cx = (al[0] + al[2]) / 2; fond_nord = abs(tr[1] - al[1]) < 1e-6
        vc(M, rnd, cx, tr[3] + 0.1 + 1.32 if fond_nord else tr[1] - 0.1 - 1.32, -math.pi / 2 if fond_nord else math.pi / 2, 'boit')
    for (u, v) in ((27.4, 12.5), (27.4, 31.6), (39.4, 17.5), (39.4, 24.0)): vc(M, rnd, u, v, math.pi / 2, 'marche')
    vc(M, rnd, 41.5, 24.9, 0.0, 'marche'); vc(M, rnd, 36.0, 13.3, math.pi, 'marche')
    vc(M, rnd, 29.8, 39.86, 0.38, 'marche')                                                                             # couloirs VIDES : une seule vache, en marche
    C = SA.CARRE; Bh = Builder('tuyaux_traite')
    for k in range(12):
        a = C['entree'] + (k + 0.5) * 2 * math.pi / 16
        vc(M, rnd, C['cu'] + 3.28 * math.cos(a), C['cv'] + 3.28 * math.sin(a), a, 'traite', z0=C['h'], claws=True)
        tuyau_traite(X, Bh, M, C, a)
    Bh.finish()
    vc(M, rnd, 26.6, 47.2, math.pi, 'marche'); vc(M, rnd, 47.9, 24.9, 0.0, 'marche')
    vc(M, rnd, 44.0, 46.0, math.pi, 'couchee'); vc(M, rnd, 44.0, 50.3, math.pi, 'rumine')
    for (u, v, th, pose, z0) in VEAUX_HOOK: vc(M, rnd, u, v, th, pose, z0=z0)
    if not avec_humains: return
    h = X.humain
    h('eleveur', 'tablette', 33.4, 39.25, (0, 1), 0)                                                                  # poste d'ENTRÉE : sur l'îlot entre les deux couloirs (hors passage)
    C0 = (C['cu'], C['cv'])
    h('technicienne', 'machine', C0[0] + 1.15 * math.cos(0.3), C0[1] + 1.15 * math.sin(0.3), (math.cos(0.3), math.sin(0.3)), 0)         # fosse : 2 trayeurs
    h('ouvrier_usine', 'machine', C0[0] + 1.15 * math.cos(2.2), C0[1] + 1.15 * math.sin(2.2), (math.cos(2.2), math.sin(2.2)), 1)
    h('ouvrier_agricole', 'brouette', 21.2, 14.0, (0, 1), 1)                                                         # FOURRAGE : brouette (F1)
    h('ouvrier_agricole', 'travail_penche', 45.5, 21.0, (-1, 0.3), 2, dict(outil='binette'))                         # FOURRAGE : pousse le foin vers le cornadis (F3)
    h('conducteur_camion', 'assis', 33.4, 19.0, (0, -1), 0, None, 0.85)                                              # FOURRAGE : conducteur de la mélangeuse (F2)
    h('ouvrier_agricole', 'travail_penche', 33.4, 16.0, (0, 1), 1, dict(outil='binette'))                            # FOURRAGE : ouvrier à pied EN AVANT de la mélangeuse, ramène le foin
    h('eleveur', 'tuyau', SA.NETTOYEURS[0][0], SA.NETTOYEURS[0][1], (-0.2, -1), 0)                                                                 # NETTOYAGE : jet d'eau en BOUT d'allée A1, hors de l'axe de reculade
    h('ouvrier_agricole', 'travail_penche', SA.NETTOYEURS[1][0], SA.NETTOYEURS[1][1], (0, -1), 2, dict(outil='binette'))                            # NETTOYAGE : racle le bout de l'allée A2 à la main
    h('technicienne', 'tablette', 25.9, 43.2, (0, -1), 0)                                                            # local vétérinaire
    h('technicienne', 'machine', 17.6, 47.0, (0, -1), 1)                                                             # local des tanks : contrôle au coffret
    h('technicienne', 'machine', 4.5, 51.1, (1, 0), 2)                                                               # NURSERIE : prépare le lait à la table (contre le mur est)
    if X.backend_vaches() not in ('lib', '3d'): h('eleveur', 'travail_penche', 3.35, 46.75, (-1, 0), 1)                                                          # NURSERIE : tient le biberon au veau
