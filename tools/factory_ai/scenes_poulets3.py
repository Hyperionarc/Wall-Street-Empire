#!/usr/bin/env python3
"""Gabarit EXTÉRIEUR de la ferme de poulets v3 (reprise de la v2 : même bâtiment, même parc d'herbe, mêmes poules) avec :
 - un QUAI de chargement surélevé (boîte de 1,3 m à face verticale + escalier) à la place de la rampe, porte du bâtiment au niveau du quai, camion collé au quai ;
 - des MANGEOIRES rondes à assiette, deux longues auges et des ABREUVOIRS ronds, bien visibles et répartis dans le parc (même style que la coupe : assiettes galvanisées, abreuvoirs bleu-gris) ;
 - AUCUN accessoire sans usage : plus de palettes, caisses, balles ni cuve. Restent : silo relié au bâtiment, quai, camion (sprite), clôtures.
    /root/imggen/venv/bin/python scenes_poulets3.py"""
import math, os, random, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam
from gabarit_objets import Scene3
from dossiers_fermes import DOSSIERS, HERBE
import scenes_fermes as SF
from scenes_poulets2 import aire_poly, masque_occulteurs
CLE = (205, 205, 205); GRAVIER = SF.GRAVIER; CLE_D = 'poulets_v3'; BETON = (176, 176, 170)
GALVA = (172, 176, 180)


def equipements_parc():
    """Positions (m) : cabanes basses, mangeoires rondes à assiette, longues auges, abreuvoirs ronds. Répartis sur tout le parc, loin des clôtures et du bâtiment."""
    arks = [(9.0, 22.0, 0.0), (30.0, 8.5, 0.0), (46.0, 20.0, 0.0), (57.0, 36.0, math.pi / 2)]
    feed = [(15.0, 12.0), (24.0, 26.0), (36.0, 21.0), (47.0, 7.0), (7.0, 28.0), (53.0, 27.0), (20.0, 5.0), (41.0, 27.5)]       # mangeoires rondes (assiette suspendue)
    augets = [(28.0, 16.0, 0.0), (12.0, 17.5, 0.0)]                                                                              # longues auges (5 m)
    drink = [(19.0, 19.0), (41.0, 12.0), (10.0, 7.0), (52.0, 16.0), (33.0, 28.0), (4.5, 16.0), (56.0, 41.0)]
    return arks, feed, augets, drink


def exterieur_poulets3():
    D = DOSSIERS[CLE_D]; b = D['bat']; q = D['quai']
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    cam = Cam(w, h, wc, W_, H_, marge_bas=24); s = Scene3(cam, fond=CLE, sol=HERBE)
    meta = dict(vehicules=[], animaux=[], zones={})
    u0, v0, u1, v1 = b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    # aire de service en gravier : seulement là où le camion travaille ; le reste du bas de la parcelle reste en herbe (plus de grande cour vide)
    s.plat(14, 46.3, 60, 59.2, GRAVIER); s.plat(52, 49.5, 60, 57.5, (170, 168, 160))
    s.plat(2.5, 47.5, 8.0, 52.5, BETON)                                        # dalle sous le silo
    meta['acces'] = [(52, 49.5), (60, 49.5), (60, 57.5), (52, 57.5)]; meta['cour'] = [(16, 47), (52, 47), (52, 59), (16, 59)]
    P = D['parc']
    for a_, b_ in zip(P, P[1:] + P[:1]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 4))
        for k in range(n_):
            s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=1.3, col=(120, 100, 80))
            if a_[1] == b_[1] == 32.2: s.objs[-1] = (0.5, s.objs[-1][1])
    arks, feed, augets, drink = equipements_parc()
    occ = []
    for (au, av, th) in arks:
        L_, W_a = (4.6, 2.8) if th == 0 else (2.8, 4.6)
        s.obox(au, av, 0, L_, W_a, 1.9, 0, (196, 170, 120), toit=(112, 118, 120), prof=au + av + 1)
        occ.append(('cabane', [(au - L_ / 2, av - W_a / 2), (au + L_ / 2, av + W_a / 2)], 1.9))
    for (fu, fv) in feed:                                                      # mangeoire ronde à assiette : poteau + assiette galvanisée large + couvercle conique (comme les assiettes sur chaîne de la coupe)
        s.ecyl((fu, fv, 0), (fu, fv, 1.5), 0.12, (110, 114, 118), prof=fu + fv + 0.2)
        s.cyl_v(fu, fv, 1.15, 0.5, GALVA, z0=0.9, cone=0.0)
        s.cyl_v(fu, fv, 0.55, 0.6, (214, 70, 54), z0=1.4, cone=0.5)            # trémie rouge au centre (visible, repère de couleur)
        occ.append(('mangeoire', [(fu - 1.25, fv - 1.25), (fu + 1.25, fv + 1.25)], 2.5))
    for (au, av, th) in augets:                                                # longues auges galvanisées sur pieds
        s.obox(au, av, 0.35, 5.2, 1.0, 0.55, th, GALVA, toit=(206, 210, 214), prof=au + av + 0.8)
        for dx in (-2.2, 2.2): s.obox(au + dx, av, 0, 0.3, 0.8, 0.35, th, (110, 114, 118), prof=au + av + 0.7)
        occ.append(('auge', [(au - 2.7, av - 0.7), (au + 2.7, av + 0.7)], 1.0))
    for (du, dv) in drink:                                                     # abreuvoirs ronds : cuvette bleu-gris + cloche
        s.cyl_v(du, dv, 1.0, 0.45, (150, 156, 164), cone=0.0)
        s.cyl_v(du, dv, 0.6, 0.55, (70, 120, 190), z0=0.45, cone=0.25)
        occ.append(('abreuvoir', [(du - 1.1, dv - 1.1), (du + 1.1, dv + 1.1)], 1.3))
    SF.bat_ext(s, b, portes=D['portes_x'], vent=True)
    # QUAI SURÉLEVÉ : plate-forme à face verticale sombre, dessus clair, deux butoirs, escalier à gauche ; la porte du bâtiment est au niveau du dessus du quai
    qu0, qu1 = u0 + q['x0'], u0 + q['x1']; qv = v1 + q['prof'] / 2
    s.obox((qu0 + qu1) / 2, qv, 0, qu1 - qu0, q['prof'], q['haut'], 0, (128, 128, 124), toit=(204, 204, 198), prof=(qu0 + qu1) / 2 + qv + 1.0)
    for ub in (qu0 + 2.0, qu1 - 2.0): s.obox(ub, v1 + q['prof'] + 0.12, 0.2, 0.7, 0.25, 0.7, 0, (36, 36, 36), toit=(50, 50, 50), prof=ub + v1 + q['prof'] + 2)
    for k in range(3):                                                         # escalier (3 marches) sur le côté gauche du quai
        s.obox(qu0 - 0.5 - 0.5 * (2 - k) + 0.25, v1 + q['prof'] - 1.0, 0, 1.0 + 0.0 * k, 1.6, 0.4 * (3 - k), 0, (150, 150, 146), toit=(190, 190, 184), prof=qu0 + v1 + q['prof'] + 2 - k * 0.1)
    dep = (u0 + u1 + v0 + v1) / 2 + 0.01 + 6
    porte_quai = [(qu0 + 1.2, v1 + 0.03, q['haut']), (qu1 - 1.2, v1 + 0.03, q['haut']), (qu1 - 1.2, v1 + 0.03, 3.0), (qu0 + 1.2, v1 + 0.03, 3.0)]
    s.quad(porte_quai, (52, 48, 44), dep + 3)
    for (typ, su, sv, r, hh) in D['silos']:                                    # silo d'aliment unique, relié au bâtiment
        s.cyl_v(su, sv, r, hh, (196, 198, 202), cone=0.9); s.ecyl((su, sv, 0), (su, sv, 0.6), r * 0.9, (120, 124, 128))
        s.tube((su, sv - r * 0.6, 5.6), (su + 0.5, v1 + 0.2, 3.0), 9, (150, 154, 158), prof=su + sv + 3)
        s.tube((su - r * 0.6, sv, 1.6), (su - r * 0.6, sv, 0.0), 8, (120, 124, 128), prof=su + sv + 0.5)
    for v_ in (49.5, 57.5): s.ecyl((60, v_, 0), (60, v_, 2.2), 0.18, (90, 90, 90), prof=60 + v_)
    occ.insert(0, ('batiment', [(u0, v0), (u1, v1)], b['faite']))
    for (typ, su, sv, r, hh) in D['silos']: occ.append(('silo', [(su - r, sv - r), (su + r, sv + r)], hh + 0.9))
    occ.append(('quai', [(qu0, v1), (qu1, v1 + q['prof'])], q['haut']))
    for (nom, u, v, ax, *fc) in D['vehicules']: meta['vehicules'].append(dict(nom=nom, u=u, v=v, axe=ax, facteur=(fc[0] if fc else 1.0)))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz, **({'egout': b['egout']} if n == 'batiment' else {})) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['arks'] = arks; meta['feed'] = feed; meta['drink'] = drink; meta['augets'] = augets; meta['porte_quai'] = porte_quai
    meta['quai'] = dict(face_v=v1 + q['prof'], x=(qu0, qu1), haut=q['haut'], dessus=[(qu0, v1, q['haut']), (qu1, v1, q['haut']), (qu1, v1 + q['prof'], q['haut']), (qu0, v1 + q['prof'], q['haut'])],
                        face=[(qu0, v1 + q['prof'], 0), (qu1, v1 + q['prof'], 0), (qu1, v1 + q['prof'], q['haut']), (qu0, v1 + q['prof'], q['haut'])])
    meta['equipements_gabarit'] = ['batiment', 'quai', 'escalier', 'butoirs', 'silo', 'vis', 'cloture', 'cabanes', 'mangeoires', 'auges', 'abreuvoirs', 'camion']          # liste complète : rien d'autre n'est dessiné
    meta['emprises'] = [('batiment', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), ('quai', [(qu0, v1), (qu1, v1), (qu1, v1 + q['prof']), (qu0, v1 + q['prof'])]),
                        ('silo', [(3.5, 48.5), (6.5, 48.5), (6.5, 51.5), (3.5, 51.5)]), ('parc', P), ('camion', [(25.5, 48.5), (28.5, 48.5), (28.5, 58), (25.5, 58)]), ('cour_gravier', [(14, 46.3), (60, 46.3), (60, 59.2), (14, 59.2)])]
    meta['bat'] = dict(b); meta['hauteur_max_m'] = max([x[4] for x in D['silos']] + [b['faite']])
    meta['zones_sans_poules'] = dict(gravier=[[(14, 46.3), (60, 46.3), (60, 59.2), (14, 59.2)]])
    return s, meta


if __name__ == '__main__':
    s, m = exterieur_poulets3(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v2', 'gab'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'poulets_v3_ext.png'))
    print('parc %.1f %%' % (100 * aire_poly(m['parc']) / (s.cam.Lu * s.cam.Lv)))
