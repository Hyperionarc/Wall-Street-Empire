#!/usr/bin/env python3
"""LAITERIE « DANS L'AXE » v2 (ext v8 / int v9) : UN seul grand bâtiment long (stabulation 4 rangs + salle de traite dans l'axe, au bout), aile perpendiculaire = tanks + local technique.
SOURCE UNIQUE du plan (constantes, circulation, contrôles, schéma).  Parcelle 60 x 60 m ; u -> bas-droite, v -> bas-gauche ; mètres.   /root/imggen/venv/bin/python scenes_laiterie_axe.py
Corrections du ré-audit du plan (ee67321) :
  C1  abreuvoirs sortis de l'axe : un abreuvoir remplace la dernière logette d'un bloc, collé au bord du passage (qui reste libre sur 3,2 m) ;
  M1  plus d'entonnoir : DEUX couloirs de 3,2 m (prolongement exact de A1 et A2) qui se rejoignent en un goulot de 1,4 m devant le carrousel (aucune surface libre) ;
  M2  passages 3,2 m libres ; M3  le flux post-traite vers le paddock a SON couloir (sortie ouest -> couloir sud -> porte sud-est -> couloir clôturé -> paddock), sans croiser le flux d'entrée ;
  M4  tous les couloirs >= 3,0 m (F1/F3 à 3,0 m), porte fourrage (mur nord sur F1/F2/F3 + porte est du passage 1) ; carrousel à 3,9 m du mur sud (couloir sud entre les deux) ;
  m2  triangles morts affectés (local vétérinaire / boxes de soins) ; m3  cuves 2 x 3,4 m3 ; m6  clé `aire_attente` renommée `paddock`.
Le vérificateur (verifier_circulation) : logettes FERMÉES, allées d'alimentation non marchables, 4-connexité, érosion 0,3 m, ALLER et RETOUR pour chaque logette, largeurs mesurées par transformée de distance."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)

BLANC = (232, 232, 228); MUR = (214, 200, 168); TOIT = (96, 100, 104); GALVA = (176, 182, 188); INOX = (200, 206, 212)

# ------------------------------------------------------------------ bâtiment unique
STAB = dict(u0=20.0, u1=46.8, v0=3.0, v1=55.8, egout=5.4, faite=8.8, mur=MUR, toit=TOIT)       # 26,8 x 52,8 m ; intérieur u 20,3..46,5 / v 3,3..55,5
IN = dict(u0=20.3, u1=46.5, v0=3.3, v1=55.5)
BARN_V1 = 38.1                                                                                    # fin de l'étable ; salle de traite v 38,1..55,5
BANDES = [('F1', 20.3, 23.3), ('R1', 23.3, 25.8), ('A1', 25.8, 29.0), ('R2', 29.0, 31.5), ('F2', 31.5, 35.3), ('R3', 35.3, 37.8), ('A2', 37.8, 41.0), ('R4', 41.0, 43.5), ('F3', 43.5, 46.5)]
BU = {n: (a, b) for n, a, b in BANDES}
CORNADIS = (23.3, 31.5, 35.3, 43.5)
LOG_W = 1.2
BLOCS = [(3.3, 7), (14.9, 7), (26.5, 7)]                                                          # (v0, nb de logettes)
CP = [(11.7, 14.9), (23.3, 26.5)]                                                                 # passages transversaux (3,2 m)
ALLEE_BOUT = (34.9, 38.1)
RANGS = {'R1': ((23.3 + 25.8) / 2, math.pi, 'A1'), 'R2': ((29.0 + 31.5) / 2, 0.0, 'A1'), 'R3': ((35.3 + 37.8) / 2, math.pi, 'A2'), 'R4': ((41.0 + 43.5) / 2, 0.0, 'A2')}
# abreuvoirs : ALCOVES de 2 logettes (2,4 m de profondeur) retirées en bout de bloc, côté passage ; auge 2,4 x 0,5 m au FOND de l'alcôve : la vache boit dans l'alcôve (pas de slalom, passage libre 3,2 m)
ABREUV_SLOTS = [('R2', 0, 5), ('R2', 0, 6), ('R3', 1, 0), ('R3', 1, 1), ('R3', 1, 5), ('R3', 1, 6), ('R2', 2, 0), ('R2', 2, 1)]
ALCOVES = []; ABREUVOIRS_INT = []          # (u0, v0, u1, v1) ; auges (fond de l'alcôve)
for (r_, b_, i_) in ABREUV_SLOTS[::2]:
    a_, b2_ = BU[r_]; v0_ = BLOCS[b_][0] + LOG_W * i_; v1_ = v0_ + 2 * LOG_W
    ALCOVES.append((a_, v0_, b2_, v1_)); fond_nord = (i_ > 0)          # bout de bloc (i=5) : passage au sud, fond au nord ; début de bloc (i=0) : passage au nord, fond au sud
    ABREUVOIRS_INT.append((a_ + 0.05, v0_, b2_ - 0.05, v0_ + 0.5) if fond_nord else (a_ + 0.05, v1_ - 0.5, b2_ - 0.05, v1_))
LOCAL_VETO = (23.9, 41.3, 28.0, 44.9)                                                             # triangle ouest affecté : local vétérinaire / consommables
SOINS = [(41.9, 43.6, 46.1, 48.4), (41.9, 49.0, 46.1, 51.6)]                                       # boxes de soins / vêlage (est du carrousel)
SOINS_LANE = (38.4, 43.6, 41.6, 52.1)                                                              # couloir (3,2 m) d'accès aux boxes, ouvert sur le couloir sud

# ------------------------------------------------------------------ salle de traite (même bâtiment)
CARRE = dict(cu=33.4, cv=47.2, R=4.4, r_in=2.0, nb=16, h=0.8, entree=-math.pi / 2, sortie=math.pi)   # entrée au nord, sortie à l'ouest (270 degrés de tour)
GOULOT = (32.7, 41.4, 34.1, 43.3)                                                                  # 1,4 m, portillon d'entrée (bleu) à v = 42,3
PORTILLON_V = 42.3
RUBAN_W = 3.2
A1S = [(27.4, 37.9), (27.4, 38.9), (33.4, 41.3)]                                                   # axes des deux couloirs qui prolongent A1 et A2
A2S = [(39.4, 37.9), (39.4, 38.9), (33.4, 41.3)]
EXIT_LANE = (23.6, 45.6, 29.8, 48.8)                                                               # sortie du carrousel (ouest)
COUL_OUEST = (20.4, 37.9, 23.6, 55.3)                                                              # couloir de retour le long du mur ouest, 3,2 m
GATE_TRI_V = 44.6                                                                                  # porte de tri (bleue) : ferme le bras nord (retour étable) ou le bras sud (paddock)
COUL_SUD = (20.4, 52.1, 46.5, 55.3)                                                                # couloir post-traite vers le paddock, 3,2 m, sous le carrousel
PORTE_SE = (52.1, 55.3)                                                                            # porte du mur est (v0, v1) -> couloir clôturé
LANE_EST = (46.8, 44.8, 50.0, 55.3)
PORTE_PADDOCK2 = (23.3, 26.5)                                                                      # porte du mur est dans le passage 2 : sortie libre vers le paddock (hors flux de traite)
LANE_P2 = (46.8, 23.3, 50.0, 26.5)
PADDOCK = (50.0, 22.0, 59.5, 48.0)
PORTAIL = (44.8, 48.0, 50.0)                                                                       # portail 3,2 m du couloir sud-est dans la clôture ouest du paddock : v0, v1, u
PORTAIL2 = (23.3, 26.5, 50.0)
PORTE_FOURRAGE_EST = CP[0]                                                                         # grande porte du mur est dans le passage 1 (tracteur / mélangeuse)
PORTES_NORD = [(21.8 - 1.5, 21.8 + 1.5), (33.4 - 1.5, 33.4 + 1.5), (45.0 - 1.5, 45.0 + 1.5)]            # portes de livraison du fourrage, mur nord : 3,0 m, centrées sur les bandes F1 / F2 / F3
PIGNON_PORTE = (28.0, 31.0)
TRAIT_PARTITION_V = BARN_V1                                                                        # cloison basse étable / salle de traite
OUV_PARTITION = [(20.4, 23.6), BU['A1'], BU['A2']]                                                 # seules ouvertures : couloir ouest, A1, A2

# ------------------------------------------------------------------ aile perpendiculaire : tanks + local technique
LAITERIE = dict(u0=6.0, u1=20.0, v0=44.0, v1=53.5, egout=7.0, faite=8.4, mur=BLANC, toit=(150, 154, 156))      # P1 : local des tanks haut (tanks verticaux de 5,2 m + dôme)
TANKS = (7.9, 11.7, 15.5)                                                                          # P1 rev3 : 3 grands tanks VERTICAUX inox (u des axes), Ø2,8 m x 5,2 m (32 m3 pièce, ~96 000 L au total = CHOIX VISUEL : le besoin réel de ~76 vaches est de 5-10 m3) ; 1,0 m libre entre tanks
TANK_R = 1.4; TANK_L = 5.2; TANK_V0 = 46.6                                                         # rayon, hauteur de virole, v de l'axe
CAB_TECH = [(18.4, 45.4, 1.8, 1.1)]                                                                # armoire technique (tanks) ; tout le reste du local = aire de travail
NURSERIE = dict(u0=0.9, u1=6.0, v0=44.0, v1=53.5, egout=3.0, faite=4.2, mur=BLANC, toit=(150, 154, 156))   # petit bâtiment attenant à l'OUEST de l'aile du lait (hygiène : pas de veaux dans le local des tanks)
VEAUX_PENS = [(1.2, 44.8 + 1.3 * k, 2.7, 44.8 + 1.3 * (k + 1)) for k in range(6)]                  # 6 cases individuelles le long du mur ouest de la nurserie (paille), couloir de travail à l'est
PREP_VEAUX = (5.0, 50.2, 5.9, 52.0)                                                                # table de préparation du lait, CONTRE le mur est de la nurserie (couloir de travail libre : 2,3 m)
PORTE_NURSERIE = (6.0, 52.2, 53.1)                                                                 # porte de communication aile <-> nurserie : 0,9 m x 2,1 m, vantail plein (u, v0, v1)
TRAPPE_LAIT = (6.0, 48.6)                                                                          # trappe 0,4 x 0,4 m dans le mur (z 0,8-1,2) : le seul passage du tuyau de lait
ROBINET_TANK = (6.9, 48.5)                                                                         # soutirage du lait sur la nourrice, côté ouest
TUYAU_LAIT_Z = 4.6                                                                                 # conduite de lait : 4,6 m au-dessus du sol, sur potences (>= 3 m exigé)
TUYAU_LAIT_V = 49.0

D = dict(
    nom='fcattle_axe', emprise=(6, 6), stab=STAB, laiterie=LAITERIE, port_lait=(7.6, 53.5, 1.1),
    aire_collecte=[(0.0, 53.5), (32.0, 53.5), (32.0, 57.0), (0.0, 57.0)], route=[(0.0, 57.0), (60.0, 57.0), (60.0, 60.0), (0.0, 60.0)],
    silos=dict(n=3, u0=0.6, larg=5.4, mur=0.3, v0=1.0, v1=13.5, h_mur=2.4, h_ens=3.0),
    tracteur=('tracteur', 55.8, 13.3, 'u', 1.0), remorque=('remorque_balles', 51.4, 13.3, 'u', 1.0), camion=('camion_citerne', 13.0, 55.0, 'u', 0.85),
    hangar=dict(u0=1.0, u1=13.0, v0=22.0, v1=27.5, egout=4.0, faite=5.4, mur=MUR, toit=(120, 126, 128)),
    niches=dict(u0=51.5, v=52.2, n=5, pas=1.6), fosse=dict(u0=48.0, u1=58.0, v0=3.0, v1=9.0),
    paddock=PADDOCK, abreuvoirs=[(56.0, 29.0, 0.0), (56.0, 41.0, 0.0)], rateliers=[(53.5, 25.5), (53.8, 44.0)],
    E_vache=1.0, E_ouvrier=1.0,
)


def logettes():
    out = []
    for r, (uc, cap, al) in RANGS.items():
        for b, (v0, nb) in enumerate(BLOCS):
            for i in range(nb):
                if (r, b, i) in ABREUV_SLOTS: continue
                out.append(dict(rang=r, bloc=b, i=i, u=uc, v=v0 + LOG_W * (i + 0.5), cap=cap, allee=al))
    return out


# ------------------------------------------------------------------ grille de circulation (10 cm)
PAS = 0.1; NU = int(62 / PAS); NV = int(60 / PAS)


def _rect(G, r, val=True):
    u0, v0, u1, v1 = r; G[int(round(v0 / PAS)):int(round(v1 / PAS)), int(round(u0 / PAS)):int(round(u1 / PAS))] = val


def _poly(G, pts, val=True):
    im = Image.new('L', (NU, NV), 0); ImageDraw.Draw(im).polygon([(u / PAS, v / PAS) for (u, v) in pts], fill=1); G[np.asarray(im).astype(bool)] = val


def ruban(axe, w=RUBAN_W):
    """Polygone (miter) d'un ruban de largeur w autour de la ligne brisée axe."""
    n = len(axe); L, R = [], []
    for i, p in enumerate(axe):
        if i == 0: d = (axe[1][0] - p[0], axe[1][1] - p[1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); nm = (-d[1], d[0]); m = 1.0
        elif i == n - 1: d = (p[0] - axe[i - 1][0], p[1] - axe[i - 1][1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); nm = (-d[1], d[0]); m = 1.0
        else:
            d1 = (p[0] - axe[i - 1][0], p[1] - axe[i - 1][1]); l1 = math.hypot(*d1); d1 = (d1[0] / l1, d1[1] / l1)
            d2 = (axe[i + 1][0] - p[0], axe[i + 1][1] - p[1]); l2 = math.hypot(*d2); d2 = (d2[0] / l2, d2[1] / l2)
            nm = (-(d1[1] + d2[1]), d1[0] + d2[0]); l = math.hypot(*nm); nm = (nm[0] / l, nm[1] / l); m = 1.0 / max(0.3, nm[0] * (-d1[1]) + nm[1] * d1[0])
        L.append((p[0] + nm[0] * w / 2 * m, p[1] + nm[1] * w / 2 * m)); R.append((p[0] - nm[0] * w / 2 * m, p[1] - nm[1] * w / 2 * m))
    return L + R[::-1]


def zones():
    """Masques nommés (bool, NV x NU)."""
    Z = {}
    def z(n): Z[n] = np.zeros((NV, NU), bool); return Z[n]
    g = z('A');  [_rect(g, (BU[n][0], IN['v0'], BU[n][1], BARN_V1 + 0.1)) for n in ('A1', 'A2')]
    g = z('passages'); [_rect(g, (IN['u0'], a, IN['u1'], b)) for (a, b) in CP]
    g = z('bout'); _rect(g, (IN['u0'], ALLEE_BOUT[0], IN['u1'], ALLEE_BOUT[1]))
    g = z('funnel'); _poly(g, ruban(A1S)); _poly(g, ruban(A2S)); _rect(g, GOULOT)
    h = z('mouth')
    g = z('carrousel'); cu, cv, R, ri = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['r_in']
    yy, xx = np.mgrid[0:NV, 0:NU]; rr = np.hypot((xx + 0.5) * PAS - cu, (yy + 0.5) * PAS - cv); g[(rr > ri + 0.45) & (rr < R - 0.25)] = True
    g = z('exit'); _rect(g, EXIT_LANE)
    g = z('ouest'); _rect(g, COUL_OUEST)
    g = z('sud'); _rect(g, COUL_SUD); _rect(g, (IN['u1'] - 0.1, PORTE_SE[0], IN['u1'] + 0.4, PORTE_SE[1]))
    g = z('lane'); _rect(g, LANE_EST)
    g = z('paddock'); _rect(g, PADDOCK); _rect(g, (PORTAIL[2] - 0.3, PORTAIL[0], PORTAIL[2] + 0.4, PORTAIL[1]))
    g = z('p2'); _rect(g, (IN['u1'] - 0.1, PORTE_PADDOCK2[0], IN['u1'] + 0.4, PORTE_PADDOCK2[1])); _rect(g, LANE_P2); _rect(g, (PORTAIL2[2] - 0.3, PORTAIL2[0], PORTAIL2[2] + 0.4, PORTAIL2[1]))
    g = z('soins_lane'); _rect(g, SOINS_LANE)
    return Z


OBSTACLES_EXTRA = []      # pour les contre-épreuves (ex. un abreuvoir posé sur l'embouchure d'une allée)


# ------------------------------------------------------------------ OUVERTURES : source UNIQUE (extérieur ET intérieur lisent cette liste) ; (id, libellé, a, b, hauteur) ; a..b = intervalle le long du mur
OUV_EST = [('E1', 'porte fourrage coulissante (tracteur / mélangeuse)', CP[0][0], CP[0][1], 3.8), ('E2', 'porte du passage 2 (sortie libre vers le paddock)', PORTE_PADDOCK2[0], PORTE_PADDOCK2[1], 3.2),
           ('E3', 'porte des vaches SE (couloir clôturé)', PORTE_SE[0], PORTE_SE[1], 3.2)]
OUV_SUD = [('S1', 'porte du personnel (salle de traite)', PIGNON_PORTE[0], PIGNON_PORTE[1], 2.9)]
OUV_NORD = [('N%d' % (k + 1), 'porte de livraison du fourrage', a, b, 3.6) for k, (a, b) in enumerate(PORTES_NORD)]
OUV_AILE_SUD = [('A1', 'porte roulante du local des tanks', 15.5, 18.5, 3.2)]
OUV_NURS_SUD = [('R1', 'porte de la nurserie', 3.2, 4.6, 2.2)]
FEN_SUD = [(33.0, 36.6, 1.4, 3.4), (37.0, 40.6, 1.4, 3.4), (41.0, 44.6, 1.4, 3.4), (22.0, 24.2, 1.6, 3.0), (24.6, 26.8, 1.6, 3.0)]          # baies de la salle de traite (mur sud)
FEN_AILE_SUD = [(8.0, 10.4, 1.4, 3.0), (11.4, 13.8, 1.4, 3.0), (9.8, 12.2, 4.6, 6.4), (12.8, 15.2, 4.6, 6.4), (16.0, 18.4, 4.6, 6.4)]      # hautes décalées : elles ne barrent plus la paire veau + éleveur vue depuis la caméra
FEN_AILE_NORD = [(8.0, 10.4, 4.6, 6.4), (12.0, 14.4, 4.6, 6.4), (16.0, 18.4, 4.6, 6.4)]
FEN_NURS_SUD = [(1.4, 2.8, 1.2, 2.3)]
FEN_OUEST = [(6.1 + 7.0 * k, 8.9 + 7.0 * k, 4.0, 5.1) for k in range(5)]                                                   # mur ouest de l'étable (face intérieure)


def fen_nord():
    out = []
    for k in range(9):
        a = STAB['u0'] + 1.2 + k * 3.0
        if any(a - 0.3 < o[3] and a + 2.0 + 0.3 > o[2] for o in OUV_NORD): continue
        out.append((a, a + 2.0, 4.0, 5.1))
    return out


def fen_est():
    """Fenêtres de la bande haute du mur est (hors portes) : (a, b, z0, z1)."""
    out = []
    for k in range(10):
        va = STAB['v0'] + 1.6 + k * 5.2; vb = va + 3.2
        if any(va - 0.4 < o[3] and vb + 0.4 > o[2] for o in OUV_EST): continue
        out.append((va, vb, 2.7, 4.3))
    return out


NETTOYEURS = [(28.4, 36.4), (40.4, 36.4)]      # ouvriers de nettoyage (jet A1, raclette A2) : obstacles FIXES de 0,6 m pour le test de circulation ; >= 1,8 m des points de recul (v 34,3)


def grille(mode):
    """aller : logette -> entrée du carrousel (sans le couloir de retour) ; retour : sortie du carrousel -> logette ou paddock (sans les couloirs d'entrée) ; paddock_seul : couloirs post-traite -> paddock."""
    Z = zones(); G = np.zeros((NV, NU), bool)
    comp = {'aller': ('A', 'passages', 'bout', 'funnel', 'carrousel'),
            'retour': ('A', 'passages', 'bout', 'exit', 'ouest', 'sud', 'lane', 'paddock', 'p2', 'soins_lane'),
            'paddock_seul': ('exit', 'ouest', 'sud', 'lane', 'paddock')}[mode]
    for c in comp: G |= Z[c]
    for r in ABREUVOIRS_INT + [LOCAL_VETO] + SOINS + OBSTACLES_EXTRA + [(u - 0.3, v - 0.3, u + 0.3, v + 0.3) for (u, v) in NETTOYEURS]: _rect(G, r, False)      # équipements et ouvriers fixes : jamais marchables
    return G


def point_arriere(L):
    uc, cap, al = RANGS[L['rang']]; a, b = BU[al]
    return (a + 0.55, L['v']) if cap == math.pi else (b - 0.55, L['v'])          # point dans l'allée, 55 cm après l'arrière de la logette (la vache a reculé)


def point_entree_carrousel(): return (33.4, 43.0)
def point_sortie_carrousel(): return (27.6, 47.2)


def erosion(G, r=0.3):
    from scipy.ndimage import distance_transform_edt, label
    d = distance_transform_edt(np.pad(G, 1, constant_values=False))[1:-1, 1:-1] * PAS
    return d >= r, d


def verifier_circulation(r_ero=0.3):
    """(ok, nb, echecs, details). 4-connexité (scipy.ndimage.label), érosion r_ero, logettes fermées, F non marchables."""
    from scipy.ndimage import label
    L = logettes(); echecs = []; det = {}
    cc = {}
    for mode in ('aller', 'retour', 'paddock_seul'):
        G = grille(mode); E, d = erosion(G, r_ero); lab, n = label(E); cc[mode] = (G, E, d, lab)
    pe, ps = point_entree_carrousel(), point_sortie_carrousel()
    ix = lambda p: (int(p[1] / PAS), int(p[0] / PAS))
    labA = cc['aller'][3]; labR = cc['retour'][3]
    if labA[ix(pe)] == 0: echecs.append(('carrousel', 'entree hors zone marchable'))
    if labR[ix(ps)] == 0: echecs.append(('carrousel', 'sortie hors zone marchable'))
    if labA[ix(pe)] != labA[ix(point_sortie_carrousel())] and False: pass
    for l in L:
        p0 = point_arriere(l); k = ix(p0); tag = (l['rang'], l['bloc'], l['i'])
        if labA[k] == 0 or labR[k] == 0: echecs.append(tag + ('depart non marchable',)); continue
        if labA[k] != labA[ix(pe)]: echecs.append(tag + ('aller',))
        if labR[k] != labR[ix(ps)]: echecs.append(tag + ('retour',))
    # tour du carrousel : l'anneau relie l'entrée à la sortie
    Gt = zones()['carrousel'] | zones()['exit'] | zones()['funnel']; Et, _ = erosion(Gt, r_ero); lt, _ = label(Et)
    if lt[ix(pe)] == 0 or lt[ix(pe)] != lt[ix(ps)]: echecs.append(('carrousel', 'tour impossible'))
    # post-traite vers le paddock : sortie -> paddock, par son propre couloir ; retour libre paddock -> étable par la porte du passage 2
    labP = cc['paddock_seul'][3]; Z = zones(); pp = (PADDOCK[0] + 2.0, 35.0)
    if labP[ix(pp)] == 0 or labP[ix(pp)] != labP[ix(ps)]: echecs.append(('paddock', 'sortie du carrousel -> paddock impossible'))
    if labR[ix(pp)] != labR[ix(point_arriere(L[0]))]: echecs.append(('paddock', 'paddock -> logette impossible'))
    p2 = (IN['u1'] + 2.0, 24.9); a2 = (BU['A1'][0] + 1.6, 24.9)
    G2 = zones(); Gp2 = G2['passages'] | G2['p2'] | G2['paddock'] | G2['A']; Ep2, _ = erosion(Gp2, r_ero); l2, _ = label(Ep2)
    if l2[ix(p2)] == 0 or l2[ix(p2)] != l2[ix(a2)]: echecs.append(('paddock', 'porte du passage 2 -> allee impossible'))
    det['labels'] = {m: int(cc[m][3].max()) for m in cc}
    return len(echecs) == 0, len(L), echecs, det


def largeurs():
    """Largeur libre (2 x distance à l'obstacle, sol marchable de TOUS les couloirs réunis) le long des axes de circulation. Renvoie {nom: (min_m, exigé_m)}."""
    Z = zones(); G = np.zeros((NV, NU), bool)
    for c in Z: G |= Z[c]
    from scipy.ndimage import distance_transform_edt
    d = distance_transform_edt(np.pad(G, 1, constant_values=False))[1:-1, 1:-1] * PAS
    def ligne(pts, marge_fin=1.7):
        out = []
        for (a, b) in zip(pts[:-1], pts[1:]):
            ln = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(ln / 0.1))
            for k in range(n + 1):
                t = k / n; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out[int(marge_fin / 0.1):len(out) - int(marge_fin / 0.1)] if len(out) > 2 * int(marge_fin / 0.1) + 2 else out
    R = {}
    def mesure(nom, pts, exige, marge=1.7):
        v = [2 * d[int(p[1] / PAS), int(p[0] / PAS)] for p in ligne(pts, marge)]
        R[nom] = (round(min(v), 2) if v else 0.0, exige)
    for n in ('A1', 'A2'): mesure(n, [((BU[n][0] + BU[n][1]) / 2, 4.5), ((BU[n][0] + BU[n][1]) / 2, 34.0)], 3.0)
    for i, (a, b) in enumerate(CP): mesure(f'passage{i + 1}', [(21.5, (a + b) / 2), (45.3, (a + b) / 2)], 3.0, 1.3)
    mesure('allee_bout', [(21.5, 36.5), (45.3, 36.5)], 3.0, 1.3)
    mesure('ruban_A1', A1S[1:], 3.0, 0.0); mesure('ruban_A2', A2S[1:], 3.0, 0.0)
    mesure('goulot', [(33.4, 41.6), (33.4, 42.9)], 1.2, 0.0)
    mesure('sortie_carrousel', [(24.4, 47.2), (29.2, 47.2)], 3.0, 0.4)
    mesure('couloir_ouest', [(22.0, 39.0), (22.0, 54.0)], 3.0, 1.3)
    mesure('couloir_sud', [(22.0, 53.7), (46.0, 53.7)], 3.0, 1.3)
    mesure('porte_sud_est_lane', [(45.0, 53.7), (48.4, 53.7), (48.4, 46.0)], 3.0, 0.5)
    mesure('couloir_soins', [(40.1, 44.5), (40.1, 51.5)], 3.0, 0.6)
    mesure('portail_paddock', [(48.8, 46.4), (51.2, 46.4)], 3.0, 0.0)
    mesure('porte_passage2', [(45.0, 24.9), (50.6, 24.9)], 3.0, 0.5)
    return R, d


def mesures_plan():
    """Surfaces / dégagements demandés par l'audit."""
    Z = zones(); m = {}
    f = Z['funnel']; a1 = np.zeros_like(f); a2 = np.zeros_like(f); _poly(a1, ruban(A1S)); _poly(a2, ruban(A2S))
    m['funnel_m2'] = round(float(f.sum()) * PAS * PAS, 1); m['fusion_m2'] = round(float((a1 & a2).sum()) * PAS * PAS + (GOULOT[2] - GOULOT[0]) * (GOULOT[3] - GOULOT[1]), 1)
    from scipy.ndimage import distance_transform_edt
    G = np.zeros((NV, NU), bool)
    for c in Z: G |= Z[c]
    d = distance_transform_edt(np.pad(G, 1, constant_values=False))[1:-1, 1:-1] * PAS
    from scipy.ndimage import distance_transform_edt as _edt
    df = _edt(np.pad(f, 1, constant_values=False))[1:-1, 1:-1] * PAS
    m['funnel_plus_grand_disque_m'] = round(float(2 * df[f].max()), 2)
    m['carrousel_dist_mur_sud_m'] = round(IN['v1'] - (CARRE['cv'] + CARRE['R']), 2)
    m['carrousel_dist_couloir_sud_m'] = round(COUL_SUD[1] - (CARRE['cv'] + CARRE['R']), 2)
    # équipements dans un couloir ? (abreuvoirs, local véto, boxes de soins, cuves) intersectés avec tout ce qui est marchable
    eq = np.zeros((NV, NU), bool)
    for r in ABREUVOIRS_INT + [LOCAL_VETO] + SOINS: _rect(eq, r)
    walk = np.zeros((NV, NU), bool)
    for c in ('A', 'passages', 'bout', 'funnel', 'exit', 'ouest', 'sud', 'lane', 'soins_lane'): walk |= Z[c]
    m['equipement_dans_couloir_m2'] = round(float((eq & walk).sum()) * PAS * PAS, 3)
    # croisement : surface commune entre le flux d'entrée (A, passages, bout, rubans) et le flux post-traite vers le paddock (sortie, couloirs ouest-sud, lane, portail)
    aller = Z['A'] | Z['passages'] | Z['bout'] | Z['funnel']; pad = Z['exit'] | Z['sud'] | Z['lane']
    ouest_sud = np.zeros((NV, NU), bool); _rect(ouest_sud, COUL_OUEST)      # tout le couloir ouest (bras nord compris) : on mesure les jonctions
    from scipy.ndimage import binary_dilation
    st3 = np.ones((7, 7), bool)
    m['croisement_entree_vs_paddock_m2'] = round(float((binary_dilation(aller, st3) & binary_dilation(pad | ouest_sud, st3)).sum()) * PAS * PAS, 2)      # avec 0,3 m de tolérance : jonctions seulement
    vol = len(TANKS) * math.pi * TANK_R ** 2 * TANK_L; m['cuves_m3'] = round(vol, 1)
    m['nb_logettes'] = len(logettes()); return m


# ------------------------------------------------------------------ caméras (identiques à celles du jeu : Cam de gabarit_iso)
def _camera_ext():
    from gabarit_iso import Cam
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    return Cam(w, h, wc, W_, H_, marge_bas=24)


U0, V0, U1, V1 = 6.0, 3.0, 46.8, 55.8


def cam_int(Wc=1440, Hc=720, kx=None, marge=14):
    """Caméra de l'intérieur : kx (px par m de u) ajusté pour que TOUT (nurserie, aile, étable, couloirs clôturés et parvis visibles en coupe) tienne dans l'image avec `marge` px."""
    from gabarit_iso import Cam
    import contrat as K
    pts = [(NURSERIE['u0'], 53.8, 0), (NURSERIE['u0'], NURSERIE['v0'], NURSERIE['egout']), (6.0, 44.0, LAITERIE['egout']), (20.0, 3.0, 5.4), (46.8, 3.0, 5.4), (50.0, 8.4, 0), (50.0, 18.2, 0), (50.0, 23.3, 0), (50.0, 55.3, 0), (49.4, 3.0, 0), (49.4, 58.2, 0), (46.8, 58.2, 0), (26.0, 58.2, 0), (33.0, 58.0, 0), (6.0, 53.5, 0)]
    def mk(k_):
        wc = 2 * K.CASE_M * k_; c = Cam(1, 1, wc, Wc, Hc); c.ox = 0.0; c.oy = 0.0; return c
    k_ = kx or 14.2
    while True:
        c = mk(k_); xy = [c.p(u, v, z) for (u, v, z) in pts]; x0, x1 = min(q[0] for q in xy), max(q[0] for q in xy); y0, y1 = min(q[1] for q in xy), max(q[1] for q in xy)
        if kx or ((x1 - x0) <= Wc - 2 * marge and (y1 - y0) <= Hc - 2 * marge): break
        k_ -= 0.05
    c.ox = (Wc - (x1 - x0)) / 2 - x0; c.oy = (Hc - (y1 - y0)) / 2 - y0
    return c


# ------------------------------------------------------------------ schéma annoté
def schema_circulation(chemin_png, K=16):
    ok, n, echecs, _ = verifier_circulation(); LG, _d = largeurs(); mp = mesures_plan()
    W, H = int(62 * K), int(60 * K) + 190; im = Image.new('RGB', (W, H), (244, 243, 238)); d = ImageDraw.Draw(im)
    P = lambda u, v: (u * K, v * K)
    def R(r, c, o=None, w=1): d.rectangle([P(r[0], r[1]), P(r[2], r[3])], fill=c, outline=o, width=w)
    def T(u, v, s, col=(30, 30, 30)): d.text(P(u, v), s, fill=col)
    R((0, 0, 62, 60), (226, 232, 214))
    R((0, 53.5, 32, 57), (206, 204, 196)); R((0, 57, 60, 60), (150, 150, 152)); R((D['hangar']['u0'], D['hangar']['v0'], D['hangar']['u1'], D['hangar']['v1']), (200, 196, 186), (90, 90, 90))
    R((STAB['u0'], STAB['v0'], STAB['u1'], STAB['v1']), (236, 235, 228), (50, 50, 50), 3)
    R((LAITERIE['u0'], LAITERIE['v0'], LAITERIE['u1'], LAITERIE['v1']), (246, 246, 248), (50, 50, 50), 3)
    R(PADDOCK, (214, 202, 164), (120, 100, 80), 2)
    for rg in (LANE_EST, LANE_P2): R(rg, (214, 214, 210), (110, 110, 110))
    for r in RANGS:
        for (v0, nb) in BLOCS:
            R((BU[r][0], v0, BU[r][1], v0 + nb * LOG_W), (222, 198, 140), (150, 120, 60))
            for i in range(nb + 1): d.line([P(BU[r][0], v0 + i * LOG_W), P(BU[r][1], v0 + i * LOG_W)], fill=(150, 120, 60), width=1)
    for n_ in ('F1', 'F2', 'F3'): R((BU[n_][0], IN['v0'], BU[n_][1], BARN_V1), (205, 224, 190)); T(BU[n_][0] + 0.2, 4.0, n_ + ' fourrage', (40, 100, 40))
    for n_ in ('A1', 'A2'): R((BU[n_][0], IN['v0'], BU[n_][1], BARN_V1), (205, 210, 228))
    for (a, b) in CP: R((IN['u0'], a, IN['u1'], b), (205, 210, 228))
    R((IN['u0'], ALLEE_BOUT[0], IN['u1'], ALLEE_BOUT[1]), (205, 210, 228))
    for pts in (A1S, A2S): d.polygon([P(*p) for p in ruban(pts)], fill=(205, 210, 228), outline=(60, 60, 130))
    R(GOULOT, (190, 200, 232), (60, 60, 130)); R(EXIT_LANE, (205, 232, 205), (60, 120, 60)); R(COUL_OUEST, (205, 232, 205), (60, 120, 60)); R(COUL_SUD, (236, 222, 200), (140, 100, 50)); R(SOINS_LANE, (232, 222, 206), (150, 120, 60))
    R(LOCAL_VETO, (200, 204, 210), (80, 80, 90)); T(LOCAL_VETO[0] + 0.3, LOCAL_VETO[1] + 0.3, 'local\nveterinaire')
    for r in SOINS: R(r, (232, 214, 170), (150, 120, 60))
    for r in ALCOVES: R(r, (238, 238, 232), (120, 120, 120))
    for r in ABREUVOIRS_INT: R(r, (96, 150, 190), (30, 60, 120))
    cu, cv, Rr = CARRE['cu'], CARRE['cv'], CARRE['R']; d.ellipse([P(cu - Rr, cv - Rr), P(cu + Rr, cv + Rr)], fill=(190, 190, 190), outline=(40, 40, 40), width=2); d.ellipse([P(cu - 2.0, cv - 2.0), P(cu + 2.0, cv + 2.0)], fill=(120, 120, 120))
    for ut in TANKS: d.ellipse([P(ut - TANK_R, TANK_V0 - TANK_R), P(ut + TANK_R, TANK_V0 + TANK_R)], fill=(214, 218, 222), outline=(90, 90, 90), width=2); d.ellipse([P(ut - 0.5, TANK_V0 - 0.5), P(ut + 0.5, TANK_V0 + 0.5)], outline=(120, 120, 120))
    R((NURSERIE['u0'], NURSERIE['v0'], NURSERIE['u1'], NURSERIE['v1']), (246, 240, 226), (50, 50, 50), 3)
    for r in VEAUX_PENS: R((r[0], r[1], r[2], r[3]), (236, 222, 176), (150, 120, 60), 2)
    R(PREP_VEAUX, (200, 215, 235), (50, 90, 150), 2); T(PREP_VEAUX[0], PREP_VEAUX[1] - 0.8, 'prepa lait', (50, 90, 150)); d.line([P(PORTE_NURSERIE[0], PORTE_NURSERIE[1]), P(PORTE_NURSERIE[0], PORTE_NURSERIE[2])], fill=(244, 243, 238), width=5)
    for c in CORNADIS: d.line([P(c, 3.6), P(c, BARN_V1 - 3.2)], fill=(30, 140, 70), width=3)
    for l in logettes():
        x, y = P(l['u'], l['v']); dx = math.cos(l['cap']) * 0.9 * K; d.ellipse([x - 0.65 * K, y - 0.22 * K, x + 0.65 * K, y + 0.22 * K], fill=(50, 50, 50)); d.ellipse([x + dx - 0.2 * K, y - 0.2 * K, x + dx + 0.2 * K, y + 0.2 * K], fill=(200, 60, 60))
    # portes
    BLEU = (30, 60, 200)
    for (a, b) in OUV_PARTITION: pass
    d.line([P(IN['u0'], BARN_V1), P(IN['u1'], BARN_V1)], fill=(90, 90, 90), width=2)
    for (a, b) in OUV_PARTITION: d.line([P(a, BARN_V1), P(b, BARN_V1)], fill=(244, 243, 238), width=4)
    d.line([P(GOULOT[0], PORTILLON_V), P(GOULOT[2], PORTILLON_V)], fill=BLEU, width=5); d.line([P(COUL_OUEST[0], GATE_TRI_V), P(COUL_OUEST[2], GATE_TRI_V)], fill=BLEU, width=5)
    for (a, b, u) in ((PORTE_SE[0], PORTE_SE[1], STAB['u1']), (PORTE_PADDOCK2[0], PORTE_PADDOCK2[1], STAB['u1']), (CP[0][0], CP[0][1], STAB['u1'])): d.line([P(u, a), P(u, b)], fill=(40, 120, 70), width=5)
    for (a, b) in [(f[0], f[1]) for f in PORTES_NORD]: d.line([P(a, STAB['v0']), P(b, STAB['v0'])], fill=(40, 120, 70), width=5)
    def fleche(p, q, col, w=4):
        d.line([P(*p), P(*q)], fill=col, width=w); a = math.atan2(q[1] - p[1], q[0] - p[0]); x, y = P(*q)
        d.polygon([(x, y), (x - 13 * math.cos(a - 0.4), y - 13 * math.sin(a - 0.4)), (x - 13 * math.cos(a + 0.4), y - 13 * math.sin(a + 0.4))], fill=col)
    ROUGE, VERTF, ORANGE, MARRON, VIOLET, VERTFONCE = (200, 30, 30), (20, 150, 40), (230, 130, 20), (140, 90, 30), (130, 50, 160), (10, 90, 30)
    for l in logettes(): fleche((l['u'], l['v']), point_arriere(l), ORANGE, 2)
    for n_ in ('A1', 'A2'):
        u = (BU[n_][0] + BU[n_][1]) / 2
        for (a, b) in ((4.0, 10.8), (15.5, 22.6), (27.0, 34.3)): fleche((u, a), (u, b), ROUGE, 4)
    for pts in (A1S, A2S): fleche(pts[0], pts[1], ROUGE, 4); fleche(pts[1], (pts[2][0] + (0.9 if pts is A1S else -0.9), pts[2][1] + 0.1), ROUGE, 4)
    fleche((33.4, 41.4), (33.4, 44.2), ROUGE, 5)
    a0 = CARRE['entree']; a1 = CARRE['sortie'] + (2 * math.pi if CARRE['sortie'] < a0 else 0); r_ = 3.2
    pts = [P(cu + r_ * math.cos(a0 + (a1 - a0) * t / 40), cv + r_ * math.sin(a0 + (a1 - a0) * t / 40)) for t in range(41)]; d.line(pts, fill=BLEU, width=5)
    x, y = pts[-1]; d.polygon([(x - 9, y - 4), (x + 9, y - 4), (x, y + 12)], fill=BLEU)
    fleche((29.4, 47.2), (24.2, 47.2), VERTF, 5)
    fleche((22.0, 46.0), (22.0, 39.5), VERTF, 5); fleche((22.0, 39.0), (22.0, 36.5), VERTF, 4); fleche((22.0, 36.5), (26.4, 36.5), VERTF, 4)     # retour étable : couloir ouest -> allée de bout -> A1/A2
    fleche((22.0, 48.2), (22.0, 52.6), MARRON, 5); fleche((22.0, 53.7), (44.5, 53.7), MARRON, 5); fleche((46.2, 53.7), (48.4, 53.7), MARRON, 5); fleche((48.4, 53.5), (48.4, 46.4), MARRON, 5); fleche((48.8, 46.4), (53.5, 46.4), MARRON, 5)
    fleche((45.2, 24.9), (53.0, 24.9), VIOLET, 3); fleche((53.0, 26.6), (45.2, 26.6), VIOLET, 3)
    fleche((32.5, 1.6), (32.5, 6.0), VERTFONCE, 3); fleche((21.8, 1.6), (21.8, 6.0), VERTFONCE, 3); fleche((45.0, 1.6), (45.0, 6.0), VERTFONCE, 3); fleche((53.0, 13.3), (45.4, 13.3), VERTFONCE, 3)
    T(35.0, 42.6, 'portillon d\'entree\n(1 ouvrier)', BLEU); T(20.6, 43.8, 'porte de tri (1 ouvrier)', BLEU); T(24.0, 49.2, 'sortie\ncarrousel', (10, 90, 30)); T(31.4, 46.3, 'carrousel\n16 postes', (40, 40, 40))
    T(31.0, 38.3, 'reserve produits', (60, 60, 60))
    y0 = 60 * K + 8
    lignes = ["LEGENDE : orange = la vache recule dans A1/A2 ; rouge = DEUX couloirs de 3,2 m (prolongement de A1 et A2) -> goulot 1,4 m -> carrousel ; bleu = tour du carrousel (16 postes) ;",
              "vert = sortie ouest -> couloir de retour -> allee de bout -> A1/A2 ; marron = post-traite vers le paddock par SON couloir (ouest-sud -> porte sud-est -> couloir cloture) ;",
              "violet = porte libre passage 2 <-> paddock ; vert fonce = fourrage (portes nord F1/F2/F3 + porte est du passage 1) ; bleu fonce = auges d'abreuvoir 2,4 x 0,5 m au fond d'une alcove de 2 logettes ; traits bleus = portillon / porte de tri.",
              f"Logettes {n}. Ruptures : {len(echecs)} {'(AUCUNE)' if not echecs else echecs[:3]}  [logettes fermees, F1/F2/F3 non marchables, 4-connexite, erosion 0,3 m, ALLER + RETOUR pour chaque logette]",
              'Largeurs libres mesurees (m, exigee) : ' + ' | '.join(f'{k} {float(v[0])}/{v[1]}' for k, v in LG.items()),
              f"Entonnoir : 2 couloirs, {mp['funnel_m2']} m2 au total, zone de fusion {mp['fusion_m2']} m2, plus grand disque {mp['funnel_plus_grand_disque_m']} m ; carrousel a {mp['carrousel_dist_mur_sud_m']} m du mur sud (couloir sud entre les deux, {mp['carrousel_dist_couloir_sud_m']} m de garde)",
              f"Equipement dans un couloir : {mp['equipement_dans_couloir_m2']} m2 ; surface commune flux d'entree / flux paddock (tolerance 0,3 m) : {mp['croisement_entree_vs_paddock_m2']} m2 (jonctions) ; 3 tanks verticaux = {mp['cuves_m3']} m3"]
    out = []
    for l_ in lignes:
        while len(l_) > 168: k = l_.rfind(' ', 0, 168); out.append(l_[:k]); l_ = '  ' + l_[k + 1:]
        out.append(l_)
    for i, s_ in enumerate(out): d.text((8, y0 + i * 14), s_, fill=(0, 0, 0))
    im.save(chemin_png); return ok, n, echecs


def schema_p1(chemin_png, K=16):
    """Plan P1 (v11) : schéma de base + flèches nourrissage / évacuation du fumier / traite / lait / veaux."""
    schema_circulation(chemin_png, K)
    im = Image.open(chemin_png).convert('RGB'); W, H = im.size
    im2 = Image.new('RGB', (W, H + 150), (244, 243, 238)); im2.paste(im, (0, 0)); d = ImageDraw.Draw(im2, 'RGBA')
    P = lambda u, v: (u * K, v * K)
    def fl(pts, col, w=5, dash=False):
        xy = [P(*p_) for p_ in pts]
        if dash:
            for (a_, b_) in zip(xy[:-1], xy[1:]):
                L_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); n_ = max(1, int(L_ / 14))
                for k in range(0, n_, 2): d.line([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], fill=col, width=w)
        else: d.line(xy, fill=col, width=w, joint='curve')
        (x0, y0), (x1, y1) = xy[-2], xy[-1]; ang = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1, y1), (x1 - 14 * math.cos(ang - 0.4), y1 - 14 * math.sin(ang - 0.4)), (x1 - 14 * math.cos(ang + 0.4), y1 - 14 * math.sin(ang + 0.4))], fill=col)
    OLIVE, MARR, BLEU, CYAN = (120, 150, 20, 235), (120, 70, 20, 235), (20, 70, 220, 235), (0, 160, 200, 235)
    for n_ in ('F1', 'F2', 'F3'):                                                       # 1) NOURRISSAGE : table de fourrage continue + mélangeuse
        u = (BU[n_][0] + BU[n_][1]) / 2; d.rectangle([P(u - 0.35, IN['v0']), P(u + 0.35, BARN_V1)], fill=(214, 190, 80, 120)) if False else None
        fl([(u, 5.0), (u, 34.0)], OLIVE, 7)
    d.text(P(BU['F2'][0] + 0.2, 31.0), 'melangeuse + ouvrier', fill=(80, 100, 10)); d.rectangle([P(BU['F2'][0] + 0.8, 17.0), P(BU['F2'][1] - 0.8, 21.0)], fill=(200, 60, 40, 200), outline=(90, 20, 10))
    for n_ in ('A1', 'A2'):                                                             # 2) FUMIER : caniveau de raclage central + racleur automatique, vers le bout, puis fosse
        u = (BU[n_][0] + BU[n_][1]) / 2; d.rectangle([P(u - 0.25, IN['v0']), P(u + 0.25, BARN_V1 - 1.5)], fill=(90, 60, 30, 170)); fl([(u + 0.7, 4.0), (u + 0.7, 33.0)], MARR, 5, True)
    d.text(P(BU['A1'][0] + 0.1, 35.0), 'caniveau + racleur', fill=(110, 60, 20)); d.text(P(BU['A2'][0] + 0.1, 35.0), 'caniveau + racleur', fill=(110, 60, 20))
    fl([(BU['A1'][0] + 1.5, 36.3), (23.5, 36.3), (21.8, 36.3)], MARR, 3, True)
    # 3) TRAITE : desengagement par l'arriere (deja trace en orange/rouge) ; 4) LAIT : carrousel -> conduite 4,6 m -> nourrice des tanks -> robinet -> table de preparation -> veaux
    cu, cv = CARRE['cu'], CARRE['cv']
    fl([(cu - 1.8, TUYAU_LAIT_V), (13.9, TUYAU_LAIT_V), (ROBINET_TANK[0] + 1.0, TUYAU_LAIT_V)], BLEU, 6, True)
    fl([ROBINET_TANK, (5.4, 48.7), (5.4, PREP_VEAUX[1])], CYAN, 5, False)
    for r in VEAUX_PENS[:3]: fl([(PREP_VEAUX[0] - 0.2, PREP_VEAUX[1] + 0.3), (r[2] + 0.5, (r[1] + r[3]) / 2)], CYAN, 2)
    d.text(P(0.9, 53.8), 'NURSERIE : 6 cases veaux', fill=(20, 90, 130)); d.text(P(6.5, 43.0), '3 tanks verticaux 3 x 37 m3', fill=(40, 40, 40))
    d.text(P(23.0, 48.9), 'conduite de lait a 4,6 m (potences) ', fill=(20, 70, 220))
    d.rectangle([(0, H), (W, H + 150)], fill=(244, 243, 238))
    lg = ["P1 : olive = table de fourrage CONTINUE devant les cornadis, vaches face a face (F1 | F2 | F3), melangeuse + ouvrier pousse-fourrage ; marron pointille = caniveau de raclage + racleur dans A1/A2 (a l'arriere des logettes) -> fosse ;",
          "orange = la vache RECULE hors de sa logette dans A1/A2 ; rouge = 2 couloirs VIDES de 3,2 m (aucun abreuvoir, barriere, auge, materiel, humain a poste fixe) -> goulot -> carrousel ; vert = sortie -> couloir de retour VIDE -> porte de tri -> etable ou paddock ;",
          "bleu pointille = conduite de lait au plafond (4,6 m) carrousel -> 3 tanks ; cyan = robinet de soutirage -> table de preparation -> 6 cases veaux (humain avec biberon). Abreuvoirs UNIQUEMENT dans les 4 alcoves laterales hors passage."]
    for i, l_ in enumerate(lg):
        while len(l_) > 170: k = l_.rfind(' ', 0, 170); d.text((8, H + 6 + i * 36), l_[:k], fill=(0, 0, 0)); l_ = l_[k + 1:]; i += 0.5
        d.text((8, H + 6 + i * 36), l_, fill=(0, 0, 0))
    im2.save(chemin_png)


def contre_epreuve():
    """Preuve que le vérificateur détecte le défaut de l'audit : 4 abreuvoirs 3,0 x 0,7 m posés comme avant sur l'embouchure de A1/A2 -> doit échouer."""
    global OBSTACLES_EXTRA
    OBSTACLES_EXTRA = [(25.9, 11.4, 28.9, 12.1), (37.9, 11.4, 40.9, 12.1), (25.9, 23.0, 28.9, 23.7), (37.9, 23.0, 40.9, 23.7)]
    try: ok, n, ech, _ = verifier_circulation()
    finally: OBSTACLES_EXTRA = []
    return ok, len(ech)


if __name__ == '__main__':
    o = os.path.join(ICI, 'travail', 'v8'); os.makedirs(o, exist_ok=True)
    ok, n, echecs, det = verifier_circulation(); print('circulation ok', ok, 'logettes', n, 'echecs', echecs[:8])
    print('contre-epreuve (abreuvoirs sur les embouchures) : ok =', contre_epreuve()[0], ' echecs =', contre_epreuve()[1])
    LG, _ = largeurs()
    for k, v in LG.items(): print('  largeur', k, v, 'OK' if v[0] >= v[1] - 0.05 else '<<< TROP ETROIT')
    print(mesures_plan())
    schema_circulation(os.path.join(o, 'schema_circulation.png')); schema_p1(os.path.join(o, 'schema_p1.png'))
