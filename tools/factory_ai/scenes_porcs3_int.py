#!/usr/bin/env python3
"""Gabarit INTERIEUR du porcherie v3 (coupe iso 1280x800) : COQUILLE VIDE DESENCOMBREE.
Même bâtiment que l'extérieur v3 (48 m x 16 m, murs de brique, même quai de chargement à l'extrémité droite côté avant), toit et murs avant retirés (soubassement de 0,5 m),
murs arrière pleine hauteur. Contenu volontairement minimal (audit : plots jaunes, haubans, gros tubes, rampe = retirés) :
  deux rangées de 7 cases face à face de part et d'autre d'une allée centrale en béton ; chaque case : cloisons basses, bande de caillebotis au fond, une auge inox côté allée, un abreuvoir à cuvette ;
  à droite, l'aire de chargement (béton plein, deux barrières basses de tri) devant la porte du quai ; aucun animal, aucune personne (sprites posés ensuite).
    /root/imggen/venv/bin/python scenes_porcs3_int.py   -> travail/v3/gab/porcs_v3_int.png"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import ombre
from gabarit_objets import Scene3
import dossier_porcs_v3 as D
import scenes_fermes as SF

B = D.BAT; L, W = B['L'], B['W']                      # 48 x 16
MUR = B['mur']; EG = B['egout']
BETON = (190, 188, 182); BETON_CL = (206, 204, 198); CAILLEB = (96, 92, 86); ACIER = (176, 182, 188); CLOIS = (148, 154, 158)
ALLEE = (6.8, 9.2)                                     # axe central de l'allée d'alimentation (v)
PEN_W = 5.0; NB_CASES = 7; U_CASES = NB_CASES * PEN_W   # 35 m de cases ; 36..48 = aire de chargement (face à la porte du quai : u local 36..46)
PORTE = (D.QUAI['x0'], D.QUAI['x1'])                   # porte de chargement dans le mur avant (u local)
CLE = (205, 205, 205)


def cases():
    """Liste des cases : dict(u0, u1, v0, v1, rangee 'arriere'/'avant', v_auge, v_fond). Rangée arrière = côté -v (mur peint), avant = côté +v (mur coupé)."""
    out = []
    for k in range(NB_CASES):
        u0 = k * PEN_W
        out.append(dict(u0=u0, u1=u0 + PEN_W, v0=0.3, v1=ALLEE[0], rangee='arriere', v_auge=ALLEE[0] - 0.4, v_fond=0.3))
        out.append(dict(u0=u0, u1=u0 + PEN_W, v0=ALLEE[1], v1=W - 0.3, rangee='avant', v_auge=ALLEE[1] + 0.4, v_fond=W - 0.3))
    return out


def interieur_porcs3(seed=5):
    cam = SF.cam_int(L, W); s = Scene3(cam, fond=CLE, sol=(150, 146, 136)); meta = dict()
    s.plat(0, 0, L, W, BETON, 'sol')
    mur = ombre(MUR, 0.95)
    # murs arrière pleine hauteur (long pan -v et pignon -u), murs avant en soubassement 0,5 m
    s.obox(L / 2, 0.15, 0, L, 0.3, EG, 0, mur, prof=-50); s.obox(0.15, W / 2, 0, 0.3, W, EG, 0, mur, prof=-50)
    for x in range(4, int(L) - 3, 7):                                   # petites fenêtres hautes sur le mur arrière (comme l'extérieur)
        s.quad([(x, 0.32, 1.9), (x + 1.4, 0.32, 1.9), (x + 1.4, 0.32, 2.7), (x, 0.32, 2.7)], (86, 104, 120), -40)
    s.obox(PORTE[0] / 2 - 0.1, W - 0.1, 0, PORTE[0] - 0.2, 0.2, 0.5, 0, ombre(mur, 0.9), prof=200)                        # soubassement avant, interrompu par la porte du quai
    s.obox((PORTE[1] + L) / 2 + 0.1, W - 0.1, 0, L - PORTE[1] - 0.2, 0.2, 0.5, 0, ombre(mur, 0.9), prof=200)
    s.obox(L - 0.1, W / 2, 0, 0.2, W, 0.5, 0, ombre(mur, 0.8), prof=200)                                                  # soubassement du pignon +u
    s.plat(PORTE[0], W - 0.3, PORTE[1], W, (150, 150, 146), 'seuil')                                                      # seuil en béton gris de la porte du quai
    # allée centrale + aire de chargement
    s.plat(0.3, ALLEE[0], L - 0.2, ALLEE[1], BETON_CL, 'allee')
    s.plat(U_CASES + 0.2, 0.3, L - 0.2, W - 0.3, BETON_CL, 'aire_chargement')
    # cases
    for c in cases():
        if c['rangee'] == 'arriere':
            s.plat(c['u0'] + 0.1, 0.3, c['u1'] - 0.1, 2.5, CAILLEB, 'caillebotis')                                          # fond : caillebotis
            s.plat(c['u0'] + 0.1, 2.5, c['u1'] - 0.1, ALLEE[0], (182, 180, 172), 'aire_repos')
        else:
            s.plat(c['u0'] + 0.1, W - 2.5, c['u1'] - 0.1, W - 0.3, CAILLEB, 'caillebotis')
            s.plat(c['u0'] + 0.1, ALLEE[1], c['u1'] - 0.1, W - 2.5, (182, 180, 172), 'aire_repos')
    for k in range(NB_CASES + 1):                                                                                          # cloisons pleines basses entre les cases
        u = k * PEN_W
        s.obox(u + 0.05, (0.3 + ALLEE[0]) / 2, 0, 0.1, ALLEE[0] - 0.3, 0.95, 0, CLOIS, toit=(190, 194, 198), prof=u + 2)
        s.obox(u + 0.05, (ALLEE[1] + W - 0.3) / 2, 0, 0.1, W - 0.3 - ALLEE[1], 0.95, 0, CLOIS, toit=(190, 194, 198), prof=u + 14)
    for c in cases():                                                                                                       # auge inox côté allée + abreuvoir à cuvette dans l'angle du fond
        uc = (c['u0'] + c['u1']) / 2
        s.obox(uc, c['v_auge'], 0, 3.2, 0.5, 0.3, 0, ACIER, toit=(214, 218, 222), prof=uc + c['v_auge'] + 1)
        ud = c['u0'] + 0.8; vd = 0.9 if c['rangee'] == 'arriere' else W - 0.9
        s.ecyl((ud, vd, 0.0), (ud, vd, 0.35), 0.28, ACIER, prof=ud + vd + 1, capcol=(110, 160, 200))
    for ub in (U_CASES + 0.15,):                                                                                            # barrières de tri de l'aire de chargement (deux, basses, sur les lignes des cloisons)
        s.obox(ub + 0.05, (0.3 + ALLEE[0]) / 2, 0, 0.1, ALLEE[0] - 0.3, 0.95, 0, CLOIS, toit=(190, 194, 198), prof=ub + 2)
    s.obox(U_CASES + 6.0, ALLEE[0] + 0.05, 0, 11.6, 0.1, 0.95, 0, CLOIS, toit=(190, 194, 198), prof=U_CASES + 6 + ALLEE[0])
    deb = cases()
    meta.update(cases=deb, L=L, W=W, allee=ALLEE, porte=PORTE, u_cases=U_CASES)
    s.cam_int = cam
    return s, meta


if __name__ == '__main__':
    s, m = interieur_porcs3(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v3', 'gab'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'porcs_v3_int.png')); print(g.size, len(m['cases']), 'cases')
