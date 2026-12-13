#!/usr/bin/env python3
"""Gabarit EXTÉRIEUR de la ferme de poulets v2 (méthode alignée : projection du jeu, sol plat 6x6, volumes simples).
UN SEUL poulailler (le même que la coupe intérieure verrouillée : 50 x 12 m), GRAND parc d'herbe clôturé en haut et à droite (>= 50 % de l'emprise, derrière le bâtiment),
logistique en bas (cour de gravier, silo unique, quai, palettes d'oeufs, balles, cuve) ; PAS de poule dessinée (les poules sont des sprites posés ensuite, poules_lib.py),
PAS de véhicule (le camion une cabine est un sprite posé ensuite), pas de tracteur, pas de second bâtiment.
    /root/imggen/venv/bin/python scenes_poulets2.py     -> écrit travail/v2/gab/poulets_v2_ext.png"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from gabarit_iso import Cam, ombre
from gabarit_objets import Scene3
from dossiers_fermes import DOSSIERS, HERBE
import scenes_fermes as SF
CLE = (205, 205, 205); GRAVIER = SF.GRAVIER
CLE_D = 'poulets_v2'


def aire_poly(P):
    return 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))))


def points_parc(rnd):
    """Équipements du parc (positions m) : cabanes basses, mangeoires rondes, abreuvoirs ronds. Écartés des clôtures et du bâtiment."""
    arks = [(9.0, 22.0, 0.0), (29.0, 9.5, 0.0), (45.0, 21.0, 0.0), (17.5, 5.0, 0.0), (57.0, 36.0, math.pi / 2)]
    feed = [(14.0, 13.0), (36.0, 22.5), (22.0, 27.0), (47.0, 7.0), (6.0, 28.0), (33.0, 5.5), (55.5, 20.0), (50.0, 28.0)]
    drink = [(19.5, 19.0), (40.5, 12.5), (11.0, 8.5), (51.0, 15.5), (26.0, 16.5), (4.5, 16.0), (56.0, 41.0)]
    return arks, feed, drink


def exterieur_poulets2():
    D = DOSSIERS[CLE_D]; b = D['bat']; q = D['quai']; rnd = random.Random(7)
    w, h = D['emprise']; W_, H_ = 1024, 640; wc = (W_ - 64) * 2 / (w + h)
    cam = Cam(w, h, wc, W_, H_, marge_bas=24); s = Scene3(cam, fond=CLE, sol=HERBE)
    meta = dict(vehicules=[], animaux=[], zones={})
    u0, v0, u1, v1 = b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    # cour de gravier (bas de la parcelle) + bande d'accès à la route (bord u = 60)
    s.plat(1, 46.3, 60, 59.2, GRAVIER); s.plat(52, 49.5, 60, 57.5, (170, 168, 160))
    meta['acces'] = [(52, 49.5), (60, 49.5), (60, 57.5), (52, 57.5)]; meta['cour'] = [(5, 47), (52, 47), (52, 59), (5, 59)]
    # clôture du parc (haut + droite), herbe partout
    P = D['parc']
    for a_, b_ in zip(P, P[1:] + P[:1]):                      # morceaux de 4 m : chacun a sa profondeur (la clôture du fond passe derrière le bâtiment)
        n_ = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 4))
        for k in range(n_):
            s.barriere([(a_[0] + (b_[0] - a_[0]) * k / n_, a_[1] + (b_[1] - a_[1]) * k / n_), (a_[0] + (b_[0] - a_[0]) * (k + 1) / n_, a_[1] + (b_[1] - a_[1]) * (k + 1) / n_)], h=1.3, col=(120, 100, 80))
    arks, feed, drink = points_parc(rnd)
    occ = []                                                                  # volumes qui cachent les poules (u0,u1,v0,v1,z)
    for (au, av, th) in arks:                                                 # cabanes basses : corps clair + toit 2 pans sombre (boîte, agrandies x2 pour la lisibilité)
        L_, W_a = (4.6, 2.8) if th == 0 else (2.8, 4.6)
        s.obox(au, av, 0, L_, W_a, 1.9, 0, (196, 170, 120), toit=(112, 118, 120), prof=au + av + 1)
        occ.append(('cabane', [(au - L_ / 2, av - W_a / 2), (au + L_ / 2, av + W_a / 2)], 1.9))
    for (fu, fv) in feed:                                                     # mangeoires rondes (suspendues : cylindre gris + toit rouge)
        s.cyl_v(fu, fv, 0.8, 0.9, (150, 154, 158), cone=0.35)
        occ.append(('mangeoire', [(fu - 0.9, fv - 0.9), (fu + 0.9, fv + 0.9)], 1.3))
    for (du, dv) in drink:                                                    # abreuvoirs ronds (cloche bleue)
        s.cyl_v(du, dv, 0.65, 0.7, (70, 120, 190), cone=0.2)
        occ.append(('abreuvoir', [(du - 0.75, dv - 0.75), (du + 0.75, dv + 0.75)], 0.9))
    # bâtiment unique (même modèle que les autres fermes) + portes + fenêtres + extracteurs de faîtage
    SF.bat_ext(s, b, portes=D['portes_x'], vent=True)
    # quai + rampe (même x0..x1 que la coupe)
    qu0, qu1 = u0 + q['x0'], u0 + q['x1']
    s.obox((qu0 + qu1) / 2, v1 + q['prof'] / 2, 0, qu1 - qu0, q['prof'], q['haut'], 0, (170, 170, 164), toit=(196, 196, 190), prof=2.0)
    s.rampe(qu0, v1 + q['prof'], qu1, v1 + q['prof'] + q['rampe'], q['haut'], 'v+', (176, 176, 170))
    dep = (u0 + u1 + v0 + v1) / 2 + 0.01 + 6
    qd = q
    porte_quai = [(qu0 + 1.2, v1 + 0.03, qd['haut']), (qu1 - 1.2, v1 + 0.03, qd['haut']), (qu1 - 1.2, v1 + 0.03, 3.0), (qu0 + 1.2, v1 + 0.03, 3.0)]
    s.quad(porte_quai, (52, 48, 44), dep + 3)
    # silo d'aliment UNIQUE en bas à gauche + vis de transfert jusqu'au coin du bâtiment
    for (typ, su, sv, r, hh) in D['silos']:
        s.cyl_v(su, sv, r, hh, (196, 198, 202), cone=0.9); s.ecyl((su, sv, 0), (su, sv, 0.6), r * 0.9, (120, 124, 128))
        s.tube((su, sv - r * 0.6, 5.6), (su + 0.5, v1 + 0.2, 3.0), 9, (150, 154, 158), prof=su + sv + 3)
        s.tube((su - r * 0.6, sv, 1.6), (su - r * 0.6, sv, 0.0), 8, (120, 124, 128), prof=su + sv + 0.5)
    # logistique : palettes de caisses d'oeufs, balles, cuve d'eau ronde
    pal = []
    for i, (pu, pv, hh) in enumerate(((11.0, 53.5, 2.2), (14.2, 53.5, 1.6), (17.4, 53.5, 2.2), (12.6, 57.0, 1.6))):
        s.obox(pu, pv, 0, 2.5, 1.7, 0.25, 0, (150, 110, 70), toit=(170, 130, 86), prof=pu + pv + 0.2)               # palette bois
        s.obox(pu, pv, 0.25, 2.3, 1.55, hh, 0, (226, 214, 188), toit=(236, 226, 204), prof=pu + pv + 0.4)           # pile de caisses d'oeufs (cartons clairs)
        pal.append((pu, pv))
    SF.balles_stock(s, 37.5, 52.5, 3, 2, h=2)
    s.cyl_v(47.0, 55.5, 1.9, 2.8, (140, 170, 190), cone=0.3)
    for v_ in (49.5, 57.5): s.ecyl((60, v_, 0), (60, v_, 2.2), 0.18, (90, 90, 90), prof=60 + v_)
    # occulteurs 3D : (nom, polygone, hauteur) -> enveloppes écran (poules derrière / jamais par-dessus)
    occ.insert(0, ('batiment', [(u0, v0), (u1, v1)], b['faite']))
    for (typ, su, sv, r, hh) in D['silos']: occ.append(('silo', [(su - r, sv - r), (su + r, sv + r)], hh + 0.9))
    occ.append(('cuve', [(45.1, 53.6), (48.9, 57.4)], 3.1))
    occ.append(('balles', [(36.7, 51.7), (42.3, 54.9)], 3.0))
    for (pu, pv) in pal: occ.append(('palettes', [(pu - 1.3, pv - 0.9), (pu + 1.3, pv + 0.9)], 2.5))
    for (nom, v_, ax, fc) in [(x[0], x[1:], 0, 0) for x in []]: pass
    for (nom, u, v, ax, *fc) in D['vehicules']: meta['vehicules'].append(dict(nom=nom, u=u, v=v, axe=ax, facteur=(fc[0] if fc else 1.0)))
    meta['occulteurs'] = [dict(nom=n, rect=r_, haut=hz, **({'egout': b['egout']} if n == 'batiment' else {})) for (n, r_, hz) in occ]       # le bâtiment a un toit à 2 pans : enveloppe du prisme (égout + faîtage), pas de la boîte
    meta['parc'] = P; meta['arks'] = arks; meta['feed'] = feed; meta['drink'] = drink
    meta['porte_quai'] = porte_quai
    meta['emprises'] = [('batiment', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), ('quai', [(qu0, v1), (qu1, v1), (qu1, v1 + q['prof'] + q['rampe']), (qu0, v1 + q['prof'] + q['rampe'])]),
                        ('silo', [(3.5, 48.5), (6.5, 48.5), (6.5, 51.5), (3.5, 51.5)]), ('parc', P), ('cuve', [(45.1, 53.6), (48.9, 53.6), (48.9, 57.4), (45.1, 57.4)]),
                        ('balles', [(36.7, 51.7), (42.3, 51.7), (42.3, 54.9), (36.7, 54.9)]), ('palettes', [(9.7, 52.5), (18.7, 52.5), (18.7, 58), (9.7, 58)]),
                        ('camion', [(23, 50), (32, 50), (32, 59.2), (23, 59.2)]), ('cour_gravier', [(1, 46.3), (60, 46.3), (60, 59.2), (1, 59.2)])]
    meta['bat'] = dict(b); meta['hauteur_max_m'] = max([x[4] for x in D['silos']] + [b['faite']])
    meta['zones_sans_poules'] = dict(gravier=[[(1, 46.3), (60, 46.3), (60, 59.2), (1, 59.2)]])
    return s, meta


def masque_occulteurs(cam, occ, noms=None, marge=3):
    """Masque écran (bool) de l'enveloppe convexe de chaque volume (rectangle u,v x hauteur) ; marge en pixels."""
    from scipy.spatial import ConvexHull
    from scipy import ndimage as ndi
    mk = Image.new('L', (cam.W, cam.H), 0); dr = ImageDraw.Draw(mk)
    for o in occ:
        if noms and o['nom'] not in noms: continue
        (ua, va), (ub, vb) = o['rect']
        if 'egout' in o: pa = np.array([cam.p(a, c, z) for a in (ua, ub) for (c, z) in ((va, 0), (va, o['egout']), ((va + vb) / 2, o['haut']), (vb, o['egout']), (vb, 0))])
        else: pa = np.array([cam.p(a, c, z) for a in (ua, ub) for c in (va, vb) for z in (0, o['haut'])])
        hl = ConvexHull(pa); dr.polygon([tuple(pa[i]) for i in hl.vertices], fill=255)
    m = np.asarray(mk) > 0
    return ndi.binary_dilation(m, iterations=marge) if marge else m


if __name__ == '__main__':
    s, m = exterieur_poulets2(); g = s.rendu().convert('RGB')
    o = os.path.join(ICI, 'travail', 'v2', 'gab'); os.makedirs(o, exist_ok=True); g.save(os.path.join(o, 'poulets_v2_ext.png'))
    P = m['parc']; print('parc %.1f %% de l\'emprise' % (100 * aire_poly(P) / (s.cam.Lu * s.cam.Lv)))
