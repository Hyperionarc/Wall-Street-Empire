#!/usr/bin/env python3
"""LAITERIE v3 : dossier de conception + gabarit EXTÉRIEUR (un seul fichier, source unique pour l'extérieur, l'intérieur et les contrôles).
Plan 60 x 60 m (6 x 6 cases de 10 m). u vers le bas-droite de l'écran, v vers le bas-gauche. Rien n'est écrit dans un fichier existant.

Références de Rémy reprises (références_remy/) : stabulation TRÈS longue, grise et claire (toit gris, murs clairs) ; bâtiment de traite perpendiculaire formant un L avec la stabulation,
cour d'herbe au milieu ; TROIS silos couloirs en béton parallèles, identiques, avec tracteur ; rangée de niches à veaux blanches ; hangar à matériel ; route d'accès au bord.
Recherche : RECHERCHE_LAITERIE.md.      /root/imggen/venv/bin/python scenes_laiterie3.py
"""
import math, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
from dossiers_fermes import HERBE

CLE = (205, 205, 205)
BETON = (176, 176, 170); ASPHALTE = (92, 94, 98); GRAVIER = (168, 160, 146); INOX = (190, 194, 198); BLANC = (238, 238, 232)
MUR = (222, 218, 206); TOIT = (136, 140, 142); VERT_BARRIERE = (60, 150, 96)

# ------------------------------------------------------------------ DOSSIER DE CONCEPTION (mètres)
D = dict(
    nom='fcattle', emprise=(6, 6),
    stab=dict(u0=42.0, u1=56.0, v0=12.0, v1=46.0, egout=4.5, faite=7.4, mur=MUR, toit=TOIT),           # stabulation longue le long de v : 34 x 14 m, 2 portes seulement sur le pignon avant
    traite=dict(u0=28.0, u1=42.0, v0=34.0, v1=46.0, egout=4.0, faite=6.3, mur=MUR, toit=TOIT),          # bâtiment de traite (salle rotative DANS le bâtiment) perpendiculaire : L avec la stabulation
    laiterie=dict(u0=21.0, u1=28.0, v0=36.0, v1=46.0, egout=3.4, faite=4.2, mur=BLANC, toit=(150, 154, 156)),   # local du tank, collé au bâtiment de traite
    port_lait=(23.6, 46.0, 1.1),                                                                          # prise de transfert du lait sur le mur de la laiterie
    aire_collecte=[(19.0, 46.0), (36.0, 46.0), (36.0, 54.8), (19.0, 54.8)],                                # béton, devant la laiterie
    route=[(0.0, 56.0), (60.0, 56.0), (60.0, 60.0), (0.0, 60.0)],
    silos=dict(n=3, u0=1.0, larg=5.4, mur=0.3, v0=15.5, v1=35.5, h_mur=2.4, h_ens=3.0),                    # 3 silos couloirs IDENTIQUES, parallèles, ouverts vers +v
    tracteur=('tracteur', 17.0, 45.5, 'v', 1.0), remorque=('remorque_balles', 17.0, 40.0, 'v', 1.0),
    camion=('camion_citerne', 27.4, 48.4, 'u', 1.0),                                                       # cabine vers +u, arrière (prise) du côté de la laiterie
    hangar=dict(u0=1.0, u1=13.0, v0=49.5, v1=55.0, egout=4.0, faite=5.4, mur=MUR, toit=(120, 126, 128)),
    balles=dict(u0=19.6, v=30.6, bas=5),                                                                   # pyramide 5 + 4 + 3 (3 de haut au plus)
    niches=dict(u0=37.0, v=51.6, n=6, pas=1.6),                                                            # niches à veaux
    fosse=dict(u0=47.0, u1=59.0, v0=49.5, v1=54.6),                                                        # fosse / lagune à lisier, tuyau depuis le pignon de la stabulation
    parc=[(0, 0), (56, 0), (56, 11), (42, 11), (42, 28), (17.5, 28), (17.5, 14), (0, 14)],                 # pré clos
    aire_attente=[(30.0, 28.0), (42.0, 28.0), (42.0, 34.0), (30.0, 34.0)],                                 # parc d'attente béton clôturé devant le mur arrière du bâtiment de traite
    abreuvoirs=[(26.0, 19.5, 0.0), (9.0, 7.0, 0.0), (48.0, 5.0, 0.0)],                                      # longs bacs à eau (u, v, cap)
    rateliers=[(34.0, 22.0), (22.0, 9.5), (40.0, 6.0)],                                                    # râteliers à balle ronde
    ouvriers=[(22.6, 47.6), (12.0, 44.0), (29.0, 30.0)],
    E_vache=1.6, E_ouvrier=1.6, n_vaches=(30, 40),
)

# équipements : (libellé, visible dehors, visible dedans)
EQUIPEMENTS = [
    ('Stabulation à logettes TRÈS longue (34 x 14 m), toit gris à 2 pans, murs clairs, faîtage ouvert, 2 portes seulement sur le pignon', True, True),
    ('Couloir d\'alimentation central en terre/fourrage, barrières (cornadis) VERTES, vaches alignées tête dans l\'auge de chaque côté', False, True),
    ('Logettes + couloirs raclés', False, True),
    ('Bâtiment de traite perpendiculaire (L avec la stabulation), même toit gris : la salle de traite rotative est À L\'INTÉRIEUR (jamais un cône)', True, True),
    ('Salle de traite rotative : carrousel circulaire, ≥ 20 vaches la tête vers l\'extérieur, garde-corps, bras de traite BLEUS, sol clair, ouvrier au centre', False, True),
    ('Laiterie attenante (local blanc) : tank à lait inox relié à la salle de traite par un tuyau', True, True),
    ('Aire de collecte en béton + prise de transfert sur le mur de la laiterie + camion-citerne (une cabine) collé au mur', True, False),
    ('Aire d\'attente clôturée (béton) devant le bâtiment de traite, accès au pré', True, False),
    ('3 silos couloirs en béton, parallèles et IDENTIQUES, ouverts vers la cour + tracteur et remorque devant', True, False),
    ('Pyramide de balles rondes (5 + 4 + 3, 3 de haut au plus)', True, False),
    ('Fosse à lisier clôturée, tuyau depuis le pignon de la stabulation', True, False),
    ('Rangée de 6 niches à veaux blanches', True, False),
    ('Hangar à matériel', True, False),
    ('Route d\'accès (asphalte, ligne d\'axe) le long du bord ; chemin vers l\'aire de collecte', True, False),
    ('Pré clos (herbe) : 3 abreuvoirs complets (bac + tuyau d\'eau), 3 râteliers à balle ronde, 30 à 40 vaches debout ou en train de brouter', True, False),
    ('Ouvriers (≥ 2) : au camion, au tracteur, à l\'aire d\'attente', True, False),
]


def aire(P):
    return 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))))


def dans_poly(P, u, v):
    c = False
    for i in range(len(P)):
        (a, b), (c2, d) = P[i], P[(i + 1) % len(P)]
        if (b > v) != (d > v) and u < (c2 - a) * (v - b) / (d - b) + a: c = not c
    return c


def _camera():
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    return Cam(w, h, wc, W_, H_, marge_bas=24)


def _vide(s, u0, v0, u1, v1, col, h=0.0):
    s.plat(u0, v0, u1, v1, col)


def exterieur_laiterie3(avec_vehicules=False):
    cam = _camera(); s = Scene3(cam, fond=CLE, sol=HERBE); meta = dict(vehicules=[], zones={})
    S, T_, L_ = D['stab'], D['traite'], D['laiterie']
    # ---------------- sols plats
    ro = D['route']; s.plat(ro[0][0], ro[0][1], ro[2][0], ro[2][1], ASPHALTE)
    for k in range(10): s.plat(1.5 + 6 * k, 57.9, 4.5 + 6 * k, 58.2, (226, 222, 200))
    ac = D['aire_collecte']; s.plat(ac[0][0], ac[0][1], ac[2][0], ac[2][1], BETON)
    s.plat(18.0, 46.0, 36.0, 56.0, BETON) if False else None
    s.plat(0.8, 36.0, 19.0, 56.0, GRAVIER)                                   # cour devant les silos et le hangar (gravier)
    s.plat(36.0, 46.0, 46.0, 56.0, GRAVIER)                                  # cour des niches
    s.plat(46.0, 46.0, 60.0, 56.0, GRAVIER) if False else None
    aa = D['aire_attente']; s.plat(aa[0][0], aa[0][1], aa[2][0], aa[2][1], BETON)
    s.plat(50.2, 46.0, 51.8, 49.6, BETON)                                    # caniveau / tuyau à lisier du pignon vers la fosse
    s.plat(56.0, 46.0, 60.0, 56.0, GRAVIER)                                  # chemin vers la route (bord u = 60)
    # ---------------- pré clos : clôture, abreuvoirs, râteliers
    P = D['parc']
    for a_, b_ in zip(P, P[1:] + P[:1]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 4))
        for k in range(n_):
            if (a_[0] == b_[0] == 56 and 0 <= a_[1] <= 11) and False: continue
            s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=1.3, col=(120, 100, 80))
    for k in range(4):                                                       # parc d'attente béton clôturé (côté pré et côtés)
        pass
    A = aa; s.barriere([(A[0][0], A[0][1]), (A[1][0], A[1][1])], h=1.4, col=(110, 112, 116))
    s.barriere([(A[0][0], A[0][1]), (A[3][0], A[3][1])], h=1.4, col=(110, 112, 116))
    occ = []
    for (au, av, th) in D['abreuvoirs']:                                     # long bac à eau : cuve béton gris clair, eau bleue, pieds, tuyau d'eau + flotteur
        s.obox(au, av, 0.0, 3.6, 0.9, 0.62, th, (150, 152, 154), toit=(70, 130, 190), prof=au + av + 0.8)
        s.obox(au, av, 0.62, 3.2, 0.5, 0.02, th, (70, 130, 190), toit=(88, 150, 210), prof=au + av + 0.9)
        s.ecyl((au - 1.7, av - 0.8, 0), (au - 1.7, av - 0.8, 0.8), 0.05, (110, 114, 118), prof=au + av + 0.7)
        s.tube((au - 1.7, av - 0.8, 0.8), (au - 1.0, av - 0.4, 0.62), 5, (110, 114, 118), prof=au + av + 1.0)
        occ.append(('abreuvoir', [(au - 1.9, av - 0.6), (au + 1.9, av + 0.6)], 0.9))
    for (fu, fv) in D['rateliers']:                                          # râtelier : anneau galvanisé autour d'une balle ronde de foin
        s.ecyl((fu, fv, 0.0), (fu, fv, 1.2), 0.78, (200, 170, 92), prof=fu + fv + 0.2, capcol=(214, 184, 106))
        for k in range(8):
            a_ = k * math.pi / 4; s.ecyl((fu + 1.15 * math.cos(a_), fv + 1.15 * math.sin(a_), 0), (fu + 1.15 * math.cos(a_), fv + 1.15 * math.sin(a_), 1.35), 0.04, (170, 174, 178), prof=fu + fv + 0.4 + 0.3 * math.sin(a_))
        s.ecyl((fu, fv, 1.3), (fu, fv, 1.35), 1.18, (170, 174, 178), prof=fu + fv + 0.9, capcol=(190, 194, 198))
        occ.append(('ratelier', [(fu - 1.3, fv - 1.3), (fu + 1.3, fv + 1.3)], 1.4))
    # ---------------- silos couloirs : 3 identiques
    sc_ = D['silos']; sl = []
    for i in range(sc_['n']):
        u0 = sc_['u0'] + i * (sc_['larg'] + sc_['mur']); u1 = u0 + sc_['larg']
        s.boite(u0 + 0.35, sc_['v0'], u1 - 0.35, sc_['v1'], 0.0, sc_['h_ens'], (176, 164, 78), toit=(46, 74, 50))          # ensilage bâché (dessus noir-vert), face d'attaque jaune-vert côté +v
        s.boite(u0, sc_['v0'], u0 + 0.35, sc_['v1'], 0.0, sc_['h_mur'], (184, 182, 176))                                    # mur béton gauche
        s.boite(u1 - 0.35, sc_['v0'], u1, sc_['v1'], 0.0, sc_['h_mur'], (184, 182, 176))                                    # mur béton droit
        s.boite(u0, sc_['v0'] - 0.35, u1, sc_['v0'], 0.0, sc_['h_mur'], (184, 182, 176))                                    # fond fermé
        for uc_ in (u0 + 1.3, (u0 + u1) / 2, u1 - 1.3):                                                                      # pneus posés sur la bâche (3 files)
            for k_ in range(15): s.ecyl((uc_, sc_['v0'] + 0.9 + 1.25 * k_, sc_['h_ens']), (uc_, sc_['v0'] + 0.9 + 1.25 * k_, sc_['h_ens'] + 0.2), 0.3, (22, 22, 24), prof=uc_ + sc_['v0'] + 0.9 + 1.25 * k_ + 0.5)
        sl.append((u0, u1)); occ.append(('silo_couloir', [(u0, sc_['v0'] - 0.35), (u1, sc_['v1'])], sc_['h_ens']))
    meta['silos'] = sl
    # ---------------- bâtiments
    s.batiment(S['u0'], S['v0'], S['u1'], S['v1'], S['egout'], S['faite'], S['mur'], S['toit'], axe='v')
    dep = (S['u0'] + S['u1'] + S['v0'] + S['v1']) / 2 + 0.01
    vm = (S['u0'] + S['u1']) / 2
    s.quad([(46.5, S['v1'] + 0.02, 0), (51.5, S['v1'] + 0.02, 0), (51.5, S['v1'] + 0.02, 4.0), (46.5, S['v1'] + 0.02, 4.0)], (62, 58, 54), dep + 5)         # grande porte du couloir d'alimentation (centre du pignon)
    s.quad([(43.0, S['v1'] + 0.02, 0), (44.4, S['v1'] + 0.02, 0), (44.4, S['v1'] + 0.02, 2.2), (43.0, S['v1'] + 0.02, 2.2)], (62, 58, 54), dep + 5)           # porte piéton
    for k in range(5):                                                       # bandeau de ventilation (filet brise-vent) sur le long pan +u
        v_a = S['v0'] + 1.5 + k * 6.6
        s.quad([(S['u1'] + 0.02, v_a, 2.4), (S['u1'] + 0.02, v_a + 5.2, 2.4), (S['u1'] + 0.02, v_a + 5.2, 4.1), (S['u1'] + 0.02, v_a, 4.1)], (96, 112, 122), dep + 5)
    for k in range(6):                                                       # lanterneaux de faîtage
        s.obox(vm, S['v0'] + 3 + k * 5.6, S['faite'], 0.7, 1.8, 0.55, 0, (160, 164, 166), toit=(176, 180, 182), prof=1.0)
    s.batiment(T_['u0'], T_['v0'], T_['u1'], T_['v1'], T_['egout'], T_['faite'], T_['mur'], T_['toit'], axe='u')
    dt = (T_['u0'] + T_['u1'] + T_['v0'] + T_['v1']) / 2 + 0.01
    s.quad([(37.0, T_['v1'] + 0.02, 0), (40.2, T_['v1'] + 0.02, 0), (40.2, T_['v1'] + 0.02, 2.9), (37.0, T_['v1'] + 0.02, 2.9)], (62, 58, 54), dt + 5)    # porte de sortie des vaches
    s.quad([(29.0, T_['v1'] + 0.02, 1.9), (35.5, T_['v1'] + 0.02, 1.9), (35.5, T_['v1'] + 0.02, 3.1), (29.0, T_['v1'] + 0.02, 3.1)], (96, 112, 122), dt + 5)   # bandeau vitré (salle de traite)
    s.batiment(L_['u0'], L_['v0'], L_['u1'], L_['v1'], L_['egout'], L_['faite'], L_['mur'], L_['toit'], axe='u')
    dl = (L_['u0'] + L_['u1'] + L_['v0'] + L_['v1']) / 2 + 0.01
    s.quad([(22.0, L_['v1'] + 0.02, 0), (24.3, L_['v1'] + 0.02, 0), (24.3, L_['v1'] + 0.02, 2.3), (22.0, L_['v1'] + 0.02, 2.3)], (150, 154, 158), dl + 5)    # porte de la laiterie
    s.quad([(25.4, L_['v1'] + 0.02, 1.7), (27.0, L_['v1'] + 0.02, 1.7), (27.0, L_['v1'] + 0.02, 2.7), (25.4, L_['v1'] + 0.02, 2.7)], (110, 120, 130), dl + 5)  # persienne
    pu, pv, pz = D['port_lait']
    s.ecyl((pu, pv, pz), (pu, pv + 0.9, pz), 0.12, INOX, prof=pu + pv + 3)                                               # prise de transfert du lait (inox)
    s.obox(pu, pv + 0.1, pz - 0.25, 0.5, 0.2, 0.5, 0, (170, 174, 178), toit=INOX, prof=pu + pv + 2.5)
    s.ecyl((25.0, 41.0, L_['faite']), (25.0, 41.0, L_['faite'] + 1.4), 0.15, INOX, prof=25 + 41 + 2)                       # cheminée inox de la laiterie
    # ---------------- hangar à matériel
    H = D['hangar']; s.batiment(H['u0'], H['v0'], H['u1'], H['v1'], H['egout'], H['faite'], H['mur'], H['toit'], axe='u')
    s.quad([(3.0, H['v1'] + 0.02, 0), (8.5, H['v1'] + 0.02, 0), (8.5, H['v1'] + 0.02, 3.7), (3.0, H['v1'] + 0.02, 3.7)], (62, 58, 54), (H['u0'] + H['u1'] + H['v0'] + H['v1']) / 2 + 5)
    # ---------------- balles rondes : pyramide 5-4-3 (axe le long de v, face ronde visible)
    B = D['balles']; r = 0.62; z = 0.0; d_ = 2 * r + 0.04
    for etage, n in enumerate((5, 4, 3)):
        for k in range(n):
            u = B['u0'] + (k + 0.5 * etage) * d_ + r; zc = r + etage * 1.04
            s.ecyl((u, B['v'] - 0.6, zc), (u, B['v'] + 0.6, zc), r, (205, 178, 96), prof=u + B['v'] + 0.4 + etage * 0.3, capcol=(222, 196, 112))
    occ.append(('balles', [(B['u0'], B['v'] - 0.7), (B['u0'] + 5 * d_ + 0.3, B['v'] + 0.7)], 3.0))
    # ---------------- niches à veaux : 6 niches blanches en rangée
    N = D['niches']
    for k in range(N['n']):
        u = N['u0'] + k * N['pas'] + 0.8
        s.obox(u, N['v'], 0, 1.3, 1.8, 1.15, 0, (240, 240, 236), toit=(250, 250, 246), prof=u + N['v'])
        s.quad([(u - 0.35, N['v'] + 0.92, 0), (u + 0.35, N['v'] + 0.92, 0), (u + 0.35, N['v'] + 0.92, 0.75), (u - 0.35, N['v'] + 0.92, 0.75)], (40, 40, 40), u + N['v'] + 1.5)
    occ.append(('niches', [(N['u0'], N['v'] - 0.9), (N['u0'] + N['n'] * N['pas'] + 0.2, N['v'] + 0.9)], 1.2))
    # ---------------- fosse à lisier clôturée
    F = D['fosse']
    s.plat(F['u0'] - 1.2, F['v0'] - 1.0, F['u1'] + 1.2, F['v1'] + 1.0, (118, 124, 78))                                  # talus (herbe) autour de la fosse
    s.plat(F['u0'], F['v0'], F['u1'], F['v1'], (74, 62, 42))                                                              # lisier brun
    for a_, b_ in (((F['u0'] - 1.4, F['v0'] - 1.2), (F['u1'] + 1.4, F['v0'] - 1.2)), ((F['u1'] + 1.4, F['v0'] - 1.2), (F['u1'] + 1.4, F['v1'] + 1.2)),
                   ((F['u1'] + 1.4, F['v1'] + 1.2), (F['u0'] - 1.4, F['v1'] + 1.2)), ((F['u0'] - 1.4, F['v1'] + 1.2), (F['u0'] - 1.4, F['v0'] - 1.2))):
        s.barriere([a_, b_], h=1.2, col=(120, 120, 124))
    s.tube((50.9, 46.4, 0.5), (50.9, 49.4, 0.2), 8, (100, 104, 108), prof=50.9 + 47)                                      # tuyau du pignon vers la fosse
    occ.append(('fosse', [(F['u0'] - 1.4, F['v0'] - 1.2), (F['u1'] + 1.4, F['v1'] + 1.2)], 1.2))
    # ---------------- occulteurs et méta
    occ.insert(0, ('stabulation', [(S['u0'], S['v0']), (S['u1'], S['v1'])], S['faite']))
    occ.insert(1, ('traite', [(T_['u0'], T_['v0']), (T_['u1'], T_['v1'])], T_['faite']))
    occ.insert(2, ('laiterie', [(L_['u0'], L_['v0']), (L_['u1'], L_['v1'])], L_['faite']))
    occ.append(('hangar', [(H['u0'], H['v0']), (H['u1'], H['v1'])], H['faite']))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['aire_attente'] = aa; meta['aire_collecte'] = ac; meta['route'] = ro
    meta['vehicules'] = [dict(nom=D['camion'][0], u=D['camion'][1], v=D['camion'][2], axe=D['camion'][3], facteur=D['camion'][4]),
                         dict(nom=D['tracteur'][0], u=D['tracteur'][1], v=D['tracteur'][2], axe=D['tracteur'][3], facteur=D['tracteur'][4]),
                         dict(nom=D['remorque'][0], u=D['remorque'][1], v=D['remorque'][2], axe=D['remorque'][3], facteur=D['remorque'][4])]
    meta['equipements_gabarit'] = ['stabulation', 'traite', 'laiterie', 'aire_collecte', 'silos_couloirs', 'balles', 'fosse', 'niches', 'hangar', 'route', 'parc', 'abreuvoirs', 'rateliers', 'aire_attente']
    return s, meta


if __name__ == '__main__':
    s, m = exterieur_laiterie3(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v4'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'gab_laiterie3_ext.png'))
    print('parc %.1f %%' % (100 * aire(D['parc']) / (s.cam.Lu * s.cam.Lv)))
