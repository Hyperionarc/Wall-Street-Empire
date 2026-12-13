#!/usr/bin/env python3
"""Scènes (gabarits) des sprites pilotes. La géométrie du jeu (projection, métrage, emprise) vient UNIQUEMENT de contrat_jeu.json ;
ce fichier ne décrit que la disposition des volumes en mètres (donnée de conception, vérifiée ensuite par verifier_regles.py).
Chaque fonction renvoie (Scene, meta) ; meta contient type du jeu, emprise, hauteur réelle attendue du plus haut volume, zones de bétail."""
from gabarit_iso import Cam, Scene
import contrat as K

BRIQUE, TOIT, GRAVIER, BETON, PAILLE, TERRE = (170, 98, 78), (58, 63, 72), (160, 158, 150), (190, 190, 184), (176, 150, 84), (110, 82, 58)
HERBE = (124, 147, 60)
CLE = (205, 205, 205)      # fond gris clair neutre (sans dominante : le magenta avait teinté les murs en violet) ; les objets blancs (camion, pales) restent distincts


def cam_pour(type_jeu, force=None, W=1024, H=640, wc=None, marge_bas=24):
    w, h = K.emprise(type_jeu, force)
    wc = wc or (W - 64) * 2 / (w + h)          # le losange occupe la largeur du canevas moins 2 x 32 px
    return Cam(w, h, wc, W, H, marge_bas=marge_bas), (w, h)


def fpig_6x6():
    cam, (w, h) = cam_pour('fpig', force=(6, 6), W=1024, H=640)
    s = Scene(cam, sol=HERBE)
    L = K.CASE_M
    # sols plats (z = 0) : allées de gravier, cour en béton, paille des enclos
    s.plat(2, 22, 47, 28, GRAVIER)                 # allée centrale entre les deux rangs
    s.plat(2, 46, 47, 50, GRAVIER)                 # allée du fond
    s.plat(48, 20, 58, 34, BETON)                  # aire de chargement du camion
    s.plat(47, 2, 59, 20, GRAVIER)                 # cour des silos
    pens = {}
    for rang, (v0, v1) in enumerate(((13, 21), (37, 45))):
        for i, (u0, u1) in enumerate(((4, 17), (18, 31), (32, 44))):
            s.plat(u0, v0, u1, v1, PAILLE if (i + rang) % 2 == 0 else TERRE)
            pens[f'enclos_{rang}{i}'] = [(u0 + 0.8, v0 + 0.8), (u1 - 0.8, v0 + 0.8), (u1 - 0.8, v1 - 0.8), (u0 + 0.8, v1 - 0.8)]
    # paddock du fond (herbe/terre) clôturé
    s.plat(30, 51, 46, 58, TERRE)
    pens['paddock'] = [(31, 52), (45, 52), (45, 57), (31, 57)]
    # bâtiments bas, plein pied (porcheries : 40 x 10 m, égout 3,5 m, faîtage 5,5 m)
    s.batiment(4, 3, 44, 13, 3.5, 5.5, BRIQUE, TOIT, axe='u')
    s.batiment(4, 27, 44, 37, 3.5, 5.5, BRIQUE, TOIT, axe='u')
    s.batiment(4, 49, 26, 57, 3.2, 5.0, BRIQUE, TOIT, axe='u')          # maternité (22 x 8 m)
    s.batiment(49, 40, 57, 48, 3.2, 4.8, BRIQUE, TOIT, axe='u')         # local technique / bureau (8 x 8 m)
    # silos (4 m de diamètre, 10 m de haut) et camion d'aliment (8 x 2,5 x 3,5 m)
    s.cylindre(51.5, 8.0, 2.0, 10.0, (190, 192, 196), cone=1)
    s.cylindre(56.0, 8.0, 2.0, 10.0, (190, 192, 196), cone=1)
    s.boite(50.0, 24.0, 52.5, 32.0, 0.4, 3.9, (235, 235, 238), toit=(240, 240, 242))
    # clôtures des enclos (1,2 m)
    for rang, (v0, v1) in enumerate(((13, 21), (37, 45))):
        s.barriere([(4, v1), (44, v1)])
        for u in (4, 17.5, 31.5, 44):
            s.barriere([(u, v0), (u, v1)])
    s.barriere([(30, 58), (46, 58), (46, 51), (30, 51), (30, 58)])
    haut_max = 10.0
    return s, dict(type='fpig', emprise=(w, h), face_l=list(BRIQUE), face_r=[round(c * 0.72) for c in BRIQUE], hauteur_max_m=haut_max, zones=pens, bat_long_m=40.0,
                   objets=dict(silo_h=10.0, camion_l=8.0, porcherie=[40, 10, 3.5, 5.5]))


def usine_petite_f1():
    cam, (w, h) = cam_pour('f1', W=768, H=704)
    s = Scene(cam, fond=CLE, sol=BETON)                                        # la cour en béton couvre toute la parcelle
    s.plat(0.6, 0.6, 9.4, 9.4, (178, 178, 172))
    s.plat(6.2, 7.2, 9.0, 9.2, GRAVIER)
    GRIS = (140, 146, 152)
    s.batiment(1.2, 1.5, 8.8, 6.8, 5.0, 6.2, GRIS, (96, 104, 112), axe='u')      # atelier 7,6 x 5,3 m, égout 5 m
    s.boite(1.2, 6.9, 4.4, 9.2, 0, 3.0, (150, 152, 156), toit=(120, 124, 130))      # annexe bureaux 3,2 x 2,3 m, 3 m
    s.cylindre(2.0, 1.0, 0.45, 7.5, (170, 120, 100))                                # cheminée 7,5 m
    s.boite(7.2, 7.4, 8.6, 8.2, 0, 1.0, (120, 90, 60))                              # palettes
    return s, dict(type='f1', emprise=(w, h), face_l=list(GRIS), face_r=[round(c * 0.72) for c in GRIS], hauteur_max_m=7.5, zones={}, objets=dict(atelier=[7.6, 5.3, 5.0, 6.2], cheminee_h=7.5))


def eolienne():
    cam, (w, h) = cam_pour('wind', W=512, H=864, wc=420, marge_bas=40)
    s = Scene(cam, fond=CLE, sol=HERBE)
    s.plat(2.5, 2.5, 7.5, 7.5, (170, 170, 164))                      # socle béton 5 x 5 m
    s.plat(6.8, 6.2, 9.0, 8.4, (150, 156, 150))
    s.boite(7.0, 6.4, 8.8, 8.0, 0, 2.4, (176, 178, 182), toit=(150, 152, 156))    # cabine du transformateur 1,8 x 1,6 x 2,4 m
    BL = (240, 240, 240); H_TOUR = 18.0; R = 8.0
    s.cylindre(5.0, 5.0, 1.0, H_TOUR, BL)                           # mât tubulaire : 18 m, base 2 m de diamètre
    import math
    hub = (5.0, 5.0, H_TOUR + 0.6)
    s.boite(4.2, 4.0, 5.8, 6.4, H_TOUR - 0.6, H_TOUR + 1.4, (230, 230, 232), toit=(236, 236, 238))   # nacelle
    for k in range(3):
        ang = math.radians(90 + 120 * k)
        du = math.cos(ang) * R / math.sqrt(2); dz = math.sin(ang) * R
        for e in (0.0, ):
            pts = [(hub[0] + 0.0, hub[1], hub[2]), (hub[0] + du * 0.25 + 1.0 * math.sin(ang), hub[1] - du * 0.25 - 1.0 * math.sin(ang), hub[2] + dz * 0.25 - 0.5 * math.cos(ang)),
                   (hub[0] + du, hub[1] - du, hub[2] + dz), (hub[0] + du * 0.25 - 0.6 * math.sin(ang), hub[1] - du * 0.25 + 0.6 * math.sin(ang), hub[2] + dz * 0.25 + 0.3 * math.cos(ang))]
            s.poly3d(pts, (246, 246, 246), 5.0 + 5.0 + 3.0 + 0.01 * k)
    return s, dict(type='wind', emprise=(w, h), face_l=None, face_r=None, hauteur_max_m=H_TOUR + R, zones={}, objets=dict(mat=H_TOUR, pale=R))


def _ferme(cle):
    import scenes_fermes as SF
    from dossiers_fermes import DOSSIERS
    D = DOSSIERS[cle]; sc, m = SF.exterieur(cle); mur = D['bat']['mur']
    meta = dict(type=D['nom'], emprise=D['emprise'], face_l=list(mur), face_r=[round(c * 0.72) for c in mur], hauteur_max_m=m['hauteur_max_m'], zones={}, objets={}, ferme=cle, vehicules=m['vehicules'],
                acces=m.get('acces'), cour=m.get('cour'), animaux=m.get('animaux', []), zones_sans_porcs=m.get('zones_sans_porcs'), porte_quai=m.get('porte_quai'), occulteurs=m.get('occulteurs'))
    return sc, meta


SCENES = {'fpig_6x6': fpig_6x6, 'fpig_6x6_controle': fpig_6x6, 'usine_petite_f1': usine_petite_f1, 'eolienne': eolienne, 'ferme_cochons_ext': lambda: _ferme('cochons'), 'ferme_poulets_ext': lambda: _ferme('poulets'), 'ferme_bovins_ext': lambda: _ferme('bovins')}

if __name__ == '__main__':
    import sys
    nom = sys.argv[1] if len(sys.argv) > 1 else 'fpig_6x6'
    s, meta = SCENES[nom]()
    im = s.rendu(); im.convert('RGB').save(f'/tmp/claude-0/s/008671911035/scratchpad/{nom}_gabarit.png'); print(im.size, meta['emprise'], s.cam.wc)
