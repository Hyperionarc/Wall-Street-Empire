#!/usr/bin/env python3
"""Laiterie « dans l'axe » : INTÉRIEUR en coupe isométrique (mêmes murs et mêmes portes que l'extérieur). Appelé par blender_laiterie_axe.py int."""
import math, random
import blender_laiterie_lib as L
from blender_laiterie_lib import *
import scenes_laiterie_axe as SA


def construire_int(X, M, rnd, avec_humains=True):
    S = SA.STAB; IN = SA.IN; BU = SA.BU; EG = S['egout']; t = 0.3
    B = Builder('int'); XB = X.box_uv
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
        B.extrude(mat or M['fumier'], [(u, -v) for (u, v) in pts], (0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0, 0.012)
    for k in range(34):
        v = rnd.uniform(IN['v0'] + 1.0, SA.BARN_V1 - 1.0); u = rnd.uniform(BU['A2'][0] + 0.5, BU['A2'][1] - 0.5); tache(u, v, rnd.uniform(0.35, 1.0), rnd.uniform(0.5, 1.6))
    for k in range(10):
        v = rnd.uniform(IN['v0'] + 1.0, SA.BARN_V1 - 1.0); u = rnd.uniform(BU['A1'][0] + 0.5, BU['A1'][1] - 0.5); tache(u, v, rnd.uniform(0.2, 0.5), rnd.uniform(0.3, 0.8), M['lisier'], 0.02)     # flaques d'eau de lavage (brillantes)
    for k in range(12): tache(rnd.uniform(IN['u0'] + 4, IN['u1'] - 4), rnd.uniform(SA.CP[1][0] + 0.4, SA.CP[1][1] - 0.4), rnd.uniform(0.4, 1.1), rnd.uniform(0.3, 0.8))
    for k in range(10): tache(rnd.uniform(IN['u0'] + 2, IN['u1'] - 2), rnd.uniform(SA.ALLEE_BOUT[0] + 0.5, SA.ALLEE_BOUT[1] - 0.5), rnd.uniform(0.4, 1.2), rnd.uniform(0.3, 0.8))
    for k in range(5): tache(rnd.uniform(BU['F1'][0] + 0.5, BU['F3'][1] - 0.5), rnd.uniform(IN['v0'] + 2, SA.BARN_V1 - 2), 0.4, 0.5, M['terre'], 0.02)
    # ------------------------------------------------------------------ murs en coupe
    mur = M['mur']; cap = M['beton_clair']
    ouv_nord = [(p[0], p[1], 3.6) for p in SA.PORTES_NORD]
    X.mur_ouvert(B, mur, 'u', S['u0'], S['u1'], S['v0'], S['v0'] + t, EG, ouv_nord)                                  # mur nord, haut, portes fourrage
    for (a, b, h) in ouv_nord: X.cadre_porte(B, M['galva'], 'u', S['v0'] + t / 2, a, b, h, 0.12, 0.17); box_uv(B, M['galva'], a - 0.05, S['v0'] + 0.02, a + 1.0, S['v0'] + 0.1, 0.1, 3.5)   # vantail replié
    box_uv(B, cap, S['u0'], S['v0'] - 0.02, S['u1'], S['v0'] + t + 0.02, EG, EG + 0.05)
    for k in range(9):                                                                                                # fenêtres hautes mur nord
        a = S['u0'] + 1.2 + k * 3.0
        if any(a - 0.3 < o[1] and a + 2.0 + 0.3 > o[0] for o in ouv_nord): continue
        box_uv(B, M['vert'], a - 0.06, S['v0'] + t - 0.02, a + 2.06, S['v0'] + t + 0.05, 3.9, 5.2); box_uv(B, M['verre'], a, S['v0'] + t, a + 2.0, S['v0'] + t + 0.07, 4.0, 5.1)
    X.mur_ouvert(B, mur, 'v', S['v0'], 44.0, S['u0'], S['u0'] + t, EG, [])                                           # mur ouest haut (étable)
    box_uv(B, cap, S['u0'] - 0.02, S['v0'], S['u0'] + t + 0.02, 44.0, EG, EG + 0.05)
    for k in range(5): box_uv(B, M['vert'], S['u0'] + t - 0.02, 6.0 + k * 7.0, S['u0'] + t + 0.05, 9.0 + k * 7.0, 3.9, 5.2); box_uv(B, M['verre'], S['u0'] + t, 6.1 + k * 7.0, S['u0'] + t + 0.07, 8.9 + k * 7.0, 4.0, 5.1)
    # cloison vitrée basse entre la salle du tank et le couloir de retour (v 44..53,5), porte technique à v 50,4..51,8
    for v in (44.0, 53.5): cyl(B, M['galva'], P(S['u0'] + 0.15, v, 0), P(S['u0'] + 0.15, v, 1.3), 0.05, 6)
    box_uv(B, mur, S['u0'], 44.0, S['u0'] + t, 53.5, 0, 0.55)
    B.quad(M['verre'], P(S['u0'] + 0.15, 44.1, 0.55), P(S['u0'] + 0.15, 50.3, 0.55), P(S['u0'] + 0.15, 50.3, 1.3), P(S['u0'] + 0.15, 44.1, 1.3))
    B.quad(M['verre'], P(S['u0'] + 0.15, 51.9, 0.55), P(S['u0'] + 0.15, 53.4, 0.55), P(S['u0'] + 0.15, 53.4, 1.3), P(S['u0'] + 0.15, 51.9, 1.3))
    cyl(B, M['galva'], P(S['u0'] + 0.15, 44.0, 1.3), P(S['u0'] + 0.15, 53.5, 1.3), 0.03, 6)
    for v in (50.3, 51.9): cyl(B, M['galva'], P(S['u0'] + 0.15, v, 0), P(S['u0'] + 0.15, v, 2.1), 0.05, 6)
    cyl(B, M['galva'], P(S['u0'] + 0.15, 50.3, 2.1), P(S['u0'] + 0.15, 51.9, 2.1), 0.05, 6)
    X.mur_ouvert(B, mur, 'v', 53.5, S['v1'], S['u0'], S['u0'] + t, 0.55, [])
    # murs est et sud : BAS (0,55 m), percés des mêmes portes que l'extérieur
    op_est = [(SA.CP[0][0], SA.CP[0][1], 0.0), (SA.PORTE_PADDOCK2[0], SA.PORTE_PADDOCK2[1], 0.0), (SA.PORTE_SE[0], SA.PORTE_SE[1], 0.0)]
    X.mur_ouvert(B, mur, 'v', S['v0'], S['v1'], S['u1'] - t, S['u1'], 0.55, op_est)
    box_uv(B, cap, S['u1'] - t - 0.02, S['v0'], S['u1'] + 0.02, S['v1'], 0.55, 0.59) if False else None
    X.mur_ouvert(B, mur, 'u', S['u0'], S['u1'], S['v1'] - t, S['v1'], 0.55, [(SA.PIGNON_PORTE[0], SA.PIGNON_PORTE[1], 0.0)])
    for (a, b, h) in op_est:
        for v in (a, b): cyl(B, M['galva'], P(S['u1'] - t / 2, v, 0), P(S['u1'] - t / 2, v, 3.4 if (a, b) == SA.CP[0] else 3.0), 0.07, 8)
    for v in SA.PIGNON_PORTE: cyl(B, M['galva'], P(v, S['v1'] - t / 2, 0), P(v, S['v1'] - t / 2, 2.9), 0.07, 8)
    # aile du tank : murs haut ouest et nord, bas sud
    Lw = SA.LAITERIE
    X.mur_ouvert(B, M['mur_blanc'], 'v', Lw['v0'], Lw['v1'], Lw['u0'], Lw['u0'] + t, Lw['egout'], []); X.mur_ouvert(B, M['mur_blanc'], 'u', Lw['u0'], S['u0'], Lw['v0'], Lw['v0'] + t, Lw['egout'], [])
    X.mur_ouvert(B, M['mur_blanc'], 'u', Lw['u0'], S['u0'], Lw['v1'] - t, Lw['v1'], 0.5, [(15.5, 18.5, 0.0)])
    for (a, b) in ((8.6, 11.0), (11.6, 14.0)): box_uv(B, M['vert'], a - 0.06, Lw['v0'] + t - 0.02, b + 0.06, Lw['v0'] + t + 0.05, 1.3, 2.7); box_uv(B, M['verre'], a, Lw['v0'] + t, b, Lw['v0'] + t + 0.07, 1.4, 2.6)
    # carrelage mural blanc bas dans la salle du tank
    box_uv(B, M['beton_clair'], Lw['u0'] + t, Lw['v0'] + t, S['u0'], Lw['v0'] + t + 0.04, 0, 1.6); box_uv(B, M['beton_clair'], Lw['u0'] + t, Lw['v0'] + t, Lw['u0'] + t + 0.04, Lw['v1'] - t, 0, 1.6)
    # ------------------------------------------------------------------ logettes
    pailles = []
    for r, (uc, cap_, al) in SA.RANGS.items():
        a, b = BU[r]; sens = 1.0 if cap_ == math.pi else -1.0                      # sens : direction arrière -> allée (+u si la tête est à l'ouest)
        for bi, (v0, nb) in enumerate(SA.BLOCS):
            for i in range(nb):
                if (r, bi, i) in SA.ABREUV_SLOTS: continue
                va = v0 + i * SA.LOG_W
                box_uv(B, M['paille'], a + 0.04, va + 0.05, b - 0.04, va + SA.LOG_W - 0.05, 0.0, rnd.uniform(0.07, 0.13))
                if rnd.random() < 0.45:                                            # tas de paille remué
                    cu = rnd.uniform(a + 0.5, b - 0.8); cv = va + SA.LOG_W / 2 + rnd.uniform(-0.2, 0.2); box_uv(B, M['paille'], cu, cv - 0.25, cu + rnd.uniform(0.4, 0.8), cv + 0.25, 0.1, 0.2)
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
    foin = random.Random(rnd.random())
    for c, dec in ((SA.CORNADIS[0], -1), (SA.CORNADIS[1], 1), (SA.CORNADIS[2], -1), (SA.CORNADIS[3], 1)):
        for (v0, nb) in SA.BLOCS:
            v = v0
            while v < v0 + nb * SA.LOG_W - 0.3:
                Lh = min(foin.uniform(2.0, 4.0), v0 + nb * SA.LOG_W - v)
                if foin.random() < 0.15: v += Lh; continue                                                                   # trous : le fourrage a déjà été mangé
                col = foin.choice(('foin', 'foin', 'foin_vert', 'ensilage')); h = foin.uniform(0.35, 0.62); w = foin.uniform(0.85, 1.15)
                sg = -dec
                poly = [(0.0, 0.0), (sg * w, 0.0), (sg * w * 0.78, h * 0.55), (sg * w * 0.45, h), (sg * w * 0.15, h * 0.8), (0.0, h * 0.35)]
                B.extrude(M[col], [(c + p_[0], p_[1]) for p_ in poly], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v, v + Lh)
                for k in range(int(Lh / 0.5)):                                                                               # brins / mottes
                    vv = v + foin.uniform(0.1, Lh - 0.1); box_uv(B, M[col], c + sg * foin.uniform(0.7, 1.4), vv, c + sg * foin.uniform(1.4, 1.7), vv + 0.2, 0.0, 0.05)
                v += Lh + foin.uniform(0.3, 0.9)
    # ------------------------------------------------------------------ cloison étable / salle de traite et couloirs
    Hh = 1.35; rp = lambda pts, **kw: X.rail_poly(B, M, pts, Hh, 2, **kw)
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
    rp(L1, pas=2.2); rp(R2, pas=2.2); rp(coupe(R1, 33.4), pas=2.2); rp(coupe(L2, 33.4), pas=2.2)
    G = SA.GOULOT
    rp([(G[0], L1[-1][1]), (G[0], G[3])], pas=1.0); rp([(G[2], R2[-1][1]), (G[2], G[3])], pas=1.0)
    # portillon d'entrée (bleu) : deux montants + barre pivotante ouverte
    for u in (G[0], G[2]): cyl(B, M['bleu'], P(u, SA.PORTILLON_V, 0), P(u, SA.PORTILLON_V, 1.6), 0.07, 8)
    cyl(B, M['bleu'], P(G[0], SA.PORTILLON_V, 1.45), P(G[0] - 0.9, SA.PORTILLON_V - 0.6, 1.45), 0.035, 6); cyl(B, M['bleu'], P(G[0], SA.PORTILLON_V, 0.85), P(G[0] - 0.9, SA.PORTILLON_V - 0.6, 0.85), 0.035, 6)
    cyl(B, M['bleu'], P(G[0] - 0.9, SA.PORTILLON_V - 0.6, 0.85), P(G[0] - 0.9, SA.PORTILLON_V - 0.6, 1.45), 0.03, 6)
    # couloir ouest : bord est, tri, sortie du carrousel
    CO = SA.COUL_OUEST; EL = SA.EXIT_LANE
    rp([(CO[2], SA.BARN_V1), (CO[2], EL[1])], pas=2.4); rp([(CO[2], EL[3]), (CO[2], SA.COUL_SUD[1])], pas=2.4)
    rp([(EL[0], EL[1]), (EL[2] - 1.0, EL[1])], pas=2.4); rp([(EL[0], EL[3]), (EL[2] - 1.0, EL[3])], pas=2.4)
    rp([(CO[2], SA.COUL_SUD[1]), (SA.IN['u1'], SA.COUL_SUD[1])][:1] + [(38.4, SA.COUL_SUD[1])], pas=2.4); rp([(41.6, SA.COUL_SUD[1]), (46.5, SA.COUL_SUD[1])], pas=2.4)
    # porte de tri (bleue) en travers du bras nord du couloir ouest, battant ouvert vers le sud
    gv = SA.GATE_TRI_V
    for u in (CO[0], CO[2]): cyl(B, M['bleu'], P(u, gv, 0), P(u, gv, 1.6), 0.07, 8)
    cyl(B, M['bleu'], P(CO[0], gv, 1.45), P(CO[0] + 1.6, gv + 1.6, 1.45), 0.035, 6); cyl(B, M['bleu'], P(CO[0], gv, 0.85), P(CO[0] + 1.6, gv + 1.6, 0.85), 0.035, 6); cyl(B, M['bleu'], P(CO[0] + 1.6, gv + 1.6, 0.85), P(CO[0] + 1.6, gv + 1.6, 1.45), 0.03, 6)
    # zone matériel (nord-est) et couloir de soins + boxes
    rp([(41.6, SA.BARN_V1), (41.6, 43.6)], pas=2.4); rp([(38.4, 43.6), (41.6, 43.6)], pas=2.4); rp([(38.4, 43.6), (38.4, SA.COUL_SUD[1])], pas=2.4) if False else None
    for r in SA.SOINS:
        rp([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]), (r[0], r[1] + 0.0)], pas=2.4, mat_r=M['galva'])
        box_uv(B, M['paille'], r[0] + 0.1, r[1] + 0.1, r[2] - 0.1, r[3] - 0.1, 0.0, 0.1)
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
    # zone matériel nord-est : big-bags, palettes
    for (u, v, c) in ((42.4, 39.4, 'cab'), (43.9, 39.4, 'cab'), (45.2, 39.4, 'cab'), (42.5, 41.5, 'cab')):
        box_uv(B, M['bois'] if 'bois' in M else M['galva'], u - 0.55, v - 0.55, u + 0.55, v + 0.55, 0.0, 0.14); B.box(M['cab'], u - 0.5, u + 0.5, -v - 0.5, -v + 0.5, 0.14, 1.2); B.box(M['hutte'], u - 0.42, u + 0.42, -v - 0.42, -v + 0.42, 1.2, 1.26)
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
    for ut in SA.TANKS:
        v0, v1 = SA.TANK_V0, SA.TANK_V0 + SA.TANK_L; zc = 1.25; r = SA.TANK_R
        n = 28; vs = []; fs = []
        for (v, rr) in ((v0, 1.0), (v1, 1.0)):
            for i in range(n): an = 2 * math.pi * i / n; vs.append((ut + r * math.cos(an), -v, zc + r * math.sin(an)))
        for i in range(n): j = (i + 1) % n; fs.append((i, j, n + j, n + i))
        B.add(M['inox'], vs, fs, True)
        for k, ve in enumerate((v0, v1)):
            B.lathe(M['inox_mat'], 0, 0, [(0.0, 0.12), (r * 0.62, 0.09), (r * 0.9, 0.04), (r, 0.0)], n, True, xf=Matrix.Translation((ut, -ve, zc)) @ Matrix.Rotation(math.pi / 2 * (-1 if k == 0 else 1), 4, 'X'), closed=False)
        for v in (v0 + 0.6, v1 - 0.6): box_uv(B, M['galva'], ut - 0.12, v - 0.1, ut + 0.12, v + 0.1, 0.0, zc - r + 0.05); box_uv(B, M['galva'], ut - 0.55, v - 0.1, ut + 0.55, v + 0.1, 0.0, 0.1)
        cyl(B, M['galva'], P(ut, v1 + 0.01, zc + r * 0.5), P(ut, v1 + 0.3, zc + r * 0.5), 0.1, 10); cyl(B, M['inox'], P(ut, v0 + 1.3, zc + r), P(ut, v0 + 1.3, zc + r + 0.14), 0.22, 14)     # trou d'homme
        box_uv(B, M['cab'], ut + 0.3, v1 + 0.02, ut + 0.55, v1 + 0.06, zc - 0.3, zc + 0.3); box_uv(B, M['ecran'], ut + 0.33, v1 + 0.06, ut + 0.52, v1 + 0.08, zc - 0.1, zc + 0.15)
    for ((cu_, cv_, w, d), h) in zip(SA.CAB_TECH, (1.6, 1.1)): box_uv(B, M['galva'], cu_ - w / 2, cv_ - d / 2, cu_ + w / 2, cv_ + d / 2, 0.0, h); box_uv(B, M['inox'], cu_ - w / 2 + 0.05, cv_ - d / 2 - 0.04, cu_ + w / 2 - 0.05, cv_ - d / 2 + 0.01, 0.3, h - 0.2)
    # conduite de lait : carrousel -> tank, en hauteur au-dessus du couloir ouest (2,5 m de passage libre)
    zp = 2.7; pts = [(cu - 1.6, cv + 3.5, hp + 1.9), (cu - 4.6, 50.0, zp), (20.4, 50.0, zp), (14.0, 50.0, zp), (SA.TANKS[1] + 0.9, 50.0, zp), (SA.TANKS[1] + 0.9, 48.6, 2.0), (SA.TANKS[1] + 0.9, 48.6, 1.55)]
    for (a, b) in zip(pts[:-1], pts[1:]): cyl(B, M['inox'], P(*a), P(*b), 0.055, 8)
    for u in (22.0, 26.0, 30.0): cyl(B, M['galva'], P(u, 50.0, 0), P(u, 50.0, zp), 0.04, 6) if False else None
    # ------------------------------------------------------------------ pastilles de repère : plaque d'identification des portes
    B.finish()
    # ------------------------------------------------------------------ vaches + humains
    peupler(X, M, rnd, avec_humains)


def peupler(X, M, rnd, avec_humains):
    S = SA.STAB; BU = SA.BU; vc = X.vache_obj
    # logettes : debout/basse = la vache mange au cornadis ; couchee ; vide.  Pas deux vides de suite plus d'une fois, jamais de vache hors logette.
    cnt = 0
    for l in SA.logettes():
        uc, cap, al = SA.RANGS[l['rang']]; etat = rnd.random()
        if etat < 0.42: continue
        pose = "couchee" if etat < 0.70 else "basse" if etat < 0.92 else "debout"
        th = math.pi if cap == math.pi else 0.0
        vc(M, rnd, uc + (0.0), l['v'] + rnd.uniform(-0.08, 0.08), th, pose); cnt += 1
    # abreuvoirs : une vache boit dans chaque alcôve (tête vers l'auge)
    for (al, tr) in zip(SA.ALCOVES, SA.ABREUVOIRS_INT):
        cx = (al[0] + al[2]) / 2; fond_nord = abs(tr[1] - al[1]) < 1e-6
        if fond_nord: vc(M, rnd, cx, tr[3] + 0.1 + 1.32, -math.pi / 2, 'basse')
        else: vc(M, rnd, cx, tr[1] - 0.1 - 1.32, math.pi / 2, 'basse')
    # allées A1 / A2 : vaches qui descendent vers l'allée de bout (reculées de leur logette), bien espacées
    for (u, v, th) in ((27.4, 9.0, math.pi / 2), (27.4, 21.0, math.pi / 2), (27.4, 31.6, math.pi / 2), (39.4, 17.5, math.pi / 2), (39.4, 29.0, math.pi / 2)): vc(M, rnd, u, v, th, 'marche')
    # passages : une vache qui traverse vers la porte du passage 2, une qui revient
    vc(M, rnd, 41.5, 24.9, 0.0, 'marche'); vc(M, rnd, 36.0, 13.3, math.pi, 'marche')
    # allée de bout : deux vaches en route vers les couloirs d'entrée
    vc(M, rnd, 29.0, 36.4, 0.2, 'marche'); vc(M, rnd, 39.4, 36.3, math.pi / 2, 'marche')
    # couloirs d'entrée : file naturelle, tête vers le portillon, 3,0 m entre les vaches ; une vache au goulot
    vc(M, rnd, 29.6, 39.6, 0.38, 'marche'); vc(M, rnd, 39.4, 39.2, math.pi / 2 + 0.4, 'marche'); vc(M, rnd, 36.1, 40.5, math.pi - 0.38, 'marche'); vc(M, rnd, 33.4, 42.2, math.pi / 2, 'debout')
    # carrousel : 12 postes occupés (de l'entrée à la sortie), 4 vides ; faisceau de traite sur chaque vache ; vache toujours dans son poste
    C = SA.CARRE
    for k in range(12):
        a = C['entree'] + (k + 0.5) * 2 * math.pi / 16
        vc(M, rnd, C['cu'] + 3.28 * math.cos(a), C['cv'] + 3.28 * math.sin(a), a, 'debout', z0=C['h'], claws=True)
    # sortie et couloirs de retour
    vc(M, rnd, 26.6, 47.2, math.pi, 'marche'); vc(M, rnd, 22.0, 41.2, -math.pi / 2, 'marche'); vc(M, rnd, 22.0, 50.6, math.pi / 2, 'marche')
    vc(M, rnd, 30.5, 53.7, 0.0, 'marche'); vc(M, rnd, 41.2, 53.7, 0.0, 'marche'); vc(M, rnd, 48.4, 50.2, -math.pi / 2, 'marche')
    vc(M, rnd, 47.9, 24.9, 0.0, 'marche')
    # boxes de soins : une vache couchée, une debout
    vc(M, rnd, 44.0, 46.0, math.pi, 'couchee'); vc(M, rnd, 44.0, 50.3, math.pi, 'debout')
    if not avec_humains: return
    h = X.humain
    h('eleveur', 'tablette', 35.3, 41.2, (-0.9, 0.9), 0)                              # poste d'ENTRÉE : au portillon, gère la file
    h('eleveur', 'tablette', 21.4, 43.2, (0.3, 1.0), 1) if False else h('conducteur_camion', 'tablette', 21.4, 43.0, (0.3, 1.0), 0)   # poste de SORTIE : à la porte de tri
    C0 = (C['cu'], C['cv'])
    h('technicienne', 'machine', C0[0] + 1.15 * math.cos(0.3), C0[1] + 1.15 * math.sin(0.3), (math.cos(0.3), math.sin(0.3)), 0)         # fosse : 2 trayeurs
    h('ouvrier_usine', 'machine', C0[0] + 1.15 * math.cos(2.2), C0[1] + 1.15 * math.sin(2.2), (math.cos(2.2), math.sin(2.2)), 1)
    h('ouvrier_agricole', 'brouette', 21.7, 14.0, (0, 1), 1)                                                                          # distribue le fourrage (F1)
    h('ouvrier_agricole', 'travail_penche', 39.4, 33.4, (0, 1), 2, dict(outil='binette'))                                              # racle l'allée A2
    h('technicienne', 'tablette', 25.9, 43.2, (0, -1), 0)                                                                              # local vétérinaire
    h('technicienne', 'machine', 15.8, 48.4, (1, 0), 2)                                                                                # salle du tank : contrôle les cuves
