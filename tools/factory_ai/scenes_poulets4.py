#!/usr/bin/env python3
"""Gabarit EXTÉRIEUR de la ferme de poulets v4 (reprise de la v3 : parc d'herbe, poules, quai) avec :
 - un poulailler ÉLARGI (52 x 14 m, +21 % de surface), seulement 2 portes côté cour (porte de quai + une porte piéton) ;
 - une ROUTE d'asphalte le long du bord bas de la parcelle, le quai et le camion (sprite) tout à l'entrée, côté route, cabine vers la route ;
 - un SILO À GRAINS (trémie) relié au bâtiment par une vis, un TRACTEUR (sprite) garé sur l'HERBE à côté ;
 - des MANGEOIRES (assiettes rondes sur poteau, trémie) et LONGUES AUGES JAUNES ; abreuvoirs ronds gris-bleu ; aucun accessoire sans usage.
    /root/imggen/venv/bin/python scenes_poulets4.py"""
import math, os, random, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam
from gabarit_objets import Scene3
from dossiers_fermes import DOSSIERS, HERBE
import scenes_fermes as SF
from scenes_poulets2 import aire_poly, masque_occulteurs
CLE = (205, 205, 205); GRAVIER = SF.GRAVIER; CLE_D = 'poulets_v4'; BETON = (176, 176, 170); ASPHALTE = (92, 94, 98)
GALVA = (172, 176, 180); JAUNE = (238, 192, 36); JAUNE_CLAIR = (250, 218, 74)


def equipements_parc():
    """Positions (m). Tout reste à v <= 25 (au-delà, le toit du bâtiment cache les poules)."""
    arks = [(7.0, 19.0, 0.0), (32.0, 6.5, 0.0), (46.0, 17.0, 0.0), (57.0, 38.0, math.pi / 2)]
    feed = [(14.0, 10.0), (22.0, 22.0), (36.0, 15.0), (47.0, 8.0), (11.5, 24.0), (54.0, 21.0), (20.0, 4.5), (41.0, 24.0)]
    augets = [(28.0, 13.0, 0.0), (12.0, 14.5, 0.0)]
    drink = [(19.0, 16.0), (41.0, 11.0), (9.0, 7.0), (51.0, 14.0), (31.0, 23.0), (4.5, 12.0), (27.0, 5.0)]
    return arks, feed, augets, drink


def exterieur_poulets4():
    D = DOSSIERS[CLE_D]; b = D['bat']; q = D['quai']
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    cam = Cam(w, h, wc, W_, H_, marge_bas=24); s = Scene3(cam, fond=CLE, sol=HERBE)
    meta = dict(vehicules=[], animaux=[], zones={})
    u0, v0, u1, v1 = b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    # aire de service en gravier devant le quai ; ROUTE d'asphalte le long du bord bas (avec ligne d'axe pointillée) ; le reste du bas de la parcelle (côté silo) reste en HERBE
    qu0, qu1 = u0 + q['x0'], u0 + q['x1']
    s.plat(24, v1 + 0.3, 60, 55.5, GRAVIER)
    rt = D['route']; s.plat(rt[0][0], rt[0][1], rt[2][0], rt[2][1], ASPHALTE)
    for k in range(10): s.plat(1.5 + 6 * k, 57.65, 4.5 + 6 * k, 57.95, (226, 222, 200))
    s.plat(2.5, 47.5, 11.5, 56.0, BETON) if False else s.plat(3.2, 47.3, 9.8, 53.2, BETON)       # dalle sous le silo à grains
    meta['acces'] = [(46, 55.5), (60, 55.5), (60, 60), (46, 60)]; meta['cour'] = [(24, 47), (60, 47), (60, 60), (24, 60)]
    P = D['parc']
    for a_, b_ in zip(P, P[1:] + P[:1]):
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 4))
        for k in range(n_):
            s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=1.3, col=(120, 100, 80))
            if a_[1] == b_[1] == P[-1][1]: s.objs[-1] = (0.5, s.objs[-1][1])
    arks, feed, augets, drink = equipements_parc()
    occ = []
    for (au, av, th) in arks:
        L_, W_a = (4.6, 2.8) if th == 0 else (2.8, 4.6)
        s.obox(au, av, 0, L_, W_a, 1.9, 0, (196, 170, 120), toit=(112, 118, 120), prof=au + av + 1)
        occ.append(('cabane', [(au - L_ / 2, av - W_a / 2), (au + L_ / 2, av + W_a / 2)], 1.9))
    for (fu, fv) in feed:                                                      # mangeoire ronde : poteau gris + grande assiette JAUNE + trémie jaune clair au centre
        s.ecyl((fu, fv, 0), (fu, fv, 1.5), 0.12, (110, 114, 118), prof=fu + fv + 0.2)
        s.cyl_v(fu, fv, 1.15, 0.5, JAUNE, z0=0.9, cone=0.0)
        s.cyl_v(fu, fv, 0.55, 0.6, JAUNE_CLAIR, z0=1.4, cone=0.5)
        occ.append(('mangeoire', [(fu - 1.25, fv - 1.25), (fu + 1.25, fv + 1.25)], 2.5))
    for (au, av, th) in augets:                                                # longues auges JAUNES sur pieds gris
        s.obox(au, av, 0.35, 5.2, 1.0, 0.55, th, JAUNE, toit=JAUNE_CLAIR, prof=au + av + 0.8)
        for dx in (-2.2, 2.2): s.obox(au + dx, av, 0, 0.3, 0.8, 0.35, th, (110, 114, 118), prof=au + av + 0.7)
        occ.append(('auge', [(au - 2.7, av - 0.7), (au + 2.7, av + 0.7)], 1.0))
    for (du, dv) in drink:                                                     # abreuvoirs ronds gris-bleu (inchangés)
        s.cyl_v(du, dv, 1.0, 0.45, (150, 156, 164), cone=0.0)
        s.cyl_v(du, dv, 0.6, 0.55, (70, 120, 190), z0=0.45, cone=0.25)
        occ.append(('abreuvoir', [(du - 1.1, dv - 1.1), (du + 1.1, dv + 1.1)], 1.3))
    SF.bat_ext(s, b, portes=D['portes_x'], vent=True)
    # QUAI SURÉLEVÉ côté route
    qv = v1 + q['prof'] / 2
    s.obox((qu0 + qu1) / 2, qv, 0, qu1 - qu0, q['prof'], q['haut'], 0, (128, 128, 124), toit=(204, 204, 198), prof=(qu0 + qu1) / 2 + qv + 1.0)
    for ub in (qu0 + 2.0, qu1 - 2.0): s.obox(ub, v1 + q['prof'] + 0.12, 0.2, 0.7, 0.25, 0.7, 0, (36, 36, 36), toit=(50, 50, 50), prof=ub + v1 + q['prof'] + 2)
    for k in range(3):                                                         # escalier (3 marches) sur le côté gauche du quai
        s.obox(qu0 - 0.5 - 0.5 * (2 - k) + 0.25, v1 + q['prof'] - 1.0, 0, 1.0, 1.6, 0.4 * (3 - k), 0, (150, 150, 146), toit=(190, 190, 184), prof=qu0 + v1 + q['prof'] + 2 - k * 0.1)
    dep = (u0 + u1 + v0 + v1) / 2 + 0.01 + 6; qc = (qu0 + qu1) / 2
    porte_quai = [(qc - 2.6, v1 + 0.03, q['haut']), (qc + 2.6, v1 + 0.03, q['haut']), (qc + 2.6, v1 + 0.03, 3.7), (qc - 2.6, v1 + 0.03, 3.7)]
    s.quad(porte_quai, (52, 48, 44), dep + 3)
    for (typ, su, sv, r, hh) in D['silos']:                                    # silo à grains (trémie) à gauche, relié au bâtiment par une vis inclinée
        s.cyl_v(su, sv, r, hh, (196, 198, 202), cone=0.9); s.ecyl((su, sv, 0), (su, sv, 0.7), r * 0.9, (120, 124, 128))
        s.tube((su, sv - r * 0.9, 7.8), (su + 0.4, v1 + 0.2, 3.4), 10, (150, 154, 158), prof=69)
        s.tube((su + r * 0.6, sv, 1.6), (su + r * 0.6, sv, 0.0), 8, (120, 124, 128), prof=su + sv + 0.5)
    occ.insert(0, ('batiment', [(u0, v0), (u1, v1)], b['faite']))
    for (typ, su, sv, r, hh) in D['silos']: occ.append(('silo', [(su - r, sv - r), (su + r, sv + r)], hh + 1.2))
    occ.append(('quai', [(qu0, v1), (qu1, v1 + q['prof'])], q['haut']))
    for (nom, u, v, ax, *fc) in D['vehicules']: meta['vehicules'].append(dict(nom=nom, u=u, v=v, axe=ax, facteur=(fc[0] if fc else 1.0)))
    tn, tu_, tv_, tax, tf = D['tracteur']; meta['tracteur'] = dict(nom=tn, u=tu_, v=tv_, axe=tax, facteur=tf)
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz, **({'egout': b['egout']} if n == 'batiment' else {})) for (n, r_, hz) in occ]
    meta['parc'] = P; meta['arks'] = arks; meta['feed'] = feed; meta['drink'] = drink; meta['augets'] = augets; meta['porte_quai'] = porte_quai; meta['route'] = rt
    meta['quai'] = dict(face_v=v1 + q['prof'], x=(qu0, qu1), haut=q['haut'], dessus=[(qu0, v1, q['haut']), (qu1, v1, q['haut']), (qu1, v1 + q['prof'], q['haut']), (qu0, v1 + q['prof'], q['haut'])],
                        face=[(qu0, v1 + q['prof'], 0), (qu1, v1 + q['prof'], 0), (qu1, v1 + q['prof'], q['haut']), (qu0, v1 + q['prof'], q['haut'])])
    su, sv, sr = D['silos'][0][1:4]; meta['silo_vis'] = dict(silo=(su, sv), bas=(su + 0.4, v1 + 0.2, 3.4), mur_v=v1)
    meta['equipements_gabarit'] = ['batiment', 'quai', 'escalier', 'butoirs', 'silo', 'vis', 'cloture', 'cabanes', 'mangeoires', 'auges', 'abreuvoirs', 'camion', 'route', 'tracteur']
    meta['emprises'] = [('batiment', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), ('quai', [(qu0, v1), (qu1, v1), (qu1, v1 + q['prof']), (qu0, v1 + q['prof'])]),
                        ('silo', [(su - sr, sv - sr), (su + sr, sv - sr), (su + sr, sv + sr), (su - sr, sv + sr)]), ('parc', P), ('route', rt)]
    meta['bat'] = dict(b); meta['hauteur_max_m'] = max([x[4] for x in D['silos']] + [b['faite']])
    meta['zones_sans_poules'] = dict(gravier=[[(24, 46.3), (60, 46.3), (60, 60), (24, 60)]])
    return s, meta


if __name__ == '__main__':
    s, m = exterieur_poulets4(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v2', 'gab'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'poulets_v4_ext.png'))
    print('parc %.1f %%' % (100 * aire_poly(m['parc']) / (s.cam.Lu * s.cam.Lv)))
