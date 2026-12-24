#!/usr/bin/env python3
"""Intérieur poulets v10 = v9 mais la TERRE BATTUE du parcours se lit vraiment à travers les 3 trappes visibles (audit v9 : « on voit surtout du bois, pas de terre ») :
  - rampe extérieure plus courte (1,3 m au lieu de 2,3 m) et plus étroite (1,24 m au lieu de 1,64 m) : le sol dehors occupe la majorité de l'embrasure ;
  - sol de dehors en terre fine claire au soleil (196,160,114), contrastée avec le bois de la rampe, bande d'ombre contre le mur, cailloux clairs, traces de grattage sombres, aucun brin d'herbe.
Tout le reste identique à v9 (poules, ouvriers, œufs, volières).
    /root/imggen/venv/bin/python scenes_poulets_int10.py -> travail/v2/cand/poulets_int10/"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int2 as SI2, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6
from scenes_poulets_int2 import P, S, KX, KZ, sh
CREME = (234, 228, 210); BETON = (168, 166, 158)
BOIS = (176, 134, 84); BOIS_S = (120, 86, 52); BOIS_C = (206, 168, 116); INOX = (200, 204, 204)
ANCIENNES = (5.0, 11.5, 18.0, 24.5, 31.0, 37.5)                 # positions des petits rectangles verts de v6 (recouverts)
TRAPPES = (5.0, 12.4, 18.0, 26.4, 30.0, 38.4)                   # nouvelles trappes : u en mètres le long du mur côté parc ; (12,4 ; 26,4 ; 38,4) sont visibles entre les modules
VISIBLES = (12.4, 26.4, 38.4)
LARG, HAUT, SEUIL = 1.4, 0.80, 0.30                            # embrasure
RAMPE_DEMI = 0.52                                              # demi-largeur de la rampe extérieure (v9 : 0,82)
RAMPE_EXT = 0.9                                                # rampe extérieure : longueur horizontale
ROLES_TRAPPES = []
RR = random.Random(5)


def _couche(pts, marge=6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; bx, by = int(min(xs)) - marge, int(min(ys)) - marge
    return bx, by, int(max(xs)) + marge - bx, int(max(ys)) + marge - by


def trappe(sc, uc, visible):
    """Dessine UNE trappe (mur v = 0) : recouvre l'ancien rectangle vert, embrasure avec vue sur l'extérieur, cadre, volet coulissant, marche-rampe intérieure."""
    d = sc.d; h2 = LARG / 2; z0 = SEUIL; z1 = SEUIL + HAUT
    # 1) recouvrement du mur (crème + soubassement béton + nervures) sur un large rectangle, ancien rectangle vert compris
    u_a = min([uc] + [a for a in ANCIENNES if abs(a - uc) < 1.2]) - 0.8; u_b = max([uc] + [a for a in ANCIENNES if abs(a - uc) < 1.2]) + 0.8
    sc.fv(0.0, u_a, u_b, 0.0, 1.45, CREME)
    for uu in np.arange(math.ceil(u_a * 2) / 2, u_b, 0.5): d.line([P(uu, 0, 0), P(uu, 0, 1.45)], fill=sh(CREME, 0.95 if int(uu * 2) % 2 else 0.9), width=1)
    sc.fv(0.0, u_a, u_b, 0.0, 0.45, sh(BETON, 1.05))
    # 2) vue sur l'extérieur à travers l'embrasure : herbe en plein jour + rampe en bois qui descend (projection exacte des points du dehors, v < 0), découpée par l'embrasure
    op = [P(uc - h2, 0, z0), P(uc + h2, 0, z0), P(uc + h2, 0, z1), P(uc - h2, 0, z1)]
    bx, by, w, h = _couche([p for p in op] + [P(uc + 1.5, -3.0, 0), P(uc - 1.5, -3.0, 0)], 8)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); T = lambda p: (p[0] - bx, p[1] - by)
    ld.polygon([T(P(uc - 4, -0.01, 0)), T(P(uc + 4, -0.01, 0)), T(P(uc + 4, -6, 0)), T(P(uc - 4, -6, 0))], fill=(196, 160, 114, 255))                    # terre battue du parcours : terre fine claire au soleil
    ld.polygon([T(P(uc - 4, -0.01, 0)), T(P(uc + 4, -0.01, 0)), T(P(uc + 4, -0.7, 0)), T(P(uc - 4, -0.7, 0))], fill=(150, 118, 82, 255))                   # terre à l ombre du mur
    for k in range(0, 150):                                                                                                                              # brins d'herbe / touffes
        uu = uc + RR.uniform(-2, 2); vv = -RR.uniform(0.1, 3.5); xx, yy = T(P(uu, vv, 0)); t = RR.random()
        if t < 0.50: ld.ellipse([xx - 1, yy - 1, xx + 1, yy], fill=(RR.randint(226, 244), RR.randint(208, 226), RR.randint(176, 196), 255))                                          # caillou clair
        else: ld.line([(xx, yy), (xx + RR.uniform(2, 5), yy + RR.uniform(0, 1))], fill=(RR.randint(104, 128), RR.randint(78, 98), RR.randint(50, 66), 255), width=1)                       # trace de grattage sombre
    for k in range(0, 40):                                                                                                                              # mottes de terre sombres (grain de la terre battue, lisible malgré le petit format)
        uu = uc + RR.uniform(-2, 2); vv = -RR.uniform(0.4, 4.5); xx, yy = T(P(uu, vv, 0)); ld.ellipse([xx - RR.uniform(1.5, 3.5), yy - 1, xx + RR.uniform(1.5, 3.5), yy + 1.2], fill=(RR.randint(158, 176), RR.randint(124, 140), RR.randint(86, 100), 255))
    rs = [(uc - RAMPE_DEMI, -0.0), (uc + RAMPE_DEMI, -0.0)]; z_r = lambda dd: SEUIL * (1 - dd / RAMPE_EXT)
    ld.polygon([T(P(uc + RAMPE_DEMI, 0.0, z0)), T(P(uc + RAMPE_DEMI, 0.0, 0.0)), T(P(uc + RAMPE_DEMI, -RAMPE_EXT, 0.0))], fill=BOIS_S + (255,))                                    # flanc de la rampe (côté +u)
    ld.polygon([T(P(uc - RAMPE_DEMI, 0.0, z0)), T(P(uc + RAMPE_DEMI, 0.0, z0)), T(P(uc + RAMPE_DEMI, -RAMPE_EXT, 0.0)), T(P(uc - RAMPE_DEMI, -RAMPE_EXT, 0.0))], fill=BOIS + (255,), outline=(88, 62, 34, 255))   # dessus
    for k in range(1, 9):
        dd = RAMPE_EXT * k / 9; ld.line([T(P(uc - RAMPE_DEMI, -dd, z_r(dd))), T(P(uc + RAMPE_DEMI, -dd, z_r(dd)))], fill=BOIS_S + (255,), width=max(1, S))
    mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).polygon([T(p) for p in op], fill=255); la = np.asarray(lay.getchannel('A')).astype(float) * (np.asarray(mk) / 255.0); lay.putalpha(Image.fromarray(la.astype(np.uint8)))
    ombre_h = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(ombre_h).polygon([T(op[3]), T(op[2]), T(P(uc + h2, 0, z1 - 0.12)), T(P(uc - h2, 0, z1 - 0.12))], fill=(0, 0, 0, 90))      # ombre du linteau
    sc.im.alpha_composite(lay, (bx, by)); sc.im.alpha_composite(ombre_h, (bx, by))
    # 3) embrasure : ébrasement gauche (face tournée +u, visible), seuil (dessus), contour bois
    ep = 0.20
    sc.fu(uc - h2, -ep, 0.0, z0, z1, sh(CREME, 0.62)); sc.top(z0, uc - h2, uc + h2, -ep, 0.0, sh(BETON, 1.15), sh(BETON, 0.6))
    cadre = 0.09
    for (a, b, c, e) in ((uc - h2 - cadre, uc - h2, z0 - cadre, z1 + cadre), (uc + h2, uc + h2 + cadre, z0 - cadre, z1 + cadre)): sc.fv(0.0, a, b, c, e, BOIS_C, BOIS_S)
    sc.fv(0.0, uc - h2 - cadre, uc + h2 + cadre, z1, z1 + cadre, BOIS_C, BOIS_S); sc.fv(0.0, uc - h2 - cadre, uc + h2 + cadre, z0 - cadre, z0, BOIS_C, BOIS_S)
    # 4) volet coulissant inox, à demi ouvert, devant l'embrasure (côté droit), sur son rail
    a0 = uc + h2 - LARG * 0.32; a1 = uc + h2 + cadre * 0.6
    sc.fv(0.03, a0, a1, z0 - 0.02, z1 + 0.03, INOX, (118, 122, 124))
    for k in range(1, 5): zz = z0 + HAUT * k / 5; d.line([P(a0, 0.03, zz), P(a1, 0.03, zz)], fill=(166, 170, 172), width=1)
    d.line([P(uc - h2 - 0.25, 0.05, z1 + cadre + 0.06), P(uc + h2 + 0.3, 0.05, z1 + cadre + 0.06)], fill=(90, 94, 96), width=2 * S)                       # rail de coulisse
    # 5) marche-rampe intérieure en bois (de la litière jusqu'au seuil) avec tasseaux
    L_i = 0.75
    sc.poly([P(uc + 0.65, 0.0, z0), P(uc + 0.65, 0.0, 0.0), P(uc + 0.65, L_i, 0.0)], BOIS_S, (78, 54, 30))
    top = [P(uc - 0.65, 0.0, z0), P(uc + 0.65, 0.0, z0), P(uc + 0.65, L_i, 0.0), P(uc - 0.65, L_i, 0.0)]; sc.poly(top, BOIS, (88, 62, 34))
    for k in range(1, 6):
        t = k / 6; d.line([P(uc - 0.65, L_i * t, z0 * (1 - t)), P(uc + 0.65, L_i * t, z0 * (1 - t))], fill=BOIS_S, width=max(1, S)); d.line([P(uc - 0.65, L_i * t - 0.03, z0 * (1 - t) + 0.01), P(uc + 0.65, L_i * t - 0.03, z0 * (1 - t) + 0.01)], fill=BOIS_C, width=1)
    ROLES_TRAPPES.append(dict(u=uc, visible=bool(visible), larg=LARG, haut=HAUT, seuil=SEUIL, rampe_ext=RAMPE_EXT, marche_int=L_i, ouverture_px=[[round(p[0] / S, 1), round(p[1] / S, 1)] for p in op]))


def ajoute_trappes(sc, graine=77):
    rr = random.Random(graine)
    for a in ANCIENNES:                                                                        # les anciens rectangles verts : toujours recouverts (même ceux qui ne sont pas sous une nouvelle trappe)
        if all(abs(a - t) >= 1.2 for t in TRAPPES):
            def patch(a=a):
                sc.fv(0.0, a - 0.5, a + 0.5, 0.0, 0.8, CREME); sc.fv(0.0, a - 0.5, a + 0.5, 0.0, 0.45, sh(BETON, 1.05))
                for uu in np.arange(math.ceil((a - 0.5) * 2) / 2, a + 0.5, 0.5): sc.d.line([P(uu, 0, 0.45), P(uu, 0, 0.8)], fill=sh(CREME, 0.95 if int(uu * 2) % 2 else 0.9), width=1)
            sc.ajoute((a - 0.5, a + 0.5, -0.02, 0.03, 0.0, 0.8), patch, f'recouvrement ancienne trappe u={a}')
    for uc in TRAPPES:
        vis = uc in VISIBLES
        def fn(uc=uc, vis=vis):
            trappe(sc, uc, vis)
            if vis:                                                                                # poules : à l'embrasure, sur la marche-rampe, au pied
                sc.poule(uc - 0.3, 0.12, SEUIL + 0.02, 'brune' if uc < 20 else 'blanche', 1, False)
                sc.poule(uc + 0.0, 0.36, SEUIL * (1 - 0.36 / 0.75) + 0.02, 'blanche' if uc < 20 else 'brune', 3, True)
                sc.poule(uc - 0.32, 0.64, SEUIL * (1 - 0.64 / 0.75) + 0.02, 'brune' if uc < 20 else 'blanche', 2, False)
        sc.ajoute((uc - 0.95, uc + 0.95, -0.25, 0.7 if vis else 0.45, 0.0, 1.55), fn, f'trappe pop-hole u={uc}')


import scenes_poulets_int8 as S8, humains_acteurs as HA
import scenes_poulets_int3 as S3_


def construire(graine=21, ignore=None):
    ROLES_TRAPPES.clear(); RR.seed(5); S3_.OEUF_PX = S8.OEUF_PX8; sc = S6.construire(graine, ignore); ajoute_trappes(sc); S8.patch_humains(sc); return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items(); return sc


def finaliser(sc, sortie, nom='ferme_poulets_int_v10'):
    return S3.finaliser(sc, sortie, nom)


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int10'); sc = rendre(); S3.visibilites(sc)
    ign = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')] + S8.hens_zone(sc)
    sc = rendre(ignore=ign); fin, meta = finaliser(sc, out); print('poules retirées :', len(ign), 'trappes', len(ROLES_TRAPPES), 'œufs', meta['oeufs'], 'ouvriers', len(meta['humains']))
