#!/usr/bin/env python3
"""LAITERIE v7 (tour 4) : NOUVEAU PLAN, large et circulable. Source unique : extérieur, intérieur, circulation, contrôles.
Retour de Rémy : pas de couloir étable -> traite, vaches dos au mur qui ne sortent pas, bâtiments étroits, intérieur plus petit que l'extérieur.
Plan 60 x 60 m. u -> bas-droite, v -> bas-gauche. Étable 25,8 x 42 m, 4 rangs de logettes (104), 3 allées d'alimentation, 2 allées de raclage, 2 passages transversaux, 1 allée de bout.
Bloc de traite à l'ouest (aire d'attente, carrousel, couloir de retour avec porte de tri). Paddock + couloir clôturé + portail sur le pignon visible (sud).
BOUCLE : logette (la vache RECULE dans l'allée de raclage) -> allée -> allée de bout -> ouverture ouest -> aire d'attente -> entrée unique -> carrousel -> sortie
-> couloir de retour (porte de tri) -> ouverture ouest 2 -> passage transversal -> allée d'alimentation -> cornadis / logette.
    /root/imggen/venv/bin/python scenes_laiterie7.py"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie3 as S3
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
from dossiers_fermes import HERBE

CLE = S3.CLE; BETON = S3.BETON; GRAVIER = S3.GRAVIER; INOX = S3.INOX; BLANC = S3.BLANC; MUR = S3.MUR; TOIT = S3.TOIT; ASPHALTE = S3.ASPHALTE
GALVA = (176, 182, 188)

STAB = dict(u0=31.0, u1=56.8, v0=3.0, v1=45.0, egout=5.4, faite=8.8, mur=MUR, toit=TOIT)
BANDES = [('F1', 31.3, 33.8), ('R1', 33.8, 36.3), ('A1', 36.3, 39.5), ('R2', 39.5, 42.0), ('F2', 42.0, 45.8), ('R3', 45.8, 48.3), ('A2', 48.3, 51.5), ('R4', 51.5, 54.0), ('F3', 54.0, 56.5)]
BU = {n: (a, b) for n, a, b in BANDES}
CORNADIS = (33.8, 42.0, 45.8, 54.0)
BLOCS = [(3.5, 11), (20.1, 8), (33.1, 7)]            # (v0, nombre de logettes)
LOG_W = 1.2
CP = [(16.7, 20.1), (29.7, 33.1)]
ALLEE_BOUT = (41.5, 44.7)
RANGS = {'R1': (35.05, math.pi, 'A1'), 'R2': (40.75, 0.0, 'A1'), 'R3': (47.05, math.pi, 'A2'), 'R4': (52.75, 0.0, 'A2')}
BLOC_TRAITE = dict(u0=8.0, u1=31.0, v0=29.0, v1=45.0, egout=4.8, faite=7.6, mur=MUR, toit=TOIT)
LAITERIE = dict(u0=1.0, u1=8.0, v0=33.0, v1=45.0, egout=3.6, faite=4.6, mur=BLANC, toit=(150, 154, 156))
CARRE = dict(cu=14.5, cv=38.5, R=5.2, r_in=2.4, nb=16, h=0.5, r_cow=3.9, entree=0.0, sortie=-math.radians(40))
HOLD = (21.0, 33.6, 31.0, 44.7)
ENTREE_LANE = (19.7, 37.85, 21.0, 39.15)
RETOUR = (10.0, 29.6, 31.0, 32.8)
GATE_TRI = 28.6
TANKS = (2.9, 5.7)
LANE_SUD = (42.4, 45.0, 45.6, 48.0)                   # couloir clôturé du pignon (F2) vers le paddock : u0, v0, u1, v1
PADDOCK = (33.0, 48.0, 58.5, 54.6)
PORTAIL = (42.4, 45.6, 48.0)                          # portail dans la clôture du paddock : u0, u1, v

D = dict(
    nom='fcattle7', emprise=(6, 6), stab=STAB, traite=BLOC_TRAITE, laiterie=LAITERIE,
    port_lait=(3.4, 45.0, 1.1),
    aire_collecte=[(0.0, 45.0), (15.5, 45.0), (15.5, 55.5), (0.0, 55.5)],
    route=[(0.0, 56.0), (60.0, 56.0), (60.0, 60.0), (0.0, 60.0)],
    silos=dict(n=3, u0=0.6, larg=5.4, mur=0.3, v0=1.0, v1=13.5, h_mur=2.4, h_ens=3.0),
    tracteur=('tracteur', 20.8, 17.6, 'u', 1.0), remorque=('remorque_balles', 15.7, 17.6, 'u', 1.0),
    camion=('camion_citerne', 7.4, 47.9, 'u', 1.0),
    hangar=dict(u0=1.0, u1=13.0, v0=22.0, v1=27.5, egout=4.0, faite=5.4, mur=MUR, toit=(120, 126, 128)),
    niches=dict(u0=17.5, v=51.6, n=6, pas=1.6),
    fosse=dict(u0=19.0, u1=29.0, v0=3.0, v1=9.0),
    parc=[(PADDOCK[0], PADDOCK[1]), (PADDOCK[2], PADDOCK[1]), (PADDOCK[2], PADDOCK[3]), (PADDOCK[0], PADDOCK[3])],
    aire_attente=[(HOLD[0], HOLD[1]), (HOLD[2], HOLD[1]), (HOLD[2], HOLD[3]), (HOLD[0], HOLD[3])],
    abreuvoirs=[(38.0, 51.5, 0.0), (52.0, 51.5, 0.0)], rateliers=[(35.5, 50.0), (56.0, 50.5)],
    E_vache=1.42, E_ouvrier=1.0,
)


# ------------------------------------------------------------------ logettes, circulation
def logettes():
    out = []
    for r, (uc, cap, al) in RANGS.items():
        for b, (v0, nb) in enumerate(BLOCS):
            for i in range(nb): out.append(dict(rang=r, bloc=b, i=i, u=uc, v=v0 + LOG_W * (i + 0.5), cap=cap, allee=al))
    return out


PAS = 0.25


def grille():
    nu, nv = int(60 / PAS), int(58 / PAS); G = np.zeros((nv, nu), bool)
    def rect(u0, v0, u1, v1, val=True): G[int(v0 / PAS):int(math.ceil(v1 / PAS)), int(u0 / PAS):int(math.ceil(u1 / PAS))] = val
    for n in ('F1', 'A1', 'F2', 'A2', 'F3'): rect(BU[n][0], 3.3, BU[n][1], 44.7)
    for (a, b) in CP: rect(31.3, a, 56.5, b)
    rect(31.3, ALLEE_BOUT[0], 56.5, ALLEE_BOUT[1])
    for r in RANGS:
        a, b = BU[r]
        for (v0, nb) in BLOCS: rect(a, v0, b, v0 + nb * LOG_W)
    for c in CORNADIS:
        for (v0, nb) in BLOCS: rect(c - 0.06, v0, c + 0.06, v0 + nb * LOG_W, False)
    rect(30.7, ALLEE_BOUT[0], 31.4, ALLEE_BOUT[1]); rect(30.7, CP[1][0], 31.4, CP[1][1])      # ouvertures du mur ouest
    rect(*HOLD); rect(ENTREE_LANE[0] - 0.3, ENTREE_LANE[1], ENTREE_LANE[2] + 0.05, ENTREE_LANE[3]); rect(*RETOUR)
    cu, cv, R, ri = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['r_in']
    for k in range(nv):
        for l in range(nu):
            u, v = (l + 0.5) * PAS, (k + 0.5) * PAS
            if ri + 0.5 < math.hypot(u - cu, v - cv) < R - 0.2: G[k, l] = True
    a = CARRE['sortie']; pu, pv = cu + (R - 0.3) * math.cos(a), cv + (R - 0.3) * math.sin(a)
    rect(pu - 1.2, RETOUR[3] - 0.1, pu + 1.6, pv + 0.5)
    # pignon sud : F2 -> portail -> couloir clôturé -> paddock (cheminement extérieur)
    rect(BU['F2'][0], 44.7, BU['F2'][1], 45.2); rect(LANE_SUD[0], 45.0, LANE_SUD[2], PADDOCK[1] + 0.2); rect(*PADDOCK)
    return G


def chemin(G, depart, arrivee):
    from collections import deque
    nv, nu = G.shape; s = (int(depart[1] / PAS), int(depart[0] / PAS)); t = (int(arrivee[1] / PAS), int(arrivee[0] / PAS))
    if not (G[s] and G[t]): return None
    prev = {s: None}; q = deque([s])
    while q:
        c = q.popleft()
        if c == t: break
        for dv in (-1, 0, 1):
            for du in (-1, 0, 1):
                if not (dv or du): continue
                n = (c[0] + dv, c[1] + du)
                if 0 <= n[0] < nv and 0 <= n[1] < nu and G[n] and n not in prev: prev[n] = c; q.append(n)
    if t not in prev: return None
    p = []; c = t
    while c: p.append(((c[1] + 0.5) * PAS, (c[0] + 0.5) * PAS)); c = prev[c]
    return p[::-1]


def point_arriere(L):
    uc, cap, al = RANGS[L['rang']]; sens = 1.0 if cap == math.pi else -1.0
    return (L['u'] + sens * 1.35, L['v'])


def point_entree_carrousel(): return (CARRE['cu'] + (CARRE['R'] - 0.8), CARRE['cv'])


def point_sortie_carrousel():
    a = CARRE['sortie']; return (CARRE['cu'] + (CARRE['R'] - 0.8) * math.cos(a), CARRE['cv'] + (CARRE['R'] - 0.8) * math.sin(a))


def verifier_circulation():
    """(ok, nb, echecs, chemins). Pour CHAQUE logette : sortie par l'arrière -> aire d'attente -> entrée du carrousel ; sortie du carrousel -> couloir de retour -> logette ; + paddock accessible."""
    G = grille(); L = logettes(); echecs = []; ch = {}
    c0 = chemin(G, (HOLD[0] + 0.5, 38.5), point_entree_carrousel())
    cc = chemin(G, point_entree_carrousel(), point_sortie_carrousel())
    if c0 is None: echecs.append(('attente', 0, 'entree carrousel impossible'))
    if cc is None: echecs.append(('carrousel', 0, 'sortie impossible'))
    for l in L:
        p0 = point_arriere(l)
        if not G[int(p0[1] / PAS), int(p0[0] / PAS)]: echecs.append((l['rang'], l['i'], 'arriere bloque')); continue
        c1 = chemin(G, p0, (HOLD[0] + 0.5, 38.5)); c2 = chemin(G, point_sortie_carrousel(), p0)
        if c1 is None: echecs.append((l['rang'], l['bloc'], l['i'], 'aller'))
        elif c2 is None: echecs.append((l['rang'], l['bloc'], l['i'], 'retour'))
        else: ch[(l['rang'], l['bloc'], l['i'])] = (c1, c2)
    p = chemin(G, (PADDOCK[0] + 1, PADDOCK[1] + 1), point_arriere(L[0]))
    if p is None: echecs.append(('paddock', 0, 'inaccessible'))
    return len(echecs) == 0, len(L), echecs, ch


# ------------------------------------------------------------------ caméras
def _camera_ext():
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    return Cam(w, h, wc, W_, H_, marge_bas=24)


U0, V0, U1, V1 = 0.0, 3.0, 58.0, 46.0


def cam_int(Wc=1440, Hc=720):
    import contrat as K
    Lu, Lv = U1 - U0, V1 - V0; kx = (Wc - 80) / (Lu + Lv); wc = 2 * K.CASE_M * kx
    c = Cam(1, 1, wc, Wc, Hc); ky = kx / 2
    ox0 = Wc / 2 + (Lv - Lu) * kx / 2; oy0 = Hc - 150 - (Lu + Lv) * ky
    c.ox = ox0 - (U0 - V0) * kx; c.oy = oy0 - (U0 + V0) * ky
    return c


# ------------------------------------------------------------------ extérieur
def _cloture(s, pts, h=1.3, col=(120, 100, 80), pas=4.0):
    for a_, b_ in zip(pts[:-1], pts[1:]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / pas))
        for k in range(n_): s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=h, col=col)


def exterieur_laiterie7():
    cam = _camera_ext(); s = Scene3(cam, fond=CLE, sol=HERBE); meta = dict(vehicules=[], zones={})
    S, T_, L_ = D['stab'], D['traite'], D['laiterie']
    ro = D['route']; s.plat(ro[0][0], ro[0][1], ro[2][0], ro[2][1], ASPHALTE)
    for k in range(10): s.plat(1.5 + 6 * k, 57.9, 4.5 + 6 * k, 58.2, (226, 222, 200))
    ac = D['aire_collecte']; s.plat(ac[0][0], ac[0][1], ac[2][0], ac[2][1], BETON)
    s.plat(0.8, 14.0, 31.0, 21.0, GRAVIER); s.plat(15.5, 45.0, 31.0, 56.0, GRAVIER); s.plat(31.0, 45.0, 60.0, 48.0, GRAVIER); s.plat(18.0, 0.5, 31.0, 14.0, GRAVIER)
    s.plat(8.0, 45.0, 31.0, 47.0, BETON)
    P = D['parc']; s.plat(PADDOCK[0], PADDOCK[1], PADDOCK[2], PADDOCK[3], (150, 134, 96))                                     # paddock en terre battue (herbe rare)
    s.plat(LANE_SUD[0], LANE_SUD[1], LANE_SUD[2], PADDOCK[1] + 0.1, (150, 150, 146))                                           # couloir : béton rainuré
    _cloture(s, [(PADDOCK[0], PADDOCK[1]), (PORTAIL[0] - 0.0, PADDOCK[1])]); _cloture(s, [(PORTAIL[1], PADDOCK[1]), (PADDOCK[2], PADDOCK[1])])
    _cloture(s, [(PADDOCK[0], PADDOCK[1]), (PADDOCK[0], PADDOCK[3]), (PADDOCK[2], PADDOCK[3]), (PADDOCK[2], PADDOCK[1])])
    _cloture(s, [(LANE_SUD[0], 45.0), (LANE_SUD[0], PADDOCK[1])], h=1.4, col=GALVA, pas=2.5); _cloture(s, [(LANE_SUD[2], 45.0), (LANE_SUD[2], PADDOCK[1])], h=1.4, col=GALVA, pas=2.5)
    # portail à deux battants (ouvert en grand, vert) au bout du couloir
    s.ecyl((PORTAIL[0], PORTAIL[2], 0), (PORTAIL[0], PORTAIL[2], 1.6), 0.07, (60, 120, 84), prof=PORTAIL[0] + PORTAIL[2] + 1); s.ecyl((PORTAIL[1], PORTAIL[2], 0), (PORTAIL[1], PORTAIL[2], 1.6), 0.07, (60, 120, 84), prof=PORTAIL[1] + PORTAIL[2] + 1)
    s.tube((PORTAIL[0], PORTAIL[2], 1.55), (PORTAIL[0] - 1.7, PORTAIL[2] + 1.3, 1.55), 4, (60, 120, 84), prof=PORTAIL[0] + PORTAIL[2] + 2); s.tube((PORTAIL[0], PORTAIL[2], 0.7), (PORTAIL[0] - 1.7, PORTAIL[2] + 1.3, 0.7), 4, (60, 120, 84), prof=PORTAIL[0] + PORTAIL[2] + 2)
    occ = []
    for (au, av, th) in D['abreuvoirs']:
        s.obox(au, av, 0.0, 3.6, 0.9, 0.62, th, (150, 152, 154), toit=(70, 130, 190), prof=au + av + 0.8)
        occ.append(('abreuvoir', [(au - 1.9, av - 0.6), (au + 1.9, av + 0.6)], 0.9))
    for (fu, fv) in D['rateliers']:
        s.ecyl((fu, fv, 0.0), (fu, fv, 1.2), 0.78, (200, 170, 92), prof=fu + fv + 0.2, capcol=(214, 184, 106))
        for k in range(8):
            a_ = k * math.pi / 4; s.ecyl((fu + 1.15 * math.cos(a_), fv + 1.15 * math.sin(a_), 0), (fu + 1.15 * math.cos(a_), fv + 1.15 * math.sin(a_), 1.35), 0.04, (170, 174, 178), prof=fu + fv + 0.4 + 0.3 * math.sin(a_))
        s.ecyl((fu, fv, 1.3), (fu, fv, 1.35), 1.18, (170, 174, 178), prof=fu + fv + 0.9, capcol=(190, 194, 198))
        occ.append(('ratelier', [(fu - 1.3, fv - 1.3), (fu + 1.3, fv + 1.3)], 1.4))
    sc_ = D['silos']; sl = []
    for i in range(sc_['n']):
        u0 = sc_['u0'] + i * (sc_['larg'] + sc_['mur']); u1 = u0 + sc_['larg']
        s.boite(u0 + 0.35, sc_['v0'], u1 - 0.35, sc_['v1'], 0.0, sc_['h_ens'], (176, 164, 78), toit=(46, 74, 50))
        s.boite(u0, sc_['v0'], u0 + 0.35, sc_['v1'], 0.0, sc_['h_mur'], (184, 182, 176)); s.boite(u1 - 0.35, sc_['v0'], u1, sc_['v1'], 0.0, sc_['h_mur'], (184, 182, 176))
        s.boite(u0, sc_['v0'] - 0.35, u1, sc_['v0'], 0.0, sc_['h_mur'], (184, 182, 176))
        for uc_ in (u0 + 1.3, (u0 + u1) / 2, u1 - 1.3):
            for k_ in range(9): s.ecyl((uc_, sc_['v0'] + 0.9 + 1.3 * k_, sc_['h_ens']), (uc_, sc_['v0'] + 0.9 + 1.3 * k_, sc_['h_ens'] + 0.2), 0.3, (22, 22, 24), prof=uc_ + sc_['v0'] + 0.9 + 1.3 * k_ + 0.5)
        sl.append((u0, u1)); occ.append(('silo_couloir', [(u0, sc_['v0'] - 0.35), (u1, sc_['v1'])], sc_['h_ens']))
    meta['silos'] = sl
    # bâtiments
    s.batiment(S['u0'], S['v0'], S['u1'], S['v1'], S['egout'], S['faite'], S['mur'], S['toit'], axe='v')
    dep = (S['u0'] + S['u1'] + S['v0'] + S['v1']) / 2 + 0.01; vm = (S['u0'] + S['u1']) / 2
    for (a, b, h) in ((32.0, 35.0, 3.0), (BU['F2'][0] + 0.2, BU['F2'][1] - 0.2, 4.2), (53.5, 56.2, 3.0)):
        s.quad([(a, S['v1'] + 0.02, 0), (b, S['v1'] + 0.02, 0), (b, S['v1'] + 0.02, h), (a, S['v1'] + 0.02, h)], (62, 58, 54), dep + 5)
    for k in range(7):
        v_a = S['v0'] + 1.5 + k * 5.8
        s.quad([(S['u1'] + 0.02, v_a, 2.6), (S['u1'] + 0.02, v_a + 4.6, 2.6), (S['u1'] + 0.02, v_a + 4.6, 4.4), (S['u1'] + 0.02, v_a, 4.4)], (96, 112, 122), dep + 5)
    for k in range(8): s.obox(vm, S['v0'] + 3 + k * 5.0, S['faite'], 0.7, 1.8, 0.55, 0, (160, 164, 166), toit=(176, 180, 182), prof=1.0)
    T2 = D['traite']
    s.batiment(T2['u0'], T2['v0'], T2['u1'], T2['v1'], T2['egout'], T2['faite'], T2['mur'], T2['toit'], axe='u')
    dt = (T2['u0'] + T2['u1'] + T2['v0'] + T2['v1']) / 2 + 0.01
    s.quad([(24.0, T2['v1'] + 0.02, 0), (28.0, T2['v1'] + 0.02, 0), (28.0, T2['v1'] + 0.02, 3.0), (24.0, T2['v1'] + 0.02, 3.0)], (62, 58, 54), dt + 5)
    s.quad([(10.0, T2['v1'] + 0.02, 1.9), (22.0, T2['v1'] + 0.02, 1.9), (22.0, T2['v1'] + 0.02, 3.3), (10.0, T2['v1'] + 0.02, 3.3)], (96, 112, 122), dt + 5)
    s.batiment(L_['u0'], L_['v0'], L_['u1'], L_['v1'], L_['egout'], L_['faite'], L_['mur'], L_['toit'], axe='u')
    dl = (L_['u0'] + L_['u1'] + L_['v0'] + L_['v1']) / 2 + 0.01
    s.quad([(2.0, L_['v1'] + 0.02, 0), (4.4, L_['v1'] + 0.02, 0), (4.4, L_['v1'] + 0.02, 2.3), (2.0, L_['v1'] + 0.02, 2.3)], (150, 154, 158), dl + 5)
    pu, pv, pz = D['port_lait']
    s.ecyl((pu, pv, pz), (pu, pv + 0.9, pz), 0.12, INOX, prof=pu + pv + 3); s.obox(pu, pv + 0.1, pz - 0.25, 0.5, 0.2, 0.5, 0, (170, 174, 178), toit=INOX, prof=pu + pv + 2.5)
    s.ecyl((5.0, 40.0, L_['faite']), (5.0, 40.0, L_['faite'] + 1.4), 0.15, INOX, prof=5 + 40 + 2)
    H = D['hangar']; s.batiment(H['u0'], H['v0'], H['u1'], H['v1'], H['egout'], H['faite'], H['mur'], H['toit'], axe='u')
    s.quad([(4.0, H['v1'] + 0.02, 0), (10.0, H['v1'] + 0.02, 0), (10.0, H['v1'] + 0.02, 3.7), (4.0, H['v1'] + 0.02, 3.7)], (62, 58, 54), (H['u0'] + H['u1'] + H['v0'] + H['v1']) / 2 + 5)
    N = D['niches']
    for k in range(N['n']):
        u = N['u0'] + k * N['pas'] + 0.8
        s.obox(u, N['v'], 0, 1.3, 1.8, 1.15, 0, (240, 240, 236), toit=(250, 250, 246), prof=u + N['v'])
        s.quad([(u - 0.35, N['v'] + 0.92, 0), (u + 0.35, N['v'] + 0.92, 0), (u + 0.35, N['v'] + 0.92, 0.75), (u - 0.35, N['v'] + 0.92, 0.75)], (40, 40, 40), u + N['v'] + 1.5)
    occ.append(('niches', [(N['u0'], N['v'] - 0.9), (N['u0'] + N['n'] * N['pas'] + 0.2, N['v'] + 0.9)], 1.2))
    F = D['fosse']
    s.plat(F['u0'] - 1.0, F['v0'] - 1.0, F['u1'] + 1.0, F['v1'] + 1.0, (118, 124, 78)); s.plat(F['u0'], F['v0'], F['u1'], F['v1'], (74, 62, 42))
    for a_, b_ in (((F['u0'] - 1.2, F['v0'] - 1.2), (F['u1'] + 1.2, F['v0'] - 1.2)), ((F['u1'] + 1.2, F['v0'] - 1.2), (F['u1'] + 1.2, F['v1'] + 1.2)),
                   ((F['u1'] + 1.2, F['v1'] + 1.2), (F['u0'] - 1.2, F['v1'] + 1.2)), ((F['u0'] - 1.2, F['v1'] + 1.2), (F['u0'] - 1.2, F['v0'] - 1.2))):
        s.barriere([a_, b_], h=1.2, col=(120, 120, 124))
    occ.append(('fosse', [(F['u0'] - 1.2, F['v0'] - 1.2), (F['u1'] + 1.2, F['v1'] + 1.2)], 1.2))
    occ.insert(0, ('stabulation', [(S['u0'], S['v0']), (S['u1'], S['v1'])], S['faite'])); occ.insert(1, ('traite', [(T2['u0'], T2['v0']), (T2['u1'], T2['v1'])], T2['faite']))
    occ.insert(2, ('laiterie', [(L_['u0'], L_['v0']), (L_['u1'], L_['v1'])], L_['faite'])); occ.append(('hangar', [(H['u0'], H['v0']), (H['u1'], H['v1'])], H['faite']))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['aire_attente'] = D['aire_attente']; meta['aire_collecte'] = ac; meta['route'] = ro
    meta['vehicules'] = [dict(nom=D[k][0], u=D[k][1], v=D[k][2], axe=D[k][3], facteur=D[k][4]) for k in ('camion', 'tracteur', 'remorque')]
    return s, meta


# ------------------------------------------------------------------ intérieur
def interieur_laiterie7(seed=5):
    cam = cam_int(); s = Scene3(cam, fond=CLE, sol=CLE); meta = {}
    S, T_, L_ = STAB, BLOC_TRAITE, LAITERIE
    CONC = (178, 176, 170); CONC2 = (160, 158, 152); LIT = (192, 164, 104)
    s.plat(S['u0'], S['v0'], S['u1'], S['v1'], CONC, 'sol_stab')
    for n in ('A1', 'A2'): s.plat(BU[n][0], 3.3, BU[n][1], 44.7, CONC2, 'allee_' + n)
    for n in ('F1', 'F2', 'F3'): s.plat(BU[n][0], 3.3, BU[n][1], 44.7, (170, 164, 150), 'alim_' + n)
    for r in RANGS:
        for (v0, nb) in BLOCS: s.plat(BU[r][0], v0, BU[r][1], v0 + nb * LOG_W, LIT, 'logettes')
    for (a, b) in CP: s.plat(31.3, a, 56.5, b, CONC2, 'passage')
    s.plat(31.3, ALLEE_BOUT[0], 56.5, ALLEE_BOUT[1], CONC2, 'allee_bout')
    s.plat(T_['u0'], T_['v0'], T_['u1'], T_['v1'], (206, 206, 200), 'sol_traite')
    s.plat(HOLD[0], HOLD[1], HOLD[2], HOLD[3], CONC2, 'aire_attente'); s.plat(RETOUR[0], RETOUR[1], RETOUR[2], RETOUR[3], CONC2, 'retour')
    s.plat(L_['u0'], L_['v0'], L_['u1'], L_['v1'], (214, 216, 216), 'sol_laiterie')
    eg = S['egout']
    s.obox((S['u0'] + S['u1']) / 2, S['v0'] + 0.15, 0, S['u1'] - S['u0'], 0.3, eg, 0, MUR, prof=-50)
    s.obox(S['u1'] - 0.1, (S['v0'] + S['v1']) / 2, 0, 0.2, S['v1'] - S['v0'], 0.5, 0, ombre(MUR, 0.85), prof=300)
    s.obox((S['u0'] + S['u1']) / 2, S['v1'] - 0.1, 0, S['u1'] - S['u0'], 0.2, 0.5, 0, ombre(MUR, 0.85), prof=300)
    for (a, b) in ((S['v0'], CP[1][0]), (CP[1][1], ALLEE_BOUT[0])): s.obox(S['u0'] + 0.15, (a + b) / 2, 0, 0.3, b - a, 1.35, 0, MUR, prof=-10)
    s.obox((T_['u0'] + T_['u1']) / 2, T_['v0'] + 0.15, 0, T_['u1'] - T_['u0'], 0.3, T_['egout'], 0, MUR, prof=-50)
    s.obox(T_['u0'] + 0.15, 31.0, 0, 0.3, 4.0, T_['egout'], 0, MUR, prof=-50)
    s.obox((T_['u0'] + T_['u1']) / 2, T_['v1'] - 0.1, 0, T_['u1'] - T_['u0'], 0.2, 0.5, 0, ombre(MUR, 0.85), prof=300)
    s.obox(L_['u0'] + 0.15, (L_['v0'] + L_['v1']) / 2, 0, 0.3, L_['v1'] - L_['v0'], L_['egout'], 0, BLANC, prof=-50)
    s.obox((L_['u0'] + L_['u1']) / 2, L_['v0'] + 0.15, 0, L_['u1'] - L_['u0'], 0.3, L_['egout'], 0, BLANC, prof=-50)
    s.obox((L_['u0'] + L_['u1']) / 2, L_['v1'] - 0.1, 0, L_['u1'] - L_['u0'], 0.2, 0.5, 0, ombre(BLANC, 0.9), prof=300)
    s.obox(L_['u1'] - 0.05, (L_['v0'] + L_['v1']) / 2, 0, 0.1, L_['v1'] - L_['v0'], 1.0, 0, (210, 214, 216), prof=-10)
    for k in range(6): s.quad([(S['u0'] + 4 + k * 4.0, S['v0'] + 0.31, 2.2), (S['u0'] + 7 + k * 4.0, S['v0'] + 0.31, 2.2), (S['u0'] + 7 + k * 4.0, S['v0'] + 0.31, 3.8), (S['u0'] + 4 + k * 4.0, S['v0'] + 0.31, 3.8)], (130, 160, 180), -40)
    # logettes : cloisons tubulaires galvanisées ; cornadis verts côté tête
    for r in RANGS:
        a, b = BU[r]
        for (v0, nb) in BLOCS:
            for i in range(nb + 1):
                v = v0 + i * LOG_W
                s.tube((a + 0.35, v, 0.95), (b - 0.2, v, 0.95), 3, GALVA, prof=(a + b) / 2 + v + 0.2); s.tube((a + 0.35, v, 0.45), (b - 0.2, v, 0.45), 3, GALVA, prof=(a + b) / 2 + v + 0.2)
                s.ecyl((b - 0.2, v, 0), (b - 0.2, v, 1.0), 0.035, GALVA, prof=(a + b) / 2 + v + 0.4)
    for c in CORNADIS:
        for (v0, nb) in BLOCS:
            v1 = v0 + nb * LOG_W
            for z in (1.3, 0.5): s.tube((c, v0, z), (c, v1, z), 4, (40, 120, 76), prof=c + (v0 + v1) / 2 + (1 if z > 1 else 0))
            for k in range(int((v1 - v0) / 0.6) + 1): s.ecyl((c, v0 + 0.6 * k, 0.0), (c, v0 + 0.6 * k, 1.32), 0.04, (50, 140, 88), prof=c + v0 + 0.6 * k + 1)
    foin = random.Random(seed + 3)
    for c, dec in ((33.8, -0.5), (42.0, 0.5), (45.8, -0.5), (54.0, 0.5)):
        for (v0, nb) in BLOCS:
            v = v0
            while v < v0 + nb * LOG_W - 0.3:
                Lh = min(foin.uniform(1.8, 3.4), v0 + nb * LOG_W - v); col = foin.choice(((120, 104, 54), (206, 176, 72), (96, 112, 56), (196, 164, 62)))
                s.obox(c + dec, v + Lh / 2, 0, 0.8, Lh, foin.uniform(0.3, 0.5), 0, col, toit=ombre(col, 1.1), prof=c + v); v += Lh + foin.uniform(0.2, 0.5)
    for (ua, va) in ((44.0, 18.3), (44.0, 31.4)): s.obox(ua, va, 0, 2.6, 0.7, 0.6, 0, (170, 176, 180), toit=(96, 150, 190), prof=ua + va + 2)
    # portiques des ouvertures du mur ouest (sortie : allée de bout ; retour : passage 2)
    for (a, b) in (ALLEE_BOUT, CP[1]):
        for v in (a, b): s.ecyl((S['u0'] + 0.15, v, 0), (S['u0'] + 0.15, v, 2.6), 0.1, GALVA, prof=-9)
        s.tube((S['u0'] + 0.15, a, 2.6), (S['u0'] + 0.15, b, 2.6), 5, GALVA, prof=-8)
    # portail sud (F2) : deux montants + battants ouverts
    for u in (BU['F2'][0] + 0.2, BU['F2'][1] - 0.2): s.ecyl((u, S['v1'], 0), (u, S['v1'], 3.4), 0.1, GALVA, prof=u + S['v1'])
    # aire d'attente et couloirs : barrières tubulaires
    h = 1.35
    def bar(p, q): s.barriere([p, q], h=h, col=GALVA)
    bar((T_['u0'] + 0.3, RETOUR[3] + 0.4), (16.5, RETOUR[3] + 0.4)); bar((20.6, RETOUR[3] + 0.4), (HOLD[0], HOLD[1]))
    bar((HOLD[0], HOLD[1]), (HOLD[0], ENTREE_LANE[1])); bar((HOLD[0], ENTREE_LANE[3]), (HOLD[0], HOLD[3]))
    bar((ENTREE_LANE[0] - 0.4, ENTREE_LANE[1]), (HOLD[0], ENTREE_LANE[1])); bar((ENTREE_LANE[0] - 0.4, ENTREE_LANE[3]), (HOLD[0], ENTREE_LANE[3]))
    bar((HOLD[0], HOLD[3]), (HOLD[2] - 0.3, HOLD[3]))
    bar((16.5, RETOUR[3] + 0.4), (16.5, 34.2)); bar((20.6, RETOUR[3] + 0.4), (20.6, 34.4))
    xg = GATE_TRI
    for v in (RETOUR[1], RETOUR[3]): s.ecyl((xg, v, 0), (xg, v, 1.5), 0.07, (120, 124, 128), prof=xg + v + 1)
    s.tube((xg, RETOUR[1], 1.45), (xg, RETOUR[3], 1.45), 5, (60, 130, 200), prof=xg + 31 + 2); s.tube((xg, RETOUR[1], 0.8), (xg, 31.2, 0.8), 5, (60, 130, 200), prof=xg + 31 + 2)
    # carrousel
    cu, cv, R, nb, hp = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['nb'], CARRE['h']; RI = CARRE['r_in']
    N = 48; rm = (R + RI) / 2; ln = 2 * math.pi * rm / N * 1.12
    for k in range(N):
        a = 2 * math.pi * k / N; s.obox(cu + rm * math.cos(a), cv + rm * math.sin(a), 0, ln, R - RI, hp, a + math.pi / 2, (150, 152, 152), toit=(196, 198, 196))
    s.cyl_v(cu, cv, 0.55, 3.0, (176, 182, 188)); s.tube((cu, cv, 3.0), (cu, cv, hp + 1.7), 5, (176, 182, 188), prof=cu + cv + 30)
    for k in range(48):
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48
        s.tube((cu + 2.7 * math.cos(a), cv + 2.7 * math.sin(a), hp + 1.75), (cu + 2.7 * math.cos(a2), cv + 2.7 * math.sin(a2), hp + 1.75), 4, (204, 208, 212), prof=cu + cv + 40 + 3 * math.sin(a))
    def dans_trou(a):
        a = (a + math.pi) % (2 * math.pi) - math.pi
        return abs(a - CARRE['entree']) < math.radians(17) or abs(a - CARRE['sortie']) < math.radians(17)
    for k in range(48):
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48; r = R + 0.12
        if dans_trou(a) or dans_trou(a2): continue
        for z in (hp + 1.15, hp + 0.55): s.tube((cu + r * math.cos(a), cv + r * math.sin(a), z), (cu + r * math.cos(a2), cv + r * math.sin(a2), z), 3, (190, 194, 198), prof=cu + cv + 60 + 5 * math.sin(a))
        if k % 3 == 0: s.ecyl((cu + r * math.cos(a), cv + r * math.sin(a), 0), (cu + r * math.cos(a), cv + r * math.sin(a), hp + 1.2), 0.035, (170, 174, 180), prof=cu + cv + 59 + 5 * math.sin(a))
    for ut in TANKS:
        s.ecyl((ut, 36.8, 1.25), (ut, 42.2, 1.25), 1.0, (214, 218, 222), n=26, prof=ut + 40, capcol=(228, 232, 236))
        for v in (37.4, 41.6): s.obox(ut, v, 0, 1.3, 0.25, 0.3, 0, (120, 124, 128), prof=ut + v + 1)
        gx = ut + 0.55; s.quad([(gx - 0.07, 42.23, 0.55), (gx + 0.07, 42.23, 0.55), (gx + 0.07, 42.23, 1.95), (gx - 0.07, 42.23, 1.95)], (200, 214, 222), ut + 44.5)
    s.tube((cu, cv, hp + 1.75), (7.6, 39.5, 3.0), 6, (204, 208, 212), prof=cu + cv + 5); s.tube((7.6, 39.5, 3.0), (TANKS[0], 39.5, 3.0), 6, (204, 208, 212), prof=27 + 41)
    s.cam_int = cam; meta.update(U0=U0, V0=V0, U1=U1, V1=V1)
    return s, meta


# ------------------------------------------------------------------ schéma de circulation (plan 2D annoté)
def schema_circulation(chemin_png, preuve=False):
    ok, n, echecs, ch = verifier_circulation()
    K = 16; W, H = 60 * K, 58 * K; im = Image.new('RGB', (W, H), (240, 240, 236)); d = ImageDraw.Draw(im)
    P = lambda u, v: (u * K, v * K)
    def R(u0, v0, u1, v1, c, o=None): d.rectangle([P(u0, v0), P(u1, v1)], fill=c, outline=o)
    R(STAB['u0'], STAB['v0'], STAB['u1'], STAB['v1'], (222, 222, 216), (60, 60, 60)); R(BLOC_TRAITE['u0'], BLOC_TRAITE['v0'], BLOC_TRAITE['u1'], BLOC_TRAITE['v1'], (232, 232, 226), (60, 60, 60)); R(LAITERIE['u0'], LAITERIE['v0'], LAITERIE['u1'], LAITERIE['v1'], (242, 242, 242), (60, 60, 60))
    R(*PADDOCK, (200, 188, 150), (120, 100, 80)); R(LANE_SUD[0], LANE_SUD[1], LANE_SUD[2], PADDOCK[1], (190, 190, 186), (80, 80, 80))
    for r in RANGS:
        for (v0, nb) in BLOCS:
            R(BU[r][0], v0, BU[r][1], v0 + nb * LOG_W, (214, 190, 130), (150, 120, 60))
            for i in range(nb + 1): d.line([P(BU[r][0], v0 + i * LOG_W), P(BU[r][1], v0 + i * LOG_W)], fill=(150, 120, 60), width=1)
    for n_ in ('A1', 'A2'): R(BU[n_][0], 3.3, BU[n_][1], 44.7, (200, 205, 220))
    for n_ in ('F1', 'F2', 'F3'): R(BU[n_][0], 3.3, BU[n_][1], 44.7, (205, 222, 190))
    for (a, b) in CP: R(31.3, a, 56.5, b, (200, 205, 220))
    R(31.3, ALLEE_BOUT[0], 56.5, ALLEE_BOUT[1], (200, 205, 220)); R(*HOLD, (205, 210, 228), (60, 60, 120)); R(RETOUR[0], RETOUR[1], RETOUR[2], RETOUR[3], (205, 228, 205), (60, 120, 60))
    cu, cv, Rr = CARRE['cu'], CARRE['cv'], CARRE['R']; d.ellipse([P(cu - Rr, cv - Rr), P(cu + Rr, cv + Rr)], fill=(190, 190, 190), outline=(40, 40, 40)); d.ellipse([P(cu - 2.4, cv - 2.4), P(cu + 2.4, cv + 2.4)], fill=(120, 120, 120))
    for c in CORNADIS: d.line([P(c, 3.5), P(c, 44.7)], fill=(30, 140, 70), width=3)
    for l in logettes():
        x, y = P(l['u'], l['v']); dx = math.cos(l['cap']) * 17; d.ellipse([x - 12, y - 4, x + 12, y + 4], fill=(40, 40, 40)); d.ellipse([x + dx - 4, y - 4, x + dx + 4, y + 4], fill=(200, 60, 60))
    def fleche(p, q, col, w=4):
        d.line([P(*p), P(*q)], fill=col, width=w); a = math.atan2(q[1] - p[1], q[0] - p[0]); x, y = P(*q)
        d.polygon([(x, y), (x - 12 * math.cos(a - 0.4), y - 12 * math.sin(a - 0.4)), (x - 12 * math.cos(a + 0.4), y - 12 * math.sin(a + 0.4))], fill=col)
    ROUGE, BLEU, VERTF, ORANGE = (200, 30, 30), (30, 60, 200), (20, 150, 40), (230, 130, 20)
    for l in logettes(): fleche((l['u'], l['v']), point_arriere(l), ORANGE, 2)                                 # chaque vache : recul dans l'allée (orange)
    for n_ in ('A1', 'A2'):
        u = (BU[n_][0] + BU[n_][1]) / 2
        for (a, b) in ((3.5, 16.7), (20.1, 29.7), (33.1, 41.5)): fleche((u, a + 0.5), (u, b - 0.5), ROUGE, 4)
        fleche((u, 41.0), (u, 43.2), ROUGE, 4)
    fleche((50.0, 43.1), (31.4, 43.1), ROUGE, 5); fleche((31.0, 43.1), (24.0, 41.5), ROUGE, 5); fleche((23.0, 38.5), (19.9, 38.5), ROUGE, 5)
    a0 = CARRE['entree']; a1 = CARRE['sortie'] + 2 * math.pi
    pts = [P(cu + 3.9 * math.cos(a0 + (a1 - a0) * t / 40), cv + 3.9 * math.sin(a0 + (a1 - a0) * t / 40)) for t in range(41)]; d.line(pts, fill=BLEU, width=5)
    x, y = pts[-1]; d.polygon([(x, y), (x - 10, y + 12), (x + 10, y + 12)], fill=BLEU)
    fleche((18.4, 34.6), (18.4, 31.2), VERTF, 5); fleche((18.4, 31.2), (30.8, 31.2), VERTF, 5); fleche((31.2, 31.2), (38.0, 31.2), VERTF, 5)
    for u in (BU['F1'][0] + 1.2, BU['F2'][0] + 1.9, BU['F3'][0] + 1.2): fleche((u, 31.4), (u, 25.0), VERTF, 3)
    fleche((44.0, 44.0), (44.0, 50.0), (140, 90, 30), 4)
    d.text((8, 6), "Plan de circulation : orange = la vache recule dans l'allee de raclage ; rouge = vers l'aire d'attente ; bleu = tour du carrousel ; vert = couloir de retour vers l'etable ; marron = paddock", fill=(0, 0, 0))
    d.text((8, 22), f"{n} logettes, tete (point rouge) au cornadis vert, arriere vers l'allee. Ruptures : {len(echecs)} {'(AUCUNE)' if not echecs else echecs[:4]}", fill=(0, 0, 0))
    im.save(chemin_png); return ok, n, echecs


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v7'); os.makedirs(o, exist_ok=True)
    ok, n, echecs, _ = verifier_circulation(); print('circulation ok', ok, 'logettes', n, 'echecs', echecs[:6])
    schema_circulation(os.path.join(o, 'schema_circulation.png'))
    s, m = exterieur_laiterie7(); s.rendu().convert('RGB').save(os.path.join(o, 'gab_laiterie7_ext.png'))
    s, m = interieur_laiterie7(); s.rendu().convert('RGB').save(os.path.join(o, 'gab_laiterie7_int.png')); print('gabarits ok')
