#!/usr/bin/env python3
"""Gabarit INTÉRIEUR (coupe iso) de la laiterie v3 : MÊMES bâtiments, mêmes coordonnées (u, v) et mêmes murs que l'extérieur (scenes_laiterie3.D).
Toit et murs avant (+u, +v) retirés (soubassement 0,5 m), murs arrière (-u, -v) pleine hauteur. Fiche 1280 x 800 (16:10).
Contenu (dossier de conception, colonne « dedans ») : stabulation longue, couloir d'alimentation central en terre/fourrage entre deux barrières VERTES, vaches debout la tête à la barrière de chaque côté,
logettes avec quelques vaches couchées ; salle de traite rotative DANS le bâtiment (24 postes, garde-corps, bras BLEUS, ouvrier au centre) ; laiterie avec tank à lait inox relié à la salle de traite.
    /root/imggen/venv/bin/python scenes_laiterie3_int.py"""
import math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
import scenes_laiterie3 as S3
import scenes_fermes as SF

D = S3.D; STAB, TRA, LAI = D['stab'], D['traite'], D['laiterie']
U0, V0, U1, V1 = 20.0, 11.0, 57.0, 47.0
SOL = (190, 188, 180); MURI = (222, 218, 206); BARRIERE = S3.VERT_BARRIERE; TERRE = (112, 90, 62); BLEU_ARM = (40, 110, 200)
CARRE = dict(cu=34.0, cv=40.0, R=5.2, r_in=2.4, nb=16, h=0.5, r_cow=3.85, vides=(0, 15, 5, 13, 9))                      # carrousel : centre, rayon de plateforme, postes, hauteur, rayon du centre des vaches
BARR_U = (46.8, 51.2)                                                              # barrières du couloir d'alimentation (plan commun)
LOGETTES_U = ((42.2, 44.6), (53.4, 55.8))
AUGES = ((46.8, 47.8), (50.2, 51.2))                                              # auges à foin (u), de chaque côté du couloir d'alimentation
TANKS = (22.9, 26.0)                                                               # axes (u) des deux tanks à lait


def cam_int(Wc=1280, Hc=800):
    Lu, Lv = U1 - U0, V1 - V0; kx = (Wc - 80) / (Lu + Lv); import contrat as K; wc = 2 * K.CASE_M * kx
    c = Cam(1, 1, wc, Wc, Hc); ky = kx / 2
    ox0 = Wc / 2 + (Lv - Lu) * kx / 2; oy0 = Hc - 150 - (Lu + Lv) * ky
    c.ox = ox0 - (U0 - V0) * kx; c.oy = oy0 - (U0 + V0) * ky
    return c


V4 = False        # v4 : rangées de 15 vaches (pas 2,0 m), carrousel = seulement les postes vus de face ou de dos, plus de vaches d'attente, ouvrier d'allée = sprite tablette


def plan_interieur(rnd):
    """Plan commun des animaux et des gens (u, v, cap en radians ; 0 = +u, pi/2 = +v) :
    - deux rangées de vaches debout face à face, la tête à la barrière verte, chacune devant son auge à foin (pas de vaches couchées) ;
    - quelques vaches de face / de dos dans l'allée d'entrée de la salle de traite (attente) ;
    - le carrousel : une vache par poste (tête vers l'extérieur, arrière vers la fosse), quelques postes vides à l'entrée ;
    - 4 personnes : 2 dans la fosse de traite, 1 à la jauge des tanks, 1 dans la stabulation."""
    rangees = []
    for i in range(16 if V4 else 20):
        v = (15.0 + 1.9 * i) if V4 else (14.8 + 1.55 * i)
        rangees.append((45.5, v + rnd.uniform(-0.08, 0.08), 0.0)); rangees.append((52.5, v + (1.0 if V4 else 0.78) + rnd.uniform(-0.08, 0.08), math.pi))
    car = []
    NB = 24 if V4 else CARRE['nb']
    for k in range(NB):
        a = 2 * math.pi * (k + 0.5) / NB
        if k in CARRE['vides'] and not V4: continue
        if V4:
            dx = math.cos(a) - math.sin(a); dy = 0.5 * (math.cos(a) + math.sin(a))
            if abs(dx) / math.hypot(dx, dy) >= 0.8 or k in (0, NB - 1): continue          # seuls les postes vus de face ou de dos (sprites propres) ; pas de vache de profil sur le plateau
        car.append((CARRE['cu'] + CARRE['r_cow'] * math.cos(a), CARRE['cv'] + CARRE['r_cow'] * math.sin(a), a))
    for (u, v, th) in (() if V4 else ((40.6, 37.0, math.pi), (39.8, 43.0, 0.0))):            # cohorte d'attente dans les couloirs d'entrée / de sortie de la salle de traite (une entre, une sort)
        car.append((u, v, th)) if False else rangees.append((u, v, th))
    hum = [('ouvrier_traire', CARRE['cu'] + (1.1 if V4 else 1.2), CARRE['cv'] - (1.65 if V4 else 1.3), 0.0, math.pi / 2), ('ouvrier_tablette', CARRE['cu'] - (1.1 if V4 else 1.6), CARRE['cv'] + (1.65 if V4 else -0.4), 0.0, math.pi / 4),
           ('ouvrier_jauge', 24.4, 44.3, 0.0, 0.0), ('ouvrier_tablette' if V4 else 'ouvrier_marche', 49.0, 30.0, 0.0, math.pi / 2)]
    return rangees, car, hum


def interieur_laiterie3(seed=5, avec_vaches=False):
    rnd = random.Random(seed); cam = cam_int(); s = Scene3(cam, fond=S3.CLE, sol=S3.CLE); P = cam.p; meta = dict()
    # ---------- sols
    s.plat(STAB['u0'], STAB['v0'], STAB['u1'], STAB['v1'], SOL, 'sol_stab')
    s.plat(BARR_U[0], STAB['v0'] + 0.3, BARR_U[1], STAB['v1'], TERRE, 'couloir_alimentation')                 # couloir central en terre / fourrage
    for (a, b) in ((44.6, 46.8), (51.2, 53.4)): s.plat(a, STAB['v0'] + 0.3, b, STAB['v1'], (150, 148, 142), 'allee_vaches')
    for (a, b) in LOGETTES_U: s.plat(a, STAB['v0'] + 0.3, b, STAB['v1'], (176, 154, 104), 'logettes')
    s.plat(TRA['u0'], TRA['v0'], TRA['u1'], TRA['v1'], (206, 206, 200), 'sol_traite')
    s.plat(LAI['u0'], LAI['v0'], LAI['u1'], LAI['v1'], (214, 216, 216), 'sol_laiterie')
    # ---------- murs arrière pleine hauteur, murs avant en soubassement
    eg_s, eg_t, eg_l = STAB['egout'], TRA['egout'], LAI['egout']
    s.obox(STAB['u0'] + 0.15, (STAB['v0'] + 34.0) / 2, 0, 0.3, 34.0 - STAB['v0'], eg_s, 0, MURI, prof=-50)                         # mur -u de la stabulation (v 12..34 ; v 34..46 = ouverture vers la salle de traite)
    s.obox(49.0, STAB['v0'] + 0.15, 0, 14.0, 0.3, eg_s, 0, MURI, prof=-50)                                                      # pignon arrière (-v)
    s.obox(STAB['u1'] - 0.1, 29.0, 0, 0.2, 34.0, 0.5, 0, ombre(MURI, 0.85), prof=300)                                           # long pan +u : soubassement
    s.obox(49.0, STAB['v1'] - 0.1, 0, 14.0, 0.2, 0.5, 0, ombre(MURI, 0.85), prof=300)                                           # pignon avant : soubassement
    s.obox(35.0, TRA['v0'] + 0.15, 0, 14.0, 0.3, eg_t, 0, MURI, prof=-50)                                                       # salle de traite : mur arrière (-v)
    s.obox(35.0, TRA['v1'] - 0.1, 0, 14.0, 0.2, 0.5, 0, ombre(MURI, 0.85), prof=300)                                            # mur avant : soubassement
    s.obox(LAI['u0'] + 0.15, 41.0, 0, 0.3, 10.0, eg_l, 0, S3.BLANC, prof=-50)                                                   # laiterie : mur -u
    s.obox(24.5, LAI['v0'] + 0.15, 0, 7.0, 0.3, eg_l, 0, S3.BLANC, prof=-50)                                                    # laiterie : mur arrière
    s.obox(24.5, LAI['v1'] - 0.1, 0, 7.0, 0.2, 0.5, 0, ombre(S3.BLANC, 0.9), prof=300)
    s.obox(LAI['u1'] - 0.05, 41.0, 0, 0.1, 10.0, 1.0, 0, (210, 214, 216), prof=-10)                                             # cloison laiterie / salle de traite : basse + vitrée (le tank se voit de la salle)
    for k in range(5): s.quad([(STAB['u0'] + 0.31, 14 + k * 4.2, 2.0), (STAB['u0'] + 0.31, 17 + k * 4.2, 2.0), (STAB['u0'] + 0.31, 17 + k * 4.2, 3.4), (STAB['u0'] + 0.31, 14 + k * 4.2, 3.4)], (130, 160, 180), -40)
    # ---------- stabulation : barrières vertes (cornadis) + auges + cloisons de logettes + racleurs
    for ub in BARR_U:                                                                                                         # barrière à fourrage VERTE à barreaux (cornadis) : lisse haute, lisse basse, montants tous les 0,66 m (on voit l'auge à travers)
        v0b, v1b = STAB['v0'] + 0.3, STAB['v1'] - 0.3
        for z in (1.3, 0.55): s.tube((ub, v0b, z), (ub, v1b, z), 4, (40, 120, 76), prof=ub + 40 + (1 if z > 1 else 0))
        for v in [v0b + 0.4 + 0.66 * i for i in range(int((v1b - v0b) / 0.66))]: s.ecyl((ub, v, 0.0), (ub, v, 1.32), 0.045, (50, 140, 88), prof=ub + v + 41)
        for v in [v0b + 0.4 + 6.6 * i for i in range(6)]: s.ecyl((ub, v, 0.0), (ub, v, 1.42), 0.08, (36, 104, 66), prof=ub + v + 42)
    for (a, b) in AUGES:
        s.obox((a + b) / 2, (STAB['v0'] + STAB['v1']) / 2, 0, b - a, STAB['v1'] - STAB['v0'] - 1.0, 0.45, 0, (150, 150, 146), toit=(176, 176, 172), prof=a + 12)          # bord de l'auge
    foin = random.Random(seed + 3)                                                                                           # foin visible dans chaque auge (tas irréguliers)
    for (a, b) in AUGES:
        v = STAB['v0'] + 0.9
        while v < STAB['v1'] - 1.6:
            L = foin.uniform(1.6, 3.2); L = min(L, STAB['v1'] - 1.2 - v); c = foin.choice(((206, 176, 72), (196, 164, 62), (214, 186, 88)))
            s.obox((a + b) / 2, v + L / 2, 0.42, b - a - 0.16, L, foin.uniform(0.38, 0.62), 0, c, toit=ombre(c, 1.12), prof=a + 15 + v * 0.01); v += L + foin.uniform(0.15, 0.5)
    for (a, b) in LOGETTES_U:
        for v in [STAB['v0'] + 1.0 + 1.25 * i for i in range(26)]: s.obox((a + b) / 2, v, 0, b - a - 0.2, 0.05, 0.5, 0, (130, 140, 148), prof=a + v + 2)           # cloisons de logettes
    for uc in (45.7, 52.3): s.tube((uc, STAB['v0'] + 1, 0.15), (uc, STAB['v1'] - 1, 0.15), 4, (90, 94, 100), prof=uc + 8)                                   # rail du racleur
    # ---------- salle de traite rotative (DANS le bâtiment, toit classique : on la voit ici sans le toit)
    cu, cv, R, nb, hp = CARRE['cu'], CARRE['cv'], CARRE['R'], CARRE['nb'], CARRE['h']; RI = CARRE['r_in']
    N = 48; rm = (R + RI) / 2; ln = 2 * math.pi * rm / N * 1.12
    for k in range(N):                                                                                                         # plateforme tournante EN ANNEAU (fosse du trayeur au centre, plus basse)
        a = 2 * math.pi * k / N; s.obox(cu + rm * math.cos(a), cv + rm * math.sin(a), 0, ln, R - RI, hp, a + math.pi / 2, (150, 152, 152), toit=(196, 198, 196))
    s.cyl_v(cu, cv, 0.55, 3.0, (176, 182, 188))                                                                                # colonne centrale (alimentation, distribution)
    s.tube((cu, cv, 3.0), (cu, cv, hp + 1.7), 5, (176, 182, 188), prof=cu + cv + 30)
    for k in range(48):                                                                                                        # anneau de lait inox au-dessus de la fosse (rayon 2,7 m)
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48
        s.tube((cu + 2.7 * math.cos(a), cv + 2.7 * math.sin(a), hp + 1.75), (cu + 2.7 * math.cos(a2), cv + 2.7 * math.sin(a2), hp + 1.75), 4, (204, 208, 212), prof=cu + cv + 40 + 3 * math.sin(a))
    for k in range(nb):
        a = 2 * math.pi * k / nb; ca, sa = math.cos(a), math.sin(a)
        ab = a + math.pi / nb; cb, sb = math.cos(ab), math.sin(ab)
        s.tube((cu + 2.4 * ca, cv + 2.4 * sa, hp + 0.95), (cu + 5.05 * ca, cv + 5.05 * sa, hp + 0.95), 3, (184, 190, 196), prof=cu + cv + 25 + 3 * sa)     # barre de séparation de poste
        s.tube((cu + 2.7 * cb, cv + 2.7 * sb, hp + 1.75), (cu + 3.15 * cb, cv + 3.15 * sb, hp + 0.62), 4, BLEU_ARM, prof=cu + cv + 42 + 3 * sb)               # bras de traite BLEU
        s.ell(cu + 3.15 * cb, cv + 3.15 * sb, hp + 0.55, 0.16, 0.1, 0.1, ab, (60, 130, 220), prof=cu + cv + 43 + 3 * sb)                               # griffe bleue
    for k in range(48):                                                                                                        # garde-corps circulaire inox (rayon extérieur) : deux lisses + montants
        a = 2 * math.pi * k / 48; a2 = 2 * math.pi * (k + 1) / 48; r = R + 0.12
        for z in (hp + 1.15, hp + 0.55): s.tube((cu + r * math.cos(a), cv + r * math.sin(a), z), (cu + r * math.cos(a2), cv + r * math.sin(a2), z), 3, (190, 194, 198), prof=cu + cv + 60 + 5 * math.sin(a))
        if k % 3 == 0: s.ecyl((cu + r * math.cos(a), cv + r * math.sin(a), 0), (cu + r * math.cos(a), cv + r * math.sin(a), hp + 1.2), 0.035, (170, 174, 180), prof=cu + cv + 59 + 5 * math.sin(a))
    for (y0, y1) in ((36.0, 38.0), (42.0, 44.0)): s.obox(41.0, (y0 + y1) / 2, 0, 2.0, 0.1, 1.2, 0, (176, 180, 184), prof=cu + cv + 8)       # couloirs d'entrée / sortie vers la stabulation
    # ---------- abreuvoirs dans la stabulation (2) : auge inox, eau
    for (ua, va) in ((45.75, 13.2), (52.25, 13.2)):
        s.obox(ua, va, 0, 2.4, 0.6, 0.55, 0, (170, 176, 180), toit=(96, 150, 190), prof=ua + 4)
    # ---------- laiterie : DEUX tanks à lait inox horizontaux, alimentés par le tuyau de lait venu de la salle de traite ; jauge de niveau ; tuyau jusqu'à la prise du mur extérieur
    for ut in TANKS:
        s.ecyl((ut, 37.8, 1.25), (ut, 43.0, 1.25), 1.0, (214, 218, 222), n=26, prof=ut + 40, capcol=(228, 232, 236))
        for v in (38.4, 42.4): s.obox(ut, v, 0, 1.3, 0.25, 0.3, 0, (120, 124, 128), prof=ut + v + 1)
        s.ecyl((ut, 40.2, 2.2), (ut, 40.2, 2.75), 0.28, (190, 194, 198), prof=ut + 41)                                          # trou d'homme sur le dessus
        s.tube((ut, 40.2, 2.7), (ut, 40.5, 2.7), 6, (196, 200, 204), prof=ut + 44)
        gx = ut + 0.55                                                                                                         # jauge de niveau : tube de verre sur la face avant du tank (lait blanc dans le bas)
        s.quad([(gx - 0.07, 43.03, 0.55), (gx + 0.07, 43.03, 0.55), (gx + 0.07, 43.03, 1.95), (gx - 0.07, 43.03, 1.95)], (200, 214, 222), ut + 44.5)
        s.quad([(gx - 0.07, 43.04, 0.55), (gx + 0.07, 43.04, 0.55), (gx + 0.07, 43.04, 1.45 if ut < 24 else 1.25), (gx - 0.07, 43.04, 1.45 if ut < 24 else 1.25)], (250, 250, 248), ut + 44.6)
    s.tube((cu, cv, hp + 1.75), (27.6, 40.2, 3.0), 6, (204, 208, 212), prof=cu + cv + 5)                                     # ligne de lait : anneau -> traverse la cloison -> laiterie
    s.tube((27.6, 40.2, 3.0), (TANKS[0], 40.2, 3.0), 6, (204, 208, 212), prof=27 + 41)                                       # collecteur au-dessus des tanks
    for ut in TANKS: s.tube((ut, 40.2, 3.0), (ut, 40.2, 2.6), 6, (204, 208, 212), prof=ut + 45)                              # descentes dans les trous d'homme
    for ut, vt in ((TANKS[0], 43.4), (TANKS[1], 43.4)):
        s.tube((ut, 43.0, 0.7), (ut, vt, 0.5), 6, (196, 200, 204), prof=ut + 44)
    s.tube((TANKS[0], 43.4, 0.5), (S3.D['port_lait'][0], LAI['v1'], S3.D['port_lait'][2]), 6, (196, 200, 204), prof=24 + 46)  # sortie vers la prise du mur extérieur (la même que dehors)
    s.tube((TANKS[1], 43.4, 0.5), (TANKS[0], 43.4, 0.5), 6, (196, 200, 204), prof=25 + 46)
    s.obox(22.0, LAI['v0'] + 0.7, 0, 1.0, 0.4, 1.6, 0, (200, 200, 196), prof=22.0 + 37)                                        # armoire électrique
    s.cyl_v(26.8, LAI['v0'] + 1.0, 0.45, 1.6, (200, 204, 208))                                                                # chauffe-eau
    # ---------- plan des animaux et des gens (posés ensuite, en sprites isolés) ; la version « gabarit » peut les dessiner pour tester la place
    deb, car, hum = plan_interieur(rnd)
    meta['rangees'] = deb; meta['carrousel'] = car; meta['humains'] = hum
    if avec_vaches:
        noir = ((238, 238, 234), (40, 40, 42))
        for (u, v, th) in deb: SF.vache(s, u, v, th, col=noir[0], tache=noir[1], pose='stand', E=1.0, prof=u + v + 2.5)
        for (u, v, th) in car: SF.vache(s, u, v, th, col=noir[0], tache=noir[1], pose='stand', E=1.0, z0=hp, prof=cu + cv + 30 + 3 * math.sin(th))
    s.cam_int = cam
    meta.update(U0=U0, V0=V0, U1=U1, V1=V1, carrousel_def=CARRE, barrieres=BARR_U, tanks=TANKS)
    return s, meta


if __name__ == '__main__':
    s, m = interieur_laiterie3(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v4'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'gab_laiterie3_int.png'))
    print({k: (len(v) if isinstance(v, list) else v) for k, v in m.items()})
