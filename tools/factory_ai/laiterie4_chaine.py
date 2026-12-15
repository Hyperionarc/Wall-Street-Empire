#!/usr/bin/env python3
"""Chaîne EXTÉRIEUR v4 = v3 + correctifs ciblés (audit indépendant) : E1 silos 3 identiques (retouche_silos_v4, sur le brut), E2 prise de lait + tuyau au camion et ouvrier décalé, E3 vaches sans aucun contact, E8 blocs bruns retirés.
Sortie : travail/v4/cand/laiterie_v4_<seed>/ferme_bovins_ext_v4.png.    /root/imggen/venv/bin/python laiterie4_chaine.py --brut brut.png seed"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from PIL import Image, ImageDraw
import laiterie3_chaine as C, scenes_pilote as SP, vaches_v3_lib as VL
C.DM = 14; C.D['E_vache'] = 1.42; C.NOM = 'ferme_bovins_ext_v4'; SP.SCENES[C.NOM] = C._scene; VL.RX = (0.4, 0.6); VL.EXACT = 2
import scenes_laiterie3 as S3
S3.D['tracteur'] = ('tracteur', 14.3, 45.5, 'v', 1.0); S3.D['remorque'] = ('remorque_balles', 14.3, 40.0, 'v', 1.0)      # hors du toit de la laiterie
C.HUM_EXT[1] = ('ouvrier_marche', 10.2, 43.5)
C.HUM_EXT[0] = ('ouvrier_tablette', 21.2, 50.6)                                   # chauffeur à côté du raccord, plus derrière la cuve
_poser = C.poser_humains


def tuyau(im, cam):
    """Prise de lait inox sur le mur de la laiterie (u 23,6 v 46) + flexible noir cannelé vers la vanne arrière de la citerne (E2)."""
    S = 6; W, H = im.size; x0, y0 = 280, 360; w, h = 90, 80
    lay = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda x, y: ((x - x0) * S, (y - y0) * S)
    px, py = cam.p(23.6, 46.0, 1.1)[:2]                                            # prise sur le mur (point du gabarit)
    px, py = px - 8, py - 11                                                       # un peu au-dessus de la cuve : visible
    A = P(px, py); B = P(px + 5, py - 1.5)
    d.line([A, B], fill=(205, 210, 214, 255), width=int(3.2 * S)); d.line([A, B], fill=(150, 156, 160, 255), width=int(1.0 * S))      # tube inox sur le mur
    d.ellipse([A[0] - 2.2 * S, A[1] - 2.2 * S, A[0] + 2.2 * S, A[1] + 2.2 * S], fill=(225, 228, 230, 255), outline=(110, 115, 120, 255), width=int(0.6 * S))   # bride
    ex, ey = px - 6, py + 12                                                       # vanne arrière de la citerne
    pts = [P(px, py), P(px - 2.5, py + 5), P(px - 4.5, py + 9), P(ex, ey)]
    d.line(pts, fill=(25, 25, 28, 255), width=int(2.6 * S), joint='curve'); d.line(pts, fill=(70, 72, 78, 255), width=int(0.9 * S), joint='curve')
    for i in range(1, 8):                                                          # cannelures
        t = i / 8; qx = px + (ex - px) * t - 2.5 * np.sin(np.pi * t); qy = py + (ey - py) * t; X, Y = P(qx, qy); d.line([X - 1.5 * S, Y - 0.6 * S, X + 1.5 * S, Y + 0.6 * S], fill=(10, 10, 12, 255), width=int(0.7 * S))
    d.ellipse([P(ex, ey)[0] - 1.8 * S, P(ex, ey)[1] - 1.8 * S, P(ex, ey)[0] + 1.8 * S, P(ex, ey)[1] + 1.8 * S], fill=(200, 204, 208, 255), outline=(90, 95, 100, 255), width=int(0.5 * S))   # raccord inox
    lay = lay.resize((w, h), Image.LANCZOS); im = im.convert('RGBA'); im.alpha_composite(lay, (x0, y0)); return im


def poser_humains(im, cam, gen, E=None):
    im = tuyau(im, cam); return _poser(im, cam, gen, E)


C.poser_humains = poser_humains
if __name__ == '__main__':
    args = sys.argv[1:]; brut = None
    if args and args[0] == '--brut': brut = args[1]; args = args[2:]
    for sd in args:
        sortie = os.path.join(C.T4, 'cand', f'laiterie_v4_{sd}'); fich, M = C.finaliser(int(sd), brut=brut, sortie=sortie, graine_vaches=int(os.environ.get('GV', '23')))
        print('seed', sd, fich, 'vaches', len(M['vaches']), 'humains', len(M['humains']), flush=True)
