#!/usr/bin/env python3
"""LAITERIE « DANS L'AXE » (ext v8 / int v9) : UN seul grand bâtiment long (stabulation 4 rangs + salle de traite dans l'axe, au bout), aile perpendiculaire = tank à lait + local technique.
Retour de Rémy : pas de bâtiment de traite à la perpendiculaire ; les allées arrière des rangées se PROLONGENT en corridors vers le carrousel ; pas d'aire d'attente dessinée (juste un corridor qui
débouche sur l'entrée du carrousel, file naturelle, un ouvrier qui gère) ; aucun équipement au milieu d'un couloir ; retour après traite = couloir parallèle vers l'étable OU porte vers le paddock.
Plan 60 x 60 m. u -> bas-droite, v -> bas-gauche.  Source unique extérieur / intérieur / circulation / contrôles.   /root/imggen/venv/bin/python scenes_laiterie_axe.py
BOUCLE : logette (la vache RECULE dans l'allée de raclage A1/A2) -> A1/A2 se prolongent -> allée de bout -> corridor en entonnoir -> entrée du carrousel -> 16 postes -> sortie (ouest)
-> couloir de retour (porte de tri) -> allée de bout -> allée d'alimentation F1 / passages transversaux -> cornadis, OU porte est -> couloir clôturé -> paddock."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie3 as S3
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
from dossiers_fermes import HERBE

CLE = S3.CLE; BETON = S3.BETON; GRAVIER = S3.GRAVIER; INOX = S3.INOX; BLANC = S3.BLANC; MUR = S3.MUR; TOIT = S3.TOIT; ASPHALTE = S3.ASPHALTE
GALVA = (176, 182, 188)

STAB = dict(u0=20.0, u1=45.8, v0=3.0, v1=55.8, egout=5.4, faite=8.8, mur=MUR, toit=TOIT)        # bâtiment unique : étable (v 3..37,8) + salle de traite (v 37,8..55,8)
BARN_V1 = 37.8
BANDES = [('F1', 20.3, 22.8), ('R1', 22.8, 25.3), ('A1', 25.3, 28.5), ('R2', 28.5, 31.0), ('F2', 31.0, 34.8), ('R3', 34.8, 37.3), ('A2', 37.3, 40.5), ('R4', 40.5, 43.0), ('F3', 43.0, 45.5)]
BU = {n: (a, b) for n, a, b in BANDES}
CORNADIS = (22.8, 31.0, 34.8, 43.0)
BLOCS = [(3.0, 7), (14.6, 7), (26.2, 7)]
LOG_W = 1.2
CP = [(11.4, 14.6), (23.0, 26.2)]
ALLEE_BOUT = (34.6, 37.8)
RANGS = {'R1': (24.05, math.pi, 'A1'), 'R2': (29.75, 0.0, 'A1'), 'R3': (36.05, math.pi, 'A2'), 'R4': (41.75, 0.0, 'A2')}
BLOC_TRAITE = dict(u0=20.0, u1=45.8, v0=37.8, v1=55.8)                    # (même bâtiment, même toit : sert aux contrôles)
LAITERIE = dict(u0=6.0, u1=20.0, v0=44.0, v1=53.5, egout=3.8, faite=5.0, mur=BLANC, toit=(150, 154, 156))     # aile perpendiculaire : tank à lait + local technique
CARRE = dict(cu=32.9, cv=50.8, R=4.5, r_in=2.2, nb=16, h=0.5, r_cow=3.55, entree=-math.pi / 2, sortie=math.pi)
ENTONNOIR = [(24.6, 37.8), (41.2, 37.8), (34.2, 46.0), (31.6, 46.0)]       # corridor qui débouche sur l'entrée du carrousel (pas d'aire d'attente)
ENTREE_LANE = (31.6, 46.0, 34.2, 46.4)
RETOUR_H = (20.6, 49.2, 28.6, 52.4)                                         # sortie du carrousel (ouest) -> couloir de retour
RETOUR_V = (20.6, 37.8, 24.2, 52.4)                                         # couloir de retour, longe le mur ouest vers l'allée de bout
GATE_TRI = 41.5                                                             # v de la porte de tri (bleue) dans RETOUR_V
PORTE_EST = (34.8, 37.6)                                                    # porte du mur est (v0, v1) -> couloir clôturé -> paddock
LANE_EST = (45.8, 34.8, 50.0, 37.6)
PADDOCK = (50.0, 22.0, 59.5, 47.0)
PORTAIL = (34.8, 37.6, 50.0)                                                # portail dans la clôture ouest du paddock : v0, v1, u
SOINS = [(41.9, 40.3, 45.5, 45.8), (41.9, 46.3, 45.5, 52.0)]                # boxes de soins / vêlage (zone calme, non circulée)
TANKS = (9.5, 13.0)                                                         # u des deux cuves (axe le long de v)
PIGNON_PORTE = (28.0, 31.0)

D = dict(
    nom='fcattle_axe', emprise=(6, 6), stab=STAB, traite=BLOC_TRAITE, laiterie=LAITERIE,
    port_lait=(7.6, 53.5, 1.1),
    aire_collecte=[(0.0, 53.5), (32.0, 53.5), (32.0, 57.0), (0.0, 57.0)],
    route=[(0.0, 57.0), (60.0, 57.0), (60.0, 60.0), (0.0, 60.0)],
    silos=dict(n=3, u0=0.6, larg=5.4, mur=0.3, v0=1.0, v1=13.5, h_mur=2.4, h_ens=3.0),
    tracteur=('tracteur', 54.5, 14.0, 'u', 1.0), remorque=('remorque_balles', 49.0, 14.0, 'u', 1.0),
    camion=('camion_citerne', 13.0, 55.0, 'u', 0.85),
    hangar=dict(u0=1.0, u1=13.0, v0=22.0, v1=27.5, egout=4.0, faite=5.4, mur=MUR, toit=(120, 126, 128)),
    niches=dict(u0=48.5, v=50.8, n=6, pas=1.6),
    fosse=dict(u0=48.0, u1=58.0, v0=3.0, v1=9.0),
    parc=[(PADDOCK[0], PADDOCK[1]), (PADDOCK[2], PADDOCK[1]), (PADDOCK[2], PADDOCK[3]), (PADDOCK[0], PADDOCK[3])],
    aire_attente=[(PADDOCK[0], PADDOCK[1]), (PADDOCK[2], PADDOCK[1]), (PADDOCK[2], PADDOCK[3]), (PADDOCK[0], PADDOCK[3])],
    abreuvoirs=[(56.0, 29.0, 0.0), (56.0, 41.0, 0.0)], rateliers=[(53.5, 25.5), (53.8, 44.0)],
    E_vache=1.0, E_ouvrier=1.0,
)
ABREUVOIRS_INT = [(26.9, 11.75), (39.0, 11.75), (26.9, 23.35), (39.0, 23.35)]      # dans les passages transversaux, collés au bord nord, jamais dans l'axe de marche


def logettes():
    out = []
    for r, (uc, cap, al) in RANGS.items():
        for b, (v0, nb) in enumerate(BLOCS):
            for i in range(nb): out.append(dict(rang=r, bloc=b, i=i, u=uc, v=v0 + LOG_W * (i + 0.5), cap=cap, allee=al))
    return out


PAS = 0.25


def _poly_mask(pts, nu, nv):
    im = Image.new('L', (nu, nv), 0); ImageDraw.Draw(im).polygon([(u / PAS, v / PAS) for (u, v) in pts], fill=1); return np.asarray(im).astype(bool)


def grille(mode='tout'):
    """mode : 'aller' (sans le couloir de retour), 'retour' (sans l'entonnoir ni le carrousel), 'tout'."""
    nu, nv = int(62 / PAS), int(60 / PAS); G = np.zeros((nv, nu), bool)
    def rect(u0, v0, u1, v1, val=True): G[int(v0 / PAS):int(math.ceil(v1 / PAS)), int(u0 / PAS):int(math.ceil(u1 / PAS))] = val
    for n in ('F1', 'A1', 'F2', 'A2', 'F3'): rect(BU[n][0], 3.3, BU[n][1], BARN_V1)
    for (a, b) in CP: rect(20.3, a, 45.5, b)
    rect(20.3, ALLEE_BOUT[0], 45.5, ALLEE_BOUT[1])
    for r in RANGS:
        a, b = BU[r]
        for (v0, nb) in BLOCS: rect(a, v0, b, v0 + nb * LOG_W)
    for c in CORNADIS:
        for (v0, nb) in BLOCS: rect(c - 0.06, v0, c + 0.06, v0 + nb * LOG_W, False)
    for (ua, va) in ABREUVOIRS_INT: rect(ua - 1.5, va - 0.35, ua + 1.5, va + 0.35, False)
    if mode != 'retour': G |= _poly_mask(ENTONNOIR, nu, nv); rect(31.6, 45.5, 34.2, 46.8)
    cu, cv, R, ri = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['r_in']
    if mode != 'retour':
        for k in range(nv):
            for l in range(nu):
                u, v = (l + 0.5) * PAS, (k + 0.5) * PAS
                if ri + 0.5 < math.hypot(u - cu, v - cv) < R - 0.2: G[k, l] = True
    if mode != 'aller': rect(*RETOUR_H); rect(*RETOUR_V); rect(28.4, 49.6, 29.9, 52.0)
    rect(*LANE_EST); rect(*PADDOCK)
    rect(45.5, PORTE_EST[0], 45.9, PORTE_EST[1])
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


def point_entree_carrousel(): return (CARRE['cu'] + (CARRE['R'] - 0.8) * math.cos(CARRE['entree']), CARRE['cv'] + (CARRE['R'] - 0.8) * math.sin(CARRE['entree']))


def point_sortie_carrousel(): return (CARRE['cu'] + (CARRE['R'] - 0.8) * math.cos(CARRE['sortie']), CARRE['cv'] + (CARRE['R'] - 0.8) * math.sin(CARRE['sortie']))


def verifier_circulation():
    """(ok, nb, echecs, chemins). Pour CHAQUE logette : recul -> allée -> allée de bout -> entonnoir -> entrée du carrousel ; sortie du carrousel -> couloir de retour -> logette ; + sortie -> paddock -> logette."""
    Ga = grille('aller'); Gr = grille('retour'); L = logettes(); echecs = []; ch = {}
    cc = chemin(grille('tout'), point_entree_carrousel(), point_sortie_carrousel())
    if cc is None: echecs.append(('carrousel', 0, 'tour impossible'))
    pe = point_entree_carrousel(); ps = point_sortie_carrousel()
    for l in L:
        p0 = point_arriere(l)
        if not Ga[int(p0[1] / PAS), int(p0[0] / PAS)]: echecs.append((l['rang'], l['bloc'], l['i'], 'arriere bloque')); continue
        c1 = chemin(Ga, p0, pe); c2 = chemin(Gr, ps, p0)
        if c1 is None: echecs.append((l['rang'], l['bloc'], l['i'], 'aller'))
        elif c2 is None: echecs.append((l['rang'], l['bloc'], l['i'], 'retour'))
        else: ch[(l['rang'], l['bloc'], l['i'])] = (c1, c2)
    pp = chemin(Gr, ps, (PADDOCK[0] + 2.0, 35.2)); pr = chemin(Gr, (PADDOCK[0] + 2.0, 35.2), point_arriere(L[0]))
    if pp is None: echecs.append(('paddock', 0, 'sortie du carrousel -> paddock impossible'))
    if pr is None: echecs.append(('paddock', 1, 'paddock -> etable impossible'))
    ch['paddock'] = (pp, pr)
    return len(echecs) == 0, len(L), echecs, ch


# ------------------------------------------------------------------ caméras
def _camera_ext():
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    return Cam(w, h, wc, W_, H_, marge_bas=24)


U0, V0, U1, V1 = 6.0, 3.0, 45.8, 55.8


def cam_int(Wc=1440, Hc=720, kx=14.2):
    import contrat as K
    wc = 2 * K.CASE_M * kx; c = Cam(1, 1, wc, Wc, Hc); ky = kx / 2; kz = c.kz
    xmin, xmax = (6.0 - 53.5), (45.8 - 3.0)
    ymin = min((20.0 + 3.0) * ky - kz * 5.4, (6.0 + 44.0) * ky - kz * 4.8)
    c.ox = Wc / 2 - (xmin + xmax) / 2 * kx; c.oy = 44 - ymin
    return c


# ------------------------------------------------------------------ extérieur
def _cloture(s, pts, h=1.3, col=(120, 100, 80), pas=4.0):
    for a_, b_ in zip(pts[:-1], pts[1:]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / pas))
        for k in range(n_): s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=h, col=col)


def exterieur_laiterie7(seed=5):
    cam = _camera_ext(); s = Scene3(cam, fond=CLE, sol=HERBE); meta = dict(vehicules=[], zones={})
    S, L_ = D['stab'], D['laiterie']
    ro = D['route']; s.plat(ro[0][0], ro[0][1], ro[2][0], ro[2][1], ASPHALTE)
    for k in range(10): s.plat(1.5 + 6 * k, 58.4, 4.5 + 6 * k, 58.7, (226, 222, 200))
    ac = D['aire_collecte']; s.plat(ac[0][0], ac[0][1], ac[2][0], ac[2][1], BETON)
    s.plat(0.8, 14.0, 19.0, 21.0, GRAVIER); s.plat(45.8, 0.5, 60.0, 21.0, GRAVIER); s.plat(32.0, 53.5, 60.0, 57.0, GRAVIER); s.plat(45.8, 37.6, 50.0, 53.5, GRAVIER)
    P = D['parc']; s.plat(PADDOCK[0], PADDOCK[1], PADDOCK[2], PADDOCK[3], (150, 134, 96))
    s.plat(LANE_EST[0], LANE_EST[1], LANE_EST[2], LANE_EST[3], (150, 150, 146))
    _cloture(s, [(PADDOCK[0], PADDOCK[3]), (PADDOCK[2], PADDOCK[3]), (PADDOCK[2], PADDOCK[1]), (PADDOCK[0], PADDOCK[1])])
    _cloture(s, [(PADDOCK[0], PADDOCK[1]), (PADDOCK[0], PORTAIL[0] - 0.0)]); _cloture(s, [(PADDOCK[0], PORTAIL[1]), (PADDOCK[0], PADDOCK[3])])
    _cloture(s, [(LANE_EST[0], LANE_EST[1]), (LANE_EST[2], LANE_EST[1])], h=1.4, col=GALVA, pas=2.5); _cloture(s, [(LANE_EST[0], LANE_EST[3]), (LANE_EST[2], LANE_EST[3])], h=1.4, col=GALVA, pas=2.5)
    pu = PORTAIL[2]                                                               # portail à deux battants, vert, ouvert vers l'intérieur du paddock
    for v in (PORTAIL[0], PORTAIL[1]): s.ecyl((pu, v, 0), (pu, v, 1.6), 0.07, (60, 120, 84), prof=pu + v + 1)
    for (v, dv) in ((PORTAIL[0], -1.5), (PORTAIL[1], 1.5)):
        s.tube((pu, v, 1.55), (pu + 1.5, v + dv * 0.2 + 0.0, 1.55), 4, (60, 120, 84), prof=pu + v + 2); s.tube((pu, v, 0.7), (pu + 1.5, v + dv * 0.2, 0.7), 4, (60, 120, 84), prof=pu + v + 2)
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
    # bâtiment unique
    s.batiment(S['u0'], S['v0'], S['u1'], S['v1'], S['egout'], S['faite'], S['mur'], S['toit'], axe='v')
    dep = (S['u0'] + S['u1'] + S['v0'] + S['v1']) / 2 + 0.01; vm = (S['u0'] + S['u1']) / 2
    # pignon sud (salle de traite) : porte du personnel, grande baie vitrée sur le carrousel
    for (a, b, h) in ((PIGNON_PORTE[0], PIGNON_PORTE[1], 2.9), ):
        s.quad([(a, S['v1'] + 0.02, 0), (b, S['v1'] + 0.02, 0), (b, S['v1'] + 0.02, h), (a, S['v1'] + 0.02, h)], (62, 58, 54), dep + 5)
    s.quad([(33.5, S['v1'] + 0.02, 1.4), (43.5, S['v1'] + 0.02, 1.4), (43.5, S['v1'] + 0.02, 3.4), (33.5, S['v1'] + 0.02, 3.4)], (108, 134, 150), dep + 5)
    s.quad([(22.0, S['v1'] + 0.02, 1.6), (26.5, S['v1'] + 0.02, 1.6), (26.5, S['v1'] + 0.02, 3.0), (22.0, S['v1'] + 0.02, 3.0)], (96, 112, 122), dep + 5)
    # mur est (face visible) : bande de fenêtres, porte de sortie vers le couloir clôturé, grandes portes
    for k in range(8):
        v_a = S['v0'] + 1.5 + k * 4.2
        if v_a + 3.4 > PORTE_EST[0] - 0.4 and v_a < PORTE_EST[1] + 0.4: continue
        s.quad([(S['u1'] + 0.02, v_a, 2.6), (S['u1'] + 0.02, v_a + 3.4, 2.6), (S['u1'] + 0.02, v_a + 3.4, 4.4), (S['u1'] + 0.02, v_a, 4.4)], (96, 112, 122), dep + 5)
    s.quad([(S['u1'] + 0.02, PORTE_EST[0], 0), (S['u1'] + 0.02, PORTE_EST[1], 0), (S['u1'] + 0.02, PORTE_EST[1], 3.4), (S['u1'] + 0.02, PORTE_EST[0], 3.4)], (62, 58, 54), dep + 5)
    for k in range(5): s.quad([(S['u1'] + 0.02, 40.0 + k * 3.0, 2.6), (S['u1'] + 0.02, 42.2 + k * 3.0, 2.6), (S['u1'] + 0.02, 42.2 + k * 3.0, 4.2), (S['u1'] + 0.02, 40.0 + k * 3.0, 4.2)], (96, 112, 122), dep + 5)
    for k in range(9): s.obox(vm, S['v0'] + 3 + k * 5.6, S['faite'], 0.7, 1.8, 0.55, 0, (160, 164, 166), toit=(176, 180, 182), prof=1.0)
    # aile perpendiculaire : tank à lait + local technique
    s.batiment(L_['u0'], L_['v0'], L_['u1'], L_['v1'], L_['egout'], L_['faite'], L_['mur'], L_['toit'], axe='u')
    dl = (L_['u0'] + L_['u1'] + L_['v0'] + L_['v1']) / 2 + 0.01
    s.quad([(15.5, L_['v1'] + 0.02, 0), (18.5, L_['v1'] + 0.02, 0), (18.5, L_['v1'] + 0.02, 2.5), (15.5, L_['v1'] + 0.02, 2.5)], (150, 154, 158), dl + 5)
    s.quad([(9.0, L_['v1'] + 0.02, 1.2), (14.0, L_['v1'] + 0.02, 1.2), (14.0, L_['v1'] + 0.02, 2.6), (9.0, L_['v1'] + 0.02, 2.6)], (96, 112, 122), dl + 5)
    pu_, pv_, pz_ = D['port_lait']
    s.ecyl((pu_, pv_, pz_), (pu_, pv_ + 0.9, pz_), 0.12, INOX, prof=pu_ + pv_ + 3); s.obox(pu_, pv_ + 0.1, pz_ - 0.25, 0.5, 0.2, 0.5, 0, (170, 174, 178), toit=INOX, prof=pu_ + pv_ + 2.5)
    s.ecyl((12.0, 48.0, L_['faite']), (12.0, 48.0, L_['faite'] + 1.4), 0.15, INOX, prof=12 + 48 + 2)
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
    occ.insert(0, ('stabulation', [(S['u0'], S['v0']), (S['u1'], S['v1'])], S['faite'])); occ.insert(1, ('laiterie', [(L_['u0'], L_['v0']), (L_['u1'], L_['v1'])], L_['faite']))
    occ.append(('hangar', [(H['u0'], H['v0']), (H['u1'], H['v1'])], H['faite']))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['aire_attente'] = D['aire_attente']; meta['aire_collecte'] = ac; meta['route'] = ro
    meta['vehicules'] = [dict(nom=D[k][0], u=D[k][1], v=D[k][2], axe=D[k][3], facteur=D[k][4]) for k in ('camion', 'tracteur', 'remorque')]
    return s, meta


# ------------------------------------------------------------------ intérieur
def interieur_laiterie7(seed=5):
    import random
    cam = cam_int(); s = Scene3(cam, fond=CLE, sol=CLE); meta = {}
    S, L_ = STAB, LAITERIE
    CONC = (178, 176, 170); CONC2 = (160, 158, 152); LIT = (192, 164, 104)
    s.plat(S['u0'], S['v0'], S['u1'], S['v1'], CONC, 'sol_stab')
    for n in ('A1', 'A2'): s.plat(BU[n][0], 3.3, BU[n][1], BARN_V1, CONC2, 'allee_' + n)
    for n in ('F1', 'F2', 'F3'): s.plat(BU[n][0], 3.3, BU[n][1], BARN_V1, (170, 164, 150), 'alim_' + n)
    for r in RANGS:
        for (v0, nb) in BLOCS: s.plat(BU[r][0], v0, BU[r][1], v0 + nb * LOG_W, LIT, 'logettes')
    for (a, b) in CP: s.plat(20.3, a, 45.5, b, CONC2, 'passage')
    s.plat(20.3, ALLEE_BOUT[0], 45.5, ALLEE_BOUT[1], CONC2, 'allee_bout')
    s.plat(24.6, 37.8, 41.2, 46.0, CONC2, 'entonnoir'); s.plat(31.6, 46.0, 34.2, 46.6, CONC2, 'entonnoir')
    s.plat(RETOUR_V[0], RETOUR_V[1], RETOUR_V[2], RETOUR_V[3], CONC2, 'retour'); s.plat(RETOUR_H[0], RETOUR_H[1], RETOUR_H[2], RETOUR_H[3], CONC2, 'retour')
    s.plat(L_['u0'], L_['v0'], L_['u1'], L_['v1'], (214, 216, 216), 'sol_laiterie')
    s.plat(LANE_EST[0], LANE_EST[1], LANE_EST[2], LANE_EST[3], CONC2, 'sortie_est')
    for (a, b, c, d_) in SOINS: s.plat(a, b, c, d_, LIT, 'soins')
    eg = S['egout']
    s.obox((S['u0'] + S['u1']) / 2, S['v0'] + 0.15, 0, S['u1'] - S['u0'], 0.3, eg, 0, MUR, prof=-50)                # mur nord (fond)
    s.obox(S['u0'] + 0.15, (S['v0'] + 44.0) / 2, 0, 0.3, 44.0 - S['v0'], eg, 0, MUR, prof=-50)                         # mur ouest, étable
    s.obox(S['u0'] + 0.15, (44.0 + 53.5) / 2, 0, 0.3, 53.5 - 44.0, 1.25, 0, MUR, prof=-10)                             # cloison basse avec la salle du tank (vue sur les cuves)
    s.obox(S['u0'] + 0.15, (53.5 + S['v1']) / 2, 0, 0.3, S['v1'] - 53.5, 1.25, 0, MUR, prof=-10)
    for (a, b) in ((46.0, 52.0),): pass
    s.obox(S['u1'] - 0.1, (S['v0'] + PORTE_EST[0]) / 2, 0, 0.2, PORTE_EST[0] - S['v0'], 0.5, 0, ombre(MUR, 0.85), prof=300)           # mur est bas, ouvert à la porte du couloir clôturé
    s.obox(S['u1'] - 0.1, (PORTE_EST[1] + S['v1']) / 2, 0, 0.2, S['v1'] - PORTE_EST[1], 0.5, 0, ombre(MUR, 0.85), prof=300)
    s.obox((S['u0'] + S['u1']) / 2, S['v1'] - 0.1, 0, S['u1'] - S['u0'], 0.2, 0.5, 0, ombre(MUR, 0.85), prof=300)               # mur sud bas
    # aile du tank : murs ouest et nord hauts, sol blanc
    s.obox(L_['u0'] + 0.15, (L_['v0'] + L_['v1']) / 2, 0, 0.3, L_['v1'] - L_['v0'], L_['egout'], 0, BLANC, prof=-50)
    s.obox((L_['u0'] + L_['u1']) / 2, L_['v0'] + 0.15, 0, L_['u1'] - L_['u0'], 0.3, L_['egout'], 0, BLANC, prof=-50)
    s.obox((L_['u0'] + L_['u1']) / 2, L_['v1'] - 0.1, 0, L_['u1'] - L_['u0'], 0.2, 0.5, 0, ombre(BLANC, 0.9), prof=300)
    for k in range(6): s.quad([(S['u0'] + 1.0, S['v0'] + 3 + k * 5.4, 2.4), (S['u0'] + 1.0, S['v0'] + 5.6 + k * 5.4, 2.4), (S['u0'] + 1.0, S['v0'] + 5.6 + k * 5.4, 3.9), (S['u0'] + 1.0, S['v0'] + 3 + k * 5.4, 3.9)], (130, 160, 180), -40) if False else None
    for k in range(6): s.quad([(S['u0'] + 4 + k * 3.6, S['v0'] + 0.31, 2.2), (S['u0'] + 6.4 + k * 3.6, S['v0'] + 0.31, 2.2), (S['u0'] + 6.4 + k * 3.6, S['v0'] + 0.31, 3.8), (S['u0'] + 4 + k * 3.6, S['v0'] + 0.31, 3.8)], (130, 160, 180), -40)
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
    for c, dec in ((22.8, -0.5), (31.0, 0.5), (34.8, -0.5), (43.0, 0.5)):
        for (v0, nb) in BLOCS:
            v = v0
            while v < v0 + nb * LOG_W - 0.3:
                Lh = min(foin.uniform(1.8, 3.4), v0 + nb * LOG_W - v); col = foin.choice(((120, 104, 54), (206, 176, 72), (96, 112, 56), (196, 164, 62)))
                s.obox(c + dec, v + Lh / 2, 0, 0.8, Lh, foin.uniform(0.3, 0.5), 0, col, toit=ombre(col, 1.1), prof=c + v); v += Lh + foin.uniform(0.2, 0.5)
    for (ua, va) in ABREUVOIRS_INT: s.obox(ua, va, 0, 3.0, 0.7, 0.6, 0, (170, 176, 180), toit=(96, 150, 190), prof=ua + va + 2)       # abreuvoirs : au bord des passages, jamais sur la ligne de marche
    # entonnoir : barrières tubulaires diagonales ; porte d'entrée du carrousel ; couloir de retour : barrière côté entonnoir + porte de tri bleue
    h = 1.35
    def bar(p, q): s.barriere([p, q], h=h, col=GALVA)
    bar(ENTONNOIR[0], ENTONNOIR[3]); bar(ENTONNOIR[1], ENTONNOIR[2])
    bar((24.2, 37.8), (24.2, RETOUR_V[3])); bar((24.2, 49.0), (RETOUR_H[2], 49.0))                                       # bord est du couloir de retour
    for v in (RETOUR_V[1] + 0.2, ): pass
    xg = (RETOUR_V[0] + RETOUR_V[2]) / 2
    for u in (RETOUR_V[0], RETOUR_V[2]): s.ecyl((u, GATE_TRI, 0), (u, GATE_TRI, 1.5), 0.07, (120, 124, 128), prof=u + GATE_TRI + 1)
    s.tube((RETOUR_V[0], GATE_TRI, 1.45), (RETOUR_V[2], GATE_TRI, 1.45), 5, (60, 130, 200), prof=xg + GATE_TRI + 2); s.tube((RETOUR_V[0], GATE_TRI, 0.8), (xg + 0.3, GATE_TRI, 0.8), 5, (60, 130, 200), prof=xg + GATE_TRI + 2)
    for u in (ENTREE_LANE[0], ENTREE_LANE[2]): s.ecyl((u, 46.0, 0), (u, 46.0, 1.5), 0.07, (60, 130, 200), prof=u + 47)                  # portillon d'entrée du carrousel (bleu)
    # porte est : deux montants
    for v in PORTE_EST: s.ecyl((S['u1'], v, 0), (S['u1'], v, 3.0), 0.1, GALVA, prof=S['u1'] + v)
    # boxes de soins / vêlage (zone calme à l'est du carrousel, hors circulation)
    for (a, b, c, d_) in SOINS:
        s.barriere([(a, b), (c, b), (c, d_), (a, d_), (a, b)], h=1.3, col=GALVA)
    # carrousel
    cu, cv, R, nb, hp = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['nb'], CARRE['h']; RI = CARRE['r_in']
    N = 48; rm = (R + RI) / 2; ln = 2 * math.pi * rm / N * 1.12
    for k in range(N):
        a = 2 * math.pi * k / N; s.obox(cu + rm * math.cos(a), cv + rm * math.sin(a), 0, ln, R - RI, hp, a + math.pi / 2, (150, 152, 152), toit=(196, 198, 196))
    s.cyl_v(cu, cv, 0.55, 3.0, (176, 182, 188)); s.tube((cu, cv, 3.0), (cu, cv, hp + 1.7), 5, (176, 182, 188), prof=cu + cv + 30)
    for k in range(48):
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48
        s.tube((cu + 2.55 * math.cos(a), cv + 2.55 * math.sin(a), hp + 1.75), (cu + 2.55 * math.cos(a2), cv + 2.55 * math.sin(a2), hp + 1.75), 4, (204, 208, 212), prof=cu + cv + 40 + 3 * math.sin(a))
    def dans_trou(a):
        a = (a + math.pi) % (2 * math.pi) - math.pi
        return min(abs((a - CARRE['entree'] + math.pi) % (2 * math.pi) - math.pi), abs((a - CARRE['sortie'] + math.pi) % (2 * math.pi) - math.pi)) < math.radians(18)
    for k in range(48):
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48; r = R + 0.12
        if dans_trou(a) or dans_trou(a2): continue
        for z in (hp + 1.15, hp + 0.55): s.tube((cu + r * math.cos(a), cv + r * math.sin(a), z), (cu + r * math.cos(a2), cv + r * math.sin(a2), z), 3, (190, 194, 198), prof=cu + cv + 60 + 5 * math.sin(a))
        if k % 3 == 0: s.ecyl((cu + r * math.cos(a), cv + r * math.sin(a), 0), (cu + r * math.cos(a), cv + r * math.sin(a), hp + 1.2), 0.035, (170, 174, 180), prof=cu + cv + 59 + 5 * math.sin(a))
    # salle du tank : deux cuves inox (axe le long de v), local technique (compresseur, refroidisseur)
    for ut in TANKS:
        s.ecyl((ut, 45.3, 1.25), (ut, 50.7, 1.25), 1.0, (214, 218, 222), n=26, prof=ut + 48, capcol=(228, 232, 236))
        for v in (46.0, 50.0): s.obox(ut, v, 0, 1.3, 0.25, 0.3, 0, (120, 124, 128), prof=ut + v + 1)
        gx = ut + 0.55; s.quad([(gx - 0.07, 50.73, 0.55), (gx + 0.07, 50.73, 0.55), (gx + 0.07, 50.73, 1.95), (gx - 0.07, 50.73, 1.95)], (200, 214, 222), ut + 52)
    s.obox(17.5, 46.0, 0, 2.6, 1.6, 1.6, 0, (120, 128, 134), toit=(150, 158, 164), prof=17.5 + 46 + 1); s.obox(17.5, 49.5, 0, 2.2, 1.4, 1.1, 0, (176, 182, 188), toit=INOX, prof=17.5 + 49.5 + 1)
    s.tube((cu, cv, hp + 1.75), (21.0, 50.8, 3.0), 6, (204, 208, 212), prof=cu + cv + 5); s.tube((21.0, 50.8, 3.0), (TANKS[0], 51.2, 3.0), 6, (204, 208, 212), prof=TANKS[1] + 55)
    s.cam_int = cam; meta.update(U0=U0, V0=V0, U1=U1, V1=V1)
    return s, meta


def schema_circulation(chemin_png):
    ok, n, echecs, ch = verifier_circulation()
    K = 14; W, H = 62 * K, 60 * K; im = Image.new('RGB', (W, H), (240, 240, 236)); d = ImageDraw.Draw(im)
    P = lambda u, v: (u * K, v * K)
    def R(u0, v0, u1, v1, c, o=None): d.rectangle([P(u0, v0), P(u1, v1)], fill=c, outline=o)
    R(STAB['u0'], STAB['v0'], STAB['u1'], STAB['v1'], (226, 226, 220), (60, 60, 60)); R(LAITERIE['u0'], LAITERIE['v0'], LAITERIE['u1'], LAITERIE['v1'], (244, 244, 244), (60, 60, 60))
    R(*PADDOCK, (200, 188, 150), (120, 100, 80)); R(*LANE_EST, (190, 190, 186), (80, 80, 80))
    for (a, b, c, d_) in SOINS: R(a, b, c, d_, (232, 214, 170), (150, 120, 60))
    for r in RANGS:
        for (v0, nb) in BLOCS:
            R(BU[r][0], v0, BU[r][1], v0 + nb * LOG_W, (214, 190, 130), (150, 120, 60))
            for i in range(nb + 1): d.line([P(BU[r][0], v0 + i * LOG_W), P(BU[r][1], v0 + i * LOG_W)], fill=(150, 120, 60), width=1)
    for n_ in ('A1', 'A2'): R(BU[n_][0], 3.3, BU[n_][1], BARN_V1, (200, 205, 220))
    for n_ in ('F1', 'F2', 'F3'): R(BU[n_][0], 3.3, BU[n_][1], BARN_V1, (205, 222, 190))
    for (a, b) in CP: R(20.3, a, 45.5, b, (200, 205, 220))
    R(20.3, ALLEE_BOUT[0], 45.5, ALLEE_BOUT[1], (200, 205, 220)); d.polygon([P(*p) for p in ENTONNOIR], fill=(205, 210, 228), outline=(60, 60, 120))
    R(*RETOUR_H, (205, 228, 205), (60, 120, 60)); R(*RETOUR_V, (205, 228, 205), (60, 120, 60))
    cu, cv, Rr = CARRE['cu'], CARRE['cv'], CARRE['R']; d.ellipse([P(cu - Rr, cv - Rr), P(cu + Rr, cv + Rr)], fill=(190, 190, 190), outline=(40, 40, 40)); d.ellipse([P(cu - 2.2, cv - 2.2), P(cu + 2.2, cv + 2.2)], fill=(120, 120, 120))
    for ut in TANKS: d.ellipse([P(ut - 1.0, 45.3), P(ut + 1.0, 50.7)], fill=(214, 218, 222), outline=(90, 90, 90))
    for c in CORNADIS: d.line([P(c, 3.5), P(c, BARN_V1 - 3.1)], fill=(30, 140, 70), width=3)
    for l in logettes():
        x, y = P(l['u'], l['v']); dx = math.cos(l['cap']) * 17; d.ellipse([x - 12, y - 4, x + 12, y + 4], fill=(40, 40, 40)); d.ellipse([x + dx - 4, y - 4, x + dx + 4, y + 4], fill=(200, 60, 60))
    def fleche(p, q, col, w=4):
        d.line([P(*p), P(*q)], fill=col, width=w); a = math.atan2(q[1] - p[1], q[0] - p[0]); x, y = P(*q)
        d.polygon([(x, y), (x - 12 * math.cos(a - 0.4), y - 12 * math.sin(a - 0.4)), (x - 12 * math.cos(a + 0.4), y - 12 * math.sin(a + 0.4))], fill=col)
    ROUGE, BLEU, VERTF, ORANGE, MARRON = (200, 30, 30), (30, 60, 200), (20, 150, 40), (230, 130, 20), (140, 90, 30)
    for l in logettes(): fleche((l['u'], l['v']), point_arriere(l), ORANGE, 2)
    for n_ in ('A1', 'A2'):
        u = (BU[n_][0] + BU[n_][1]) / 2
        for (a, b) in ((3.6, 11.0), (15.0, 22.7), (26.6, 34.3)): fleche((u, a), (u, b), ROUGE, 4)
        fleche((u, 34.6), (u, 38.5), ROUGE, 4)
    fleche((26.5, 39.5), (31.8, 45.0), ROUGE, 5); fleche((39.3, 39.5), (34.0, 45.0), ROUGE, 5); fleche((32.9, 45.0), (32.9, 47.6), ROUGE, 5)
    a0 = CARRE['entree']; a1 = CARRE['sortie'] + (2 * math.pi if CARRE['sortie'] < a0 else 0)
    pts = [P(cu + 3.55 * math.cos(a0 + (a1 - a0) * t / 40), cv + 3.55 * math.sin(a0 + (a1 - a0) * t / 40)) for t in range(41)]; d.line(pts, fill=BLEU, width=5)
    x, y = pts[-1]; d.polygon([(x, y - 8), (x - 10, y + 8), (x + 10, y + 8)], fill=BLEU)
    fleche((29.0, 50.8), (22.4, 50.8), VERTF, 5); fleche((22.4, 50.8), (22.4, 39.0), VERTF, 5); fleche((22.4, 38.5), (21.6, 31.0), VERTF, 4)
    for u in (BU['F1'][0] + 1.2, BU['F2'][0] + 1.9, BU['F3'][0] + 1.2): fleche((u, 31.4), (u, 25.0), VERTF, 3)
    fleche((24.0, 36.2), (44.6, 36.2), MARRON, 4); fleche((46.0, 36.2), (53.0, 36.2), MARRON, 4)
    d.text((8, 6), "Plan de circulation : orange = la vache recule dans l'allee de raclage ; rouge = les allees A1/A2 se prolongent en corridor (entonnoir) jusqu'au carrousel ; bleu = tour du carrousel ;", fill=(0, 0, 0))
    d.text((8, 20), f"vert = couloir de retour (porte de tri) vers l'etable et les cornadis ; marron = porte est -> couloir cloture -> paddock. {n} logettes. Ruptures : {len(echecs)} {'(AUCUNE)' if not echecs else echecs[:4]}", fill=(0, 0, 0))
    im.save(chemin_png); return ok, n, echecs


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v8'); os.makedirs(o, exist_ok=True)
    ok, n, echecs, _ = verifier_circulation(); print('circulation ok', ok, 'logettes', n, 'echecs', echecs[:6])
    schema_circulation(os.path.join(o, 'schema_circulation.png'))
    s, m = exterieur_laiterie7(); s.rendu().convert('RGB').save(os.path.join(o, 'gab_axe_ext.png'))
    s, m = interieur_laiterie7(); s.rendu().convert('RGB').save(os.path.join(o, 'gab_axe_int.png')); print('gabarits ok')
