#!/usr/bin/env python3
"""Intérieurs « guichets » de Wall Street Empire rendus en 3D (Blender, Cycles CPU) : coupes isométriques à la projection EXACTE du jeu (pente de dalle 0,500).

    nice -n 10 python3 tools/factory_ai/blender_guichets.py station            # station-service
    nice -n 10 python3 tools/factory_ai/blender_guichets.py bornes             # bornes de recharge électrique
    nice -n 10 python3 tools/factory_ai/blender_guichets.py chantier           # chantier naval
    nice -n 10 python3 tools/factory_ai/blender_guichets.py marina             # port de plaisance
    nice -n 10 python3 tools/factory_ai/blender_guichets.py tous               # les quatre, l'un après l'autre
Options : --rapide (640 x 400, 12 échantillons : mise au point) ; --echantillons N ; --sortie DOSSIER ; --threads N ; --graine N ; --verifier (contrôle de la caméra seul, sans rendu).

Sortie : assets/phase2_hd_cloud/pilote/<nom>_int_v2.png (RGBA 1280 x 800, fond transparent, comme les coupes de fermes ferme_*_int.png que l'onglet Intérieur dessine
plein cadre sur son canevas) + <nom>_int_v2.json (mesures : projection, échelle, humains).
Repère monde : X vers le bas-droite de l'écran, Y vers le haut-droite, Z vers le haut ; 1 m = 1 unité ; la dalle va de (0, 0) à (LX, LY) ; le spectateur est du côté +X / −Y ;
les murs arrière conservés sont x = 0 (haut-gauche) et y = LY (haut-droite). Soleil : celui du jeu (haut-gauche). Humains : 1,75 m ; échelle commune : 1 m de haut = 24,3 px à ppc = 385.
"""
import os, sys, math, json, time, argparse, random
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import blender_guichets_lib as L
from blender_guichets_lib import haie, buisson, paint, glow, metal, concrete, asphalt, decking, bardage, toit_bac, carrelage, eau, verre, pelouse, gravier, tissu, rouille

RACINE = os.path.dirname(os.path.dirname(ICI))
SORTIE = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
RES = (1280, 800)
PPC = 385          # pixels par case de 10 m : humain 1,75 m = 41 px ; 1 m de sol = 27,2 px


# ================================================================================================================================================================
#  Utilitaires de scène
# ================================================================================================================================================================
class Inventaire:
    """Registre des humains / véhicules / gros objets posés (pour l'audit F+ : qui fait quoi, où)."""
    def __init__(s): s.h = []; s.v = []; s.o = []
    def hum(s, B, x, y, yaw, pose, tache, **kw):
        s.h.append(dict(x=round(x, 2), y=round(y, 2), yaw=yaw, pose=pose, tache=tache)); return L.human(B, x, y, yaw=yaw, pose=pose, **kw)
    def veh(s, nom, x, y, yaw, role): s.v.append(dict(nom=nom, x=round(x, 2), y=round(y, 2), yaw=yaw, role=role))
    def obj(s, nom, n=1, note=''): s.o.append(dict(nom=nom, n=n, note=note))


def dalle_sol(B, LX, LY, top, epaisseur=0.8, haut=0.0, sol=None, flanc=None, x0=0.0, y0=0.0):
    """Bloc de sol : dessus (matériau `top`) à z = haut, couche de forme en coupe sur les flancs visibles."""
    sol = sol or asphalt(); flanc = flanc or concrete('#aeaca4', joints=None)
    B.box(sol, x0, x0 + LX, y0, y0 + LY, haut - 0.14, haut)
    B.box(flanc, x0, x0 + LX, y0, y0 + LY, haut - epaisseur, haut - 0.14)


def mur(B, mat, x0, y0, x1, y1, h, e=0.22, z0=0.0, mat_int=None):
    """Mur plein droit (axes X ou Y) : boîte de section e ; mat_int : matériau de la face intérieure si différent (ajoute une peau fine)."""
    if abs(x1 - x0) < 1e-6: B.box(mat, x0 - e / 2, x0 + e / 2, y0, y1, z0, z0 + h)
    else: B.box(mat, x0, x1, y0 - e / 2, y1 + e / 2 if abs(y1 - y0) < 1e-6 else y1, z0, z0 + h)


def fenetre_h(B, y_ou_x, a0, a1, z0, z1, axe, mat_v, cadre, e=0.24):
    """Bandeau vitré dans un mur : axe 'x' = mur le long de X (à y = y_ou_x), axe 'y' = mur le long de Y (à x = y_ou_x)."""
    if axe == 'x':
        B.box(mat_v, a0, a1, y_ou_x - e / 2 - 0.01, y_ou_x + e / 2 + 0.01, z0, z1)
        for t in (a0, a1): B.box(cadre, t - 0.04, t + 0.04, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, z0 - 0.04, z1 + 0.04)
        B.box(cadre, a0, a1, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, z0 - 0.04, z0 + 0.02); B.box(cadre, a0, a1, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, z1 - 0.02, z1 + 0.04)
    else:
        B.box(mat_v, y_ou_x - e / 2 - 0.01, y_ou_x + e / 2 + 0.01, a0, a1, z0, z1)
        for t in (a0, a1): B.box(cadre, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, t - 0.04, t + 0.04, z0 - 0.04, z1 + 0.04)
        B.box(cadre, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, a0, a1, z0 - 0.04, z0 + 0.02); B.box(cadre, y_ou_x - e / 2 - 0.03, y_ou_x + e / 2 + 0.03, a0, a1, z1 - 0.02, z1 + 0.04)


def tuyau(B, pts, r=0.03, col='#2a2d31', seg=6):
    B.tube(paint(col, 0.7, bev=0), pts, r, seg=seg)


def cable(B, pts, r=0.022, col='#1a1c1f'):
    B.tube(paint(col, 0.6, bev=0), pts, r, seg=5)


def caisse_carton(B, x, y, z0, w=0.45, d=0.35, h=0.3, col='#c79a62', yaw=0.0):
    with B.at(x, y, z0, yaw=yaw): B.box(paint(col, 0.8, bev=0.01), -w / 2, w / 2, -d / 2, d / 2, 0, h); B.box(paint('#a67b46', 0.8, bev=0), -w / 2 - 0.002, w / 2 + 0.002, -0.02, 0.02, 0.0, h * 0.999)


def etagere(B, x0, y0, x1, y1, z0=0.0, niv=4, h=1.9, col='#d9dbe0', prod=None, graine=1, dens=0.9):
    """Gondole de magasin (le long de X ou de Y) avec produits colorés (petites boîtes) sur les niveaux."""
    rnd = random.Random(graine); m = paint(col, 0.5, metal=0.3, bev=0.01); pal = prod or ['#d6452f', '#2f78c4', '#f2c230', '#3da35d', '#f2f2ee', '#8a4fb5', '#e9833a', '#2a2d31']
    ax = abs(x1 - x0) > abs(y1 - y0)
    B.box(m, x0, x1, y0, y1, z0, z0 + 0.06)
    for i in range(niv):
        zz = z0 + 0.25 + i * (h - 0.35) / (niv - 1 if niv > 1 else 1)
        B.box(m, x0, x1, y0, y1, zz, zz + 0.03)
        n = int((abs(x1 - x0) if ax else abs(y1 - y0)) / 0.22)
        for j in range(n):
            if rnd.random() > dens: continue
            c = rnd.choice(pal); a = (min(x0, x1) + 0.11 + j * 0.22) if ax else (min(y0, y1) + 0.11 + j * 0.22); hh = 0.12 + rnd.random() * 0.14
            if ax: B.box(paint(c, 0.5, bev=0.005), a - 0.08, a + 0.08, y0 + 0.05, y1 - 0.05, zz + 0.03, zz + 0.03 + hh)
            else: B.box(paint(c, 0.5, bev=0.005), x0 + 0.05, x1 - 0.05, a - 0.08, a + 0.08, zz + 0.03, zz + 0.03 + hh)
    for t in ((x0, y0), (x1, y1)): B.box(m, t[0] - 0.03, t[0] + 0.03, t[1] - 0.03, t[1] + 0.03, z0, z0 + h)


def pompe(B, x, y, yaw=0.0, active=None, col='#1f5fbf'):
    """Distributeur de carburant bleu à deux faces (écran, pistolets). active : (côté, point main) -> pistolet sorti relié à un tuyau."""
    bleu = paint(col, 0.35, coat=0.6, bev=0.015); blanc = paint('#eceae4', 0.4, bev=0.012); jaune = paint('#f2b21a', 0.4, bev=0.01); noir = paint('#202328', 0.6, bev=0.008)
    ecran = glow('#ffd36a', 1.2); vitre = verre('#10202c'); inox = metal('#b7bcc1', 0.3)
    with B.at(x, y, 0.0, yaw=yaw):
        B.box(paint('#3a3d42', 0.8, bev=0.01), -0.42, 0.42, -0.27, 0.27, 0.0, 0.1)
        B.box(bleu, -0.33, 0.33, -0.2, 0.2, 0.1, 1.42); B.box(blanc, -0.36, 0.36, -0.23, 0.23, 1.42, 1.80); B.box(jaune, -0.37, 0.37, -0.235, 0.235, 1.80, 1.86)
        for sd in (-1, 1):
            yy = sd * 0.205
            B.box(vitre, -0.2, 0.2, yy - 0.012, yy + 0.012, 1.0, 1.3); B.box(ecran, -0.15, 0.15, yy + sd * 0.0125 - 0.003, yy + sd * 0.0125 + 0.003, 1.14, 1.26)
            B.box(noir, -0.28, 0.28, yy - 0.01, yy + 0.01, 0.62, 0.92)
            for dx in (-0.2, 0.2): B.box(jaune if dx < 0 else paint('#3da35d', 0.5, bev=0), dx - 0.08, dx + 0.08, yy + sd * 0.01 - 0.01, yy + sd * 0.01 + 0.01, 0.66, 0.88)
            B.box(blanc, -0.2, 0.2, yy + sd * 0.01 - 0.01, yy + sd * 0.01 + 0.01, 1.52, 1.68)   # bandeau haut (sans texte)
            B.box(inox, -0.08, 0.08, yy + sd * 0.04 - 0.04, yy + sd * 0.04 + 0.04, 0.48, 0.58)   # logement du pistolet
            tuyau(B, [(0.0, sd * 0.24, 0.55), (0.0, sd * 0.38, 0.35), (0.12, sd * 0.42, 0.18), (0.3, sd * 0.4, 0.3), (0.28, sd * 0.28, 0.5)], 0.028)
        B.sph(paint('#a31a1a', 0.5, bev=0), (0, 0, 1.88), 0.06, seg=6, rings=3) if False else None


def pistolet(B, p, d=(0, 0, -1), col='#222428'):
    p = L.Vector(p); d = L.Vector(d).normalized()
    B.cyl(paint(col, 0.5, bev=0), p - d * 0.1, p + d * 0.16, 0.022, 0.017, 6)
    B.box(paint('#d9a21b', 0.5, bev=0), p.x - 0.03, p.x + 0.03, p.y - 0.02, p.y + 0.02, p.z - 0.04, p.z + 0.05)


# ================================================================================================================================================================
#  1. STATION-SERVICE
# ================================================================================================================================================================
def scene_station(B, inv, graine=7):
    LX, LY = 38.0, 26.0
    rnd = random.Random(graine)
    bleu = paint('#1f5fbf', 0.35, coat=0.6, bev=0.015); jaune = paint('#f2b21a', 0.35, coat=0.5, bev=0.012); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01); orange = paint('#e8851f', 0.4, bev=0.01)
    asph = asphalt(); beton = concrete('#bdbab1', joints=3.0); flanc = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    # --- sol : asphalte + bordures + espaces verts ---
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    B.box(trottoir, 0.0, 14.4, 12.6, 14.5, 0.0, 0.15)                 # trottoir devant la boutique (côté piste)
    B.box(trottoir, 12.4, 14.4, 14.5, LY, 0.0, 0.15)
    B.box(gazon, 0.0, 1.6, 0.0, 12.6, 0.0, 0.16)                       # bande verte au fond gauche
    B.box(gazon, 0.0, 14.0, 0.0, 1.0, 0.0, 0.16)
    haie(B, 0.4, 1.4, 0.4, 12.0, 1.0, 0.8, 0.16); haie(B, 1.4, 0.45, 13.0, 0.45, 1.0, 0.8, 0.16)
    L.arbre(B, 1.2, 4.5, 6.0, 2.0, 0.16, graine=2); L.arbre(B, 1.2, 9.5, 5.2, 1.7, 0.16, graine=3); L.arbre(B, 7.0, 0.5, 4.8, 1.5, 0.16, graine=4)
    # marquages : places, flèches, bande de sortie
    for i in range(6): L.trait(B, 14.2 + i * 3.0, 2.0, 14.2 + i * 3.0, 4.2, 0.1, '#e6e4dc')
    L.trait(B, 14.0, 2.0, 33.0, 2.0, 0.12, '#e6e4dc')
    for yy in (6.6, 11.2): L.trait(B, 15.5, yy - 1.2, 15.5, yy + 1.2, 0.1, '#e6e4dc', 0.004)
    # --- îlots de pompes ---
    ilot = concrete('#c9c6bc'); bord = paint('#f2b21a', 0.6, bev=0.01)
    for iy in (8.8, 13.6):
        B.box(ilot, 17.0, 29.0, iy - 0.6, iy + 0.6, 0.0, 0.16); B.box(bord, 17.0, 29.0, iy - 0.6, iy - 0.58, 0.0, 0.16)
        for ix in (21.0, 25.0): pompe(B, ix, iy, 0.0)
        for ix in (17.4, 28.6): L.bollard(B, ix, iy, 0.16)
    # --- auvent (cadre jaune sans toit sur la zone d'ilots : on voit les pompes) ---
    zc = 5.2
    cxa, cxb, cya, cyb = 15.0, 33.0, 5.0, 17.2
    for cx in (15.6, 24.0, 32.4):
        for cy in (5.6, 16.6): B.box(blanc, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.0, zc)
    for cy in (cya, cyb):   # grandes poutres de rive (jaune + liseré blanc) : le dessus reste ouvert au-dessus des îlots
        B.box(jaune, cxa, cxb, cy - 0.3, cy + 0.3, zc, zc + 0.75); B.box(blanc, cxa, cxb, cy - 0.31, cy + 0.31, zc + 0.75, zc + 0.86)
    for cx in (cxa, cxb):
        B.box(jaune, cx - 0.3, cx + 0.3, cya + 0.3, cyb - 0.3, zc, zc + 0.75); B.box(blanc, cx - 0.31, cx + 0.31, cya + 0.3, cyb - 0.3, zc + 0.75, zc + 0.86)
    for cx in (18.0, 24.0, 30.0): B.box(gris, cx - 0.15, cx + 0.15, cya + 0.3, cyb - 0.3, zc + 0.05, zc + 0.55)          # poutres transversales
    for lx in (19.0, 23.0, 27.0):
        for ly in (8.8, 13.6): B.box(glow('#fff6dc', 3.0), lx - 0.5, lx + 0.5, ly - 0.15, ly + 0.15, zc - 0.02, zc + 0.01)
    # --- boutique (coupe) ---
    bx0, bx1, by0, by1, bh = 1.8, 12.4, 14.5, 25.4, 3.6
    sol_b = carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6); murb = paint('#eeece6', 0.55, bev=0.01); murb_in = paint('#d9d6cc', 0.6, bev=0.01)
    B.box(sol_b, bx0, bx1, by0, by1, 0.0, 0.16)
    B.box(murb, bx0 - 0.25, bx0, by0, by1, 0.0, bh); B.box(murb, bx0 - 0.25, bx1, by1, by1 + 0.25, 0.0, bh)
    B.box(bleu, bx0 - 0.27, bx0 + 0.01, by0, by1, bh - 0.55, bh - 0.3); B.box(bleu, bx0 - 0.27, bx1, by1 - 0.01, by1 + 0.27, bh - 0.55, bh - 0.3)
    B.box(murb_in, bx0, bx0 + 0.04, by0, by1, 0.16, bh); B.box(murb_in, bx0, bx1, by1 - 0.04, by1, 0.16, bh)
    for (a0, a1) in ((by0 + 1.2, by0 + 3.8), (by0 + 5.0, by0 + 7.6)): fenetre_h(B, bx0 - 0.12, a0, a1, 1.0, 2.6, 'y', vit, gris, 0.2)
    fenetre_h(B, by1 + 0.12, bx0 + 5.5, bx0 + 8.8, 1.0, 2.6, 'x', vit, gris, 0.2)
    # toit (deux bandes de 3,5 m le long des murs arrière : elles ne cachent rien de l'intérieur)
    B.box(paint('#6e7379', 0.5, bev=0.02), bx0 - 0.4, bx0 + 3.4, by0 - 0.0, by1 + 0.4, bh, bh + 0.35); B.box(paint('#6e7379', 0.5, bev=0.02), bx0 + 3.4, bx1 + 0.0, by1 - 3.4, by1 + 0.4, bh, bh + 0.35)
    rt = paint('#c9cdd1', 0.5, bev=0.01); B.box(rt, bx0 - 0.4, bx0 + 3.4, by0 - 0.0, by1 + 0.4, bh + 0.35, bh + 0.5); B.box(rt, bx0 + 3.4, bx1, by1 - 3.4, by1 + 0.4, bh + 0.35, bh + 0.5)
    B.box(jaune, bx0 - 0.4, bx0 + 3.4, by0 - 0.04, by0 + 0.03, bh - 0.02, bh + 0.5)
    # mobilier : réfrigérateurs le long du mur de fond gauche, gondoles, comptoir, café
    for i in range(4):
        yy = by0 + 1.2 + i * 1.5
        B.box(paint('#c9d0d6', 0.4, metal=0.5, bev=0.01), bx0 + 0.04, bx0 + 0.9, yy, yy + 1.4, 0.16, 2.2)
        B.box(glow('#b8d8ee', 0.9), bx0 + 0.9, bx0 + 0.93, yy + 0.05, yy + 1.35, 0.35, 2.1)
        for j in range(5):
            for q in range(5):
                c = rnd.choice(['#2f78c4', '#d6452f', '#3da35d', '#f2c230', '#f2f2ee', '#e9833a'])
                B.box(paint(c, 0.4, bev=0), bx0 + 0.45, bx0 + 0.85, yy + 0.08 + q * 0.26, yy + 0.08 + q * 0.26 + 0.14, 0.4 + j * 0.34, 0.4 + j * 0.34 + 0.24)
    etagere(B, 4.6, by0 + 3.2, 4.6 + 4.6, by0 + 3.7, 0.16, 4, 1.7, graine=3); etagere(B, 4.6, by0 + 5.4, 4.6 + 4.6, by0 + 5.9, 0.16, 4, 1.7, graine=4)
    etagere(B, 4.6, by0 + 7.6, 4.6 + 4.6, by0 + 8.1, 0.16, 4, 1.4, graine=5)
    cx0, cx1, cy0, cy1 = 8.2, 12.0, by1 - 3.6, by1 - 2.4   # comptoir de caisse le long du mur de fond droit
    B.box(paint('#e9e5da', 0.4, bev=0.02), cx0, cx1, cy0, cy1, 0.16, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), cx0 - 0.03, cx1 + 0.03, cy0 - 0.03, cy1 + 0.03, 1.05, 1.1)
    B.box(noir, cx0 + 0.6, cx0 + 1.1, cy0 + 0.1, cy0 + 0.5, 1.1, 1.4); B.box(glow('#7fd0ff', 1.4), cx0 + 0.62, cx0 + 1.08, cy0 + 0.08, cy0 + 0.12, 1.18, 1.34)   # TPE + écran
    B.box(paint('#b8bcc2', 0.3, metal=0.6, bev=0.01), cx1 - 1.0, cx1 - 0.3, cy1 - 0.5, cy1 - 0.1, 1.1, 1.55)                                              # machine à café
    for q in range(3): B.box(paint(['#d6452f', '#f2c230', '#3da35d'][q], 0.5, bev=0), cx0 + 0.1 + q * 0.45, cx0 + 0.45 + q * 0.45, cy0 - 0.25, cy0 - 0.02, 1.0 - 0.0, 1.25) if False else None
    B.box(paint('#c9a46a', 0.7, bev=0), 3.2, 4.3, by1 - 1.6, by1 - 0.5, 0.16, 0.9)        # présentoir de journaux / bidons d'huile
    for i in range(3): B.cyl(paint(['#d6452f', '#2f78c4', '#f2c230'][i], 0.5, bev=0), (3.5 + i * 0.3, by1 - 1.0, 0.9), (3.5 + i * 0.3, by1 - 1.0, 1.3), 0.11, 0.11, 8)
    # --- lave-auto (tunnel à portique, coupe) ---
    tx0, tx1, ty0, ty1, th = 16.6, 36.8, 18.8, 25.4, 3.9
    B.box(concrete('#9aa0a6', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.14)
    for ix in range(int((tx1 - tx0) / 0.5)): B.box(paint('#4a4f55', 0.5, metal=0.6, bev=0), tx0 + ix * 0.5 + 0.05, tx0 + ix * 0.5 + 0.2, ty0 + 1.0, ty1 - 1.0, 0.14, 0.16) if ix % 2 == 0 and ix < 18 else None
    mw = paint('#f0f2f4', 0.45, bev=0.01)
    B.box(mw, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(bleu, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.75, th - 0.4)
    B.box(mw, tx0 - 0.25, tx0, ty0, ty1 + 0.25, 0.0, th - 0.0); B.box(mw, tx1, tx1 + 0.25, ty0, ty1 + 0.25, 0.0, th)   # murs d'about : ouverts par un portail
    B.box(noir, tx0 - 0.26, tx0 + 0.01, ty0 + 0.6, ty1 - 0.6, 0.0, 3.0) ; B.box(noir, tx1 - 0.01, tx1 + 0.26, ty0 + 0.6, ty1 - 0.6, 0.0, 3.0)   # portails sombres (entrée / sortie)
    B.box(paint('#6e7379', 0.5, bev=0.02), tx0 - 0.4, tx1 + 0.4, ty1 - 3.2, ty1 + 0.4, th, th + 0.35); B.box(paint('#c9cdd1', 0.5, bev=0.01), tx0 - 0.4, tx1 + 0.4, ty1 - 3.2, ty1 + 0.4, th + 0.35, th + 0.5)
    for i in range(7): B.box(glow('#dff4ff', 2.0), tx0 + 1.5 + i * 2.6, tx0 + 2.5 + i * 2.6, ty1 - 0.1, ty1 - 0.02, 2.9, 3.0)
    # portique de lavage : montants, rampe, brosse horizontale, brosses latérales, mousse
    gx = 26.0; pb = paint('#2b6cb0', 0.4, bev=0.015); pg = paint('#d8dde2', 0.45, bev=0.012)
    for yy in (ty0 + 0.4, ty1 - 0.4): B.box(pb, gx - 0.3, gx + 0.3, yy - 0.3, yy + 0.3, 0.0, 3.3); B.box(pg, gx - 0.32, gx + 0.32, yy - 0.32, yy + 0.32, 0.0, 0.3)
    B.box(pb, gx - 0.3, gx + 0.3, ty0 + 0.1, ty1 - 0.1, 3.3, 3.7); B.box(pg, gx - 0.32, gx + 0.32, ty0 + 0.1, ty1 - 0.1, 3.7, 3.8)
    brosse = paint('#2f8be0', 0.9, bev=0, spec=0.1); brosse2 = paint('#f2f2ee', 0.9, bev=0, spec=0.1)
    B.cyl(brosse, (gx - 0.55, ty0 + 0.8, 2.0), (gx - 0.55, ty1 - 0.8, 2.0), 0.28, 0.28, 14)   # brosse de toit
    B.cyl(brosse2, (gx - 0.55, ty0 + 0.8, 2.0), (gx - 0.55, ty1 - 0.8, 2.0), 0.2, 0.2, 14)
    for yy in (ty0 + 1.0, ty1 - 1.0): B.cyl(brosse, (gx + 0.1, yy, 0.3), (gx + 0.1, yy, 2.4), 0.3, 0.3, 14); B.cyl(inox, (gx + 0.1, yy, 0.3), (gx + 0.1, yy, 2.5), 0.05, 0.05, 6)
    # voiture dans le tunnel, sous le portique (mousse)
    L.voiture(B, gx + 0.1, (ty0 + ty1) / 2, yaw=0.0, couleur='#2e5a8a', kind='berline'); inv.veh('berline bleue', gx, (ty0 + ty1) / 2, 0, 'en lavage sous le portique')
    for i in range(34):
        B.sph(paint('#f7fbff', 0.9, bev=0, spec=0.2), (gx - 1.6 + rnd.random() * 3.4, (ty0 + ty1) / 2 + (rnd.random() - 0.5) * 1.6, 1.35 + rnd.random() * 0.25 + (0.25 if rnd.random() > 0.5 else 0)), 0.11 + rnd.random() * 0.14, seg=6, rings=3)
    for xx in (21.0, 33.0): B.box(paint('#2f3338', 0.6, bev=0.01), xx - 0.2, xx + 0.2, ty0 + 0.1, ty0 + 0.4, 0.14, 1.3); B.box(glow('#7fe0a0', 1.5), xx - 0.1, xx + 0.1, ty0 + 0.08, ty0 + 0.1, 0.9, 1.05)   # bornes de paiement / feux
    # --- camion-citerne en dépotage (côté droit), cuve enterrée et tuyau ---
    L.camion_citerne(B, 35.0, 8.2, yaw=-90, z0=0.0); inv.veh('camion-citerne', 35.0, 8.2, -90, 'dépotage dans la cuve enterrée')
    B.box(paint('#6e7379', 0.5, metal=0.5, bev=0.02), 32.6, 33.8, 16.4, 17.6, 0.0, 0.03)
    B.cyl(paint('#b0231c', 0.4, bev=0), (33.2, 17.0, 0.03), (33.2, 17.0, 0.5), 0.28, 0.28, 10); B.cyl(paint('#2a2d31', 0.5, metal=0.6, bev=0), (33.2, 17.0, 0.5), (33.2, 17.0, 0.58), 0.3, 0.3, 10)
    tuyau(B, [(34.7, 3.1, 0.95), (34.7, 3.1, 0.4), (33.6, 5.0, 0.12), (33.4, 11.0, 0.12), (33.2, 14.0, 0.12), (33.2, 17.0, 0.5)], 0.075, '#d9a21b', 8) if False else None
    tuyau(B, [(35.2, 13.1, 1.0), (35.0, 14.2, 0.18), (34.2, 15.4, 0.12), (33.2, 16.6, 0.45)], 0.07, '#e0a21b', 8)
    for (cx, cy) in ((31.6, 14.6), (34.8, 15.2), (31.4, 18.0), (36.2, 16.8)): L.cone(B, cx, cy)
    # --- pylône de prix, borne air/eau, aspirateurs ---
    B.box(paint('#3b4048', 0.4, metal=0.6, bev=0.01), 3.0 - 0.18, 3.0 + 0.18, 3.0 - 0.18, 3.0 + 0.18, 0.16, 8.2)
    B.box(jaune, 3.0 - 1.4, 3.0 + 1.4, 3.0 - 0.22, 3.0 + 0.22, 6.2, 8.6); B.box(bleu, 3.0 - 1.4, 3.0 + 1.4, 3.0 - 0.24, 3.0 + 0.24, 8.35, 8.75); B.box(bleu, 3.0 - 1.4, 3.0 + 1.4, 3.0 - 0.24, 3.0 + 0.24, 6.1, 6.35)
    B.sph(bleu, (3.0 - 0.1, 3.0 - 0.3, 7.5), 0.38, 0.05, 0.5, seg=10, rings=5) if False else None
    for k_ in range(3): B.box(blanc, 3.0 - 1.1 + k_ * 0.8, 3.0 - 0.45 + k_ * 0.8, 3.0 - 0.26, 3.0 - 0.235, 6.55, 8.0)
    B.box(bleu, 8.0, 8.5, 10.2, 10.7, 0.0, 1.4); B.box(vit, 8.05, 8.45, 10.18, 10.2, 0.9, 1.3); tuyau(B, [(8.25, 10.2, 0.7), (8.0, 9.4, 0.3), (7.0, 9.0, 0.1), (6.4, 9.6, 0.1)], 0.025)
    for xx in (30.0, 33.2): B.box(paint('#d9dde2', 0.5, bev=0.01), xx - 0.25, xx + 0.25, 11.0, 11.5, 0.0, 1.6); B.box(paint('#2b6cb0', 0.5, bev=0), xx - 0.27, xx + 0.27, 10.98, 11.52, 1.2, 1.6)
    L.lampadaire(B, 13.4, 2.6, 7.0, yaw=-90); L.lampadaire(B, 36.0, 21.0, 7.0, yaw=90) if False else None
    L.poubelle(B, 15.4, 3.6); L.poubelle(B, 14.0, 12.3)
    inv.obj('canopée à auvent jaune (cadre)', 1, 'sans toit au-dessus des îlots : vue des pompes'); inv.obj('pompes bleues', 4); inv.obj('boutique en coupe', 1); inv.obj('lave-auto à portique', 1); inv.obj('camion-citerne', 1)

    # --- véhicules aux pompes ---
    L.voiture(B, 20.0, 6.6, yaw=0.0, couleur='#b33a32', kind='citadine'); inv.veh('citadine rouge', 20.0, 6.6, 0, 'au plein, côté îlot 1')
    L.voiture(B, 24.4, 11.2, yaw=180.0, couleur='#ecedee', kind='suv', ev=False); inv.veh('SUV blanc', 24.4, 11.2, 180, 'à l\'arrêt, conducteur parti payer')
    L.voiture(B, 18.4, 11.2, yaw=180.0, couleur='#6b7076', kind='break'); inv.veh('break gris', 18.4, 11.2, 180, 'au plein (îlot 1 côté arrière / îlot 2)')
    L.voiture(B, 27.2, 6.6, yaw=0.0, couleur='#2f4f6f', kind='berline'); inv.veh('berline bleue', 27.2, 6.6, 0, 'attend son tour')
    L.voiture(B, 6.5, 4.4, yaw=90.0, couleur='#c9a227', kind='citadine'); inv.veh('citadine jaune', 6.5, 4.4, 90, 'arrive à la station')
    L.voiture(B, 19.4, 15.8, yaw=0.0, couleur='#d8dde2', kind='utilitaire') if False else None
    # --- humains : une tâche chacun ---
    h = inv.hum(B, 19.15, 7.75, -88, 'tient', 'fait le plein de la citadine rouge (pistolet dans la trappe)', haut='#2f6f4f', bas='#2d3646', cheveux='#2a1d12')
    pistolet(B, h['main_d'] + L.Vector((0, -0.12, 0.0)), (0, -1, -0.2)); tuyau(B, [(20.0 - 0.18, 8.35, 0.55), (19.5, 8.1, 0.3), (19.3, 7.9, 0.2), (19.2, 7.8, 0.6), tuple(h['main_d'] + L.Vector((0, 0.0, 0.0)))], 0.028)
    inv.hum(B, 24.1, 11.9, 90, 'marche', 'va payer à la boutique', haut='#c9c3b4', bas='#4a4f63', f=True, coiffure='long', cheveux='#4a2e1b')
    inv.hum(B, 20.6, 12.4, -90, 'penche', 'nettoie un pare-brise à la raclette', haut='#d65a2a', bas='#2a2f3a', gilet='#e8641a', casquette='#2a2d31')
    L.cone(B, 21.6, 12.0)
    inv.hum(B, 5.8, 21.4, 0, 'travail', 'caissière : scanne et encaisse', haut='#2b6cb0', bas='#2a2f3a', f=True, coiffure='queue', cheveux='#2a1d12', tablier='#e9e5da') if False else None
    h2 = inv.hum(B, 10.0, by1 - 1.8, -90, 'travail', 'caissier : encaisse un client', haut='#2b6cb0', bas='#2a2f3a', cheveux='#241a10', tablier='#eceae4')
    inv.hum(B, 9.6, by1 - 5.2, 90, 'marche', 'client : va à la caisse avec ses achats', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22')
    inv.hum(B, 6.6, by1 - 7.6, 90, 'tient', 'client : choisit une boisson au frigo', haut='#3b6f55', bas='#33384a', pose_params=dict(aR=(78, 8, 10)))
    h3 = inv.hum(B, 7.5, by0 + 3.7 + 0.8, 90, 'porte', 'employé : réapprovisionne un rayon (caisse)', haut='#2b6cb0', bas='#2a2f3a', cheveux='#241a10')
    caisse_carton(B, h3['main_d'].x, h3['main_d'].y, h3['main_d'].z - 0.12, 0.5, 0.36, 0.28)
    inv.hum(B, 33.6, 13.4, 160, 'tient', 'chauffeur-livreur : surveille le dépotage (jauge)', haut='#d65a2a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 26.0, ty0 - 0.9, 90, 'pointe', 'guide un client vers l\'entrée du lave-auto', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casquette='#2b6cb0')
    inv.hum(B, 7.0, 9.5, 0, 'accroupi', 'gonfle un pneu à la borne air', haut='#7a6f9a', bas='#3a3f4a', cheveux='#2a2d31', pose_params=dict(aR=(60, 6, 40), aL=(50, 6, 40)))
    inv.hum(B, 32.0, 12.0, 170, 'tel', 'attend son tour au téléphone', haut='#e0b84a', bas='#33384a', f=True, coiffure='long', cheveux='#2a1d12') if False else None
    inv.hum(B, 17.2, 15.2, 0, 'marche', 'sort de la boutique avec un café', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10') if False else None
    return dict(LX=LX, LY=LY, haut_max=8.8)


# ================================================================================================================================================================
#  2. BORNES DE RECHARGE
# ================================================================================================================================================================
def borne(B, x, y, yaw=0.0, col='#2fa35a'):
    """Borne de recharge : fût vert à écran lumineux, deux prises (une face de chaque côté en Y)."""
    vert = paint(col, 0.35, coat=0.6, bev=0.015); blanc = paint('#eceae4', 0.4, bev=0.012); noir = paint('#202328', 0.6, bev=0.008)
    with B.at(x, y, 0.0, yaw=yaw):
        B.box(paint('#3a3d42', 0.8, bev=0.01), -0.3, 0.3, -0.3, 0.3, 0.0, 0.08)
        B.box(vert, -0.22, 0.22, -0.2, 0.2, 0.08, 1.95); B.box(blanc, -0.24, 0.24, -0.22, 0.22, 1.95, 2.05)
        for sd in (-1, 1):
            yy = sd * 0.205
            B.box(noir, -0.16, 0.16, yy - 0.01, yy + 0.01, 1.2, 1.7); B.box(glow('#6dffb0', 1.6), -0.12, 0.12, yy + sd * 0.0105 - 0.003, yy + sd * 0.0105 + 0.003, 1.3, 1.6)
            B.box(blanc, -0.17, 0.17, yy + sd * 0.01 - 0.01, yy + sd * 0.01 + 0.01, 0.75, 1.1)
            B.box(glow('#7dffc0', 1.2), -0.04, 0.04, yy + sd * 0.02 - 0.004, yy + sd * 0.02 + 0.004, 0.86, 1.0)
            B.cyl(noir, (0, yy, 0.95), (0, yy + sd * 0.07, 0.95), 0.05, 0.05, 8)
            B.box(glow('#ffffff', 1.6), -0.12, 0.12, yy - 0.012, yy + 0.012, 0.3, 0.34) if False else None


def voiture_branchee(B, inv, x, y, yaw, couleur, kind, borne_xy, role, charge=True, **kw):
    L.voiture(B, x, y, yaw=yaw, couleur=couleur, kind=kind, ev=True); inv.veh(kind + ' ' + couleur, x, y, yaw, role)
    if charge:
        s = 1 if y < borne_xy[1] else -1
        cable(B, [(borne_xy[0], borne_xy[1] + s * -0.25, 0.95), (borne_xy[0] + 0.2, borne_xy[1] - s * 0.5, 0.35), (borne_xy[0] + 0.8, (borne_xy[1] + y) / 2, 0.06), (x + 0.4, y + s * 0.95, 0.12), (x + 0.5, y + s * 0.95, 0.72)], 0.024)


def scene_bornes(B, inv, graine=11):
    LX, LY = 38.0, 26.0
    rnd = random.Random(graine)
    vert = paint('#2fa35a', 0.35, coat=0.6, bev=0.015); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012); noir = paint('#25282d', 0.6, bev=0.01)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); pv = carrelage('#16264f', '#1c3466', '#aeb8cc', 0.95, 0.12, 'pv')
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    B.box(gazon, 0.0, LX, 0.0, 1.5, 0.0, 0.16); B.box(gazon, 0.0, 1.6, 1.5, 12.0, 0.0, 0.16)
    L.arbre(B, 2.4, 0.6, 6.0, 2.1, 0.16, graine=2); L.arbre(B, 8.5, 0.5, 5.0, 1.7, 0.16, graine=3); L.arbre(B, 20.0, 0.5, 5.4, 1.8, 0.16, graine=5); L.arbre(B, 33.0, 0.6, 5.8, 2.0, 0.16, graine=6)
    haie(B, 12.0, 1.0, 17.0, 1.0, 0.9, 0.6, 0.16)
    # allée centrale : 6 bornes sur un îlot, baies de part et d'autre
    ilot = concrete('#c9c6bc'); jaune = paint('#f2c21a', 0.6, bev=0.01)
    xs = [12.0 + i * 4.0 for i in range(6)]
    B.box(ilot, 10.2, 33.6, 10.6, 12.2, 0.0, 0.16); B.box(jaune, 10.2, 33.6, 10.6, 10.62, 0.0, 0.16)
    for xb in xs: borne(B, xb, 11.4, 0.0); L.bollard(B, xb - 1.0, 11.4, 0.16, 0.9, '#f2f2ee') if False else None
    for xb in xs:
        for yb, s in ((4.8, 1), (16.4, 1)):
            pass
    # baies de recharge : marquage + pictogramme éclair vert au sol
    ec = paint('#2fa35a', 0.7, bev=0, spec=0.2)
    for i, xb in enumerate(xs):
        for (y0, y1) in ((5.4, 10.4), (12.4, 17.4)):
            L.trait(B, xb - 1.8, y0, xb - 1.8, y1, 0.1, '#e6e4dc'); L.trait(B, xb + 1.8, y0, xb + 1.8, y1, 0.1, '#e6e4dc') if i == len(xs) - 1 else None
        yy = 15.4; B.prism_xy(ec, [(xb + 0.15, yy - 0.5), (xb - 0.35, yy + 0.05), (xb - 0.05, yy + 0.05), (xb - 0.2, yy + 0.55), (xb + 0.35, yy - 0.1), (xb + 0.05, yy - 0.1)], 0.004, 0.012)
    L.trait(B, 10.0, 17.6, 34.0, 17.6, 0.12, '#e6e4dc'); L.trait(B, 10.0, 4.8, 34.0, 4.8, 0.12, '#e6e4dc')
    # ombrière solaire : poteaux + longerons + bandes de panneaux PV inclinés (ouverts entre les bandes)
    zc = 5.4
    cy0, cy1 = 12.9, 19.8
    for cx in (9.6, 20.4, 30.6):
        for cy in (cy0, cy1): B.box(blanc, cx - 0.2, cx + 0.2, cy - 0.2, cy + 0.2, 0.0, zc)
    for cy in (cy0, cy1): B.box(blanc, 9.0, 31.4, cy - 0.3, cy + 0.3, zc, zc + 0.35)
    for cx in (9.6, 20.4, 30.6): B.box(gris, cx - 0.2, cx + 0.2, cy0, cy1, zc + 0.02, zc + 0.3)
    ya, yb_ = 12.3, 20.5
    for i in range(6):   # bandes de PV (pente légère), joints entre bandes
        xa = 9.0 + i * 3.7
        zf = lambda yy: zc + 0.35 + (yy - ya) * 0.05
        B.quad(pv, (xa, ya, zf(ya)), (xa + 3.55, ya, zf(ya)), (xa + 3.55, yb_, zf(yb_)), (xa, yb_, zf(yb_)))
        B.box(paint('#d6dade', 0.4, metal=0.6, bev=0), xa - 0.04, xa + 3.59, ya - 0.04, ya, zf(ya) - 0.05, zf(ya) + 0.01)
        B.box(paint('#d6dade', 0.4, metal=0.6, bev=0), xa - 0.04, xa + 3.59, yb_, yb_ + 0.04, zf(yb_) - 0.05, zf(yb_) + 0.01)
    # local technique (coupe, fond droit) : transformateur, armoires, batterie, climatisation
    tx0, tx1, ty0, ty1, th = 27.0, 37.4, 20.2, 25.6, 3.4
    tmur = paint('#c9ccd0', 0.55, bev=0.01); tint = paint('#aeb2b8', 0.6, bev=0.01)
    B.box(concrete('#a8abaf', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.16)
    B.box(tmur, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(tmur, tx1, tx1 + 0.25, ty0, ty1 + 0.25, 0.0, th); B.box(vert, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.5, th - 0.28)
    B.box(paint('#6e7379', 0.5, bev=0.02), tx0 - 0.3, tx1 + 0.4, ty1 - 2.2, ty1 + 0.4, th, th + 0.3); B.box(blanc, tx0 - 0.3, tx1 + 0.4, ty1 - 2.2, ty1 + 0.4, th + 0.3, th + 0.45)
    B.box(paint('#4a4f55', 0.6, bev=0.01), tx1 - 0.01, tx1 + 0.27, ty0 + 1.0, ty0 + 2.4, 0.0, 2.4)   # porte métallique au fond
    # transformateur
    B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0.015), tx0 + 0.8, tx0 + 3.0, ty1 - 1.8, ty1 - 0.4, 0.16, 1.9)
    for i in range(5): B.box(paint('#8a9097', 0.4, metal=0.6, bev=0), tx0 + 0.8 + i * 0.44, tx0 + 1.1 + i * 0.44, ty1 - 0.4, ty1 - 0.25, 0.4, 1.7)
    for i in range(3): B.cyl(paint('#f2f2ee', 0.3, bev=0), (tx0 + 1.2 + i * 0.7, ty1 - 1.1, 1.9), (tx0 + 1.2 + i * 0.7, ty1 - 1.1, 2.45), 0.13, 0.09, 8)
    for i in range(4):   # armoires électriques alignées
        B.box(paint('#d8dde2', 0.4, metal=0.4, bev=0.01), tx0 + 3.6 + i * 1.0, tx0 + 4.5 + i * 1.0, ty1 - 1.0, ty1 - 0.3, 0.16, 2.1); B.box(paint('#2fa35a', 0.4, bev=0), tx0 + 3.62 + i * 1.0, tx0 + 4.48 + i * 1.0, ty1 - 1.02, ty1 - 1.0, 1.55, 1.75)
        B.box(glow('#6dffb0' if i != 2 else '#ffb23a', 1.5), tx0 + 3.8 + i * 1.0, tx0 + 3.9 + i * 1.0, ty1 - 1.03, ty1 - 1.0, 1.9, 2.0)
    for i in range(3):    # batterie tampon (conteneur) + armoire de climatisation
        B.box(paint('#e9ecef', 0.4, bev=0.015), tx0 + 0.6 + i * 1.3, tx0 + 1.8 + i * 1.3, ty0 + 0.4, ty0 + 1.6, 0.16, 1.9) if False else None
    B.box(paint('#e9ecef', 0.4, bev=0.015), tx0 + 0.6, tx0 + 4.4, ty0 + 0.3, ty0 + 1.3, 0.16, 2.0); B.box(vert, tx0 + 0.6, tx0 + 4.4, ty0 + 0.28, ty0 + 0.32, 1.0, 1.25)
    B.box(paint('#4a4f55', 0.5, bev=0), tx0 + 4.9, tx0 + 5.9, ty0 + 0.3, ty0 + 1.3, 0.16, 1.4); B.cyl(paint('#2a2d31', 0.5, bev=0), (tx0 + 5.4, ty0 + 0.8, 1.4), (tx0 + 5.4, ty0 + 0.8, 1.46), 0.42, 0.42, 14)
    # abribus : abri d'attente avec banc (côté gauche)
    for xx in (3.0, 6.4): B.box(gris, xx - 0.07, xx + 0.07, 18.0 - 0.07, 18.0 + 0.07, 0.16, 2.6); B.box(gris, xx - 0.07, xx + 0.07, 21.4 - 0.07, 21.4 + 0.07, 0.16, 2.6)
    B.box(trottoir, 2.4, 7.2, 17.2, 22.2, 0.0, 0.18); B.box(paint('#6e7379', 0.5, bev=0.02), 2.6, 6.9, 17.8, 21.6, 2.6, 2.72); B.box(vit, 3.0, 6.4, 21.4 - 0.02, 21.4 + 0.02, 0.8, 2.6)
    L.banc(B, 4.7, 20.7, yaw=0.0, z0=0.18)
    L.poubelle(B, 7.4, 17.4, 0.18); L.lampadaire(B, 9.0, 22.0, 7.0, yaw=180) if False else None
    L.lampadaire(B, 37.0, 3.0, 7.0, yaw=180)
    inv.obj('ombrière solaire PV', 1, 'bandes ouvertes : on voit bornes et voitures'); inv.obj('bornes vertes à 2 prises', 6); inv.obj('local technique en coupe (transfo, armoires, batterie)', 1); inv.obj('abri d\'attente + banc', 1)
    # véhicules : 5 électriques branchées / arrivant
    voiture_branchee(B, inv, 12.0, 7.9, 0.0, '#e8ecef', 'citadine', (12.0, 11.4), 'en charge (câble branché)') if False else None
    L.voiture(B, 12.0, 8.0, yaw=0.0, couleur='#e8ecef', kind='citadine', ev=True); inv.veh('citadine blanche', 12, 8.0, 0, 'en charge')
    cable(B, [(12.0, 11.2, 0.95), (12.3, 10.4, 0.3), (12.2, 9.4, 0.08), (12.6, 8.9, 0.14), (12.7, 8.9, 0.75)], 0.024)
    L.voiture(B, 16.0, 8.0, yaw=0.0, couleur='#2f4f6f', kind='berline', ev=True); inv.veh('berline bleue', 16, 8.0, 0, 'en charge')
    cable(B, [(16.0, 11.2, 0.95), (16.3, 10.4, 0.3), (16.2, 9.4, 0.08), (16.6, 8.9, 0.14), (16.7, 8.9, 0.75)], 0.024)
    L.voiture(B, 20.0, 8.0, yaw=0.0, couleur='#6b7076', kind='suv', ev=True); inv.veh('SUV gris', 20, 8.0, 0, 'en charge')
    cable(B, [(20.0, 11.2, 0.95), (20.3, 10.4, 0.3), (20.2, 9.4, 0.08), (20.6, 8.9, 0.14), (20.7, 8.9, 0.75)], 0.024)
    L.voiture(B, 24.0, 14.4, yaw=180.0, couleur='#b33a32', kind='citadine', ev=True); inv.veh('citadine rouge', 24, 14.4, 180, 'en charge')
    cable(B, [(24.0, 11.6, 0.95), (23.8, 12.2, 0.3), (23.9, 13.2, 0.08), (23.5, 13.7, 0.14), (23.4, 13.7, 0.75)], 0.024)
    L.voiture(B, 28.0, 14.4, yaw=180.0, couleur='#d8cf9a', kind='break', ev=True); inv.veh('break beige', 28, 14.4, 180, 'en charge')
    cable(B, [(28.0, 11.6, 0.95), (27.8, 12.2, 0.3), (27.9, 13.2, 0.08), (27.5, 13.7, 0.14), (27.4, 13.7, 0.75)], 0.024)
    L.voiture(B, 32.0, 14.4, yaw=180.0, couleur='#c9a227', kind='suv', ev=True); inv.veh('SUV jaune', 32, 14.4, 180, 'vient de se brancher')
    L.voiture(B, 14.0, 21.6, yaw=0.0, couleur='#2e5a8a', kind='citadine', ev=True); inv.veh('citadine bleue', 14, 21.6, 0, 'cherche une place libre (circulation)') if False else None
    L.voiture(B, 28.0, 8.0, yaw=0.0, couleur='#3a6f8a', kind='utilitaire', ev=True); inv.veh('utilitaire électrique bleu', 28, 8.0, 0, 'en charge')
    cable(B, [(28.0, 11.2, 0.95), (28.3, 10.4, 0.3), (28.2, 9.4, 0.08), (28.6, 8.9, 0.14), (28.7, 8.9, 0.9)], 0.024)
    L.voiture(B, 16.0, 14.4, yaw=180.0, couleur='#4a4f55', kind='suv', ev=True); inv.veh('SUV anthracite', 16, 14.4, 180, 'en charge')
    cable(B, [(16.0, 11.6, 0.95), (15.8, 12.2, 0.3), (15.9, 13.2, 0.08), (15.5, 13.7, 0.14), (15.4, 13.7, 0.75)], 0.024)
    L.voiture(B, 6.0, 7.5, yaw=-90.0, couleur='#e9833a', kind='citadine', ev=True); inv.veh('citadine orange', 6, 7.5, -90, 'arrive vers les bornes')
    # humains
    inv.hum(B, 11.9, 10.1, -90, 'tient', 'branche son câble sur la citadine', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    inv.hum(B, 20.0, 9.9, -90, 'tel', 'attend près de son SUV, au téléphone', haut='#d65a2a', bas='#33384a', f=True, coiffure='long', cheveux='#2a1d12')
    inv.hum(B, 23.8, 12.6, 90, 'tient', 'débranche sa citadine rouge', haut='#7a6f9a', bas='#3a3f4a', f=True, coiffure='queue', cheveux='#5a3a22')
    inv.hum(B, 30.0, 12.6, 90, 'marche', 'rejoint sa voiture, gobelet à la main', haut='#e0b84a', bas='#33384a', cheveux='#2a2d31')
    inv.hum(B, 4.8, 19.9, 0, 'assis', 'attend assis à l\'abri', haut='#3b6f55', bas='#33384a', cheveux='#2a2d31') if False else None
    inv.hum(B, 4.4, 18.6, 90, 'tel', 'attend sous l\'abri (banc), regarde son téléphone', haut='#3b6f55', bas='#33384a', f=True, coiffure='long', cheveux='#241a10')
    inv.hum(B, 28.0, 21.3, -90, 'travail', 'technicien : contrôle une armoire électrique', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 26.8, 22.7, 90, 'tient', 'technicien : lit le transformateur', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee') if False else None
    inv.hum(B, 15.0, 15.8, 0, 'accroupi', 'inspecteur : change le câble usé d\'une borne', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee', pose_params=dict()) if False else None
    return dict(LX=LX, LY=LY, haut_max=6.8)


# ================================================================================================================================================================
#  3. CHANTIER NAVAL
# ================================================================================================================================================================
def etincelles(B, p, n=14, graine=1, r=0.5):
    rnd = random.Random(graine); m = glow('#ffc24a', 9.0)
    for i in range(n):
        a = rnd.random() * 6.28; d = rnd.random() * r; B.sph(m, (p[0] + math.cos(a) * d, p[1] + math.sin(a) * d * 0.7, p[2] + rnd.random() * 0.45 - 0.15), 0.018 + rnd.random() * 0.02, seg=5, rings=3)
    B.sph(glow('#e8f6ff', 40.0), p, 0.05, seg=6, rings=3)


def chariot_elevateur(B, x, y, yaw=0.0, col='#f2b21a', charge=None):
    jaune = paint(col, 0.4, coat=0.4, bev=0.02); noir = paint('#25282d', 0.6, bev=0.01); gris = paint('#4a4f55', 0.5, metal=0.6, bev=0.01)
    with B.at(x, y, 0.0, yaw=yaw):
        B.box(jaune, -1.0, 0.8, -0.55, 0.55, 0.25, 0.95); B.box(noir, -1.0, 0.8, -0.56, 0.56, 0.2, 0.3)   # capot + contrepoids
        B.box(jaune, -1.1, -0.9, -0.55, 0.55, 0.3, 1.1)
        for sd in (-1, 1):
            B.box(noir, -0.2, 0.1, sd * 0.5 - 0.03, sd * 0.5 + 0.03, 0.95, 2.1); B.box(noir, -0.2, 0.1, sd * 0.5 - 0.03, sd * 0.5 + 0.03, 2.1, 2.14) if False else None
            B.box(gris, 0.85, 0.95, sd * 0.25 - 0.04, sd * 0.25 + 0.04, 0.0, 2.1)
        B.box(noir, -0.2, 0.1, -0.5, 0.5, 2.06, 2.12); B.box(noir, 0.45, 0.65, -0.5, 0.5, 0.95, 1.0) if False else None
        B.box(paint('#2a2d31', 0.5, bev=0.01), -0.5, 0.0, -0.3, 0.3, 0.95, 1.05)                                 # siège
        for sd in (-1, 1): B.box(gris, 0.85 + 0.1, 1.9, sd * 0.35 - 0.05, sd * 0.35 + 0.05, 0.03, 0.09)           # fourches
        B.box(gris, 0.9, 1.0, -0.55, 0.55, 0.12, 1.05)
        for sd in (-1, 1):
            roue(B, 0.45, sd * 0.45, 0.3, 0.3, 0.22); roue(B, -0.7, sd * 0.45, 0.28, 0.28, 0.2)
        if charge: charge(B)


def roue(B, cx, cy, cz, r=0.33, w=0.22):
    L.roue(B, cx, cy, cz, r, w)


def conteneur(B, x, y, z0=0.0, yaw=0.0, col='#5b6b3a', L_=6.1):
    c = paint(col, 0.6, metal=0.2, bev=0.01); c2 = paint(col, 0.6, metal=0.2, bev=0.0)
    with B.at(x, y, z0, yaw=yaw):
        B.box(c, -L_ / 2, L_ / 2, -1.22, 1.22, 0.0, 2.6)
        for i in range(int(L_ / 0.28)):   # tôle ondulée (nervures)
            xx = -L_ / 2 + 0.1 + i * 0.28
            B.box(paint('#4a5830', 0.6, metal=0.2, bev=0), xx, xx + 0.08, -1.23, -1.215, 0.1, 2.5); B.box(paint('#4a5830', 0.6, metal=0.2, bev=0), xx, xx + 0.08, 1.215, 1.23, 0.1, 2.5)
        B.box(paint('#3a4426', 0.6, metal=0.2, bev=0), L_ / 2 - 0.02, L_ / 2 + 0.03, -1.15, 1.15, 0.08, 2.52)
        for sd in (-1, 1): B.box(metal('#b0b4b8', 0.3), L_ / 2 + 0.02, L_ / 2 + 0.05, sd * 0.35 - 0.025, sd * 0.35 + 0.025, 0.2, 2.4)


def portacabin(B, x0, y0, x1, y1, z0=0.0, h=2.7):
    bl = paint('#eef0f2', 0.5, bev=0.012); bu = paint('#2b6cb0', 0.45, bev=0.01); vit = verre('#14212c'); gris = paint('#6e7379', 0.5, bev=0.02)
    B.box(bl, x0, x1, y0, y1, z0 + 0.45, z0 + h); B.box(bu, x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z0 + h - 0.35, z0 + h - 0.12); B.box(gris, x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, z0 + h, z0 + h + 0.15)
    B.box(paint('#4a4f55', 0.7, bev=0), x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, z0, z0 + 0.45)
    for i in range(3):
        a = x0 + 0.8 + i * (x1 - x0 - 1.6) / 3
        B.box(vit, a, a + 1.0, y0 - 0.03, y0 + 0.01, z0 + 1.2, z0 + 2.1); B.box(bl, a - 0.04, a + 1.04, y0 - 0.045, y0 - 0.02, z0 + 1.16, z0 + 1.2)
    B.box(paint('#9aa0a6', 0.5, bev=0.01), x1 - 0.01, x1 + 0.03, y0 + 0.5, y0 + 1.4, z0 + 0.45, z0 + 2.4)
    B.box(paint('#4a4f55', 0.5, bev=0), x1 + 0.0, x1 + 1.2, y0 + 0.4, y0 + 1.5, z0 + 0.0, z0 + 0.45)   # marche


def portique_A(B, x, y0, y1, h=8.2, z0=0.0, col='#f2b21a'):
    """Portique en A jaune sur rails (le long de Y) : deux jambes en A, poutre, chariot, câbles."""
    j = paint(col, 0.4, coat=0.4, bev=0.015); gris = paint('#4a4f55', 0.5, metal=0.6, bev=0.01); acier = metal('#9aa0a6', 0.35)
    for yy in (y0, y1):
        for dx in (-1.1, 1.1): B.tube(j, [(x + dx, yy, z0 + 0.35), (x + dx * 0.15, yy, z0 + h)], 0.15, seg=6)
        B.box(j, x - 0.2, x + 0.2, yy - 0.2, yy + 0.2, z0 + h - 0.2, z0 + h + 0.2); B.box(gris, x - 1.4, x + 1.4, yy - 0.18, yy + 0.18, z0, z0 + 0.35)
        B.tube(j, [(x - 0.68, yy, z0 + h * 0.4), (x + 0.68, yy, z0 + h * 0.4)], 0.07, seg=5)
        for dx in (-0.85, 0.85): B.cyl(gris, (x + dx, yy - 0.18, z0 + 0.18), (x + dx, yy + 0.18, z0 + 0.18), 0.17, 0.17, 10)
    B.box(j, x - 0.45, x + 0.45, y0 - 0.3, y1 + 0.3, z0 + h, z0 + h + 0.6); B.box(gris, x - 0.5, x + 0.5, y0 - 0.3, y1 + 0.3, z0 + h + 0.6, z0 + h + 0.7)
    for yy in (y0, y1): B.box(gris, x - 1.3, x + 1.3, yy - 0.05, yy + 0.05, z0 - 0.04, z0 + 0.0) if False else None
    B.box(paint('#3a3f48', 0.6, bev=0.01), x - 0.6, x + 0.6, (y0 + y1) / 2 - 0.8, (y0 + y1) / 2 + 0.8, z0 + h - 0.8, z0 + h)   # chariot de levage


def pont_roulant(B, x, y0, y1, z, col='#f2b21a'):
    j = paint(col, 0.4, coat=0.4, bev=0.015); gris = paint('#4a4f55', 0.5, metal=0.6, bev=0.01)
    B.box(j, x - 0.25, x + 0.25, y0, y1, z, z + 0.7); B.box(j, x - 0.5, x + 0.5, y0 - 0.2, y0 + 0.4, z - 0.1, z + 0.8); B.box(j, x - 0.5, x + 0.5, y1 - 0.4, y1 + 0.2, z - 0.1, z + 0.8)
    B.box(gris, x - 0.4, x + 0.4, (y0 + y1) / 2 - 0.6, (y0 + y1) / 2 + 0.6, z - 0.5, z)


def coque_chantier(B, L=14.0, Bm=4.6, H=2.7, z0=0.0, plaque_u=0.5, graine=1):
    """Coque en construction (acier apprêté) le long de X : bordé sur la moitié avant (u >= plaque_u), membrures et lisses apparentes à l'arrière ; sur des tins en bois."""
    amorce = paint('#b04a36', 0.75, metal=0.0, bev=0.0, spec=0.3); acier = paint('#8c949c', 0.5, metal=0.8, bev=0.0)
    def b_of(u): return (Bm / 2) * (0.78 + 0.22 * (1 - (1 - min(u, 0.45) / 0.45) ** 2)) * max(0.0, 1 - max(0.0, (u - 0.45) / 0.55) ** 2.1) ** 0.9
    def zd_of(u): return H * (1 + 0.28 * u ** 2.2)
    def zk_of(u): return H * 0.05 * (1 - u) + H * 0.3 * (u ** 3)
    def pt(u, t, sd):
        x = u * L; b = max(b_of(u), 0.002); zd = zd_of(u); zk = zk_of(u); yy = b * (1 - (1 - t) ** 2.0) ** 0.62; return (x, sd * yy, z0 + zk + (zd - zk) * t)
    n = 16; ts = [j / 6 for j in range(7)]
    rings = []
    for i in range(n + 1):
        u = i / n
        if u >= plaque_u - 0.001: rings.append([pt(u, t, -1) for t in reversed(ts)] + [pt(u, t, 1) for t in ts[1:]])
    B.loft(amorce, rings, smooth=True, caps=False, closed=False)
    # membrures (tous les ~0,8 m) sur toute la longueur, lisses à l'arrière, tin de quille
    for i in range(1, n):
        u = i / n
        if u < plaque_u - 0.001 and i % 1 == 0: B.tube(acier, [pt(u, t, -1) for t in reversed(ts)] + [pt(u, t, 1) for t in ts[1:]], 0.035, seg=4)
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        for sd in (-1, 1) if t > 0 else (1,): B.tube(acier, [pt(i / n, t, sd) for i in range(1, int(plaque_u * n) + 1)], 0.03, seg=4)
    B.tube(acier, [pt(i / n, 0.0, 1) for i in range(0, n + 1)], 0.07, seg=6)
    # pont : bordures et barrots à l'avant (pas de pont fini)
    for sd in (-1, 1): B.tube(amorce, [pt(i / n, 1.0, sd) for i in range(int(plaque_u * n), n + 1)], 0.05, seg=4)
    # tins : quilles en bois sous la coque
    bois = decking('#8a6a45', 'X', 0.2)
    for xx in (1.5, 4.5, 7.5, 10.5):
        u = xx / L; zk = zk_of(u) + z0; b = b_of(u)
        B.box(bois, xx - 0.25, xx + 0.25, -0.8, 0.8, z0 - 0.0, zk - 0.04) if zk > 0.35 else None
        B.box(bois, xx - 0.3, xx + 0.3, -b - 0.25, b + 0.25, z0 - 0.0, z0 + 0.16)
    return zd_of, b_of


def echafaudage(B, x0, x1, y, z1=3.3, niv=(1.1, 2.2, 3.3), prof=0.9, pas=2.0):
    m = metal('#a8adb3', 0.4); bois = decking('#9a7a4e', 'X', 0.15)
    nx = max(1, int(round((x1 - x0) / pas)))
    for i in range(nx + 1):
        xx = x0 + i * (x1 - x0) / nx
        for yy in (y, y + prof): B.cyl(m, (xx, yy, 0.0), (xx, yy, z1 + 1.0), 0.025, 0.025, 6)
        for z in niv: B.tube(m, [(xx, y, z), (xx, y + prof, z)], 0.02, seg=4)
    for z in niv:
        B.box(bois, x0, x1, y, y + prof, z, z + 0.04)
        for yy in (y, y + prof): B.tube(m, [(x0, yy, z + 0.95), (x1, yy, z + 0.95)], 0.02, seg=4); B.tube(m, [(x0, yy, z + 0.5), (x1, yy, z + 0.5)], 0.015, seg=4) if False else None
    for i in range(nx): B.tube(m, [(x0 + i * (x1 - x0) / nx, y, 0.0), (x0 + (i + 1) * (x1 - x0) / nx, y, niv[-1])], 0.015, seg=4)


def scene_chantier(B, inv, graine=5):
    LX, LY = 40.0, 24.0
    rnd = random.Random(graine)
    beton = concrete('#b8b6ae', joints=4.0); beton_f = concrete('#aaa8a0'); jaune = paint('#f2b21a', 0.4, coat=0.4, bev=0.015); gris_h = bardage('#8f969c', 0.25); blanc = paint('#eceae4', 0.4, bev=0.012)
    toit = toit_bac('#7e858c'); acier = paint('#8c949c', 0.5, metal=0.8, bev=0.01); noir = paint('#25282d', 0.6, bev=0.01); vit = verre('#14212c'); gazon = pelouse()
    xq = 30.5; zq = -0.55            # quai : au-delà de xq, l'eau (niveau zq)
    # sol béton jusqu'au quai ; bassin d'eau devant (côté +X)
    B.box(beton, 0.0, xq, 0.0, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -1.9, -0.15)
    B.box(eau(), xq - 0.3, LX, 0.0, LY, -2.6, zq)
    for yy in (3.0, 9.0, 15.0, 21.0): L.bollard(B, xq - 0.5, yy, 0.0, 0.5, '#2a2d31')
    for i in range(4): B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.46, xq - 0.38, 1.5 + i * 6.0, 2.0 + i * 6.0, -1.1, -0.2)   # défenses
    B.box(gazon, 0.0, 1.4, 0.0, 12.0, 0.0, 0.12); haie(B, 0.4, 0.4, 0.4, 12.0, 0.9, 0.7, 0.12)
    L.arbre(B, 1.0, 3.0, 5.0, 1.7, 0.12, graine=2); L.arbre(B, 1.0, 8.5, 4.6, 1.5, 0.12, graine=3)
    # --- grand hall (coupe) : pignon gauche x=0.5, long pan arrière y=LY-0.5 ; portiques visibles, couverture arrière seulement ---
    hx0, hx1, hy0, hy1, he, hr = 0.5, 21.0, 12.6, 23.6, 6.8, 9.2
    pv = paint('#8a9097', 0.5, metal=0.6, bev=0.015); hall_int = paint('#b7bcc1', 0.7, bev=0.01)
    B.box(concrete('#a8abaf', joints=2.5), hx0, hx1, hy0, hy1, 0.0, 0.14)
    B.box(gris_h, hx0 - 0.25, hx0, hy0, hy1 + 0.25, 0.0, he); B.box(gris_h, hx0 - 0.25, hx1, hy1, hy1 + 0.25, 0.0, he)
    B.prism_yz(gris_h, [(hy0, he), (hy1 + 0.25, he), ((hy0 + hy1) / 2 + 0.5, hr)], hx0 - 0.25, hx0)       # pignon
    B.box(paint('#6e7379', 0.5, bev=0.01), hx0 - 0.26, hx0 + 0.01, hy0 + 0.3, hy1 - 0.3, 0.0, 0.5) if False else None
    for yy in (hy0 + 2.5, hy0 + 6.0): fenetre_h(B, hx0 - 0.12, yy, yy + 2.0, 3.6, 5.0, 'y', vit, pv, 0.2)
    B.box(paint('#d9dde2', 0.5, bev=0.01), hx0 - 0.28, hx0 + 0.02, hy0 + 1.0, hy0 + 4.8, 0.0, 4.2)      # porte sectionnelle
    for z in (0.8, 1.6, 2.4, 3.2): B.box(paint('#b0b5ba', 0.4, bev=0), hx0 - 0.29, hx0 + 0.03, hy0 + 1.0, hy0 + 4.8, z, z + 0.03)
    for i, xx in enumerate((0.8, 5.9, 11.0, 16.1, 20.8)):    # portiques
        for yy in (hy0, hy1): B.box(pv, xx - 0.14, xx + 0.14, yy - 0.14, yy + 0.14, 0.0, he)
        ym = (hy0 + hy1) / 2 + 0.5
        B.tube(pv, [(xx, hy0, he), (xx, ym, hr)], 0.12, seg=4); B.tube(pv, [(xx, hy1, he), (xx, ym, hr)], 0.12, seg=4)
        B.tube(pv, [(xx, hy0 + 2.5, he - 0.6), (xx, hy0 + 2.5, he - 0.6 + 0.01)], 0.01, seg=3) if False else None
    B.tube(pv, [(hx0, (hy0 + hy1) / 2 + 0.5, hr), (hx1, (hy0 + hy1) / 2 + 0.5, hr)], 0.1, seg=4)               # faîtage
    for yy in (hy0 + 0.1, hy1): B.tube(pv, [(hx0, yy, he), (hx1, yy, he)], 0.1, seg=4)
    # couverture : demi-pan arrière (y > faîtage) en bac acier ; pan avant : pannes seules
    ym = (hy0 + hy1) / 2 + 0.5
    B.quad(toit, (hx0 - 0.3, ym, hr + 0.06), (hx1 + 0.4, ym, hr + 0.06), (hx1 + 0.4, hy1 + 0.35, he + 0.06), (hx0 - 0.3, hy1 + 0.35, he + 0.06))
    for i in range(7): B.tube(pv, [(hx0, hy0 + 0.1 + (ym - hy0) * (1 - i / 6.0) * 0 + (ym - hy0 - 0.1) * i / 6.0, he + (hr - he) * i / 6.0 if False else he + (hr - he) * (i / 6.0)), (hx1, hy0 + 0.1 + (ym - hy0 - 0.1) * i / 6.0, he + (hr - he) * (i / 6.0))], 0.045, seg=4)
    # pont roulant jaune dans le hall
    pont_roulant(B, 10.2, hy0 - 0.3, hy1 + 0.1, 7.2)
    B.cyl(acier, (10.2, 16.0, 7.0), (10.2, 16.0, 5.0), 0.03, 0.03, 4); B.cyl(acier, (10.9, 16.0, 7.0), (10.9, 16.0, 5.0), 0.03, 0.03, 4)
    # coque en construction sur tins
    hx = 3.0; hy = 18.2
    with B.at(hx, hy, 0.14):
        coque_chantier(B, L=14.0, Bm=4.8, H=2.6, z0=0.5, plaque_u=0.5)
    B.box(paint('#8c949c', 0.5, metal=0.8, bev=0.01), 9.8 - 1.4, 9.8 + 1.4, 15.7, 17.4, 5.2, 5.28) if False else None
    # tôle suspendue au pont roulant
    B.box(paint('#8c949c', 0.5, metal=0.9, bev=0.01), 9.7, 11.5, 15.3, 16.7, 4.7, 4.82)
    for (a, b) in ((9.8, 15.4), (11.4, 15.4), (9.8, 16.6), (11.4, 16.6)): B.tube(noir, [(10.55, 16.0, 6.7), (a, b, 4.82)], 0.012, seg=3)
    # postes de soudure, rouleaux de câble, bouteilles
    for i in range(2):
        B.cyl(paint('#2f78c4', 0.4, metal=0.5, bev=0), (2.4 + i * 0.35, 14.0, 0.14), (2.4 + i * 0.35, 14.0, 1.4), 0.1, 0.1, 8) if False else None
    B.box(paint('#d9dde2', 0.4, bev=0.01), 19.0, 20.2, 13.4, 14.4, 0.14, 1.3); B.box(paint('#f2b21a', 0.5, bev=0), 19.0, 20.2, 13.38, 13.42, 0.7, 1.2)      # poste à souder
    for i in range(3): B.cyl(paint(['#2f78c4', '#d6452f', '#d9dde2'][i], 0.4, metal=0.5, bev=0), (18.4 - i * 0.28, 14.1, 0.14), (18.4 - i * 0.28, 14.1, 1.5), 0.1, 0.1, 8)
    for z in range(5): B.box(paint('#8c949c', 0.5, metal=0.8, bev=0.01), 18.6, 20.6, 21.6, 23.0, 0.14 + z * 0.12, 0.26 + z * 0.12)      # pile de tôles
    B.box(paint('#d9dde2', 0.4, bev=0.01), 0.9, 2.1, 21.3, 22.9, 0.14, 1.6); B.box(paint('#2fa35a', 0.5, bev=0), 0.9, 2.1, 21.28, 21.32, 0.9, 1.4)   # armoire
    for k_ in range(3): B.cyl(paint('#e8561c', 0.5, bev=0), (2.6 + k_ * 0.6, 22.6, 0.14), (2.6 + k_ * 0.6, 22.6, 0.9), 0.22, 0.22, 10)               # fûts de peinture
    # --- cale de lancement (rampe + rails) et bateau sur chariot ---
    cy0, cy1 = 4.0, 10.6
    B.prism_xz(concrete('#a7aaac', joints=2.0, name='cale'), [(22.0, 0.012), (xq + 0.5, 0.012), (xq + 5.5, -2.3), (22.0, -0.3)], cy0, cy1)
    rail = paint('#6e7379', 0.4, metal=0.8, bev=0.01)
    for yy in (cy0 + 0.6, cy1 - 0.6): B.tube(rail, [(22.0, yy, 0.05), (xq - 0.4, yy, 0.05), (xq + 4.2, yy, -1.62)], 0.07, seg=4)
    for i in range(14):
        xx = 22.4 + i * 0.95; zz = 0.0 if xx < xq else -(xx - xq) * 0.45
        if xx < xq + 4.6: B.box(paint('#4a4f55', 0.7, bev=0), xx, xx + 0.22, cy0 + 0.35, cy1 - 0.35, zz - 0.01, zz + 0.06)
    L.voilier(B, 27.2, (cy0 + cy1) / 2, yaw=0.0, L=10.5, couleur='#e9ecef', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=0.12)
    # chariot (cradle) sous le voilier
    for xx in (24.2, 29.6): B.box(jaune, xx - 0.3, xx + 0.3, cy0 + 0.1, cy1 - 0.1, 0.16, 0.5); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy0 + 0.25, cy0 + 0.75, 0.05, 0.2); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy1 - 0.75, cy1 - 0.25, 0.05, 0.2)
    for xx in (23.8, 30.0):
        for sd in (cy0 + 0.6, cy1 - 0.6): B.tube(paint('#c88a1a', 0.5, bev=0), [(xx, sd, 0.5), (xx + (0.4 if xx < 27 else -0.4), (sd if sd > 7 else sd), 1.5)], 0.05, seg=4) if False else None
    for xx in (24.2, 27.0, 29.8):   # béquilles d'étai
        for sd in (cy0 + 0.35, cy1 - 0.35): B.tube(paint('#c88a1a', 0.5, bev=0), [(xx, sd, 0.14), (xx, sd + (0.5 if sd < 7 else -0.5), 1.7)], 0.045, seg=4)
    # portique A jaune sur rails, derrière la cale
    portique_A(B, 25.6, 3.3, 11.3, h=6.6)
    for yy in (3.2, 11.6): B.box(rail, 14.5, 20.7, yy - 0.06, yy + 0.06, 0.0, 0.05) if False else None
    for xx in (17.6,): B.box(rail, xx - 3.5, xx + 3.5, 3.0, 3.04, 0.0, 0.06) if False else None
    # mât d'éclairage et grue-flèche
    L.lampadaire(B, 29.8, 1.6, 9.0, yaw=90) if False else None
    # conteneurs, portacabin, atelier
    conteneur(B, 33.5 - 3.0, 21.8, 0.0, yaw=0.0, col='#5b6b3a'); conteneur(B, 33.5 - 3.0, 21.8, 2.6, yaw=0.0, col='#6b6f3a')
    conteneur(B, 27.5, 18.4, 0.0, yaw=0.0, col='#4f5f33') if False else None
    portacabin(B, 22.8, 15.4, 29.6, 18.2, 0.0)
    B.box(paint('#6e7379', 0.5, bev=0.02), 22.5, 27.0, 14.2, 15.4, 2.5, 2.55) if False else None
    # chariot élévateur transportant des tins
    chariot_elevateur(B, 22.8, 12.8, yaw=-90.0)
    # embarcation de servitude à l'eau
    L.yacht(B, 36.0, 15.5, yaw=90.0, L=11.5, couleur='#f0f2f4', filet='#2b6cb0', z0=zq, wl=0.0)
    L.voilier(B, 37.2, 5.5, yaw=90.0, L=9.5, couleur='#e9e6dc', filet='#1f3c6e', z0=zq, voile=False)
    # --- humains ---
    hmx = 2.8
    echafaudage(B, 4.0, 12.0, 14.2, 3.4, (1.1, 2.2), 0.95, 2.0)
    h1 = inv.hum(B, 7.0, 14.85, 90, 'soude', 'soudeur : soude une membrure du bordé (échafaudage)', z0=1.14, haut='#c9c3b4', bas='#3a4256', casque='#2b6cb0', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h1['main_d'].x + 0.1, h1['main_d'].y + 0.2, h1['main_d'].z), 16, 1)
    h2 = inv.hum(B, 14.0, 14.9, 90, 'travail', 'meuleur : ponce un cordon de soudure', haut='#d65a2a', bas='#2a2f3a', casque='#f2f2ee', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h2['main_d'].x + 0.1, h2['main_d'].y + 0.25, h2['main_d'].z), 12, 2, 0.35)
    inv.hum(B, 9.2, 13.6, 90, 'pointe', 'chef d\'équipe : guide la grue (tôle suspendue)', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 14.9, 19.4, -90, 'tient', 'ouvrier : pose un câble de soudage près de la proue', haut='#4a6a8a', bas='#2d3646', casque='#f2f2ee', gilet='#e8641a')
    hp = inv.hum(B, 5.0, 22.2, 0, 'porte', 'manutentionnaire : porte une planche vers le hall', haut='#3b6f55', bas='#33384a', casque='#f2f2ee', gilet='#e8641a')
    B.box(decking('#c79a62', 'X', 0.25), hp['main_d'].x - 0.9, hp['main_d'].x + 0.9, hp['main_d'].y - 0.12, hp['main_d'].y + 0.12, hp['main_d'].z + 0.06, hp['main_d'].z + 0.11) if False else None
    inv.hum(B, 28.4, 8.0, 180, 'pointe', 'cale : manœuvre le treuil de lancement', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 25.6, 12.4, -90, 'marche', 'ouvrier : accompagne le chariot de lancement', haut='#4a6a8a', bas='#2d3646', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 14.6, 10.6, 90, 'marche', 'ouvrier : va vers le hall avec son sac à outils', haut='#d65a2a', bas='#2a2f3a', casque='#f2b21a')
    inv.hum(B, 21.0, 12.6, 180, 'tient', 'cariste : conduit le chariot élévateur (tins)', haut='#e0b84a', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a') if False else None
    inv.hum(B, 26.4, 19.9, 0, 'marche', 'chef de chantier : sort du bungalow avec des plans', haut='#2b6cb0', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 33.0, 3.4, 90, 'tient', 'matelot : tient une aussière sur le quai', haut='#2b6cb0', bas='#33384a', casquette='#2b6cb0', gilet='#e8641a') if False else None
    inv.veh('chariot élévateur', 22.8, 12.8, -90, 'transporte des tins vers le hall')
    inv.obj('hall en coupe, portiques acier, pont roulant jaune', 1); inv.obj('coque en construction sur tins', 1, 'bordé partiel + membrures'); inv.obj('cale + voilier sur chariot', 1); inv.obj('portique A jaune sur rails', 1)
    inv.obj('portacabin blanc/bleu, 2 conteneurs olive', 1); inv.obj('quai + 2 bateaux à l\'eau', 1)
    return dict(LX=LX, LY=LY, haut_max=10.3, bas=-2.7)


# ================================================================================================================================================================
#  4. PORT DE PLAISANCE
# ================================================================================================================================================================
def ponton(B, x0, x1, y0, y1, zt, e=0.38):
    """Ponton flottant : plancher bois + flotteurs gris + liston ; zt = dessus du plancher."""
    bois = decking('#b99a6a', 'X' if (x1 - x0) >= (y1 - y0) else 'Y', 0.09); flot = paint('#7a8088', 0.6, bev=0.02); lis = paint('#5a4a38', 0.7, bev=0.01)
    B.box(bois, x0, x1, y0, y1, zt - 0.06, zt); B.box(flot, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, zt - e, zt - 0.06)
    B.box(lis, x0, x1, y0, y0 + 0.07, zt - 0.1, zt + 0.04) if (x1 - x0) >= (y1 - y0) else B.box(lis, x0, x0 + 0.07, y0, y1, zt - 0.1, zt + 0.04)


def taquet(B, x, y, z, yaw=0.0):
    m = metal('#c4c8cc', 0.25)
    with B.at(x, y, z, yaw=yaw): B.box(m, -0.12, 0.12, -0.035, 0.035, 0.0, 0.05); B.box(m, -0.04, 0.04, -0.035, 0.035, 0.05, 0.09)


def borne_quai(B, x, y, z, col='#2b6cb0'):
    B.box(paint(col, 0.4, bev=0.015), x - 0.13, x + 0.13, y - 0.13, y + 0.13, z, z + 0.85); B.box(paint('#f2f2ee', 0.4, bev=0), x - 0.14, x + 0.14, y - 0.14, y + 0.14, z + 0.85, z + 0.92); B.box(glow('#ffe9a8', 2.0), x - 0.09, x + 0.09, y - 0.09, y + 0.09, z + 0.92, z + 0.97)


def pompe_marine(B, x, y, z, yaw=0.0):
    r = paint('#c9262a', 0.35, coat=0.5, bev=0.015); b = paint('#eceae4', 0.4, bev=0.01); n = paint('#202328', 0.6, bev=0.008)
    with B.at(x, y, z, yaw=yaw):
        B.box(r, -0.3, 0.3, -0.2, 0.2, 0.0, 1.35); B.box(b, -0.32, 0.32, -0.22, 0.22, 1.35, 1.65); B.box(glow('#ffd36a', 1.2), -0.15, 0.15, 0.2, 0.225, 1.0, 1.2); B.box(n, -0.2, 0.2, 0.2, 0.225, 0.45, 0.8)
        tuyau(B, [(0.0, 0.0, 1.0), (0.0, -0.3, 0.6)], 0.02) if False else None


def travelift(B, x, y0, y1, h=5.4, z0=0.0, larg=6.8, boat=None):
    """Portique mobile sur pneus (travelift) : 4 roues, 2 montants, poutres transversales, sangles. Axe de levage : le portique enjambe une bande de largeur `larg` selon X."""
    j = paint('#2b6cb0', 0.4, coat=0.4, bev=0.015); gris = paint('#cfd3d8', 0.4, metal=0.4, bev=0.012); noir = paint('#25282d', 0.7, bev=0.01)
    for sd in (-1, 1):
        xx = x + sd * larg / 2
        for yy in (y0, y1):
            B.box(j, xx - 0.22, xx + 0.22, yy - 0.22, yy + 0.22, z0 + 0.7, z0 + h)
            L.roue(B, xx + 0.0, yy - 0.0, z0 + 0.62, 0.62, 0.4) if False else None
            with B.at(xx, yy, z0, yaw=90): L.roue(B, 0.0, -0.3, 0.62, 0.62, 0.34); L.roue(B, 0.0, 0.3, 0.62, 0.62, 0.34)
        B.box(j, xx - 0.3, xx + 0.3, y0 - 0.3, y1 + 0.3, z0 + h, z0 + h + 0.5)
    for yy in (y0, y1): B.box(gris, x - larg / 2 - 0.3, x + larg / 2 + 0.3, yy - 0.18, yy + 0.18, z0 + h - 0.15, z0 + h + 0.35); B.box(noir, x - 0.5, x + 0.5, yy - 0.25, yy + 0.25, z0 + h - 0.7, z0 + h - 0.15)
    B.box(paint('#e8851f', 0.4, bev=0.01), x + larg / 2 - 0.5, x + larg / 2 + 0.5, y0 + 0.4, y0 + 1.8, z0 + h + 0.5, z0 + h + 1.4)    # cabine opérateur


def scene_marina(B, inv, graine=3):
    LX, LY = 40.0, 26.0
    rnd = random.Random(graine)
    xq = 11.5; zq = -0.75; zp = -0.4        # quai ; niveau d'eau ; dessus des pontons
    beton = concrete('#bdbab1', joints=3.0); beton_f = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    blanc = paint('#eceae4', 0.5, bev=0.012); bleu = paint('#2b6cb0', 0.4, bev=0.012); terre = toit_bac('#b4573a', 0.5, 0.5, 0.1, 'tuile'); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01); bois = decking('#b99a6a', 'X', 0.09)
    # --- terre-plein + eau ---
    B.box(beton, 0.0, xq, 0.0, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -2.0, -0.15)
    B.box(eau(), xq - 0.3, LX, 0.0, LY, -2.8, zq)
    B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.51, xq - 0.45, 0.0, LY, -0.6, -0.55) if False else None
    for yy in (2.0, 7.0, 12.0, 17.0, 22.0): L.bollard(B, xq - 0.55, yy, 0.0, 0.45, '#2a2d31')
    B.box(gazon, 0.0, 1.3, 0.0, 10.0, 0.0, 0.1); haie(B, 0.4, 0.4, 0.4, 10.0, 0.9, 0.7, 0.1)
    L.arbre(B, 0.9, 3.0, 5.0, 1.6, 0.1, graine=2); L.arbre(B, 0.9, 8.0, 4.6, 1.5, 0.1, graine=3)
    # --- capitainerie (coupe) ---
    cx0, cx1, cy0, cy1, ch = 0.8, 9.4, 17.4, 25.4, 3.5
    B.box(carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6), cx0, cx1, cy0, cy1, 0.0, 0.14)
    B.box(blanc, cx0 - 0.25, cx0, cy0, cy1 + 0.25, 0.0, ch); B.box(blanc, cx0 - 0.25, cx1, cy1, cy1 + 0.25, 0.0, ch)
    B.box(bleu, cx0 - 0.27, cx0 + 0.01, cy0, cy1 + 0.27, ch - 0.55, ch - 0.25); B.box(bleu, cx0 - 0.27, cx1, cy1 - 0.01, cy1 + 0.27, ch - 0.55, ch - 0.25)
    B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx0 + 0.04, cy0, cy1, 0.14, ch - 0.55); B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx1, cy1 - 0.04, cy1, 0.14, ch - 0.55)
    for a in (cy0 + 0.9, cy0 + 4.4): fenetre_h(B, cx0 - 0.12, a, a + 2.4, 1.0, 2.6, 'y', vit, gris, 0.2)
    fenetre_h(B, cy1 + 0.12, cx0 + 3.2, cx0 + 5.8, 1.0, 2.6, 'x', vit, gris, 0.2)
    B.box(paint('#6e7379', 0.5, bev=0.02), cx0 - 0.4, cx0 + 3.0, cy0 - 0.0, cy1 + 0.4, ch, ch + 0.3); B.box(blanc, cx0 - 0.4, cx0 + 3.0, cy0, cy1 + 0.4, ch + 0.3, ch + 0.45)
    # tour de contrôle vitrée au coin du fond
    tx0, tx1, ty0, ty1, tz0, tz1 = 0.8, 4.4, 21.6, 25.4, 3.6, 6.4
    B.box(blanc, tx0 - 0.25, tx1, ty0, ty1 + 0.25, ch, tz0 + 0.1) if False else None
    B.box(carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6), tx0, tx1, ty0, ty1, ch, ch + 0.14)
    B.box(blanc, tx0 - 0.25, tx0, ty0, ty1 + 0.25, ch + 0.14, tz1); B.box(blanc, tx0 - 0.25, tx1, ty1, ty1 + 0.25, ch + 0.14, tz1)
    for yy in (ty0 + 0.5,): fenetre_h(B, tx0 - 0.12, yy, yy + 2.8, ch + 0.8, tz1 - 0.3, 'y', vit, gris, 0.2)
    fenetre_h(B, ty1 + 0.12, tx0 + 0.5, tx1 - 0.5, ch + 0.8, tz1 - 0.3, 'x', vit, gris, 0.2)
    B.box(bleu, tx0 - 0.4, tx1 + 0.4, ty0 - 0.0, ty1 + 0.4, tz1, tz1 + 0.35); B.box(blanc, tx0 - 0.4, tx1 + 0.4, ty0, ty1 + 0.4, tz1 + 0.35, tz1 + 0.5)
    B.cyl(inox, (1.4, 24.8, tz1 + 0.5), (1.4, 24.8, tz1 + 3.8), 0.04, 0.03, 6); B.box(paint('#d6452f', 0.8, bev=0), 1.4, 1.42, 24.8 - 0.0, 24.8 + 0.5, tz1 + 3.0, tz1 + 3.5) if False else None
    B.box(paint('#d6452f', 0.8, bev=0), 1.42, 2.6, 24.78, 24.82, tz1 + 3.1, tz1 + 3.7); B.box(paint('#f2f2ee', 0.8, bev=0), 1.42, 2.6, 24.78, 24.82, tz1 + 3.4, tz1 + 3.55)   # pavillon
    # mobilier de la capitainerie : comptoir, étagères, gilets, cartes, VHF
    B.box(paint('#d9d6cc', 0.5, bev=0.02), 3.2, 8.4, 21.0, 22.0, 0.14, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), 3.17, 8.43, 20.97, 22.03, 1.05, 1.1)
    B.box(noir, 4.2, 4.9, 21.2, 21.8, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), 4.22, 4.88, 21.18, 21.22, 1.18, 1.4)
    etagere(B, 1.0, 18.0, 1.5, 20.4, 0.14, 4, 2.0, prod=['#e8561c', '#f2f2ee', '#2b6cb0', '#f2c230'], graine=3)
    for i in range(5): B.box(paint('#e8561c', 0.8, bev=0.01), 1.55, 1.85, 18.0 + i * 0.5, 18.4 + i * 0.5, 1.3, 1.9) if False else None
    for i in range(4): B.cyl(paint(['#e8561c', '#f2f2ee', '#e8561c', '#2b6cb0'][i], 0.8, bev=0), (cx0 + 0.15, 25.0 - i * 0.55, 2.6), (cx0 + 0.15, 25.0 - i * 0.55, 3.0), 0.2, 0.2, 10) if False else None
    for i in range(6): B.cyl(paint(['#e8561c', '#f2f2ee'][i % 2], 0.8, bev=0), (cx0 + 0.1, cy0 + 1.2 + i * 0.5, 2.5), (cx0 + 0.1 + 0.2, cy0 + 1.2 + i * 0.5, 2.5), 0.2, 0.2, 10)     # bouées couronne
    B.box(paint('#f2f2ee', 0.6, bev=0), cx1 - 2.8, cx1 - 0.4, cy1 - 0.15, cy1 - 0.1, 1.5, 2.6); B.box(paint('#a9c8de', 0.6, bev=0), cx1 - 2.7, cx1 - 0.5, cy1 - 0.17, cy1 - 0.15, 1.6, 2.5)   # carte du port (sans texte)
    L.banc(B, 6.0, 18.4, yaw=0.0, z0=0.14, L=1.5); L.poubelle(B, 9.0, 18.0, 0.14)
    # --- hangar à cales : coupe, charpente + couverture tuiles côté fond ---
    hx0, hx1, hy0, hy1, hh = 0.8, 7.2, 10.8, 16.4, 4.4
    B.box(concrete('#a8abaf', joints=2.5), hx0, hx1, hy0, hy1, 0.0, 0.12)
    mur_t = paint('#e4d6bd', 0.7, bev=0.01)
    B.box(mur_t, hx0 - 0.25, hx0, hy0, hy1, 0.0, hh); B.box(mur_t, hx0 - 0.25, hx1, hy1 - 0.0, hy1 + 0.25, 0.0, hh) if False else None
    B.box(terre, hx0 - 0.4, hx1 + 0.3, hy0 + 2.4, hy1 + 0.3, hh, hh + 0.22)
    B.box(paint('#6e7379', 0.5, bev=0), hx0 - 0.4, hx1 + 0.3, hy0 + 2.4, hy0 + 2.5, hh - 0.2, hh) if False else None
    for xx in (hx0 + 0.2, 3.6, hx1 - 0.1):
        for yy in (hy0, hy1 - 0.1): B.box(paint('#8b6b47', 0.8, bev=0.01), xx - 0.1, xx + 0.1, yy - 0.1, yy + 0.1, 0.0, hh)
    B.box(paint('#8b6b47', 0.8, bev=0.01), hx0, hx1, hy1 - 0.2, hy1, hh - 0.25, hh); B.box(paint('#8b6b47', 0.8, bev=0.01), hx0, hx1, hy0 - 0.1, hy0 + 0.1, hh - 0.25, hh)
    for xx in (hx0 + 0.2, 3.6, hx1 - 0.1): B.box(paint('#8b6b47', 0.8, bev=0.01), xx - 0.08, xx + 0.08, hy0, hy1, hh - 0.25, hh - 0.05)
    # coque en carénage sur berceau dans le hangar
    L.voilier(B, 4.0, 13.5, yaw=0.0, L=7.5, couleur='#e9ecef', filet='#2b6cb0', bache='#2b6cb0', cale=True, z0=0.12)
    inv.hum(B, 2.2, 12.0, 90, 'travail', 'carénage : ponce la coque au papier (anti-fouling)', haut='#c9c3b4', bas='#3a4256', gants='#8a5a2a', masque='#e8e8e8', manches='long') if False else None
    # --- travelift sur terre-plein avant, voilier en sangles ---
    L.voilier(B, 6.3, 5.0, yaw=90.0, L=9.0, couleur='#d9dde2', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=1.35)
    travelift(B, 6.3, 1.8, 8.4, h=5.2, larg=5.6)
    for yy in (3.5, 6.6): B.box(paint('#e8851f', 0.7, bev=0), 6.3 - 1.9, 6.3 + 1.9, yy - 0.12, yy + 0.12, 1.4 + 0.0, 1.45) if False else None
    for yy in (3.8, 6.3):   # sangles de levage
        for sd in (-1, 1): B.tube(paint('#e8851f', 0.8, bev=0), [(6.3 + sd * 0.45, yy, 4.0), (6.3 + sd * 1.75, yy, 3.1), (6.3 + sd * 1.3, yy, 1.6)], 0.045, seg=4) if False else None
        B.tube(paint('#e8851f', 0.8, bev=0), [(6.3 - 0.3, yy, 4.6), (6.3 - 1.55, yy, 2.5), (6.3 - 1.4, yy, 1.55)], 0.05, seg=4); B.tube(paint('#e8851f', 0.8, bev=0), [(6.3 + 0.3, yy, 4.6), (6.3 + 1.55, yy, 2.5), (6.3 + 1.4, yy, 1.55)], 0.05, seg=4)
    # --- pontons : passerelle, ponton principal, doigts ---
    py0, py1 = 15.0, 16.5
    ponton(B, xq, LX - 1.0, py0, py1, zp)
    B.prism_xz(bois, [(xq - 0.1, 0.0), (xq + 3.2, zp), (xq + 3.2, zp - 0.1), (xq - 0.1, -0.1)], py0 + 0.1, py1 - 0.1) if False else None
    for sd, (ya, yb) in enumerate(((15.1, 16.4),)): pass
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.3, zp), (xq + 3.3, zp - 0.07), (xq - 0.2, -0.02)], py0 + 0.1, py1 - 0.1)       # passerelle articulée
    B.box(paint('#2b6cb0', 0.5, bev=0), xq + 3.3, xq + 3.4, py0, py1, zp, zp + 0.4) if False else None
    fx = [15.2 + 4.5 * i for i in range(6)]
    for xx in fx:
        ponton(B, xx - 0.28, xx + 0.28, py1, py1 + 7.6, zp, 0.34); ponton(B, xx - 0.28, xx + 0.28, py0 - 7.6, py0, zp, 0.34)
        taquet(B, xx, py1 + 3.0, zp, 90); taquet(B, xx, py0 - 3.0, zp, 90)
    for xx in (13.0 + 4.5 * 1, 13.0 + 4.5 * 4): borne_quai(B, xx + 2.2, py1 - 0.1, zp)
    for xx in range(14, 37, 3): taquet(B, xx, py0 + 0.2, zp, 0); taquet(B, xx + 1.5, py1 - 0.2, zp, 0)
    # --- ponton de ravitaillement + yacht à la pompe ---
    ponton(B, xq, 28.0, 5.0, 6.4, zp)
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.0, zp), (xq + 3.0, zp - 0.07), (xq - 0.2, -0.02)], 5.1, 6.3)
    pompe_marine(B, 16.2, 5.9, zp, yaw=0.0); pompe_marine(B, 17.4, 5.9, zp, yaw=0.0)
    inv.obj('ponton de ravitaillement + 2 pompes rouges', 1)
    L.yacht(B, 23.0, 2.55, yaw=0.0, L=12.0, couleur='#f6f7fa', filet='#1c2a4a', z0=zq)
    # --- bateaux dans les anneaux (alternance voiliers / yachts), deux côtés du ponton principal ---
    cfg_front = [('v', 8.8, '#f2f2ee', '#1f3c6e'), None, ('y', 9.0, '#e9e6dc', '#2a2f3a'), ('v', 8.4, '#f2f2ee', '#2d6a4f'), None, None]
    cfg_back = [('v', 9.2, '#f2f2ee', '#1c2a4a'), ('v', 10.0, '#e9e6dc', '#8a2b2b'), None, ('y', 9.4, '#f6f7fa', '#2b6cb0'), ('v', 8.6, '#f2f2ee', '#1f3c6e'), None]
    for i, cfg in enumerate(cfg_front[:5]):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.25 - 0.0; yc = py0 - 0.4 - Lb / 2 - 0.0
        # amarré par l'arrière au ponton : poupe vers +Y (yaw = -90 : proue vers -Y), centre décalé
        (L.voilier if k == 'v' else L.yacht)(B, xc, py0 - 0.5 - Lb / 2 + 0.2, yaw=-90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py0 - 0.5 - Lb / 2, -90, 'amarré au ponton principal (côté eau libre)')
    for i, cfg in enumerate(cfg_back[:5]):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.25
        (L.voilier if k == 'v' else L.yacht)(B, xc, py1 + 0.5 + Lb / 2 - 0.2, yaw=90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py1 + 0.5 + Lb / 2, 90, 'amarré au ponton principal (côté +Y)')
    # --- humains ---
    inv.hum(B, 6.0, 20.0, 90, 'travail', 'capitaine de port : renseigne un plaisancier au comptoir', haut='#2b3a5a', bas='#2a2f3a', casquette='#2b3a5a', manches='long')
    inv.hum(B, 6.0, 22.9, -90, 'tient', 'capitaine : fait face au plaisancier (VHF / registre)', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a') if False else None
    inv.hum(B, 3.0, 23.6, 0, 'tient', 'maître de port : veille depuis la tour (jumelles)', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a', z0=ch + 0.14)
    inv.hum(B, 6.0, 18.9, 90, 'tient', 'plaisancier : demande une place (au comptoir)', haut='#d65a2a', bas='#33384a', cheveux='#5a3a22', f=True, coiffure='long') if False else None
    inv.hum(B, 7.2, 19.4, -90, 'marche', 'plaisancier : arrive au comptoir', haut='#d65a2a', bas='#33384a', cheveux='#5a3a22', f=True, coiffure='long') if False else None
    inv.hum(B, 3.6, 12.2, 90, 'travail', 'ouvrier : ponce la coque (anti-fouling)', haut='#c9c3b4', bas='#3a4256', gants='#8a5a2a', masque='#e8e8e8', manches='long')
    inv.hum(B, 9.6, 4.4, 180, 'pointe', 'conducteur de travelift : guide la manœuvre (télécommande)', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 4.0, 1.6, 90, 'tient', 'ouvrier : lave la coque au jet haute pression', haut='#2b6cb0', bas='#2a2f3a', casque='#f2f2ee') if False else None
    inv.hum(B, 9.6, 8.6, -90, 'marche', 'chef de chantier : inspecte les sangles', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    h = inv.hum(B, 17.2, 4.7 + 0.0, 90, 'tient', 'pompiste de quai : fait le plein du yacht', haut='#c9262a', bas='#2a2f3a', casquette='#c9262a', z0=zp)
    pistolet(B, h['main_d'] + L.Vector((0, 0.1, 0)), (0, 1, -0.3))
    tuyau(B, [(16.2, 5.8, zp + 0.5), (16.4, 5.4, zp + 0.1), (16.9, 5.1, zp + 0.1), (17.3, 4.9, zp + 0.8), tuple(h['main_d'] + L.Vector((0, 0.05, 0)))], 0.028, '#d9a21b')
    inv.hum(B, 13.6, 15.75, 0, 'marche', 'plaisancier : rentre avec ses courses (sac)', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12', z0=zp, sac='#8a5a2a') if False else None
    inv.hum(B, 14.2, 15.75, 0, 'porte', 'plaisancier : monte son sac vers son bateau', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12', z0=zp)
    inv.hum(B, 19.0, 15.75, 180, 'marche', 'couple : promenade sur le ponton', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22', z0=zp)
    inv.hum(B, 17.7, 15.75, 0, 'tel', 'couple : lui téléphone en marchant', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10', z0=zp) if False else None
    inv.hum(B, 25.2, 15.75, 0, 'accroupi', 'équipier : tourne une aussière sur le taquet', haut='#2b6cb0', bas='#33384a', cheveux='#2a2d31', z0=zp)
    inv.hum(B, 33.8, 15.75, 180, 'tient', 'pêcheur : à la ligne au bout du ponton', haut='#6b7a3a', bas='#33384a', casquette='#2a2d31', z0=zp)
    inv.hum(B, fx[0] + 2.25, py0 - 5.5, 0, 'penche', 'skipper : rince le pont au jet', haut='#f2f2ee', bas='#2d3646', cheveux='#2a2d31', z0=zq + 0.9)
    inv.hum(B, fx[1] + 2.25, py1 + 3.4, 0, 'salue', 'propriétaire : salue depuis le cockpit', haut='#d65a2a', bas='#f2f2ee', cheveux='#5a3a22', f=True, coiffure='queue', z0=zq + 0.9)
    inv.hum(B, fx[2] + 0.0, py1 + 2.0, 90, 'marche', 'équipière : monte à bord par le doigt de ponton', haut='#3b6f55', bas='#33384a', cheveux='#2a1d12', z0=zp)
    inv.obj('capitainerie 2 niveaux (comptoir, tour vitrée, bouées)', 1); inv.obj('hangar à tuiles + voilier sur berceau', 1); inv.obj('travelift + voilier en sangles', 1)
    inv.obj('ponton principal + 6 doigts + passerelle', 1); inv.obj('7 bateaux amarrés + 1 au ravitaillement + 1 en levage + 1 en carénage (voiliers et yachts)', 10)
    return dict(LX=LX, LY=LY, haut_max=12.2, bas=-2.9)


# ================================================================================================================================================================
#  Registre des scènes, cadrage, rendu
# ================================================================================================================================================================
SCENES = {
    'station': dict(fn='scene_station', nom='station_service_int_v2', titre='Station-service'),
    'marina': dict(fn='scene_marina', nom='port_plaisance_int_v2', titre='Port de plaisance'),
    'chantier': dict(fn='scene_chantier', nom='chantier_naval_int_v2', titre='Chantier naval'),
    'bornes': dict(fn='scene_bornes', nom='station_recharge_int_v2', titre='Bornes de recharge'),
}


def construire(nom, graine=7):
    B = L.Builder(nom); inv = Inventaire(); info = globals()[SCENES[nom]['fn']](B, inv, graine); return B, inv, info


def rendre(nom, a):
    t0 = time.time(); res = (640, 400) if a.rapide else RES; ppc = PPC / 2 if a.rapide else PPC; samples = 12 if a.rapide else (a.echantillons or 40)
    V = L.Vue(res=res, ppc=ppc, cible=(0, 0, 0), samples=samples, threads=a.threads, graine=a.graine); V.lumiere()
    B, inv, info = construire(nom, a.graine); B.finish()
    LX, LY, HM = info['LX'], info['LY'], info['haut_max']
    zb = info.get('bas', -0.8)
    pts = [(0, 0, zb), (LX, 0, zb), (LX, LY, zb), (0, LY, zb), (0, LY, HM), (0, 0, HM), (LX, LY, HM)]
    box = V.centrer_sur(pts, decal=(0, 0))
    k = min(1.0, (res[0] - 36) / (box[2] - box[0]), (res[1] - 24) / (box[3] - box[1]))      # tient dans l'image (échelle commune <= PPC)
    if k < 1.0: V.ppc = ppc * k; V.placer(V.cible); box = V.centrer_sur(pts, decal=(0, 0)); box = V.centrer_sur(pts, decal=(0, 0))
    ppc = V.ppc; ok, mes = V.verifier()
    print('cadrage px', [round(v) for v in box], 'projection', 'OK' if ok else 'ECHEC', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in mes.items()})
    if a.verifier: return
    out = os.path.join(a.sortie, SCENES[nom]['nom'] + ('_rapide' if a.rapide else '') + '.png')
    V.rendre(out)
    meta = dict(scene=nom, res=list(res), ppc=ppc, projection=mes, temps_s=round(time.time() - t0, 1), humains=inv.h, vehicules=inv.v, objets=inv.o, boite_px=[round(v) for v in box])
    json.dump(meta, open(out[:-4] + '.json', 'w'), ensure_ascii=False, indent=1); print('->', out, '%.0f s' % (time.time() - t0))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--rapide', action='store_true'); ap.add_argument('--echantillons', type=int, default=0); ap.add_argument('--sortie', default=SORTIE)
    ap.add_argument('--threads', type=int, default=2); ap.add_argument('--graine', type=int, default=7); ap.add_argument('--verifier', action='store_true')
    a = ap.parse_args(sys.argv[1:])
    for n in (list(SCENES) if a.scene == 'tous' else [a.scene]): rendre(n, a)


if __name__ == '__main__':
    main()
