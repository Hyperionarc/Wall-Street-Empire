#!/usr/bin/env python3
"""Gabarit EXTÉRIEUR du site porcin v3 (méthode alignée : projection du jeu, sol plat 6x6, volumes simples), tiré de dossier_porcs_v3.py (lui-même tiré de RECHERCHE_FERMES_REELLES.md).
Dessiné : bâtiment unique, quai SURÉLEVÉ, bureau/sas, 3 silos IDENTIQUES alignés + tuyaux, fosse à lisier ronde couverte, route + aires d'asphalte et dalles de béton (parking, pompage, quai, équarrissage,
couloir d'aliment), grand parc de terre battue clôturé avec abri, bauge, dalle et auges. PAS de porc, PAS de véhicule, PAS d'ouvrier (sprites posés ensuite).
    /root/imggen/venv/bin/python scenes_porcs3.py   -> travail/v3/gab/porcs_v3_ext.png"""
import math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam
from gabarit_objets import Scene3
import dossier_porcs_v3 as D
import scenes_fermes as SF
CLE = (205, 205, 205); TERRE = SF.TERRE; ACIER = SF.ACIER


def cercle(uc, vc, r, n=40):
    return [(uc + r * math.cos(2 * math.pi * k / n), vc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def exterieur_porcs3():
    b = D.BAT; q = D.QUAI; w, h = D.EMPRISE; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    cam = Cam(w, h, wc, W_, H_, marge_bas=24); s = Scene3(cam, fond=CLE, sol=D.HERBE); meta = dict(vehicules=[], animaux=[], zones={})
    u0, v0, u1, v1 = b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    # ---------------- sol : parc de terre, route et aires (asphalte / béton) ; le reste = herbe
    P = D.PARC; s.plat(P[0][0], P[0][1], P[2][0], P[2][1], TERRE)
    s.plat_poly(D.BAUGE, (66, 50, 36), 'bauge'); s.plat(*D.DALLE_AUGES, SF.BETON)
    r0 = D.ROUTE; s.plat(*r0, D.ASPHALTE)
    for k in range(10): s.plat(1.5 + 6 * k, 58.0, 4.5 + 6 * k, 58.25, (226, 222, 200))                              # ligne d'axe pointillée
    for (a_, col) in ((D.APRON_QUAI, D.ASPHALTE), (D.COULOIR_ALIMENT, D.ASPHALTE), (D.PARKING, D.ASPHALTE), (D.STAND_TONNE, D.BETON), (D.PAD_EQUARRISSAGE, D.BETON), (D.SENTIER, D.BETON)):
        s.plat(*a_, col)
    f = D.FOSSE; s.plat_poly(cercle(f['u'], f['v'], f['r'] + 1.0), D.BETON, 'ceinture_fosse')
    for k in range(4): s.plat(D.PARKING[0] + 1.2 + 3.0 * k, D.PARKING[1] + 0.6, D.PARKING[0] + 1.35 + 3.0 * k, D.PARKING[3] - 0.5, (230, 230, 226))   # lignes de places
    # ---------------- parc : clôture périmétrique (le fond et la droite), abri, auges
    for a_, b_ in zip(P, P[1:] + P[:1]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 4))
        for k in range(n_):
            s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=1.2, col=(120, 100, 80))
    SF.auvent(s, *D.ABRI, nb=0)
    for cu in (24, 31, 38): s.obox(cu, 4.4, 0, 4.4, 0.55, 0.42, 0, ACIER, toit=(210, 214, 218), prof=cu + 5.4)
    for cu in (24, 31, 38): s.cyl_v(cu - 1.8, 2.6, 0.26, 1.0, (200, 160, 60), cone=0.3)
    # ---------------- bâtiment, quai, bureau/sas
    SF.bat_ext(s, b, portes=D.PORTES_X, vent=True)
    qu0, qu1 = u0 + q['x0'], u0 + q['x1']; qv = v1 + q['prof'] / 2
    s.obox((qu0 + qu1) / 2, qv, 0, qu1 - qu0, q['prof'], q['haut'], 0, (128, 128, 124), toit=(204, 204, 198), prof=(qu0 + qu1) / 2 + qv + 1.0)
    for ub in (qu0 + 2.0, qu1 - 2.0): s.obox(ub, v1 + q['prof'] + 0.12, 0.2, 0.7, 0.25, 0.7, 0, (36, 36, 36), toit=(50, 50, 50), prof=ub + v1 + q['prof'] + 2)
    for k in range(3): s.obox(qu0 - 0.5 - 0.5 * (2 - k) + 0.25, v1 + q['prof'] - 1.0, 0, 1.0, 1.6, 0.4 * (3 - k), 0, (150, 150, 146), toit=(190, 190, 184), prof=qu0 + v1 + q['prof'] + 2 - k * 0.1)
    qc = (qu0 + qu1) / 2; dep = (u0 + u1 + v0 + v1) / 2 + 0.01 + 6
    porte_quai = [(qc - 2.6, v1 + 0.03, q['haut']), (qc + 2.6, v1 + 0.03, q['haut']), (qc + 2.6, v1 + 0.03, 3.7), (qc - 2.6, v1 + 0.03, 3.7)]
    s.quad(porte_quai, (52, 48, 44), dep + 3)
    bu = D.BUREAU; bc = ((bu['u0'] + bu['u1']) / 2, (bu['v0'] + bu['v1']) / 2)
    s.obox(bc[0], bc[1], 0, bu['u1'] - bu['u0'], bu['v1'] - bu['v0'], bu['h'], 0, (214, 206, 188), toit=(120, 124, 126), prof=bc[0] + bc[1] + 1.0)
    s.quad([(bu['u0'] + 1.0, bu['v1'] + 0.03, 0), (bu['u0'] + 2.3, bu['v1'] + 0.03, 0), (bu['u0'] + 2.3, bu['v1'] + 0.03, 2.2), (bu['u0'] + 1.0, bu['v1'] + 0.03, 2.2)], (70, 66, 62), bc[0] + bc[1] + 8)      # porte du bureau
    for ux in (3.6, 5.4): s.quad([(bu['u0'] + ux, bu['v1'] + 0.03, 1.1), (bu['u0'] + ux + 1.2, bu['v1'] + 0.03, 1.1), (bu['u0'] + ux + 1.2, bu['v1'] + 0.03, 2.1), (bu['u0'] + ux, bu['v1'] + 0.03, 2.1)], (70, 84, 96), bc[0] + bc[1] + 8)
    # ---------------- 3 silos IDENTIQUES alignés + tuyaux d'aliment vers le pignon + pieds
    for (typ, su, sv, r, hh) in D.SILOS:
        s.cyl_v(su, sv, r, hh - 0.9, (196, 198, 202), z0=0.0, cone=0.9); s.ecyl((su, sv, 0), (su, sv, 0.7), r * 0.9, (120, 124, 128))
        s.tube((su - r * 0.9, sv, 6.6), (u1 + 0.25, sv, 5.2), 7, (150, 154, 158), prof=su + sv + 3)
        s.tube((su + r * 0.7, sv + r * 0.3, 1.6), (su + r * 0.7, sv + r * 0.3, 0.0), 7, (120, 124, 128), prof=su + sv + 0.5)
    s.plat(D.SILOS[0][1] - 2.2, D.SILOS[0][2] - 2.3, D.SILOS[0][1] + 2.2, D.SILOS[-1][2] + 2.3, D.BETON)
    # ---------------- fosse à lisier ronde couverte + regard de pompage
    s.cyl_v(f['u'], f['v'], f['r'], f['h'], (166, 166, 160), cone=0.5)
    s.obox(24.0, f['v'] + f['r'] + 0.55, 0, 1.0, 0.8, 0.9, 0, (120, 124, 128), prof=f['u'] + f['v'] + 6)
    s.tube((24.0, f['v'] + f['r'] + 0.55, 0.9), (22.8, f['v'] + f['r'] + 1.4, 0.9), 5, (96, 100, 104), prof=f['u'] + f['v'] + 8)
    # ---------------- occulteurs (volumes qui cachent les porcs) + emprises
    occ = [('batiment', [(u0, v0), (u1, v1)], b['faite'])]
    for (typ, su, sv, r, hh) in D.SILOS: occ.append(('silo', [(su - r, sv - r), (su + r, sv + r)], hh + 1.0))
    occ.append(('bureau', [(bu['u0'], bu['v0']), (bu['u1'], bu['v1'])], bu['h'])); occ.append(('quai', [(qu0, v1), (qu1, v1 + q['prof'])], q['haut']))
    occ.append(('cuve', [(f['u'] - f['r'], f['v'] - f['r']), (f['u'] + f['r'], f['v'] + f['r'])], f['h'] + 0.6))
    occ.append(('abri', [(D.ABRI[0], D.ABRI[1]), (D.ABRI[2], D.ABRI[3])], 3.6))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz, **({'egout': b['egout']} if n == 'batiment' else {})) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['porte_quai'] = porte_quai; meta['bat'] = dict(b); meta['route'] = r0
    meta['quai'] = dict(face_v=v1 + q['prof'], x=(qu0, qu1), haut=q['haut'])
    meta['type'] = 'fpig'; meta['emprise'] = D.EMPRISE; meta['hauteur_max_m'] = max([x[4] for x in D.SILOS] + [b['faite']]); meta['face_l'] = list(b['mur']); meta['face_r'] = [round(c * 0.72) for c in b['mur']]
    meta['emprises'] = {'batiment': [(u0, v0), (u1, v1)], 'quai': [(qu0, v1), (qu1, v1 + q['prof'])], 'bureau': [(bu['u0'], bu['v0']), (bu['u1'], bu['v1'])], 'fosse': [(f['u'] - f['r'], f['v'] - f['r']), (f['u'] + f['r'], f['v'] + f['r'])],
                        'silos': [(D.SILOS[0][1] - 1.6, D.SILOS[0][2] - 1.6), (D.SILOS[0][1] + 1.6, D.SILOS[-1][2] + 1.6)]}
    return s, meta


def aire_poly(P):
    return 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))))


if __name__ == '__main__':
    s, m = exterieur_porcs3(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v3', 'gab'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'porcs_v3_ext.png'))
    print('parc %.1f %% de l\'emprise' % (100 * aire_poly(m['parc']) / 3600))
