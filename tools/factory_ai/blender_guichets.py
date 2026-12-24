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
def fleche(B, x, y, yaw=0.0, Lg=2.4, w=0.9, col='#e6e4dc'):
    """Flèche peinte au sol (sens de circulation), sans texte."""
    m = paint(col, 0.7, bev=0, spec=0.2)
    with B.at(x, y, 0.0, yaw=yaw):
        B.prism_xy(m, [(-Lg / 2, -w * 0.17), (Lg * 0.08, -w * 0.17), (Lg * 0.08, -w / 2), (Lg / 2, 0), (Lg * 0.08, w / 2), (Lg * 0.08, w * 0.17), (-Lg / 2, w * 0.17)], 0.004, 0.011)


def route_front(B, LX, haut=0.0, ry=2.8, gaps=((13.6, 17.0), (29.0, 32.4))):
    """Voie publique le long du bord avant (y de 0 à ry) + bordure/haie avec deux ouvertures : entrée et sortie du site."""
    for x in range(0, int(LX) - 1, 3): L.trait(B, x + 0.4, ry / 2, x + 1.9, ry / 2, 0.12, '#e6e4dc', 0.004)
    L.trait(B, 0.0, 0.18, LX, 0.18, 0.1, '#e6e4dc', 0.004); L.trait(B, 0.0, ry - 0.18, LX, ry - 0.18, 0.1, '#e6e4dc', 0.004) if False else None
    segs = []; a = 0.3
    for (g0, g1) in gaps: segs.append((a, g0)); a = g1
    segs.append((a, LX - 0.3))
    for (s0, s1) in segs:
        if s1 <= s0 + 0.05: continue
        B.box(concrete('#cfccc3'), s0, s1, ry, ry + 0.3, 0.0, 0.13)
        haie(B, s0, ry + 0.15, s1, ry + 0.15, 0.7, 0.45, 0.13)


def scene_station(B, inv, graine=7):
    LX, LY = 33.0, 21.0
    rnd = random.Random(graine)
    bleu = paint('#1f5fbf', 0.35, coat=0.6, bev=0.015); jaune = paint('#f2b21a', 0.35, coat=0.5, bev=0.012); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01)
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse()
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX)
    # --- voitures sur la voie publique ---
    L.voiture(B, 22.0, 0.95, yaw=0.0, couleur='#d8dde2', kind='berline'); inv.veh('berline grise', 22.0, 0.95, 0, 'passe sur la route')
    L.voiture(B, 7.0, 1.95, yaw=180.0, couleur='#2e5a8a', kind='citadine'); inv.veh('citadine bleue', 7.0, 1.95, 180, 'passe sur la route (sens inverse)')
    fleche(B, 15.3, 4.4, 90.0); fleche(B, 30.7, 4.4, -90.0)
    # --- îlots et pompes ---
    ilot = concrete('#c9c6bc'); bord = paint('#f2b21a', 0.6, bev=0.01)
    iys = (6.6, 10.0)
    for iy in iys:
        B.box(ilot, 3.4, 11.4, iy - 0.6, iy + 0.6, 0.0, 0.16); B.box(bord, 3.4, 11.4, iy - 0.6, iy - 0.58, 0.0, 0.16)
        for ix in (5.6, 9.2): pompe(B, ix, iy, 0.0)
        for ix in (3.7, 11.1): L.bollard(B, ix, iy, 0.16)
    # --- auvent : cadre jaune bas (liseré), poteaux, poutres, éclairage ; pas de toit : on voit pompes et pompistes ---
    zc, cxa, cxb, cya, cyb = 5.2, 2.0, 13.2, 3.0, 13.2
    for cx in (2.4, 7.6, 12.8):
        for cy in (3.1, 12.95): B.box(blanc, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.0, zc)
    for cy in (cya, cyb):
        B.box(jaune, cxa, cxb, cy - 0.17, cy + 0.17, zc, zc + 0.5); B.box(blanc, cxa, cxb, cy - 0.18, cy + 0.18, zc + 0.5, zc + 0.58)
    for cx in (cxa, cxb):
        B.box(jaune, cx - 0.17, cx + 0.17, cya + 0.17, cyb - 0.17, zc, zc + 0.5); B.box(blanc, cx - 0.18, cx + 0.18, cya + 0.17, cyb - 0.17, zc + 0.5, zc + 0.58)
    for cx in (5.0, 8.2, 11.4): B.box(gris, cx - 0.12, cx + 0.12, cya + 0.17, cyb - 0.17, zc + 0.05, zc + 0.4)
    for lx in (5.6, 9.2):
        for ly in iys: B.box(glow('#fff6dc', 3.0), lx - 0.5, lx + 0.5, ly - 0.15, ly + 0.15, zc + 0.02, zc + 0.05)
    # --- boutique en coupe (fond droit) : réfrigérateurs, gondoles, caisse ---
    bx0, bx1, by0, by1, bh = 18.0, 31.4, 11.0, 20.6, 3.6
    sol_b = carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6); murb = paint('#eeece6', 0.55, bev=0.01); murb_in = paint('#d9d6cc', 0.6, bev=0.01)
    B.box(sol_b, bx0, bx1, by0, by1, 0.0, 0.16)
    B.box(murb, bx0 - 0.25, bx0, by0, by1, 0.0, bh); B.box(murb, bx0 - 0.25, bx1, by1, by1 + 0.25, 0.0, bh)
    B.box(bleu, bx0 - 0.27, bx0 + 0.01, by0, by1, bh - 0.55, bh - 0.3); B.box(bleu, bx0 - 0.27, bx1, by1 - 0.01, by1 + 0.27, bh - 0.55, bh - 0.3)
    B.box(murb_in, bx0, bx0 + 0.04, by0, by1, 0.16, bh); B.box(murb_in, bx0, bx1, by1 - 0.04, by1, 0.16, bh)
    fenetre_h(B, by1 + 0.12, bx0 + 1.0, bx0 + 4.0, 1.0, 2.6, 'x', vit, gris, 0.2)
    rt = paint('#c9cdd1', 0.5, bev=0.01); rg = paint('#6e7379', 0.5, bev=0.02)
    B.box(rg, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh, bh + 0.35); B.box(rg, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh, bh + 0.35)
    B.box(rt, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh + 0.35, bh + 0.5); B.box(rt, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh + 0.35, bh + 0.5)
    B.box(jaune, bx0 - 0.4, bx0 + 2.6, by0 - 0.04, by0 + 0.03, bh - 0.02, bh + 0.5)
    B.box(blanc, bx1 - 0.0, bx1 + 0.05, by0, by1 - 2.6, 0.16, 0.2) if False else None
    for i in range(5):    # réfrigérateurs vitrés le long du mur gauche
        yy = by0 + 1.0 + i * 1.7
        B.box(paint('#c9d0d6', 0.4, metal=0.5, bev=0.01), bx0 + 0.04, bx0 + 0.4, yy, yy + 1.55, 0.16, 2.2)
        for j in range(5): B.box(paint('#aeb4ba', 0.4, metal=0.6, bev=0), bx0 + 0.4, bx0 + 0.95, yy + 0.03, yy + 1.52, 0.34 + j * 0.34 - 0.03, 0.34 + j * 0.34)
        for yb_ in (yy, yy + 1.55 - 0.05): B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0), bx0 + 0.04, bx0 + 0.95, yb_, yb_ + 0.05, 0.16, 2.2)
        B.box(glow('#dff4ff', 2.2), bx0 + 0.04, bx0 + 0.95, yy + 0.05, yy + 1.5, 2.2, 2.28)           # bandeau lumineux : les produits restent visibles (chambre froide ouverte)
        B.box(paint('#6e7379', 0.5, bev=0.01), bx0 + 0.04, bx0 + 0.95, yy, yy + 1.55, 0.16, 0.32)
        for j in range(5):
            for q in range(5):
                c = rnd.choice(['#2f78c4', '#d6452f', '#3da35d', '#f2c230', '#f2f2ee', '#e9833a'])
                B.box(paint(c, 0.4, bev=0), bx0 + 0.45, bx0 + 0.85, yy + 0.08 + q * 0.29, yy + 0.08 + q * 0.29 + 0.16, 0.4 + j * 0.34, 0.4 + j * 0.34 + 0.24)
    etagere(B, bx0 + 3.6, 14.35, bx0 + 8.4, 14.85, 0.16, 4, 1.7, graine=3); etagere(B, bx0 + 3.6, 16.35, bx0 + 8.4, 16.85, 0.16, 4, 1.7, graine=4)
    cx0, cx1, cy0, cy1 = bx0 + 8.2, bx0 + 12.6, 18.6, 19.7      # comptoir de caisse
    B.box(paint('#e9e5da', 0.4, bev=0.02), cx0, cx1, cy0, cy1, 0.16, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), cx0 - 0.03, cx1 + 0.03, cy0 - 0.03, cy1 + 0.03, 1.05, 1.1)
    B.box(noir, cx0 + 0.6, cx0 + 1.1, cy0 + 0.3, cy0 + 0.7, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), cx0 + 0.62, cx0 + 1.08, cy0 + 0.26, cy0 + 0.3, 1.18, 1.4)
    B.box(paint('#b8bcc2', 0.3, metal=0.6, bev=0.01), cx1 - 1.0, cx1 - 0.3, cy0 + 0.4, cy0 + 0.9, 1.1, 1.55)
    B.box(paint('#c9a46a', 0.7, bev=0), bx0 + 12.4, bx0 + 13.2, by1 - 1.9, by1 - 0.5, 0.16, 0.95)
    for i in range(3): B.cyl(paint(['#d6452f', '#2f78c4', '#f2c230'][i], 0.5, bev=0), (bx0 + 12.6 + i * 0.0, by1 - 1.6 + i * 0.4, 0.95), (bx0 + 12.6, by1 - 1.6 + i * 0.4, 1.3), 0.11, 0.11, 8)
    B.box(paint('#2a2d31', 0.6, bev=0.01), bx0 + 0.9, bx0 + 3.0, by1 - 0.02 - 0.5, by1 - 0.02, 0.16, 0.9) if False else None
    # --- lave-auto à portique (fond gauche), car en lavage ---
    tx0, tx1, ty0, ty1, th = 1.0, 15.0, 15.0, 20.6, 3.9
    B.box(concrete('#9aa0a6', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.14)
    for i in range(12): B.box(paint('#4a4f55', 0.5, metal=0.6, bev=0), tx0 + 1.0 + i * 1.0, tx0 + 1.18 + i * 1.0, ty0 + 0.9, ty1 - 0.9, 0.14, 0.17)
    mw = paint('#f0f2f4', 0.45, bev=0.01)
    B.box(mw, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(bleu, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.75, th - 0.4)
    B.box(mw, tx0 - 0.25, tx0, ty0, ty1 + 0.25, 0.0, th)
    B.box(rg, tx0 - 0.4, tx1 + 0.4, ty1 - 2.6, ty1 + 0.4, th, th + 0.35); B.box(rt, tx0 - 0.4, tx1 + 0.4, ty1 - 2.6, ty1 + 0.4, th + 0.35, th + 0.5)
    for i in range(5): B.box(glow('#dff4ff', 2.0), tx0 + 1.5 + i * 2.6, tx0 + 2.5 + i * 2.6, ty1 - 0.1, ty1 - 0.02, 2.9, 3.0)
    gx = 7.6; pb = paint('#2b6cb0', 0.4, bev=0.015); pg = paint('#d8dde2', 0.45, bev=0.012)
    for yy in (ty0 + 0.4, ty1 - 0.4): B.box(pb, gx - 0.3, gx + 0.3, yy - 0.3, yy + 0.3, 0.0, 3.3); B.box(pg, gx - 0.32, gx + 0.32, yy - 0.32, yy + 0.32, 0.0, 0.3)
    B.box(pb, gx - 0.3, gx + 0.3, ty0 + 0.1, ty1 - 0.1, 3.3, 3.7); B.box(pg, gx - 0.32, gx + 0.32, ty0 + 0.1, ty1 - 0.1, 3.7, 3.8)
    brosse = paint('#2f8be0', 0.9, bev=0, spec=0.1); brosse2 = paint('#f2f2ee', 0.9, bev=0, spec=0.1)
    B.cyl(brosse, (gx + 0.55, ty0 + 0.8, 2.05), (gx + 0.55, ty1 - 0.8, 2.05), 0.28, 0.28, 14); B.cyl(brosse2, (gx + 0.55, ty0 + 0.8, 2.05), (gx + 0.55, ty1 - 0.8, 2.05), 0.2, 0.2, 14)
    for yy in (ty0 + 1.0, ty1 - 1.0): B.cyl(brosse, (gx - 0.1, yy, 0.3), (gx - 0.1, yy, 2.4), 0.3, 0.3, 14)
    ycar = (ty0 + ty1) / 2
    L.voiture(B, gx - 0.1, ycar, yaw=180.0, couleur='#2e5a8a', kind='berline'); inv.veh('berline bleue', gx, ycar, 180, 'en lavage sous le portique')
    for i in range(30): B.sph(paint('#f7fbff', 0.9, bev=0, spec=0.2), (gx - 2.0 + rnd.random() * 3.6, ycar + (rnd.random() - 0.5) * 1.7, 1.35 + rnd.random() * 0.5), 0.11 + rnd.random() * 0.14, seg=6, rings=3)
    B.box(paint('#2f3338', 0.6, bev=0.01), tx1 - 0.6, tx1 - 0.2, ty0 + 0.1, ty0 + 0.5, 0.14, 1.3); B.box(glow('#7fe0a0', 1.5), tx1 - 0.55, tx1 - 0.25, ty0 + 0.08, ty0 + 0.1, 0.9, 1.05)
    inv.hum(B, tx1 + 0.8, 16.2, 180, 'pointe', 'agent de piste : guide un client vers le portique de lavage', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casquette='#2b6cb0')
    # --- camion-citerne en dépotage (devant la boutique) ---
    ctx, cty = 22.6, 5.0
    L.camion_citerne(B, ctx, cty, yaw=180.0); inv.veh('camion-citerne', ctx, cty, 180, 'dépotage dans la cuve enterrée')
    B.box(paint('#6e7379', 0.5, metal=0.5, bev=0.02), 29.0, 30.6, 5.6, 7.0, 0.0, 0.03)
    B.cyl(paint('#b0231c', 0.4, bev=0), (29.8, 6.3, 0.03), (29.8, 6.3, 0.5), 0.28, 0.28, 10); B.cyl(paint('#2a2d31', 0.5, metal=0.6, bev=0), (29.8, 6.3, 0.5), (29.8, 6.3, 0.58), 0.3, 0.3, 10)
    tuyau(B, [(27.8, 4.5, 0.95), (28.5, 4.9, 0.2), (29.2, 5.6, 0.12), (29.7, 6.0, 0.3), (29.8, 6.3, 0.55)], 0.07, '#e0a21b', 8)
    for (cx_, cy_) in ((17.0, 7.4), (28.9, 3.6), (31.0, 7.4), (23.0, 9.6), (17.0, 3.6)): L.cone(B, cx_, cy_)
    inv.hum(B, 28.7, 4.6, 180, 'tient', 'chauffeur-livreur : ouvre la vanne et surveille la jauge', haut='#d65a2a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    # --- borne air + citadine garée, personne qui contrôle la pression ---
    L.voiture(B, 25.2, 9.4, yaw=0.0, couleur='#c9a227', kind='citadine'); inv.veh('citadine jaune', 25.2, 9.4, 0, 'garée à la borne d\'air')
    B.box(bleu, 27.55, 28.05, 7.0, 7.5, 0.0, 1.4); B.box(vit, 27.6, 28.0, 6.98, 7.0, 0.9, 1.3)
    h = inv.hum(B, 26.6, 7.4, 90, 'tient', 'automobiliste : debout, tient le flexible de la borne d\'air vers le pneu avant', haut='#7a6f9a', bas='#3a3f4a', cheveux='#2a2d31')
    tuyau(B, [(27.8, 7.05, 0.7), (27.5, 7.0, 0.2), (27.1, 7.2, 0.12), (26.9, 7.7, 0.5), tuple(h['main_d'] + L.Vector((0, 0.05, 0)))], 0.025)
    # --- entrée : citadine qui arrive ---
    L.voiture(B, 15.3, 5.6, yaw=90.0, couleur='#e9833a', kind='citadine'); inv.veh('citadine orange', 15.3, 5.6, 90, 'entre dans la station (entrée)')
    # --- véhicules aux pompes ---
    L.voiture(B, 7.4, 4.2, yaw=0.0, couleur='#b33a32', kind='citadine'); inv.veh('citadine rouge', 7.4, 4.2, 0, 'fait le plein (voie avant)')
    L.voiture(B, 9.6, 8.3, yaw=180.0, couleur='#ecedee', kind='suv'); inv.veh('SUV blanc', 9.6, 8.3, 180, 'à l\'arrêt : la conductrice est partie payer')
    L.voiture(B, 6.4, 11.7, yaw=0.0, couleur='#6b7076', kind='break'); inv.veh('break gris', 6.4, 11.7, 0, 'au plein (voie arrière)')
    # --- humains aux pompes ---
    hh = inv.hum(B, 6.3, 5.15, -88, 'tient', 'fait le plein de la citadine rouge (pistolet dans la trappe)', haut='#2f6f4f', bas='#2d3646', cheveux='#2a1d12')
    pistolet(B, hh['main_d'] + L.Vector((0, -0.1, 0.0)), (0, -1, -0.2)); tuyau(B, [(5.8, 6.4, 0.55), (6.0, 6.0, 0.25), (6.1, 5.6, 0.2), (6.2, 5.3, 0.6), tuple(hh['main_d'])], 0.028)
    inv.hum(B, 13.9, 8.4, 0, 'marche', 'conductrice : va payer à la boutique', haut='#c9c3b4', bas='#4a4f63', f=True, coiffure='long', cheveux='#4a2e1b')
    inv.hum(B, 9.35, 11.8, 180, 'penche', 'pompiste : lave le pare-brise à la raclette', haut='#d65a2a', bas='#2a2f3a', gilet='#e8641a', casquette='#2a2d31')
    L.cone(B, 10.2, 10.9)
    # --- boutique : caissier, clients, employé ---
    inv.hum(B, bx0 + 10.4, 20.2, -90, 'travail', 'caissier : scanne et encaisse', haut='#2b6cb0', bas='#2a2f3a', cheveux='#241a10', tablier='#eceae4')
    hc = inv.hum(B, bx0 + 10.4, 17.7, 90, 'tient', 'client : pose ses achats au comptoir', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22')
    inv.hum(B, bx0 + 1.9, 15.5, 180, 'tient', 'client : choisit une boisson au réfrigérateur', haut='#3b6f55', bas='#33384a')
    h3 = inv.hum(B, bx0 + 6.2, 15.6, 0, 'porte', 'employé : réapprovisionne un rayon (caisse)', haut='#2b6cb0', bas='#2a2f3a', cheveux='#241a10')
    caisse_carton(B, h3['main_d'].x, h3['main_d'].y, h3['main_d'].z - 0.12, 0.5, 0.36, 0.28)
    inv.hum(B, bx0 + 10.4, 16.5, -90, 'marche', 'client : attend son tour à la caisse', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12') if False else None
    # --- décor : pylône de prix, arbres, lampadaire ---
    B.box(paint('#3b4048', 0.4, metal=0.6, bev=0.01), 0.9 - 0.18, 0.9 + 0.18, 8.3 - 0.18, 8.3 + 0.18, 0.0, 8.2)
    B.box(jaune, 0.9 - 0.22, 0.9 + 0.22, 8.3 - 1.4, 8.3 + 1.4, 6.2, 8.6); B.box(bleu, 0.9 - 0.24, 0.9 + 0.24, 8.3 - 1.4, 8.3 + 1.4, 8.35, 8.75); B.box(bleu, 0.9 - 0.24, 0.9 + 0.24, 8.3 - 1.4, 8.3 + 1.4, 6.1, 6.35)
    for k_ in range(3): B.box(blanc, 0.9 + 0.22, 0.9 + 0.245, 8.3 - 1.1 + k_ * 0.8, 8.3 - 0.45 + k_ * 0.8, 6.55, 8.0)
    L.arbre(B, 0.9, 4.0, 4.8, 1.3, 0.0, graine=2); L.arbre(B, 0.9, 12.5, 4.6, 1.25, 0.0, graine=3)
    L.lampadaire(B, 14.0, 3.7, 6.5, yaw=90); L.poubelle(B, 13.3, 10.5); L.poubelle(B, 17.3, 10.5)
    inv.obj('auvent jaune (cadre, poteaux, poutres)', 1, 'sans toit au-dessus des îlots : vue des pompes'); inv.obj('pompes bleues', 4); inv.obj('boutique en coupe (4 réfrigérateurs, gondoles, caisse)', 1); inv.obj('lave-auto à portique', 1); inv.obj('camion-citerne', 1); inv.obj('route publique + entrée/sortie fléchées', 1)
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
    LX, LY = 32.0, 21.0
    rnd = random.Random(graine)
    vert = paint('#2fa35a', 0.35, coat=0.6, bev=0.015); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012); noir = paint('#25282d', 0.6, bev=0.01)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3)
    pv = carrelage('#12353b', '#184650', '#b9c8c4', 0.95, 0.12, 'pv')          # cellules teal sombre, joints clairs ; liseré vert comme le toit de l'extérieur
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX, gaps=((2.2, 5.6), (27.6, 31.0)))
    L.voiture(B, 17.0, 0.95, yaw=0.0, couleur='#ecedee', kind='suv', ev=True); inv.veh('SUV blanc', 17.0, 0.95, 0, 'passe sur la route')
    fleche(B, 3.9, 4.4, 90.0); fleche(B, 29.3, 4.4, -90.0)
    B.box(gazon, 0.0, 1.2, 3.2, LY, 0.0, 0.16)
    L.arbre(B, 0.7, 7.5, 5.2, 1.3, 0.16, graine=2); L.arbre(B, 0.7, 17.0, 5.0, 1.3, 0.16, graine=3)
    ilot = concrete('#c9c6bc'); jaune = paint('#f2c21a', 0.6, bev=0.01)
    xs = [8.0 + i * 4.8 for i in range(5)]
    iy = 8.7
    B.box(ilot, 5.6, 29.6, iy - 0.7, iy + 0.7, 0.0, 0.16); B.box(jaune, 5.6, 29.6, iy - 0.7, iy - 0.68, 0.0, 0.16)
    for xb in xs: borne(B, xb, iy, 0.0)
    ec = paint('#2fa35a', 0.7, bev=0, spec=0.2)
    for i, xb in enumerate(xs):
        for (y0, y1) in ((4.0, 7.4), (10.0, 13.4)):
            L.trait(B, xb - 2.4, y0, xb - 2.4, y1, 0.1, '#e6e4dc')
            if i == len(xs) - 1: L.trait(B, xb + 2.4, y0, xb + 2.4, y1, 0.1, '#e6e4dc')
        yy = 5.0; B.prism_xy(ec, [(xb + 0.15, yy - 0.5), (xb - 0.35, yy + 0.05), (xb - 0.05, yy + 0.05), (xb - 0.2, yy + 0.55), (xb + 0.35, yy - 0.1), (xb + 0.05, yy - 0.1)], 0.004, 0.012)
    # ombrière PV sur l'îlot et la rangée arrière : poteaux entre les baies, longerons verts
    zc = 5.4; cy0, cy1 = 10.4, 15.6
    for cx in (5.6, 15.6, 25.6):
        for cy in (cy0, cy1): B.box(blanc, cx - 0.2, cx + 0.2, cy - 0.2, cy + 0.2, 0.0, zc)
    for cy in (cy0, cy1): B.box(vert, 5.0, 28.6, cy - 0.3, cy + 0.3, zc, zc + 0.35)
    for cx in (5.6, 15.6, 25.6): B.box(gris, cx - 0.2, cx + 0.2, cy0, cy1, zc + 0.02, zc + 0.3)
    ya, yb_ = 9.8, 16.4
    for i in range(5):
        xa = 5.0 + i * 4.8
        zf = lambda yy: zc + 0.35 + (yy - ya) * 0.05
        B.quad(pv, (xa, ya, zf(ya)), (xa + 4.6, ya, zf(ya)), (xa + 4.6, yb_, zf(yb_)), (xa, yb_, zf(yb_)))
        B.box(vert, xa - 0.04, xa + 4.64, ya - 0.05, ya, zf(ya) - 0.07, zf(ya) + 0.01); B.box(vert, xa - 0.04, xa + 4.64, yb_, yb_ + 0.05, zf(yb_) - 0.07, zf(yb_) + 0.01)
        B.box(blanc, xa + 4.6, xa + 4.68, ya, yb_, zf(ya) - 0.05, zf(yb_))
    # local technique en coupe (fond droit)
    tx0, tx1, ty0, ty1, th = 22.6, 31.4, 16.8, 20.6, 3.4
    tmur = paint('#c9ccd0', 0.55, bev=0.01)
    B.box(concrete('#a8abaf', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.16)
    B.box(tmur, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(tmur, tx1, tx1 + 0.25, ty0, ty1 + 0.25, 0.0, th); B.box(vert, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.5, th - 0.28)
    B.box(paint('#6e7379', 0.5, bev=0.02), tx0 - 0.3, tx1 + 0.4, ty1 - 1.8, ty1 + 0.4, th, th + 0.3); B.box(paint('#c9cdd1', 0.5, bev=0.01), tx0 - 0.3, tx1 + 0.4, ty1 - 1.8, ty1 + 0.4, th + 0.3, th + 0.45)
    B.box(paint('#4a4f55', 0.6, bev=0.01), tx1 - 0.01, tx1 + 0.27, ty0 + 0.8, ty0 + 2.2, 0.0, 2.4)
    B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0.015), tx0 + 0.6, tx0 + 2.4, ty1 - 1.5, ty1 - 0.4, 0.16, 1.8)
    for i in range(4): B.box(paint('#8a9097', 0.4, metal=0.6, bev=0), tx0 + 0.6 + i * 0.44, tx0 + 0.9 + i * 0.44, ty1 - 0.4, ty1 - 0.25, 0.4, 1.6)
    for i in range(3): B.cyl(paint('#f2f2ee', 0.3, bev=0), (tx0 + 0.9 + i * 0.55, ty1 - 0.95, 1.8), (tx0 + 0.9 + i * 0.55, ty1 - 0.95, 2.3), 0.12, 0.08, 8)
    for i in range(3):
        B.box(paint('#d8dde2', 0.4, metal=0.4, bev=0.01), tx0 + 3.0 + i * 1.0, tx0 + 3.9 + i * 1.0, ty1 - 0.9, ty1 - 0.3, 0.16, 2.1); B.box(paint('#2fa35a', 0.4, bev=0), tx0 + 3.02 + i * 1.0, tx0 + 3.88 + i * 1.0, ty1 - 0.92, ty1 - 0.9, 1.55, 1.75)
        B.box(glow('#6dffb0' if i != 1 else '#ffb23a', 1.5), tx0 + 3.2 + i * 1.0, tx0 + 3.3 + i * 1.0, ty1 - 0.93, ty1 - 0.9, 1.9, 2.0)
    B.box(paint('#e9ecef', 0.4, bev=0.015), tx0 + 0.6, tx0 + 3.6, ty0 + 0.3, ty0 + 1.2, 0.16, 1.9); B.box(vert, tx0 + 0.6, tx0 + 3.6, ty0 + 0.28, ty0 + 0.32, 0.9, 1.15)
    # abri d'attente (devant gauche) avec banc, corbeille ; personnes
    ax0, ax1, ay0, ay1 = 7.4 - 4.4, 7.4, 14.2 + 3.0, 14.2 + 3.0
    B.box(trottoir, 1.6, 6.2, 11.6, 15.4, 0.0, 0.18)
    for yy in (11.8, 15.2): B.box(gris, 2.1 - 0.07, 2.1 + 0.07, yy - 0.07, yy + 0.07, 0.18, 2.6); B.box(gris, 5.7 - 0.07, 5.7 + 0.07, yy - 0.07, yy + 0.07, 0.18, 2.6)
    B.box(paint('#6e7379', 0.5, bev=0.02), 1.9, 6.0, 11.6, 15.4, 2.6, 2.72); B.box(vit, 2.4, 5.6, 15.2 - 0.02, 15.2 + 0.02, 0.8, 2.6)
    L.banc(B, 3.9, 14.6, yaw=0.0, z0=0.18, L=1.8); L.poubelle(B, 6.0, 12.0, 0.18)
    L.lampadaire(B, 29.6, 3.6, 6.5, yaw=90)
    inv.obj('ombrière solaire PV (liseré vert)', 1, 'sur l\'îlot et la rangée arrière : bornes et voitures visibles'); inv.obj('bornes vertes à 2 prises', 5); inv.obj('local technique en coupe (transfo, armoires, batterie)', 1); inv.obj('abri d\'attente + banc', 1); inv.obj('route publique + entrée/sortie fléchées', 1)
    # véhicules
    def ev(x, y, yaw, col, kind, role, cab=None):
        L.voiture(B, x, y, yaw=yaw, couleur=col, kind=kind, ev=True); inv.veh(kind + ' ' + col, x, y, yaw, role)
        if cab:
            bx_, by_ = cab; s = 1 if y < iy else -1
            cable(B, [(bx_, iy - s * 0.2, 0.95), (bx_ + 0.2, iy - s * 0.9, 0.3), (bx_ + 0.3, (iy + y) / 2, 0.06), (x + 0.6, y + s * 0.95 * -1 * -1 if False else y + s * -0.0 + (0.95 if s > 0 else -0.95) * -1, 0.2), (x + 0.7, y + (0.95 if s < 0 else -0.95) * 1, 0.75)], 0.024) if False else None
    for (xb, y, yaw, col, kind, role) in ((xs[0], 5.5, 0.0, '#e8ecef', 'citadine', 'en charge'), (xs[1], 5.5, 0.0, '#2f4f6f', 'berline', 'en charge'), (xs[2], 5.5, 0.0, '#6b7076', 'suv', 'en charge'), (xs[4], 5.5, 0.0, '#3a6f8a', 'utilitaire', 'en charge'),
                                          (xs[0], 11.9, 180.0, '#4a4f55', 'suv', 'en charge'), (xs[2], 11.9, 180.0, '#b33a32', 'citadine', 'en charge'), (xs[3], 11.9, 180.0, '#d8cf9a', 'break', 'en charge')):
        L.voiture(B, xb, y, yaw=yaw, couleur=col, kind=kind, ev=True); inv.veh(kind + ' ' + col, xb, y, yaw, role)
        sdd = -1 if y < iy else 1                  # côté de l'îlot : la prise est sur le flanc tourné vers la borne
        yy1 = y + (0.9 if y < iy else -0.9)
        cable(B, [(xb, iy + sdd * 0.22, 0.95), (xb + 0.15, iy + sdd * 0.8, 0.25), (xb + 0.35, (iy + yy1) / 2, 0.06), (xb + 0.9, yy1 - sdd * -0.0, 0.12), (xb + 1.0, yy1, 0.75)], 0.024)
    L.voiture(B, 4.0, 6.2, yaw=90.0, couleur='#e9833a', kind='citadine', ev=True); inv.veh('citadine orange', 4.0, 6.2, 90, 'entre sur le site (entrée)')
    # humains : 9, tous hors des zones masquées
    hc = inv.hum(B, xs[0] + 0.0, 7.55, -90, 'tient', 'branche son câble sur la citadine blanche', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    inv.hum(B, xs[2] - 1.0, 7.5, -90, 'tel', 'attend près de son SUV, au téléphone', haut='#d65a2a', bas='#33384a', f=True, coiffure='long', cheveux='#2a1d12')
    inv.hum(B, xs[2] + 0.4, 10.0, 90, 'tient', 'débranche la citadine rouge', haut='#7a6f9a', bas='#3a3f4a', f=True, coiffure='queue', cheveux='#5a3a22')
    inv.hum(B, xs[3] + 1.6, 9.9, 0, 'marche', 'rejoint son break, gobelet à la main', haut='#e0b84a', bas='#33384a', cheveux='#2a2d31')
    inv.hum(B, xs[4] - 0.9, 7.55, -90, 'tient', 'charge l\'utilitaire (pistolet dans la prise)', haut='#2b6cb0', bas='#33384a', cheveux='#2a1d12')
    inv.hum(B, 3.6, 13.2, 0, 'tel', 'attend sous l\'abri, regarde son téléphone', haut='#3b6f55', bas='#33384a', f=True, coiffure='long', cheveux='#241a10')
    inv.hum(B, 5.3, 13.4, 180, 'tient', 'attend sous l\'abri, un enfant à la main', haut='#8b3d3d', bas='#33384a', cheveux='#2a1d12')
    inv.hum(B, tx0 + 4.8, ty1 - 1.9, -90, 'travail', 'technicien : contrôle une armoire électrique', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, tx0 + 1.5, ty1 - 2.9, 90, 'tient', 'technicien : relève les compteurs du transformateur', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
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


def barriere(B, x, y, yaw=0.0):
    """Barrière levante (relevée) : coffre + lisse rouge et blanche dressée."""
    with B.at(x, y, 0.0, yaw=yaw):
        B.box(paint('#d6dade', 0.4, bev=0.01), -0.25, 0.25, -0.2, 0.2, 0.0, 1.1); B.box(glow('#ff3a2a', 2.0), -0.1, 0.1, -0.205, -0.2, 0.85, 0.95)
        for i in range(5): B.box(paint('#d6452f' if i % 2 == 0 else '#f2f2ee', 0.6, bev=0), -0.05, 0.05, -0.05, 0.05, 1.1 + i * 0.5, 1.6 + i * 0.5)


def coque_chantier(B, L=15.0, Bm=5.0, H=2.9, z0=0.6, plaque_u=0.55):
    """Coque acier en construction le long de X (proue vers +X), centrée en y = 0 : bordé du fond sur toute la longueur (virures en deux tons, joints soudés tous les 2,5 m),
    bordé des hauts seulement à l'avant ; à l'arrière membrures, lisses, barrots de pont et deux cloisons transversales apparents. Sur tins et accores en bois."""
    p1 = paint('#cc674d', 0.7, bev=0, spec=0.25); p2 = paint('#9c412c', 0.7, bev=0, spec=0.25); seam = paint('#3a2a24', 0.8, bev=0); fer = paint('#cfd3d8', 0.45, metal=0.55, bev=0); cl = paint('#8d949b', 0.6, metal=0.4, bev=0)
    def b_of(u): return (Bm / 2) * (0.80 + 0.20 * (1 - (1 - min(u, 0.45) / 0.45) ** 2)) * max(0.0, 1 - max(0.0, (u - 0.45) / 0.55) ** 2.1) ** 0.9
    def zd_of(u): return H * (1 + 0.26 * u ** 2.2)
    def zk_of(u): return H * 0.05 * (1 - u) + H * 0.28 * (u ** 3)
    def pt(u, t, sd):
        x = u * L; b = max(b_of(u), 0.003); zd = zd_of(u); zk = zk_of(u); yy = b * (1 - (1 - t) ** 2.0) ** 0.62; return (x, sd * yy, z0 + zk + (zd - zk) * t)
    n = 30; bands = [0.0, 0.17, 0.34, 0.5, 0.66, 0.83, 1.0]
    for sd in (-1, 1):
        for j in range(6):
            u0 = 0.0 if j < 3 else plaque_u
            rows = [[pt(i / n, bands[j], sd), pt(i / n, bands[j + 1], sd)] for i in range(int(u0 * n), n + 1)]
            B.loft(p1 if (j % 2 == 0) else p2, rows, smooth=False, caps=False, closed=False)
            for k in range(1, int(L / 2.5) + 1):       # joints de tôles
                u = k * 2.5 / L
                if u >= u0 and u < 1: B.tube(seam, [pt(u, bands[j], sd), pt(u, bands[j + 1], sd)], 0.018, seg=3)
    # membrures, lisses, barrots, cloisons dans la zone ouverte (hauts, arrière)
    for i in range(1, int(plaque_u * n) + 1):
        if i % 2: continue
        u = i / n; B.tube(fer, [pt(u, t, -1) for t in (0.5, 0.62, 0.74, 0.87, 1.0)], 0.04, seg=4); B.tube(fer, [pt(u, t, 1) for t in (0.5, 0.62, 0.74, 0.87, 1.0)], 0.04, seg=4)
        if i % 4 == 0: B.tube(fer, [pt(u, 1.0, -1), pt(u, 1.0, 1)], 0.05, seg=4)       # barrot de pont
    for t in (0.6, 0.8, 1.0):
        for sd in (-1, 1): B.tube(fer, [pt(i / n, t, sd) for i in range(1, int(plaque_u * n) + 1)], 0.032, seg=4)
    for ub in (0.18, 0.38):
        u = ub; poly = [pt(u, t, -1) for t in (0.5, 0.62, 0.74, 0.87, 1.0)] + [pt(u, t, 1) for t in (1.0, 0.87, 0.74, 0.62, 0.5)]
        B.ngon(cl, poly)
        for ptt in poly[:5]: pass
    B.tube(fer, [pt(i / n, 0.0, 1) for i in range(0, n + 1)], 0.09, seg=6)
    for sd in (-1, 1): B.tube(p1, [pt(i / n, 1.0, sd) for i in range(int(plaque_u * n), n + 1)], 0.05, seg=4)
    # tins (quilles) et accores en bois
    bois = decking('#8a6a45', 'X', 0.2)
    for xx in (1.2, 4.2, 7.2, 10.2, 13.0):
        u = xx / L; zk = zk_of(u) + z0; b = b_of(u)
        if zk > 0.35: B.box(bois, xx - 0.28, xx + 0.28, -0.7, 0.7, 0.0, zk - 0.02)
        B.box(bois, xx - 0.35, xx + 0.35, -b - 0.9, b + 0.9, 0.0, 0.14)
        for sd in (-1, 1): B.tube(bois, [(xx, sd * (b + 0.9), 0.14), (xx, sd * (b * 0.72), z0 + zk_of(u) + (zd_of(u) - zk_of(u)) * 0.45)], 0.07, seg=4)
    return zd_of, b_of


def scene_chantier(B, inv, graine=5):
    LX, LY = 36.0, 21.4
    rnd = random.Random(graine)
    beton = concrete('#b8b6ae', joints=4.0); beton_f = concrete('#aaa8a0'); jaune = paint('#f2b21a', 0.4, coat=0.4, bev=0.015); gris_h = bardage('#8f969c', 0.25); blanc = paint('#eceae4', 0.4, bev=0.012)
    toit = toit_bac('#7e858c'); acier = paint('#8c949c', 0.5, metal=0.8, bev=0.01); noir = paint('#25282d', 0.6, bev=0.01); vit = verre('#14212c'); gazon = pelouse()
    xq = 30.0; zq = -0.55; ry = 2.8
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -1.9, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.6, zq)
    route_front(B, xq, ry=ry, gaps=((8.6, 12.6), (21.0, 29.9)))
    fleche(B, 9.6, 4.6, 90.0); fleche(B, 11.6, 4.6, -90.0)
    for xx in (8.4, 12.8): B.box(paint('#f2b21a', 0.5, bev=0), xx - 0.12, xx + 0.12, 3.3, 3.55, 0.0, 1.3)
    barriere(B, 8.0, 3.4, 0.0)
    for yy in (4.0, 9.0, 14.0, 19.0): L.bollard(B, xq - 0.5, yy, 0.0, 0.5, '#2a2d31')
    for i in range(4): B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.08, xq - 0.0, 2.0 + i * 5.2, 2.5 + i * 5.2, -1.1, -0.2) if False else None
    B.box(gazon, 0.0, 1.2, ry + 0.4, 9.4, 0.0, 0.12); L.arbre(B, 0.8, 5.2, 5.0, 1.4, 0.12, graine=2)
    # --- grand hall en coupe : pignon gauche x=0.5, long pan arrière y=hy1 ---
    hx0, hx1, hy0, hy1, he, hr = 0.5, 20.5, 10.0, 20.4, 6.6, 8.8
    pv = paint('#8a9097', 0.5, metal=0.6, bev=0.015); ym = (hy0 + hy1) / 2
    B.box(concrete('#a8abaf', joints=2.5), hx0, hx1, hy0, hy1, 0.0, 0.14)
    B.box(gris_h, hx0 - 0.25, hx0, hy0, hy1 + 0.25, 0.0, he); B.box(gris_h, hx0 - 0.25, hx1, hy1, hy1 + 0.25, 0.0, he)
    B.prism_yz(gris_h, [(hy0, he), (hy1 + 0.25, he), (ym, hr)], hx0 - 0.25, hx0)
    for yy in (hy0 + 2.2, hy0 + 5.2): fenetre_h(B, hx0 - 0.12, yy, yy + 2.0, 3.6, 5.0, 'y', vit, pv, 0.2)
    B.box(paint('#d9dde2', 0.5, bev=0.01), hx0 - 0.28, hx0 + 0.02, hy0 + 0.8, hy0 + 4.2, 0.0, 4.2)
    for z in (0.8, 1.6, 2.4, 3.2): B.box(paint('#b0b5ba', 0.4, bev=0), hx0 - 0.29, hx0 + 0.03, hy0 + 0.8, hy0 + 4.2, z, z + 0.03)
    for xx in (0.8, 5.8, 10.8, 15.8, 20.2):    # portiques : poteaux arrière ; à l'avant seulement aux deux pignons (le hull reste dégagé)
        B.box(pv, xx - 0.14, xx + 0.14, hy1 - 0.14, hy1 + 0.14, 0.0, he)
        if xx in (0.8, 20.2): B.box(pv, xx - 0.14, xx + 0.14, hy0 - 0.14, hy0 + 0.14, 0.0, he)
        B.tube(pv, [(xx, hy0, he), (xx, ym, hr)], 0.12, seg=4); B.tube(pv, [(xx, hy1, he), (xx, ym, hr)], 0.12, seg=4)
        if xx not in (0.8, 20.2): B.tube(pv, [(xx, hy0, he), (xx, hy0 + 1.4, he - 1.4)], 0.07, seg=4)
    for xx in (0.8, 20.2): B.tube(pv, [(xx, hy0, 3.2), (xx, hy0 + 1.4, he)], 0.06, seg=4)
    B.tube(pv, [(hx0, ym, hr), (hx1, ym, hr)], 0.1, seg=4)
    for yy in (hy0, hy1): B.tube(pv, [(hx0, yy, he), (hx1, yy, he)], 0.1, seg=4)
    B.quad(toit, (hx0 - 0.3, ym, hr + 0.06), (hx1 + 0.4, ym, hr + 0.06), (hx1 + 0.4, hy1 + 0.35, he + 0.06), (hx0 - 0.3, hy1 + 0.35, he + 0.06))
    # pont roulant : chemins de roulement sous la couverture, pont jaune, chariot, tôle suspendue
    zr = 5.5
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(paint('#6e7379', 0.5, metal=0.7, bev=0.01), hx0 + 0.3, hx1 - 0.3, yy - 0.12, yy + 0.12, zr - 0.25, zr)
    xb_ = 19.7
    B.box(jaune, xb_ - 0.25, xb_ + 0.25, hy0 + 0.1, hy1 - 0.3, zr, zr + 0.6)
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(jaune, xb_ - 0.5, xb_ + 0.5, yy - 0.3, yy + 0.3, zr - 0.2, zr + 0.7)
    B.box(paint('#3a3f48', 0.6, bev=0.01), xb_ - 0.45, xb_ + 0.45, 11.0, 11.9, zr - 0.5, zr)
    B.box(paint('#8c949c', 0.5, metal=0.9, bev=0.01), xb_ - 0.9, xb_ + 0.9, 10.7, 12.2, 3.5, 3.62)
    for (a, b) in ((xb_ - 0.8, 10.8), (xb_ + 0.8, 10.8), (xb_ - 0.8, 12.1), (xb_ + 0.8, 12.1)): B.tube(noir, [(xb_, 11.45, zr - 0.5), (a, b, 3.62)], 0.012, seg=3)
    B.tube(noir, [(xb_, 11.45, zr - 0.5), (xb_, 11.45, zr - 0.6)], 0.02, seg=3)
    # coque en construction (au milieu du hall) et échafaudage devant son flanc
    hx, hy = 2.8, 15.2
    with B.at(hx, hy, 0.14):
        coque_chantier(B, L=15.0, Bm=5.0, H=2.9, z0=0.6, plaque_u=0.55)
    echafaudage(B, 8.6, 12.8, 11.3, 2.4, (1.1,), 0.95, 2.1)
    # postes de soudure, bouteilles, tôles, armoire, fûts
    B.box(paint('#d9dde2', 0.4, bev=0.01), 3.2, 4.4, 10.9, 11.9, 0.14, 1.3); B.box(paint('#f2b21a', 0.5, bev=0), 3.2, 4.4, 10.88, 10.92, 0.7, 1.2)
    for i in range(3): B.cyl(paint(['#2f78c4', '#d6452f', '#d9dde2'][i], 0.4, metal=0.5, bev=0), (2.8 - i * 0.28, 11.2, 0.14), (2.8 - i * 0.28, 11.2, 1.5), 0.1, 0.1, 8)
    for z in range(5): B.box(paint('#8c949c', 0.5, metal=0.8, bev=0.01), 17.8, 19.8, 18.4, 19.8, 0.14 + z * 0.12, 0.26 + z * 0.12)
    B.box(paint('#d9dde2', 0.4, bev=0.01), 0.9, 2.1, 18.4, 20.0, 0.14, 1.6); B.box(paint('#2fa35a', 0.5, bev=0), 0.9, 2.1, 18.38, 18.42, 0.9, 1.4)
    for k_ in range(3): B.cyl(paint('#e8561c', 0.5, bev=0), (2.6 + k_ * 0.6, 19.6, 0.14), (2.6 + k_ * 0.6, 19.6, 0.9), 0.22, 0.22, 10)
    # --- cale de lancement ; voilier sur chariot ; portique A ---
    cy0, cy1 = 4.0, 10.6
    B.prism_xz(concrete('#a7aaac', joints=2.0, name='cale'), [(22.0, 0.012), (xq + 0.5, 0.012), (xq + 5.5, -2.3), (22.0, -0.3)], cy0, cy1)
    rail = paint('#6e7379', 0.4, metal=0.8, bev=0.01)
    for yy in (cy0 + 0.6, cy1 - 0.6): B.tube(rail, [(22.0, yy, 0.05), (xq - 0.4, yy, 0.05), (xq + 4.2, yy, -1.62)], 0.07, seg=4)
    for i in range(14):
        xx = 22.4 + i * 0.95; zz = 0.0 if xx < xq else -(xx - xq) * 0.45
        if xx < xq + 4.6: B.box(paint('#4a4f55', 0.7, bev=0), xx, xx + 0.22, cy0 + 0.35, cy1 - 0.35, zz - 0.01, zz + 0.06)
    L.voilier(B, 26.6, (cy0 + cy1) / 2, yaw=0.0, L=10.0, couleur='#e9ecef', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=0.12)
    for xx in (23.8, 29.0): B.box(jaune, xx - 0.3, xx + 0.3, cy0 + 0.1, cy1 - 0.1, 0.16, 0.5); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy0 + 0.25, cy0 + 0.75, 0.05, 0.2); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy1 - 0.75, cy1 - 0.25, 0.05, 0.2)
    for xx in (23.8, 26.4, 29.0):
        for sd in (cy0 + 0.35, cy1 - 0.35): B.tube(paint('#c88a1a', 0.5, bev=0), [(xx, sd, 0.14), (xx, sd + (0.5 if sd < 7 else -0.5), 1.7)], 0.045, seg=4)
    portique_A(B, 25.0, 3.4, 11.2, h=6.4)
    # --- bungalow, conteneurs, chariot élévateur avec cariste, bateaux à l'eau ---
    portacabin(B, 22.4, 13.8, 29.0, 16.6, 0.0)
    conteneur(B, 26.4, 19.5, 0.0, yaw=0.0, col='#5b6b3a'); conteneur(B, 26.4, 19.5, 2.6, yaw=0.0, col='#6b6f3a')
    def tins(Bb):
        for k in (0, 1): Bb.box(decking('#8a6a45', 'X', 0.2), 1.35 + 0.0, 1.95, -0.5 + k * 0.0 - 0.0, 0.5, 0.2 + k * 0.38, 0.54 + k * 0.38) if False else None
    chariot_elevateur(B, 9.0, 6.4, yaw=90.0)
    for k in (0, 1): B.box(decking('#8a6a45', 'X', 0.2), 9.0 - 0.7, 9.0 + 0.7, 6.4 + 1.1, 6.4 + 1.7, 0.2 + k * 0.4, 0.55 + k * 0.4)
    inv.veh('chariot élévateur', 9.0, 6.4, 90, 'transporte des tins vers le hall')
    inv.hum(B, 8.55, 5.45, 90, 'assis', 'cariste : conduit le chariot élévateur (tins)', z0=0.42, haut='#e0b84a', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a')
    L.yacht(B, 33.2, 14.0, yaw=90.0, L=10.0, couleur='#f0f2f4', filet='#2b6cb0', z0=zq)
    L.voilier(B, 33.3, 4.8, yaw=90.0, L=8.4, couleur='#e9e6dc', filet='#1f3c6e', z0=zq)
    inv.veh('yacht 10 m', 33.2, 14.0, 90, 'amarré au quai (carénage terminé)'); inv.veh('voilier 8,4 m', 33.3, 4.8, 90, 'amarré au quai')
    # --- humains ---
    h1 = inv.hum(B, 10.6, 12.1, 90, 'soude', 'soudeur : soude une virure du bordé (échafaudage)', z0=1.14, haut='#c9c3b4', bas='#3a4256', casque='#2b6cb0', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h1['main_d'].x + 0.1, h1['main_d'].y + 0.2, h1['main_d'].z), 16, 1)
    h2 = inv.hum(B, 14.8, 11.1, 90, 'travail', 'meuleur : ponce un cordon de soudure à la proue', haut='#d65a2a', bas='#2a2f3a', casque='#f2f2ee', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h2['main_d'].x + 0.1, h2['main_d'].y + 0.25, h2['main_d'].z), 12, 2, 0.35)
    inv.hum(B, 19.8, 8.8, 90, 'pointe', 'chef d\'équipe : guide le pont roulant (tôle suspendue)', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 18.6, 14.8, 180, 'tient', 'ouvrier : tire un câble de soudage vers la proue', haut='#4a6a8a', bas='#2d3646', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 4.4, 8.4, 0, 'marche_porte', 'manutentionnaire : porte une planche vers le hall', haut='#3b6f55', bas='#33384a', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 27.4, 11.8, -90, 'pointe', 'cale : manœuvre le treuil de lancement', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 24.2, 12.6, 0, 'marche', 'ouvrier : accompagne le chariot de lancement', haut='#4a6a8a', bas='#2d3646', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 15.0, 5.6, 90, 'marche', 'ouvrier : va vers le hall avec son sac à outils', haut='#d65a2a', bas='#2a2f3a', casque='#f2b21a')
    inv.hum(B, 21.6, 15.4, 90, 'marche', 'chef de chantier : sort du bungalow avec des plans', haut='#2b6cb0', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 11.6, 3.9, 90, 'tient', 'gardien : surveille l\'entrée (barrière)', haut='#2a2f3a', bas='#2a2f3a', casquette='#2a2f3a', gilet='#e8641a')
    inv.obj('hall en coupe, portiques acier, pont roulant jaune sur chemins de roulement', 1); inv.obj('coque acier en construction sur tins (virures, joints, membrures, cloisons)', 1, 'bordé du fond complet, hauts à l\'avant seulement'); inv.obj('cale + voilier sur chariot', 1); inv.obj('portique A jaune sur rails', 1)
    inv.obj('portacabin blanc/bleu, 2 conteneurs olive', 1); inv.obj('quai + 2 bateaux à l\'eau', 1); inv.obj('entrée : route, flèches, barrière levante', 1)
    return dict(LX=LX, LY=LY, haut_max=10.3, bas=-2.7)


def scene_chantier4(B, inv, graine=5):
    LX, LY = 40.0, 26.0
    rnd = random.Random(graine)
    beton = concrete('#b8b6ae', joints=4.0); beton_f = concrete('#aaa8a0'); jaune = paint('#f2b21a', 0.4, coat=0.4, bev=0.015); gris_h = bardage('#8f969c', 0.25); blanc = paint('#eceae4', 0.4, bev=0.012)
    toit = toit_bac('#7e858c'); acier = paint('#8c949c', 0.5, metal=0.8, bev=0.01); noir = paint('#25282d', 0.6, bev=0.01); vit = verre('#14212c'); gazon = pelouse()
    xq = 34.0; zq = -0.55; ry = 3.4
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -1.9, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.6, zq)
    route_front(B, xq, ry=ry, gaps=((8.6, 13.0), (21.0, 33.9)))
    fleche(B, 9.8, 5.2, 90.0); fleche(B, 11.8, 5.2, -90.0)
    for xx in (8.4, 13.2): B.box(paint('#f2b21a', 0.5, bev=0), xx - 0.12, xx + 0.12, 3.8, 4.05, 0.0, 1.3)
    barriere(B, 7.9, 3.9, 0.0)
    for yy in (14.0, 20.0, 24.0): L.bollard(B, xq - 0.5, yy, 0.0, 0.5, '#2a2d31')
    for i in range(4): B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.08, xq - 0.0, 2.0 + i * 5.2, 2.5 + i * 5.2, -1.1, -0.2) if False else None
    B.box(gazon, 0.0, 1.2, ry + 0.4, 12.0, 0.0, 0.12); L.arbre(B, 0.8, 6.2, 5.0, 1.4, 0.12, graine=2)
    # --- grand hall en coupe : pignon gauche x=0.5, long pan arrière y=hy1 ---
    hx0, hx1, hy0, hy1, he, hr = 0.5, 21.5, 12.6, 24.0, 7.0, 9.4
    pv = paint('#8a9097', 0.5, metal=0.6, bev=0.015); ym = (hy0 + hy1) / 2
    B.box(concrete('#a8abaf', joints=2.5), hx0, hx1, hy0, hy1, 0.0, 0.14)
    B.box(gris_h, hx0 - 0.25, hx0, hy0, hy1 + 0.25, 0.0, he); B.box(gris_h, hx0 - 0.25, hx1, hy1, hy1 + 0.25, 0.0, he)
    B.prism_yz(gris_h, [(hy0, he), (hy1 + 0.25, he), (ym, hr)], hx0 - 0.25, hx0)
    for yy in (hy0 + 2.2, hy0 + 5.2): fenetre_h(B, hx0 - 0.12, yy, yy + 2.0, 3.6, 5.0, 'y', vit, pv, 0.2)
    B.box(paint('#d9dde2', 0.5, bev=0.01), hx0 - 0.28, hx0 + 0.02, hy0 + 0.8, hy0 + 4.2, 0.0, 4.2)
    for z in (0.8, 1.6, 2.4, 3.2): B.box(paint('#b0b5ba', 0.4, bev=0), hx0 - 0.29, hx0 + 0.03, hy0 + 0.8, hy0 + 4.2, z, z + 0.03)
    for xx in (0.8, 5.8, 10.8, 15.8, 20.2):    # portiques : poteaux arrière ; à l'avant seulement aux deux pignons (le hull reste dégagé)
        B.box(pv, xx - 0.14, xx + 0.14, hy1 - 0.14, hy1 + 0.14, 0.0, he)
        if xx in (0.8, 20.2): B.box(pv, xx - 0.14, xx + 0.14, hy0 - 0.14, hy0 + 0.14, 0.0, he)
        B.tube(pv, [(xx, hy0, he), (xx, ym, hr)], 0.12, seg=4); B.tube(pv, [(xx, hy1, he), (xx, ym, hr)], 0.12, seg=4)
        if xx not in (0.8, 20.2): B.tube(pv, [(xx, hy0, he), (xx, hy0 + 1.4, he - 1.4)], 0.07, seg=4)
    for xx in (0.8, 20.2): B.tube(pv, [(xx, hy0, 3.2), (xx, hy0 + 1.4, he)], 0.06, seg=4)
    B.tube(pv, [(hx0, ym, hr), (hx1, ym, hr)], 0.1, seg=4)
    for yy in (hy0, hy1): B.tube(pv, [(hx0, yy, he), (hx1, yy, he)], 0.1, seg=4)
    B.quad(toit, (hx0 - 0.3, ym, hr + 0.06), (hx1 + 0.4, ym, hr + 0.06), (hx1 + 0.4, hy1 + 0.35, he + 0.06), (hx0 - 0.3, hy1 + 0.35, he + 0.06))
    # pont roulant : chemins de roulement sous la couverture, pont jaune, chariot, tôle suspendue
    zr = 5.5
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(paint('#6e7379', 0.5, metal=0.7, bev=0.01), hx0 + 0.3, hx1 - 0.3, yy - 0.12, yy + 0.12, zr - 0.25, zr)
    xb_ = 20.5
    B.box(jaune, xb_ - 0.25, xb_ + 0.25, hy0 + 0.1, hy1 - 0.3, zr, zr + 0.6)
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(jaune, xb_ - 0.5, xb_ + 0.5, yy - 0.3, yy + 0.3, zr - 0.2, zr + 0.7)
    B.box(paint('#3a3f48', 0.6, bev=0.01), xb_ - 0.45, xb_ + 0.45, 13.9, 14.8, zr - 0.5, zr)
    B.box(paint('#8c949c', 0.5, metal=0.9, bev=0.01), xb_ - 0.9, xb_ + 0.9, 13.6, 15.1, 3.5, 3.62)
    for (a, b) in ((xb_ - 0.8, 13.7), (xb_ + 0.8, 13.7), (xb_ - 0.8, 15.0), (xb_ + 0.8, 15.0)): B.tube(noir, [(xb_, 14.35, zr - 0.5), (a, b, 3.62)], 0.012, seg=3)
    # coque en construction (au milieu du hall) et échafaudage devant son flanc
    hx, hy = 3.2, 18.3
    with B.at(hx, hy, 0.14):
        coque_chantier(B, L=15.0, Bm=5.0, H=2.9, z0=0.6, plaque_u=0.55)
    echafaudage(B, 9.2, 13.4, 13.9, 2.4, (1.1,), 0.95, 2.1)
    B.box(paint('#d9dde2', 0.4, bev=0.01), 3.0, 4.2, 12.9, 13.9, 0.14, 1.3)         # poste à souder, le long du mur pignon
    for z in range(4): B.box(paint('#8c949c', 0.5, metal=0.8, bev=0.01), 18.0, 20.4, 22.0, 23.4, 0.14 + z * 0.12, 0.26 + z * 0.12)      # une pile de tôles
    # --- cale de lancement ; voilier sur chariot ; portique A ---
    cy0, cy1 = 5.0, 11.6
    B.prism_xz(concrete('#a7aaac', joints=2.0, name='cale'), [(26.0, 0.012), (xq + 0.5, 0.012), (xq + 5.5, -2.3), (26.0, -0.3)], cy0, cy1)
    rail = paint('#6e7379', 0.4, metal=0.8, bev=0.01)
    for yy in (cy0 + 0.6, cy1 - 0.6): B.tube(rail, [(26.0, yy, 0.05), (xq - 0.4, yy, 0.05), (xq + 4.2, yy, -1.62)], 0.07, seg=4)
    for i in range(10):
        xx = 26.4 + i * 0.95; zz = 0.0 if xx < xq else -(xx - xq) * 0.45
        if xx < xq + 4.6: B.box(paint('#4a4f55', 0.7, bev=0), xx, xx + 0.22, cy0 + 0.35, cy1 - 0.35, zz - 0.01, zz + 0.06)
    L.voilier(B, 30.0, (cy0 + cy1) / 2, yaw=0.0, L=9.0, couleur='#e9ecef', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=0.12)
    for xx in (27.4, 32.0): B.box(jaune, xx - 0.3, xx + 0.3, cy0 + 0.1, cy1 - 0.1, 0.16, 0.5); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy0 + 0.25, cy0 + 0.75, 0.05, 0.2); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy1 - 0.75, cy1 - 0.25, 0.05, 0.2)
    for xx in (27.4, 29.7, 32.0):
        for sd in (cy0 + 0.35, cy1 - 0.35): B.tube(paint('#c88a1a', 0.5, bev=0), [(xx, sd, 0.14), (xx, sd + (0.5 if sd < 7 else -0.5), 1.7)], 0.045, seg=4)
    portique_A(B, 29.7, cy0 - 0.8, cy1 + 0.8, h=6.4)
    # --- bungalow, conteneurs, chariot élévateur avec cariste, bateaux à l'eau ---
    portacabin(B, 26.0, 16.0, 31.5, 18.8, 0.0)
    def tins(Bb):
        for k in (0, 1): Bb.box(decking('#8a6a45', 'X', 0.2), 1.35 + 0.0, 1.95, -0.5 + k * 0.0 - 0.0, 0.5, 0.2 + k * 0.38, 0.54 + k * 0.38) if False else None
    chariot_elevateur(B, 14.5, 9.4, yaw=90.0)
    for k in (0, 1): B.box(decking('#8a6a45', 'X', 0.2), 14.5 - 0.7, 14.5 + 0.7, 9.4 + 1.1, 9.4 + 1.7, 0.2 + k * 0.4, 0.55 + k * 0.4)
    inv.veh('chariot élévateur', 14.5, 9.4, 90, 'amène des tins vers le hall')
    inv.hum(B, 14.1, 8.4, 90, 'assis', 'cariste : conduit le chariot élévateur (tins)', z0=0.42, haut='#e0b84a', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a')
    L.yacht(B, 37.2, 16.0, yaw=90.0, L=9.5, couleur='#f0f2f4', filet='#2b6cb0', z0=zq)
    inv.veh('yacht 9,5 m', 37.2, 16.0, 90, 'amarré au quai (carénage terminé)')
    # --- humains : 6 ---
    h1 = inv.hum(B, 11.4, 14.9, 90, 'soude', 'soudeur : soude une virure du bordé (échafaudage)', z0=1.14, haut='#c9c3b4', bas='#3a4256', casque='#2b6cb0', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h1['main_d'].x + 0.1, h1['main_d'].y + 0.2, h1['main_d'].z), 16, 1)
    h2 = inv.hum(B, 16.2, 13.9, 90, 'travail', 'meuleur : ponce un cordon de soudure', haut='#d65a2a', bas='#2a2f3a', casque='#f2f2ee', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h2['main_d'].x + 0.1, h2['main_d'].y + 0.25, h2['main_d'].z), 12, 2, 0.35)
    inv.hum(B, 20.5, 11.6, 90, 'pointe', 'chef d\'équipe : guide le pont roulant (tôle suspendue)', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 5.4, 9.6, 0, 'marche_porte', 'manutentionnaire : porte une planche vers le hall', haut='#3b6f55', bas='#33384a', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 31.0, 13.2, -90, 'pointe', 'cale : manœuvre le treuil de lancement', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 11.0, 4.6, 90, 'tient', 'gardien : surveille l\'entrée (barrière)', haut='#2a2f3a', bas='#2a2f3a', casquette='#2a2f3a', gilet='#e8641a')
    inv.obj('hall en coupe, portiques acier, pont roulant jaune sur chemins de roulement', 1); inv.obj('coque acier en construction sur tins (virures, joints, membrures, cloisons)', 1, 'bordé du fond complet, hauts à l\'avant seulement'); inv.obj('cale + voilier sur chariot', 1); inv.obj('portique A jaune sur rails', 1)
    inv.obj('portacabin blanc/bleu', 1); inv.obj('quai + 1 bateau à l\'eau', 1); inv.obj('entrée : route, flèches, barrière levante', 1)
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
    LX, LY = 34.6, 24.6
    rnd = random.Random(graine)
    xq = 11.5; zq = -0.75; zp = -0.4        # quai ; niveau d'eau ; dessus des pontons
    beton = concrete('#bdbab1', joints=3.0); beton_f = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    blanc = paint('#eceae4', 0.5, bev=0.012); bleu = paint('#2b6cb0', 0.4, bev=0.012); terre = toit_bac('#b4573a', 0.5, 0.5, 0.1, 'tuile'); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01); bois = decking('#b99a6a', 'X', 0.09)
    # --- terre-plein + eau ---
    ry = 2.6
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -2.0, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.0, zq)
    route_front(B, xq, ry=ry, gaps=((9.6, 11.4),))
    # cheminement piéton quai : de la route à la passerelle du ponton principal
    B.box(trottoir, 9.8, 11.4, ry + 0.3, 14.0, 0.0, 0.03); B.box(trottoir, 9.8, xq, 14.0, 15.5, 0.0, 0.03)
    barriere(B, 9.2, 3.4, 0.0)
    for xx in (9.1, 11.0): B.box(paint('#f2b21a', 0.5, bev=0), xx - 0.1, xx + 0.1, 3.0, 3.2, 0.0, 1.0) if False else None
    B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.51, xq - 0.45, 0.0, LY, -0.6, -0.55) if False else None
    for yy in (5.0, 8.0, 11.5, 18.0, 22.0): L.bollard(B, xq - 0.55, yy, 0.0, 0.45, '#2a2d31')
    B.box(gazon, 0.0, 1.3, 3.4, 10.0, 0.0, 0.1); haie(B, 0.4, 3.6, 0.4, 10.0, 0.9, 0.7, 0.1)
    L.arbre(B, 0.9, 3.9, 5.0, 1.6, 0.1, graine=2); L.arbre(B, 0.9, 9.0, 4.6, 1.5, 0.1, graine=3)
    # --- capitainerie (coupe) ---
    with B.at(0.0, -1.8, 0.0):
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
        B.cyl(inox, (1.4, 24.8, tz1 + 0.5), (1.4, 24.8, tz1 + 1.3), 0.04, 0.03, 6); B.box(paint('#d6452f', 0.8, bev=0), 1.4, 1.42, 24.8 - 0.0, 24.8 + 0.5, tz1 + 3.0, tz1 + 3.5) if False else None
        B.box(paint('#d6452f', 0.8, bev=0), 1.42, 2.6, 24.78, 24.82, tz1 + 0.8, tz1 + 1.3); B.box(paint('#f2f2ee', 0.8, bev=0), 1.42, 2.6, 24.78, 24.82, tz1 + 1.0, tz1 + 1.12)   # pavillon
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
    hx0, hx1, hy0, hy1, hh = 0.8, 7.2, 9.8, 15.2, 4.4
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
    L.voilier(B, 4.0, 12.5, yaw=0.0, L=7.5, couleur='#e9ecef', filet='#2b6cb0', bache='#2b6cb0', cale=True, z0=0.12)
    inv.hum(B, 2.2, 12.0, 90, 'travail', 'carénage : ponce la coque au papier (anti-fouling)', haut='#c9c3b4', bas='#3a4256', gants='#8a5a2a', masque='#e8e8e8', manches='long') if False else None
    # --- travelift sur terre-plein avant, voilier en sangles ---
    L.voilier(B, 5.0, 6.2, yaw=90.0, L=8.4, couleur='#d9dde2', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=1.35)
    travelift(B, 5.0, 3.3, 9.1, h=5.2, larg=5.2)
    for yy in (3.5, 6.6): B.box(paint('#e8851f', 0.7, bev=0), 6.3 - 1.9, 6.3 + 1.9, yy - 0.12, yy + 0.12, 1.4 + 0.0, 1.45) if False else None
    for yy in (5.4, 7.2):   # sangles de levage
        for sd in (-1, 1): B.tube(paint('#e8851f', 0.8, bev=0), [(6.3 + sd * 0.45, yy, 4.0), (6.3 + sd * 1.75, yy, 3.1), (6.3 + sd * 1.3, yy, 1.6)], 0.045, seg=4) if False else None
        B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 - 0.3, yy, 4.6), (5.0 - 1.55, yy, 2.5), (5.0 - 1.4, yy, 1.55)], 0.05, seg=4); B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 + 0.3, yy, 4.6), (5.0 + 1.55, yy, 2.5), (5.0 + 1.4, yy, 1.55)], 0.05, seg=4)
    # --- pontons : passerelle, ponton principal, doigts ---
    py0, py1 = 14.0, 15.5
    ponton(B, xq, LX - 1.0, py0, py1, zp)
    B.prism_xz(bois, [(xq - 0.1, 0.0), (xq + 3.2, zp), (xq + 3.2, zp - 0.1), (xq - 0.1, -0.1)], py0 + 0.1, py1 - 0.1) if False else None
    for sd, (ya, yb) in enumerate(((15.1, 16.4),)): pass
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.3, zp), (xq + 3.3, zp - 0.07), (xq - 0.2, -0.02)], py0 + 0.1, py1 - 0.1)       # passerelle articulée
    B.box(paint('#2b6cb0', 0.5, bev=0), xq + 3.3, xq + 3.4, py0, py1, zp, zp + 0.4) if False else None
    fx = [13.6 + 4.2 * i for i in range(5)]
    for xx in fx:
        ponton(B, xx - 0.28, xx + 0.28, py1, py1 + 7.6, zp, 0.34); taquet(B, xx, py1 + 3.0, zp, 90)
        if xx > 20: ponton(B, xx - 0.28, xx + 0.28, py0 - 7.6, py0, zp, 0.34); taquet(B, xx, py0 - 3.0, zp, 90)
    for xx in (13.0 + 4.2 * 1, 13.0 + 4.2 * 3): borne_quai(B, xx + 2.2, py1 - 0.1, zp)
    for xx in range(14, 32, 3): taquet(B, xx, py0 + 0.2, zp, 0); taquet(B, xx + 1.5, py1 - 0.2, zp, 0)
    # --- ponton de ravitaillement + yacht à la pompe ---
    ponton(B, xq, 21.0, 5.0, 6.4, zp)
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.0, zp), (xq + 3.0, zp - 0.07), (xq - 0.2, -0.02)], 5.1, 6.3)
    pompe_marine(B, 17.6, 6.05, zp, yaw=0.0); pompe_marine(B, 18.8, 6.05, zp, yaw=0.0)
    inv.obj('ponton de ravitaillement + 2 pompes rouges', 1)
    L.yacht(B, 16.6, 8.1, yaw=0.0, L=8.4, couleur='#3a4f6b', filet='#f2f2ee', z0=zq, bordeaux=True)
    # --- bateaux dans les anneaux (alternance voiliers / yachts), deux côtés du ponton principal ---
    cfg_front = [None, None, ('y', 9.0, '#3a3f48', '#e9e6dc'), ('v', 8.2, '#1f3c6e', '#e9e6dc'), ('v', 7.4, '#8a2b2b', '#f2f2ee')]
    cfg_back = [('v', 8.8, '#f2f2ee', '#1c2a4a'), ('y', 8.6, '#e9e6dc', '#8a2b2b'), None, ('y', 8.4, '#2f4f6f', '#f6f7fa'), ('v', 8.0, '#2d6a4f', '#e9e6dc')]
    for i, cfg in enumerate(cfg_front):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.25 - 0.0; yc = py0 - 0.4 - Lb / 2 - 0.0
        # amarré par l'arrière au ponton : poupe vers +Y (yaw = -90 : proue vers -Y), centre décalé
        (L.voilier if k == 'v' else L.yacht)(B, xc, py0 - 0.5 - Lb / 2 + 0.2, yaw=-90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py0 - 0.5 - Lb / 2, -90, 'amarré au ponton principal (côté eau libre)')
    for i, cfg in enumerate(cfg_back):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.25
        (L.voilier if k == 'v' else L.yacht)(B, xc, py1 + 0.5 + Lb / 2 - 0.2, yaw=90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py1 + 0.5 + Lb / 2, 90, 'amarré au ponton principal (côté +Y)')
    # --- humains ---
    inv.hum(B, 6.0, 18.2, 90, 'travail', 'capitaine de port : renseigne un plaisancier au comptoir', haut='#2b3a5a', bas='#2a2f3a', casquette='#2b3a5a', manches='long')
    inv.hum(B, 6.0, 22.9, -90, 'tient', 'capitaine : fait face au plaisancier (VHF / registre)', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a') if False else None
    inv.hum(B, 3.0, 21.8, 0, 'tient', 'maître de port : veille depuis la tour (jumelles)', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a', z0=ch + 0.14)
    inv.hum(B, 6.0, 18.9, 90, 'tient', 'plaisancier : demande une place (au comptoir)', haut='#d65a2a', bas='#33384a', cheveux='#5a3a22', f=True, coiffure='long') if False else None
    inv.hum(B, 7.2, 19.4, -90, 'marche', 'plaisancier : arrive au comptoir', haut='#d65a2a', bas='#33384a', cheveux='#5a3a22', f=True, coiffure='long') if False else None
    inv.hum(B, 3.6, 11.6, 90, 'travail', 'ouvrier : ponce la coque (anti-fouling)', haut='#c9c3b4', bas='#3a4256', gants='#8a5a2a', masque='#e8e8e8', manches='long')
    inv.hum(B, 7.0, 3.7, 90, 'tient', 'conducteur de travelift : debout, télécommande en main, regarde les sangles', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 4.0, 1.6, 90, 'tient', 'ouvrier : lave la coque au jet haute pression', haut='#2b6cb0', bas='#2a2f3a', casque='#f2f2ee') if False else None
    inv.hum(B, 10.6, 8.0, 90, 'porte', 'plaisancier : remonte du parking vers le ponton avec son sac', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    h = inv.hum(B, 16.0, 5.5, 90, 'tient', 'pompiste de quai : fait le plein du yacht', haut='#c9262a', bas='#2a2f3a', casquette='#c9262a', z0=zp)
    pistolet(B, h['main_d'] + L.Vector((0, 0.1, 0)), (0, 1, -0.3))
    tuyau(B, [(17.6, 5.9, zp + 0.5), (17.4, 5.6, zp + 0.1), (16.8, 5.4, zp + 0.1), (16.3, 5.4, zp + 0.8), tuple(h['main_d'] + L.Vector((0, 0.05, 0)))], 0.028, '#d9a21b')
    inv.hum(B, 13.6, 14.75, 0, 'marche', 'plaisancier : rentre avec ses courses (sac)', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12', z0=zp, sac='#8a5a2a') if False else None
    inv.hum(B, 14.2, 14.75, 0, 'marche', 'plaisancier : rejoint son bateau', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12', z0=zp)
    inv.hum(B, 19.0, 14.75, 180, 'marche', 'couple : promenade sur le ponton', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22', z0=zp)
    inv.hum(B, 17.7, 14.75, 0, 'tel', 'couple : lui téléphone en marchant', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10', z0=zp) if False else None
    inv.hum(B, 25.2, 14.75, 0, 'accroupi', 'équipier : tourne une aussière sur le taquet', haut='#2b6cb0', bas='#33384a', cheveux='#2a2d31', z0=zp)
    inv.hum(B, 32.6, 14.75, 180, 'tient', 'pêcheur : à la ligne au bout du ponton', haut='#6b7a3a', bas='#33384a', casquette='#2a2d31', z0=zp)
    inv.hum(B, fx[2] + 2.25, py0 - 5.5, 0, 'penche', 'skipper : rince le pont au jet', haut='#f2f2ee', bas='#2d3646', cheveux='#2a2d31', z0=zq + 0.9)
    inv.hum(B, fx[1] + 2.25, py1 + 3.4, 0, 'salue', 'propriétaire : salue depuis le cockpit', haut='#d65a2a', bas='#f2f2ee', cheveux='#5a3a22', f=True, coiffure='queue', z0=zq + 0.9)
    inv.hum(B, fx[2] + 0.0, py1 + 2.0, 90, 'marche', 'équipière : monte à bord par le doigt de ponton', haut='#3b6f55', bas='#33384a', cheveux='#2a1d12', z0=zp)
    inv.obj('capitainerie 2 niveaux (comptoir, tour vitrée, bouées)', 1); inv.obj('hangar à tuiles + voilier sur berceau', 1); inv.obj('travelift + voilier en sangles', 1)
    inv.obj('ponton principal + 6 doigts + passerelle', 1); inv.obj('7 bateaux amarrés + 1 au ravitaillement + 1 en levage + 1 en carénage (voiliers et yachts)', 10)
        # parking et circulation : 2 voitures garées, 2 qui passent
    L.voiture(B, 8.9, 5.6, yaw=90.0, couleur='#3a6f8a', kind='citadine'); inv.veh('citadine bleue', 8.9, 5.6, 90, 'garée au parking du port')
    L.voiture(B, 8.9, 9.2, yaw=90.0, couleur='#c9c6bc', kind='break'); inv.veh('break gris clair', 8.9, 9.2, 90, 'garé au parking du port')
    L.voiture(B, 4.4, 0.95, yaw=0.0, couleur='#b33a32', kind='berline'); inv.veh('berline rouge', 4.4, 0.95, 0, 'passe sur la route')
    L.voiture(B, 9.2, 1.95, yaw=180.0, couleur='#ecedee', kind='suv'); inv.veh('SUV blanc', 9.2, 1.95, 180, 'passe sur la route (sens inverse)')
    inv.obj('route d\'accès + barrière levante + cheminement piéton jusqu\'à la passerelle', 1)
    return dict(LX=LX, LY=LY, haut_max=12.2, bas=-2.9)


# ================================================================================================================================================================
#  V4 : scènes simplifiées et aérées (retour Rémy sur v3 : « c'est le bordel ») — plus de sol vide, peu d'objets, véhicules garables
# ================================================================================================================================================================
def tesla_post(B, x, y, yaw=0.0):
    """Borne de recharge rapide fine (type superchargeur, sans logo) : fût blanc, bandeau rouge, deux câbles noirs (un par côté)."""
    bl = paint('#f1f1ee', 0.35, coat=0.6, bev=0.02); rouge = paint('#c8202b', 0.4, coat=0.5, bev=0.01); noir = paint('#1a1c1f', 0.6, bev=0.008)
    with B.at(x, y, 0.0, yaw=yaw):
        B.box(paint('#4a4d52', 0.8, bev=0.01), -0.32, 0.32, -0.22, 0.22, 0.0, 0.1)
        B.box(bl, -0.25, 0.25, -0.15, 0.15, 0.1, 2.0); B.box(rouge, -0.26, 0.26, -0.16, 0.16, 1.62, 1.92)
        B.box(bl, -0.22, 0.22, -0.13, 0.13, 2.0, 2.06)
        for sd in (-1, 1):
            yy = sd * 0.155
            B.box(noir, -0.14, 0.14, yy - 0.006, yy + 0.006, 1.0, 1.5); B.box(glow('#8ff0b0', 1.3), -0.1, 0.1, yy + sd * 0.007 - 0.002, yy + sd * 0.007 + 0.002, 1.12, 1.4)
            B.box(noir, -0.07, 0.07, yy - 0.04 * 0 + sd * 0.0, yy + sd * 0.07, 0.8, 0.95)


def scene_bornes4(B, inv, graine=11):
    LX, LY = 31.0, 22.0
    rnd = random.Random(graine)
    blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012); noir = paint('#25282d', 0.6, bev=0.01); vert = paint('#2fa35a', 0.5, bev=0.01)
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX, gaps=((1.5, 5.0), (25.0, 28.5)))
    fleche(B, 11.5, 5.4, 0.0, Lg=2.6); fleche(B, 26.8, 5.0, -90.0)
    # espaces verts : bande plantée au fond et à gauche, quelques arbres
    B.box(gazon, 0.0, LX, LY - 2.2, LY, 0.0, 0.16)
    B.box(gazon, 0.0, 1.6, 3.6, LY - 2.2, 0.0, 0.16)
    for (tx, ty, th, tr) in ((0.9, 9.0, 5.0, 1.4), (0.9, 17.0, 5.4, 1.5), (6.0, LY - 1.1, 5.2, 1.5), (15.0, LY - 1.1, 5.6, 1.6), (24.0, LY - 1.1, 5.0, 1.4)): L.arbre(B, tx, ty, th, tr, 0.16, graine=int(tx + ty) % 5 + 1)
    # --- épi à double rangée, chargeurs sur l'îlot central, voitures reculées (cul à cul de part et d'autre de l'îlot) ---
    ym = 12.0; iy0, iy1 = ym - 0.8, ym + 0.8; xr = [7.0 + 3.0 * i for i in range(4)]
    ilot = concrete('#c9c6bc'); jaune = paint('#f2c21a', 0.6, bev=0.01)
    B.box(ilot, xr[0] - 1.8, xr[-1] + 1.8, iy0, iy1, 0.0, 0.16)
    ca, sa = math.cos(math.radians(60)), math.sin(math.radians(60))
    for i in range(5):               # marquage des places en épi (60°)
        xl = xr[0] - 1.5 + 3.0 * i
        L.trait(B, xl, iy0 - 0.35, xl + ca * 5.2, iy0 - 0.35 - sa * 5.2, 0.12, '#e6e4dc')
        L.trait(B, xl, iy1 + 0.35, xl + ca * 5.2, iy1 + 0.35 + sa * 5.2, 0.12, '#e6e4dc')
    for x in xr: tesla_post(B, x, ym, 0.0)
    inv.obj('4 chargeurs fins blancs/rouges sur l\'îlot central, 8 places en épi cul à cul', 4)
    def voit(i, cote, col, kind, branche):
        yawv = -60.0 if cote < 0 else 60.0; nx, ny = ca, (-sa if cote < 0 else sa)
        ry_ = iy0 - 0.35 if cote < 0 else iy1 + 0.35; hl = {'citadine': 1.98, 'berline': 2.3, 'suv': 2.27, 'break': 2.3, 'utilitaire': 2.5}[kind]
        cx, cy = xr[i] + nx * hl, ry_ + ny * hl
        L.voiture(B, cx, cy, yaw=yawv, couleur=col, kind=kind, ev=True); inv.veh(kind + ' ' + col, cx, cy, yawv, 'en charge' if branche else 'garée')
        if branche:   # câble noir du fût à la prise arrière (côté gauche du véhicule)
            px_, py_ = cx - nx * (hl - 0.05) - ny * 0.0, cy - ny * (hl - 0.05)
            sd = cote
            cable(B, [(xr[i] + 0.05, ym + sd * 0.17, 1.0), (xr[i] + 0.1, ym + sd * 0.8, 0.5), (xr[i] + 0.2, ym + sd * 1.0, 0.07), (px_ + 0.2, py_ - sd * 0.3, 0.2), (px_ + 0.05, py_ - sd * 0.05, 0.72)], 0.024)
        return cx, cy
    voit(1, -1, '#e8ecef', 'berline', True); voit(3, -1, '#2f4f6f', 'suv', True)
    voit(0, 1, '#b33a32', 'citadine', True); voit(2, 1, '#d8cf9a', 'break', True)
    voit(3, 1, '#4a4f55', 'citadine', False)
    L.voiture(B, 4.0, 4.5, yaw=45.0, couleur='#e9833a', kind='citadine', ev=True); inv.veh('citadine orange', 4.0, 4.5, 45, 'arrive par l\'entrée')
    # --- local technique discret, au fond à droite ---
    tx0, tx1, ty0, ty1, th = 22.4, 28.6, 15.6, 19.2, 3.2
    tmur = paint('#c9ccd0', 0.55, bev=0.01)
    B.box(concrete('#a8abaf', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.16)
    B.box(tmur, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(tmur, tx1, tx1 + 0.25, ty0, ty1 + 0.25, 0.0, th); B.box(vert, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.5, th - 0.28)
    B.box(paint('#6e7379', 0.5, bev=0.02), tx0 - 0.3, tx1 + 0.4, ty1 - 1.4, ty1 + 0.4, th, th + 0.3); B.box(paint('#c9cdd1', 0.5, bev=0.01), tx0 - 0.3, tx1 + 0.4, ty1 - 1.4, ty1 + 0.4, th + 0.3, th + 0.45)
    B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0.015), tx0 + 0.6, tx0 + 2.4, ty1 - 1.5, ty1 - 0.4, 0.16, 1.8)
    for i in range(3): B.box(paint('#d8dde2', 0.4, metal=0.4, bev=0.01), tx0 + 3.0 + i * 1.0, tx0 + 3.9 + i * 1.0, ty1 - 0.9, ty1 - 0.3, 0.16, 2.1); B.box(glow('#6dffb0' if i != 1 else '#ffb23a', 1.5), tx0 + 3.2 + i * 1.0, tx0 + 3.3 + i * 1.0, ty1 - 0.93, ty1 - 0.9, 1.9, 2.0)
    inv.hum(B, tx0 + 4.5, ty1 - 2.0, -90, 'travail', 'technicien : contrôle une armoire électrique', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.obj('local technique en coupe (transformateur, armoires)', 1)
    # --- humains : 3 seulement ---
    inv.hum(B, xr[1] + 0.35, ym + 0.0, -90, 'tient', 'branche le câble sur la berline blanche', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    inv.hum(B, 10.0, 7.2, 0, 'marche', 'rejoint sa voiture le long de l\'allée', haut='#d65a2a', bas='#33384a', f=True, coiffure='long', cheveux='#2a1d12')
    L.lampadaire(B, 5.0, 6.5, 6.5, yaw=0); L.lampadaire(B, 27.0, 12.0, 6.5, yaw=0); L.poubelle(B, 3.2, 8.5, 0.16)
    inv.obj('route d\'accès + entrée/sortie fléchées', 1)
    return dict(LX=LX, LY=LY, haut_max=6.0)


def scene_station4(B, inv, graine=7):
    LX, LY = 36.0, 24.0
    rnd = random.Random(graine)
    bleu = paint('#1f5fbf', 0.35, coat=0.6, bev=0.015); jaune = paint('#f2b21a', 0.35, coat=0.5, bev=0.012); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); noir = paint('#25282d', 0.6, bev=0.01)
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse()
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX, ry=3.0, gaps=((14.0, 18.0), (27.0, 31.0)))
    fleche(B, 16.0, 8.8, 90.0); fleche(B, 29.0, 5.0, -90.0)
    B.box(gazon, 0.0, LX, LY - 2.0, LY, 0.0, 0.16); B.box(gazon, 0.0, 1.8, 3.6, LY - 2.0, 0.0, 0.16)
    for (tx, ty, th, tr) in ((0.9, 8.5, 5.0, 1.4), (0.9, 19.0, 5.4, 1.5), (9.0, LY - 1.0, 5.4, 1.5), (21.0, LY - 1.0, 5.0, 1.4)): L.arbre(B, tx, ty, th, tr, 0.16, graine=int(tx + ty) % 5 + 1)
    # --- îlots (2 x 3 pompes) sous un auvent à cadre jaune (sans toit : on voit tout) ---
    ilot = concrete('#c9c6bc'); bord = paint('#f2b21a', 0.6, bev=0.01)
    px = (5.2, 8.9, 12.6); iys = (8.0, 13.0)
    for iy in iys:
        B.box(ilot, 3.4, 14.4, iy - 0.6, iy + 0.6, 0.0, 0.16); B.box(bord, 3.4, 14.4, iy - 0.6, iy - 0.58, 0.0, 0.16)
        for ix in px: pompe(B, ix, iy, 0.0)
        for ix in (3.7, 14.1): L.bollard(B, ix, iy, 0.16)
    zc, cxa, cxb, cya, cyb = 5.2, 2.2, 15.4, 4.0, 17.0
    for (cx, cy) in ((2.6, 4.15), (15.0, 4.15), (2.6, 16.85), (8.8, 16.85), (15.0, 16.85)):
        if True: B.box(blanc, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.0, zc)
    for cy in (cyb,): B.box(jaune, cxa, cxb, cy - 0.17, cy + 0.17, zc, zc + 0.5); B.box(blanc, cxa, cxb, cy - 0.18, cy + 0.18, zc + 0.5, zc + 0.58)      # pas de longeron côté route : il masquerait le plein
    for cx in (cxa, cxb): B.box(jaune, cx - 0.17, cx + 0.17, cya + 0.17, cyb - 0.17, zc, zc + 0.5); B.box(blanc, cx - 0.18, cx + 0.18, cya + 0.17, cyb - 0.17, zc + 0.5, zc + 0.58)
    # --- voiture à la pompe (voie avant) et voiture qui arrive ---
    L.voiture(B, 7.6, 10.6, yaw=0.0, couleur='#b33a32', kind='citadine'); inv.veh('citadine rouge', 7.6, 10.6, 0, 'fait le plein (entre les deux îlots)')
    h = inv.hum(B, 7.2, 9.15, 90, 'tient', 'automobiliste : fait le plein (pistolet dans le réservoir)', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    pistolet(B, h['main_d'] + L.Vector((0, 0.12, 0)), (0, 1, -0.3))
    tuyau(B, [(8.9, 8.45, 0.55), (8.6, 8.8, 0.1), (7.9, 9.0, 0.1), tuple(h['main_d'] + L.Vector((0, 0.03, 0)))], 0.028, '#2a2d31')
    L.voiture(B, 16.0, 5.0, yaw=90.0, couleur='#e9833a', kind='citadine'); inv.veh('citadine orange', 16.0, 5.0, 90, 'entre dans la station (entrée)')
    # --- boutique en coupe, grande, aérée (fond droit) ---
    bx0, bx1, by0, by1, bh = 21.0, 34.0, 9.5, 21.0, 3.6
    sol_b = carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6); murb = paint('#eeece6', 0.55, bev=0.01); murb_in = paint('#d9d6cc', 0.6, bev=0.01)
    B.box(sol_b, bx0, bx1, by0, by1, 0.0, 0.16)
    B.box(murb, bx0 - 0.25, bx0, by0, by1, 0.0, bh); B.box(murb, bx0 - 0.25, bx1, by1, by1 + 0.25, 0.0, bh)
    B.box(bleu, bx0 - 0.27, bx0 + 0.01, by0, by1, bh - 0.55, bh - 0.3); B.box(bleu, bx0 - 0.27, bx1, by1 - 0.01, by1 + 0.27, bh - 0.55, bh - 0.3)
    B.box(murb_in, bx0, bx0 + 0.04, by0, by1, 0.16, bh); B.box(murb_in, bx0, bx1, by1 - 0.04, by1, 0.16, bh)
    fenetre_h(B, by1 + 0.12, bx0 + 1.2, bx0 + 4.5, 1.0, 2.6, 'x', vit, gris, 0.2)
    rg = paint('#6e7379', 0.5, bev=0.02); rt = paint('#c9cdd1', 0.5, bev=0.01)
    B.box(rg, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh, bh + 0.35); B.box(rg, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh, bh + 0.35)
    B.box(rt, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh + 0.35, bh + 0.5); B.box(rt, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh + 0.35, bh + 0.5)
    B.box(jaune, bx0 - 0.4, bx0 + 2.6, by0 - 0.04, by0 + 0.03, bh - 0.02, bh + 0.5)
    for i in range(4):     # réfrigérateurs le long du mur gauche (chambre froide ouverte : produits visibles)
        yy = by0 + 1.2 + i * 2.1
        B.box(paint('#c9d0d6', 0.4, metal=0.5, bev=0.01), bx0 + 0.04, bx0 + 0.4, yy, yy + 1.7, 0.16, 2.2)
        for j in range(5): B.box(paint('#aeb4ba', 0.4, metal=0.6, bev=0), bx0 + 0.4, bx0 + 0.95, yy + 0.03, yy + 1.67, 0.34 + j * 0.34 - 0.03, 0.34 + j * 0.34)
        for yb_ in (yy, yy + 1.65): B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0), bx0 + 0.04, bx0 + 0.95, yb_, yb_ + 0.05, 0.16, 2.2)
        B.box(glow('#dff4ff', 2.2), bx0 + 0.04, bx0 + 0.95, yy + 0.05, yy + 1.65, 2.2, 2.28)
        for j in range(5):
            for q in range(5):
                c = rnd.choice(['#2f78c4', '#d6452f', '#3da35d', '#f2c230', '#f2f2ee', '#e9833a'])
                B.box(paint(c, 0.4, bev=0), bx0 + 0.45, bx0 + 0.85, yy + 0.08 + q * 0.31, yy + 0.08 + q * 0.31 + 0.17, 0.4 + j * 0.34, 0.4 + j * 0.34 + 0.24)
    etagere(B, bx0 + 4.2, 13.2, bx0 + 9.4, 13.7, 0.16, 4, 1.7, graine=3); etagere(B, bx0 + 4.2, 16.2, bx0 + 9.4, 16.7, 0.16, 4, 1.7, graine=4)
    cx0, cx1, cy0, cy1 = bx0 + 9.4, bx0 + 12.6, by1 - 2.3, by1 - 1.2       # comptoir de caisse au fond droit
    B.box(paint('#e9e5da', 0.4, bev=0.02), cx0, cx1, cy0, cy1, 0.16, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), cx0 - 0.03, cx1 + 0.03, cy0 - 0.03, cy1 + 0.03, 1.05, 1.1)
    B.box(noir, cx0 + 0.6, cx0 + 1.1, cy0 + 0.3, cy0 + 0.7, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), cx0 + 0.62, cx0 + 1.08, cy0 + 0.26, cy0 + 0.3, 1.18, 1.4)
    B.box(paint('#c9a46a', 0.7, bev=0), cx1 - 1.6, cx1 - 0.6, by1 - 0.9, by1 - 0.2, 0.16, 0.95) if False else None
    inv.hum(B, cx0 + 1.6, by1 - 0.65, -90, 'tient', 'caissier : encaisse un client', haut='#2b6cb0', bas='#2a2f3a', casquette='#2b6cb0')
    inv.hum(B, cx0 + 1.6, cy0 - 0.9, 90, 'tient', 'client : paie à la caisse', haut='#8b3d3d', bas='#33384a', cheveux='#2a1d12', f=True, coiffure='queue')
    inv.hum(B, bx0 + 1.9, 15.2, 180, 'tient', 'client : choisit une boisson au frigo', haut='#3b6f55', bas='#33384a', cheveux='#2a2d31')
    # --- compresseur d'air unique, au bord de la voie, devant la boutique ---
    B.box(bleu, 18.7, 19.2, 4.9, 5.4, 0.0, 1.4); B.box(vit, 18.75, 19.15, 4.88, 4.9, 0.9, 1.3); tuyau(B, [(18.95, 5.4, 0.7), (19.5, 5.9, 0.12), (20.2, 5.6, 0.1)], 0.025)
    inv.obj('compresseur d\'air (1)', 1)
    L.lampadaire(B, 19.5, 3.7, 6.5, yaw=90); L.poubelle(B, 20.0, 8.6, 0.0)
    # pylône de prix sans texte
    B.cyl(paint('#4a4f55', 0.5, metal=0.5, bev=0), (0.9, 5.2, 0.0), (0.9, 5.2, 7.0), 0.12, 0.12, 8); B.box(bleu, 0.3, 1.5, 4.9, 5.5, 6.0, 8.2); B.box(jaune, 0.3, 1.5, 4.88, 4.92, 6.2, 8.0)
    inv.obj('auvent jaune, 6 pompes sur 2 îlots', 1); inv.obj('boutique en coupe : 4 frigos, 2 gondoles, caisse', 1)
    return dict(LX=LX, LY=LY, haut_max=8.4)


def scene_marina4(B, inv, graine=3):
    LX, LY = 37.0, 26.0
    xq = 12.5; zq = -0.75; zp = -0.4; ry = 3.0
    beton = concrete('#bdbab1', joints=3.0); beton_f = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    blanc = paint('#eceae4', 0.5, bev=0.012); bleu = paint('#2b6cb0', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01)
    # --- terre-plein (route, parking, aire de levage) et bassin ---
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -2.0, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.0, zq)
    route_front(B, xq, ry=ry, gaps=((10.0, 12.0),))
    B.box(trottoir, 10.0, 12.0, ry + 0.3, 14.0, 0.0, 0.03); B.box(trottoir, 10.0, xq, 14.0, 15.6, 0.0, 0.03)       # cheminement piéton jusqu'à la passerelle
    barriere(B, 9.3, 3.7, 0.0)
    for yy in (6.0, 9.5, 18.0, 22.5): L.bollard(B, xq - 0.55, yy, 0.0, 0.45, '#2a2d31')
    B.box(gazon, 0.0, 1.5, ry + 0.4, LY, 0.0, 0.1); haie(B, 0.4, ry + 0.6, 0.4, 10.0, 0.9, 0.7, 0.1)
    L.arbre(B, 0.9, 7.5, 5.0, 1.5, 0.1, graine=2); L.arbre(B, 0.9, 18.2, 5.0, 1.5, 0.1, graine=3)
    # --- parking : 4 places perpendiculaires, 2 voitures ---
    for xx in (1.9, 4.5, 7.1, 9.7): L.trait(B, xx, ry + 0.9, xx, ry + 5.3, 0.12, '#e6e4dc')
    L.voiture(B, 3.2, ry + 3.1, yaw=90.0, couleur='#3a6f8a', kind='citadine'); inv.veh('citadine bleue', 3.2, ry + 3.1, 90, 'garée au parking du port')
    L.voiture(B, 8.4, ry + 3.1, yaw=90.0, couleur='#ecedee', kind='break'); inv.veh('break blanc', 8.4, ry + 3.1, 90, 'garé au parking du port')
    # --- aire de levage : travelift + voilier en sangles ---
    L.voilier(B, 5.0, 13.6, yaw=90.0, L=7.8, couleur='#d9dde2', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=1.35)
    travelift(B, 5.0, 9.8, 17.4, h=5.2, larg=5.2)
    for yy in (12.4, 14.8):
        B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 - 0.3, yy, 4.6), (5.0 - 1.55, yy, 2.5), (5.0 - 1.4, yy, 1.55)], 0.05, seg=4); B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 + 0.3, yy, 4.6), (5.0 + 1.55, yy, 2.5), (5.0 + 1.4, yy, 1.55)], 0.05, seg=4)
    inv.hum(B, 9.6, 12.6, 180, 'tient', 'conducteur de travelift : debout, télécommande en main, surveille les sangles', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    # --- capitainerie (coupe) au fond ---
    with B.at(0.0, 0.0, 0.0):
        cx0, cx1, cy0, cy1, ch = 0.8, 10.2, 20.0, 25.4, 3.5
        B.box(carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6), cx0, cx1, cy0, cy1, 0.0, 0.14)
        B.box(blanc, cx0 - 0.25, cx0, cy0, cy1 + 0.25, 0.0, ch); B.box(blanc, cx0 - 0.25, cx1, cy1, cy1 + 0.25, 0.0, ch)
        B.box(bleu, cx0 - 0.27, cx0 + 0.01, cy0, cy1 + 0.27, ch - 0.55, ch - 0.25); B.box(bleu, cx0 - 0.27, cx1, cy1 - 0.01, cy1 + 0.27, ch - 0.55, ch - 0.25)
        B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx0 + 0.04, cy0, cy1, 0.14, ch - 0.55); B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx1, cy1 - 0.04, cy1, 0.14, ch - 0.55)
        fenetre_h(B, cy1 + 0.12, cx0 + 4.0, cx0 + 7.0, 1.0, 2.6, 'x', vit, gris, 0.2)
        B.box(paint('#6e7379', 0.5, bev=0.02), cx0 - 0.4, cx0 + 3.0, cy0, cy1 + 0.4, ch, ch + 0.3); B.box(blanc, cx0 - 0.4, cx0 + 3.0, cy0, cy1 + 0.4, ch + 0.3, ch + 0.45)
        B.box(paint('#d9d6cc', 0.5, bev=0.02), 3.8, 8.6, 23.2, 24.2, 0.14, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), 3.77, 8.63, 23.17, 24.23, 1.05, 1.1)
        B.box(noir, 4.6, 5.3, 23.4, 24.0, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), 4.62, 5.28, 23.38, 23.42, 1.18, 1.4)
        etagere(B, 1.0, 20.4, 1.5, 24.0, 0.14, 4, 2.0, prod=['#e8561c', '#f2f2ee', '#2b6cb0', '#f2c230'], graine=3)
        L.banc(B, 6.4, 20.8, yaw=0.0, z0=0.14, L=1.5); L.poubelle(B, 9.4, 20.5, 0.14)
        inv.hum(B, 6.2, 22.2, 90, 'travail', 'capitaine de port : renseigne un plaisancier au comptoir', haut='#2b3a5a', bas='#2a2f3a', casquette='#2b3a5a', manches='long')
        inv.hum(B, 6.0, 25.0, -90, 'tient', 'maître de port : derrière le comptoir, registre en main', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a') if False else None
    # --- pontons : passerelle, ponton principal, 4 doigts largement espacés ---
    py0, py1 = 14.0, 15.6
    ponton(B, xq, LX - 1.2, py0, py1, zp)
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.3, zp), (xq + 3.3, zp - 0.07), (xq - 0.2, -0.02)], py0 + 0.1, py1 - 0.1)
    fx = [17.0 + 5.6 * i for i in range(4)]
    for xx in fx:
        ponton(B, xx - 0.28, xx + 0.28, py1, py1 + 8.2, zp, 0.34); taquet(B, xx, py1 + 3.0, zp, 90)
        ponton(B, xx - 0.28, xx + 0.28, py0 - 8.2, py0, zp, 0.34); taquet(B, xx, py0 - 3.0, zp, 90)
    for xx in (20.0, 31.0): borne_quai(B, xx, py1 - 0.1, zp)
    # --- 5 bateaux, larges espaces ---
    cfg_front = [('v', 8.8, '#1f3c6e', '#e9e6dc'), None, ('y', 9.0, '#3a3f48', '#e9e6dc'), None]
    cfg_back = [None, ('y', 8.6, '#e9e6dc', '#8a2b2b'), None, ('v', 8.2, '#2d6a4f', '#e9e6dc')]
    for i, cfg in enumerate(cfg_front):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.5
        (L.voilier if k == 'v' else L.yacht)(B, xc, py0 - 0.5 - Lb / 2 + 0.2, yaw=-90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py0 - 0.5 - Lb / 2, -90, 'amarré au ponton')
    for i, cfg in enumerate(cfg_back):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.5
        (L.voilier if k == 'v' else L.yacht)(B, xc, py1 + 0.5 + Lb / 2 - 0.2, yaw=90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py1 + 0.5 + Lb / 2, 90, 'amarré au ponton')
    # --- humains : 5 ---
    inv.hum(B, 11.2, 8.0, 90, 'porte', 'plaisancier : remonte du parking vers le ponton avec son sac', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12')
    inv.hum(B, 19.0, 14.8, 0, 'marche', 'plaisancier : rejoint son bateau', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10', z0=zp)
    inv.hum(B, 28.4, 14.8, 180, 'marche', 'couple : promenade sur le ponton', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22', z0=zp)
    inv.hum(B, fx[0] + 2.5, py0 - 5.6, 0, 'penche', 'skipper : rince le pont au jet', haut='#f2f2ee', bas='#2d3646', cheveux='#2a2d31', z0=zq + 0.9)
    inv.obj('capitainerie (comptoir, rayon gilets)', 1); inv.obj('travelift + voilier en sangles', 1); inv.obj('ponton principal + 4 doigts + passerelle', 1); inv.obj('5 bateaux (voiliers et yachts)', 5); inv.obj('route d\'accès, barrière, parking 4 places (2 voitures), cheminement piéton', 1)
    return dict(LX=LX, LY=LY, haut_max=9.0, bas=-2.0)


def scene_bornes5(B, inv, graine=11):
    LX, LY = 32.0, 26.0
    rnd = random.Random(graine)
    blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012); noir = paint('#25282d', 0.6, bev=0.01); vert = paint('#2fa35a', 0.5, bev=0.01)
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse()
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX, gaps=((1.5, 5.0), (25.5, 29.0)))
    fleche(B, 13.5, 6.0, 0.0, Lg=2.6); fleche(B, 27.2, 5.2, -90.0)
    B.box(gazon, 0.0, LX, LY - 2.2, LY, 0.0, 0.16); B.box(gazon, 0.0, 1.6, 3.6, LY - 2.2, 0.0, 0.16)
    for (tx, ty, th, tr) in ((0.9, 10.0, 5.0, 1.4), (0.9, 19.0, 5.4, 1.5), (7.0, LY - 1.1, 5.2, 1.5), (17.0, LY - 1.1, 5.6, 1.6), (26.0, LY - 1.1, 5.0, 1.4)): L.arbre(B, tx, ty, th, tr, 0.16, graine=int(tx + ty) % 5 + 1)
    # --- épi à 60 degrés strictement identique des deux côtés, cul à cul de part et d'autre de l'îlot de chargeurs ---
    ym = 14.2; iy0, iy1 = ym - 0.8, ym + 0.8; P = 3.6; xr = [8.0 + P * i for i in range(4)]; GAP = 0.8; ANG = 60.0
    ilot = concrete('#c9c6bc')
    B.box(ilot, xr[0] - 2.2, xr[-1] + 2.2, iy0, iy1, 0.0, 0.16)
    ca, sa = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
    LM = 5.6
    for i in range(5):               # lignes de places : 60 degrés, même longueur, des deux côtés
        xl = xr[0] - P / 2 + P * i
        L.trait(B, xl, iy0 - GAP + 0.35, xl + ca * LM, iy0 - GAP + 0.35 - sa * LM, 0.14, '#f0eee6')
        L.trait(B, xl, iy1 + GAP - 0.35, xl + ca * LM, iy1 + GAP - 0.35 + sa * LM, 0.14, '#f0eee6')
    for x in xr: tesla_post(B, x, ym, 0.0)
    inv.obj('4 chargeurs fins blancs/rouges sur l\'îlot central, 8 places en épi à 60 degrés cul à cul', 4)
    def voit(i, cote, col, kind, branche):
        yawv = -ANG if cote < 0 else ANG; nx, ny = ca, (-sa if cote < 0 else sa)
        ry_ = iy0 - GAP if cote < 0 else iy1 + GAP; hl = {'citadine': 1.98, 'berline': 2.3, 'suv': 2.27, 'break': 2.3, 'utilitaire': 2.5}[kind]
        cx, cy = xr[i] + nx * hl, ry_ + ny * hl
        L.voiture(B, cx, cy, yaw=yawv, couleur=col, kind=kind, ev=True); inv.veh(kind + ' ' + col, cx, cy, yawv, 'en charge' if branche else 'garée')
        if branche:   # un câble noir visible par voiture branchée : du fût à la prise arrière gauche
            lx_, ly_ = -ny, nx
            px_, py_ = xr[i] + lx_ * 0.62, ry_ + ly_ * 0.62
            cable(B, [(xr[i] + 0.02, ym + cote * 0.17, 1.1), (xr[i] + 0.05, ym + cote * 0.45, 0.45), (xr[i] + 0.3 * (px_ - xr[i]) + 0.05, (ym + cote * 0.45 + py_) / 2, 0.05), (px_, py_ + cote * 0.12, 0.35), (px_, py_ + cote * 0.02, 0.74)], 0.032)
        return cx, cy
    voit(1, -1, '#e8ecef', 'berline', True); voit(3, -1, '#2f4f6f', 'suv', True)
    voit(0, 1, '#b33a32', 'citadine', True); voit(2, 1, '#d8cf9a', 'break', True)
    voit(3, 1, '#4a4f55', 'citadine', False); voit(0, -1, '#7fa27a', 'citadine', False)
    L.voiture(B, 9.0, 6.0, yaw=0.0, couleur='#e9833a', kind='citadine', ev=True); inv.veh('citadine orange', 9.0, 6.0, 0, 'arrive sur l\'allée, cherche une place')
    # --- local technique discret, au fond à droite ---
    tx0, tx1, ty0, ty1, th = 24.0, 30.2, 19.0, 22.8, 3.2
    tmur = paint('#c9ccd0', 0.55, bev=0.01)
    B.box(concrete('#a8abaf', joints=2.0), tx0, tx1, ty0, ty1, 0.0, 0.16)
    B.box(tmur, tx0, tx1, ty1, ty1 + 0.25, 0.0, th); B.box(tmur, tx1, tx1 + 0.25, ty0, ty1 + 0.25, 0.0, th); B.box(vert, tx0, tx1, ty1 - 0.01, ty1 + 0.27, th - 0.5, th - 0.28)
    B.box(paint('#6e7379', 0.5, bev=0.02), tx0 - 0.3, tx1 + 0.4, ty1 - 1.4, ty1 + 0.4, th, th + 0.3); B.box(paint('#c9cdd1', 0.5, bev=0.01), tx0 - 0.3, tx1 + 0.4, ty1 - 1.4, ty1 + 0.4, th + 0.3, th + 0.45)
    B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0.015), tx0 + 0.6, tx0 + 2.4, ty1 - 1.5, ty1 - 0.4, 0.16, 1.8)
    for i in range(3): B.box(paint('#d8dde2', 0.4, metal=0.4, bev=0.01), tx0 + 3.0 + i * 1.0, tx0 + 3.9 + i * 1.0, ty1 - 0.9, ty1 - 0.3, 0.16, 2.1); B.box(glow('#6dffb0' if i != 1 else '#ffb23a', 1.5), tx0 + 3.2 + i * 1.0, tx0 + 3.3 + i * 1.0, ty1 - 0.93, ty1 - 0.9, 1.9, 2.0)
    inv.hum(B, tx0 + 4.5, ty1 - 2.0, -90, 'travail', 'technicien : contrôle une armoire électrique', haut='#2b6cb0', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.obj('local technique en coupe (transformateur, armoires)', 1)
    # --- humains : 6 ---
    inv.hum(B, xr[1] + 0.5, ym - 0.1, -90, 'tient', 'branche le câble sur la berline blanche', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    inv.hum(B, xr[2] + 0.55, ym + 0.1, 90, 'tel', 'attend, regarde son téléphone (break crème en charge)', haut='#d65a2a', bas='#33384a', f=True, coiffure='long', cheveux='#2a1d12')
    inv.hum(B, xr[3] + 1.6, ym - 0.1, 0, 'marche', 'rejoint son SUV bleu en charge', haut='#e0b84a', bas='#33384a', cheveux='#2a2d31')
    inv.hum(B, 14.0, 8.0, 0, 'marche', 'rejoint sa voiture le long de l\'allée', haut='#3b6f55', bas='#33384a', f=True, coiffure='queue', cheveux='#5a3a22')
    inv.hum(B, xr[0] - 0.7, ym + 0.1, 90, 'tient', 'débranche la citadine rouge', haut='#7a6f9a', bas='#3a3f4a', cheveux='#241a10')
    L.lampadaire(B, xr[0] - 1.9, ym, 6.5, yaw=0); L.lampadaire(B, xr[-1] + 1.9, ym, 6.5, yaw=0)
    inv.obj('route d\'accès + entrée/sortie fléchées', 1)
    return dict(LX=LX, LY=LY, haut_max=6.0)


def scene_station5(B, inv, graine=7):
    LX, LY = 36.0, 24.0
    rnd = random.Random(graine)
    bleu = paint('#1f5fbf', 0.35, coat=0.6, bev=0.015); jaune = paint('#f2b21a', 0.35, coat=0.5, bev=0.012); blanc = paint('#eceae4', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); noir = paint('#25282d', 0.6, bev=0.01)
    asph = asphalt(); flanc = concrete('#aaa8a0'); gazon = pelouse()
    dalle_sol(B, LX, LY, asph, 0.8, 0.0, asph, flanc)
    route_front(B, LX, ry=3.0, gaps=((14.0, 18.0), (27.0, 31.0)))
    fleche(B, 16.0, 8.8, 90.0); fleche(B, 29.0, 5.0, -90.0)
    B.box(gazon, 0.0, LX, LY - 2.0, LY, 0.0, 0.16); B.box(gazon, 0.0, 1.8, 3.6, LY - 2.0, 0.0, 0.16)
    for (tx, ty, th, tr) in ((0.9, 8.5, 5.0, 1.4), (0.9, 19.0, 5.4, 1.5), (9.0, LY - 1.0, 5.4, 1.5), (21.0, LY - 1.0, 5.0, 1.4)): L.arbre(B, tx, ty, th, tr, 0.16, graine=int(tx + ty) % 5 + 1)
    # --- îlots (2 x 3 pompes) sous un auvent à cadre jaune (sans toit : on voit tout) ---
    ilot = concrete('#c9c6bc'); bord = paint('#f2b21a', 0.6, bev=0.01)
    px = (5.2, 8.9, 12.6); iys = (8.0, 13.0)
    for iy in iys:
        B.box(ilot, 3.4, 14.4, iy - 0.6, iy + 0.6, 0.0, 0.16); B.box(bord, 3.4, 14.4, iy - 0.6, iy - 0.58, 0.0, 0.16)
        for ix in px: pompe(B, ix, iy, 0.0)
        for ix in (3.7, 14.1): L.bollard(B, ix, iy, 0.16)
    zc, cxa, cxb, cya, cyb = 5.2, 2.2, 15.4, 4.0, 17.0
    for (cx, cy) in ((2.6, 4.15), (8.8, 4.15), (15.0, 4.15), (2.6, 16.85), (8.8, 16.85), (15.0, 16.85)):
        if True: B.box(blanc, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.0, zc)
    for cy in (cya, cyb): B.box(jaune, cxa, cxb, cy - 0.17, cy + 0.17, zc, zc + 0.5); B.box(blanc, cxa, cxb, cy - 0.18, cy + 0.18, zc + 0.5, zc + 0.58)
    B.box(paint('#eef0f2', 0.5, bev=0.01), cxa, cxb, 11.6, cyb + 0.17, zc + 0.58, zc + 0.7)      # toit plat de l'auvent, coupé côté route (coupe) : le plein reste visible
    for cx in (cxa, cxb): B.box(jaune, cx - 0.17, cx + 0.17, cya + 0.17, cyb - 0.17, zc, zc + 0.5); B.box(blanc, cx - 0.18, cx + 0.18, cya + 0.17, cyb - 0.17, zc + 0.5, zc + 0.58)
    # --- voiture à la pompe (voie avant) et voiture qui arrive ---
    L.voiture(B, 7.6, 10.6, yaw=0.0, couleur='#b33a32', kind='citadine'); inv.veh('citadine rouge', 7.6, 10.6, 0, 'fait le plein (entre les deux îlots)')
    h = inv.hum(B, 7.2, 9.15, 90, 'tient', 'automobiliste : fait le plein (pistolet dans le réservoir)', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10')
    pistolet(B, h['main_d'] + L.Vector((0, 0.12, 0)), (0, 1, -0.3))
    tuyau(B, [(8.9, 8.45, 0.55), (8.6, 8.8, 0.1), (7.9, 9.0, 0.1), tuple(h['main_d'] + L.Vector((0, 0.03, 0)))], 0.028, '#2a2d31')
    L.voiture(B, 16.0, 5.0, yaw=90.0, couleur='#e9833a', kind='citadine'); inv.veh('citadine orange', 16.0, 5.0, 90, 'entre dans la station (entrée)')
    # --- boutique en coupe, grande, aérée (fond droit) ---
    bx0, bx1, by0, by1, bh = 21.0, 34.0, 9.5, 21.0, 3.6
    sol_b = carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6); murb = paint('#eeece6', 0.55, bev=0.01); murb_in = paint('#d9d6cc', 0.6, bev=0.01)
    B.box(sol_b, bx0, bx1, by0, by1, 0.0, 0.16)
    B.box(murb, bx0 - 0.25, bx0, by0, by1, 0.0, bh); B.box(murb, bx0 - 0.25, bx1, by1, by1 + 0.25, 0.0, bh)
    B.box(bleu, bx0 - 0.27, bx0 + 0.01, by0, by1, bh - 0.55, bh - 0.3); B.box(bleu, bx0 - 0.27, bx1, by1 - 0.01, by1 + 0.27, bh - 0.55, bh - 0.3)
    B.box(murb_in, bx0, bx0 + 0.04, by0, by1, 0.16, bh); B.box(murb_in, bx0, bx1, by1 - 0.04, by1, 0.16, bh)
    fenetre_h(B, by1 + 0.12, bx0 + 1.2, bx0 + 4.5, 1.0, 2.6, 'x', vit, gris, 0.2)
    rg = paint('#6e7379', 0.5, bev=0.02); rt = paint('#c9cdd1', 0.5, bev=0.01)
    B.box(rg, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh, bh + 0.35); B.box(rg, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh, bh + 0.35)
    B.box(rt, bx0 - 0.4, bx0 + 2.6, by0, by1 + 0.4, bh + 0.35, bh + 0.5); B.box(rt, bx0 + 2.6, bx1, by1 - 2.6, by1 + 0.4, bh + 0.35, bh + 0.5)
    B.box(jaune, bx0 - 0.4, bx0 + 2.6, by0 - 0.04, by0 + 0.03, bh - 0.02, bh + 0.5)
    for i in range(4):     # réfrigérateurs le long du mur gauche (chambre froide ouverte : produits visibles)
        yy = by0 + 1.2 + i * 2.1
        B.box(paint('#c9d0d6', 0.4, metal=0.5, bev=0.01), bx0 + 0.04, bx0 + 0.4, yy, yy + 1.7, 0.16, 2.2)
        for j in range(5): B.box(paint('#aeb4ba', 0.4, metal=0.6, bev=0), bx0 + 0.4, bx0 + 0.95, yy + 0.03, yy + 1.67, 0.34 + j * 0.34 - 0.03, 0.34 + j * 0.34)
        for yb_ in (yy, yy + 1.65): B.box(paint('#9aa1a8', 0.4, metal=0.6, bev=0), bx0 + 0.04, bx0 + 0.95, yb_, yb_ + 0.05, 0.16, 2.2)
        B.box(glow('#dff4ff', 2.2), bx0 + 0.04, bx0 + 0.95, yy + 0.05, yy + 1.65, 2.2, 2.28)
        for j in range(5):
            for q in range(5):
                c = rnd.choice(['#8fa3b5', '#b9c6d0', '#7e9488', '#d4cdbf', '#c9b79c', '#a8574a'])
                B.box(paint(c, 0.4, bev=0), bx0 + 0.45, bx0 + 0.85, yy + 0.08 + q * 0.31, yy + 0.08 + q * 0.31 + 0.17, 0.4 + j * 0.34, 0.4 + j * 0.34 + 0.24)
    etagere(B, bx0 + 4.2, 13.2, bx0 + 9.4, 13.7, 0.16, 4, 1.7, prod=['#8fa3b5', '#6f8aa0', '#b9c6d0', '#d4cdbf', '#7e9488'], graine=3); etagere(B, bx0 + 4.2, 16.2, bx0 + 9.4, 16.7, 0.16, 4, 1.7, prod=['#c9b79c', '#b8a58a', '#d9cfae', '#a8574a', '#8a7a5e'], graine=4)
    cx0, cx1, cy0, cy1 = bx0 + 9.4, bx0 + 12.6, by1 - 2.3, by1 - 1.2       # comptoir de caisse au fond droit
    B.box(paint('#e9e5da', 0.4, bev=0.02), cx0, cx1, cy0, cy1, 0.16, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), cx0 - 0.03, cx1 + 0.03, cy0 - 0.03, cy1 + 0.03, 1.05, 1.1)
    B.box(noir, cx0 + 0.6, cx0 + 1.1, cy0 + 0.3, cy0 + 0.7, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), cx0 + 0.62, cx0 + 1.08, cy0 + 0.26, cy0 + 0.3, 1.18, 1.4)
    B.box(paint('#c9a46a', 0.7, bev=0), cx1 - 1.6, cx1 - 0.6, by1 - 0.9, by1 - 0.2, 0.16, 0.95) if False else None
    inv.hum(B, cx0 + 1.6, by1 - 0.65, -90, 'tient', 'caissier : encaisse un client', haut='#2b6cb0', bas='#2a2f3a', casquette='#2b6cb0')
    inv.hum(B, cx0 + 1.6, cy0 - 0.9, 90, 'tient', 'client : paie à la caisse', haut='#8b3d3d', bas='#33384a', cheveux='#2a1d12', f=True, coiffure='queue')
    inv.hum(B, bx0 + 1.9, 15.2, 180, 'tient', 'client : choisit une boisson au frigo', haut='#3b6f55', bas='#33384a', cheveux='#2a2d31')
    # --- compresseur d'air unique, au bord de la voie, devant la boutique ---
    B.box(bleu, 22.7, 23.2, 4.9, 5.4, 0.0, 1.4); B.box(vit, 22.75, 23.15, 4.88, 4.9, 0.9, 1.3); tuyau(B, [(22.95, 5.4, 0.7), (23.5, 5.9, 0.12), (24.2, 5.6, 0.1)], 0.025)
    inv.obj('compresseur d\'air (1)', 1)
    L.lampadaire(B, 26.0, 3.9, 6.5, yaw=90); L.poubelle(B, 20.0, 8.6, 0.0)
    # pylône de prix sans texte
    B.cyl(paint('#4a4f55', 0.5, metal=0.5, bev=0), (0.9, 5.2, 0.0), (0.9, 5.2, 7.0), 0.12, 0.12, 8); B.box(bleu, 0.3, 1.5, 4.9, 5.5, 5.4, 8.4)
    for k_, cc in enumerate(('#3da35d', '#f2c230', '#2a2d31')):   # tableau des prix : 3 carburants (pastille de couleur + afficheur lumineux), sans chiffres
        zz = 7.7 - k_ * 0.95
        B.box(paint(cc, 0.5, bev=0), 0.4, 0.8, 4.86, 4.9, zz, zz + 0.6); B.box(glow('#ffd36a', 2.2), 0.9, 1.4, 4.86, 4.9, zz + 0.1, zz + 0.5)
    inv.obj('auvent jaune, 6 pompes sur 2 îlots', 1); inv.obj('boutique en coupe : 4 frigos, 2 gondoles, caisse', 1)
    return dict(LX=LX, LY=LY, haut_max=8.4)




def scene_marina5(B, inv, graine=3):
    LX, LY = 38.0, 26.0
    xq = 12.5; zq = -0.75; zp = -0.4; ry = 3.0
    beton = concrete('#bdbab1', joints=3.0); beton_f = concrete('#aaa8a0'); gazon = pelouse(); trottoir = concrete('#cfccc3', joints=1.5)
    blanc = paint('#eceae4', 0.5, bev=0.012); bleu = paint('#2b6cb0', 0.4, bev=0.012); gris = paint('#8b9097', 0.45, bev=0.012)
    vit = verre('#14212c'); inox = metal('#b7bcc1', 0.3); noir = paint('#25282d', 0.6, bev=0.01)
    # --- terre-plein (route, parking, aire de levage) et bassin ---
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -2.0, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.0, zq)
    route_front(B, xq, ry=ry, gaps=((10.0, 12.0),))
    B.box(trottoir, 10.0, 12.0, ry + 0.3, 14.0, 0.0, 0.03); B.box(trottoir, 10.0, xq, 14.0, 15.6, 0.0, 0.03)       # cheminement piéton jusqu'à la passerelle
    barriere(B, 9.3, 3.7, 0.0)
    for yy in (6.0, 9.5, 18.0, 22.5): L.bollard(B, xq - 0.55, yy, 0.0, 0.45, '#2a2d31')
    B.box(gazon, 0.0, 1.5, ry + 0.4, LY, 0.0, 0.1); haie(B, 0.4, ry + 0.6, 0.4, 10.0, 0.9, 0.7, 0.1)
    L.arbre(B, 0.9, 7.5, 5.0, 1.5, 0.1, graine=2); L.arbre(B, 0.9, 18.2, 5.0, 1.5, 0.1, graine=3)
    # --- parking : 4 places perpendiculaires, 2 voitures ---
    for xx in (1.9, 4.5, 7.1, 9.7): L.trait(B, xx, ry + 0.9, xx, ry + 5.3, 0.12, '#e6e4dc')
    L.voiture(B, 3.2, ry + 3.1, yaw=90.0, couleur='#3a6f8a', kind='citadine'); inv.veh('citadine bleue', 3.2, ry + 3.1, 90, 'garée au parking du port')
    L.voiture(B, 8.4, ry + 3.1, yaw=90.0, couleur='#ecedee', kind='break'); inv.veh('break blanc', 8.4, ry + 3.1, 90, 'garé au parking du port')
    # --- aire de levage : travelift + voilier en sangles ---
    L.voilier(B, 5.0, 13.6, yaw=90.0, L=7.8, couleur='#d9dde2', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=1.35)
    travelift(B, 5.0, 9.8, 17.4, h=5.2, larg=5.2)
    for yy in (12.4, 14.8):
        B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 - 0.3, yy, 4.6), (5.0 - 1.55, yy, 2.5), (5.0 - 1.4, yy, 1.55)], 0.05, seg=4); B.tube(paint('#e8851f', 0.8, bev=0), [(5.0 + 0.3, yy, 4.6), (5.0 + 1.55, yy, 2.5), (5.0 + 1.4, yy, 1.55)], 0.05, seg=4)
    inv.hum(B, 9.6, 12.6, 180, 'tient', 'conducteur de travelift : debout, télécommande en main, surveille les sangles', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    # --- capitainerie (coupe) au fond ---
    with B.at(0.0, 0.0, 0.0):
        cx0, cx1, cy0, cy1, ch = 0.8, 11.4, 18.6, 25.4, 3.6
        B.box(carrelage('#e4e1d8', '#cfcbbf', '#9a968b', 0.6), cx0, cx1, cy0, cy1, 0.0, 0.14)
        B.box(blanc, cx0 - 0.25, cx0, cy0, cy1 + 0.25, 0.0, ch); B.box(blanc, cx0 - 0.25, cx1, cy1, cy1 + 0.25, 0.0, ch)
        B.box(bleu, cx0 - 0.27, cx0 + 0.01, cy0, cy1 + 0.27, ch - 0.55, ch - 0.25); B.box(bleu, cx0 - 0.27, cx1, cy1 - 0.01, cy1 + 0.27, ch - 0.55, ch - 0.25)
        B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx0 + 0.04, cy0, cy1, 0.14, ch - 0.55); B.box(paint('#dcd8cc', 0.6, bev=0.01), cx0, cx1, cy1 - 0.04, cy1, 0.14, ch - 0.55)
        fenetre_h(B, cy1 + 0.12, cx0 + 4.0, cx0 + 7.0, 1.0, 2.6, 'x', vit, gris, 0.2)
        B.box(paint('#6e7379', 0.5, bev=0.02), cx0 - 0.4, cx0 + 3.0, cy0, cy1 + 0.4, ch, ch + 0.3); B.box(blanc, cx0 - 0.4, cx0 + 3.0, cy0, cy1 + 0.4, ch + 0.3, ch + 0.45)
        B.box(paint('#d9d6cc', 0.5, bev=0.02), 3.8, 8.6, 23.2, 24.2, 0.14, 1.05); B.box(paint('#3a3f48', 0.5, bev=0.01), 3.77, 8.63, 23.17, 24.23, 1.05, 1.1)
        B.box(noir, 4.6, 5.3, 23.4, 24.0, 1.1, 1.45); B.box(glow('#7fd0ff', 1.4), 4.62, 5.28, 23.38, 23.42, 1.18, 1.4)
        etagere(B, 1.0, 20.4, 1.5, 24.0, 0.14, 4, 2.0, prod=['#e8561c', '#f2f2ee', '#2b6cb0', '#f2c230'], graine=3)
        L.banc(B, 6.4, 19.8, yaw=0.0, z0=0.14, L=1.5); L.poubelle(B, 10.4, 19.6, 0.14)
        inv.hum(B, 6.2, 22.2, 90, 'travail', 'capitaine de port : renseigne un plaisancier au comptoir', haut='#2b3a5a', bas='#2a2f3a', casquette='#2b3a5a', manches='long')
        inv.hum(B, 6.0, 25.0, -90, 'tient', 'maître de port : derrière le comptoir, registre en main', haut='#f2f2ee', bas='#2a2f3a', casquette='#2b3a5a') if False else None
    # --- pontons : passerelle, ponton principal, 4 doigts largement espacés ---
    py0, py1 = 14.0, 15.6
    ponton(B, xq, LX - 1.4, py0, py1, zp)
    B.prism_xz(paint('#9aa0a6', 0.5, metal=0.7, bev=0.01), [(xq - 0.2, 0.05), (xq + 3.3, zp), (xq + 3.3, zp - 0.07), (xq - 0.2, -0.02)], py0 + 0.1, py1 - 0.1)
    fx = [17.0 + 5.8 * i for i in range(4)]
    for xx in fx:
        ponton(B, xx - 0.28, xx + 0.28, py1, py1 + 8.2, zp, 0.34); taquet(B, xx, py1 + 3.0, zp, 90)
        ponton(B, xx - 0.28, xx + 0.28, py0 - 8.2, py0, zp, 0.34); taquet(B, xx, py0 - 3.0, zp, 90)
    for xx in (20.0, 32.0): borne_quai(B, xx, py1 - 0.1, zp)
    # --- 5 bateaux, larges espaces ---
    cfg_front = [('v', 8.8, '#1f3c6e', '#e9e6dc'), None, ('y', 9.0, '#3a3f48', '#e9e6dc'), None]
    cfg_back = [None, ('y', 8.6, '#e9e6dc', '#8a2b2b'), None, ('v', 8.2, '#2d6a4f', '#e9e6dc')]
    for i, cfg in enumerate(cfg_front):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.8
        (L.voilier if k == 'v' else L.yacht)(B, xc, py0 - 0.5 - Lb / 2 + 0.2, yaw=-90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py0 - 0.5 - Lb / 2, -90, 'amarré au ponton')
    for i, cfg in enumerate(cfg_back):
        if not cfg: continue
        k, Lb, c1, c2 = cfg; xc = fx[i] + 2.8
        (L.voilier if k == 'v' else L.yacht)(B, xc, py1 + 0.5 + Lb / 2 - 0.2, yaw=90.0, L=Lb, couleur=c1, filet=c2, z0=zq)
        inv.veh(('voilier ' if k == 'v' else 'yacht ') + '%.1f m' % Lb, xc, py1 + 0.5 + Lb / 2, 90, 'amarré au ponton')
    # --- humains : 5 ---
    inv.hum(B, 11.2, 8.0, 90, 'porte', 'plaisancier : remonte du parking vers le ponton avec son sac', haut='#e0b84a', bas='#33384a', cheveux='#2a1d12')
    inv.hum(B, 19.0, 14.8, 0, 'marche', 'plaisancier : rejoint son bateau', haut='#4a6a8a', bas='#2d3646', cheveux='#241a10', z0=zp)
    inv.hum(B, 29.4, 14.8, 180, 'marche', 'couple : promenade sur le ponton', haut='#8b3d3d', bas='#3a4a63', f=True, coiffure='long', cheveux='#5a3a22', z0=zp)
    inv.hum(B, fx[0] + 2.8, py0 - 5.6, 0, 'penche', 'skipper : rince le pont au jet', haut='#f2f2ee', bas='#2d3646', cheveux='#2a2d31', z0=zq + 0.9)
    inv.obj('capitainerie (comptoir, rayon gilets)', 1); inv.obj('travelift + voilier en sangles', 1); inv.obj('ponton principal + 4 doigts + passerelle', 1); inv.obj('5 bateaux (voiliers et yachts)', 5); inv.obj('route d\'accès, barrière, parking 4 places (2 voitures), cheminement piéton', 1)
    return dict(LX=LX, LY=LY, haut_max=9.0, bas=-2.0)




def scene_chantier5(B, inv, graine=5):
    LX, LY = 40.0, 26.0
    rnd = random.Random(graine)
    beton = concrete('#b8b6ae', joints=4.0); beton_f = concrete('#aaa8a0'); jaune = paint('#f2b21a', 0.4, coat=0.4, bev=0.015); gris_h = bardage('#8f969c', 0.25); blanc = paint('#eceae4', 0.4, bev=0.012)
    toit = toit_bac('#7e858c'); acier = paint('#8c949c', 0.5, metal=0.8, bev=0.01); noir = paint('#25282d', 0.6, bev=0.01); vit = verre('#14212c'); gazon = pelouse()
    xq = 34.0; zq = -0.55; ry = 3.4
    B.box(asphalt(), 0.0, xq, 0.0, ry, -0.15, 0.0); B.box(beton, 0.0, xq, ry, LY, -0.15, 0.0); B.box(beton_f, 0.0, xq, 0.0, LY, -1.9, -0.15)
    B.box(eau(), xq, LX, 0.0, LY, -2.6, zq)
    route_front(B, xq, ry=ry, gaps=((8.6, 13.0), (21.0, 33.9)))
    fleche(B, 9.8, 5.2, 90.0); fleche(B, 11.8, 5.2, -90.0)
    for xx in (8.4, 13.2): B.box(paint('#f2b21a', 0.5, bev=0), xx - 0.12, xx + 0.12, 3.8, 4.05, 0.0, 1.3)
    barriere(B, 7.9, 3.9, 0.0)
    for yy in (14.0, 20.0, 24.0): L.bollard(B, xq - 0.5, yy, 0.0, 0.5, '#2a2d31')
    for i in range(4): B.box(paint('#2a2d31', 0.7, bev=0.01), xq - 0.08, xq - 0.0, 2.0 + i * 5.2, 2.5 + i * 5.2, -1.1, -0.2) if False else None
    B.box(gazon, 0.0, 1.2, ry + 0.4, 12.0, 0.0, 0.12); L.arbre(B, 0.8, 6.2, 5.0, 1.4, 0.12, graine=2)
    # --- grand hall en coupe : pignon gauche x=0.5, long pan arrière y=hy1 ---
    hx0, hx1, hy0, hy1, he, hr = 0.5, 21.5, 12.6, 24.0, 7.0, 9.4
    pv = paint('#8a9097', 0.5, metal=0.6, bev=0.015); ym = (hy0 + hy1) / 2
    B.box(concrete('#a8abaf', joints=2.5), hx0, hx1, hy0, hy1, 0.0, 0.14)
    B.box(gris_h, hx0 - 0.25, hx0, hy0, hy1 + 0.25, 0.0, he); B.box(gris_h, hx0 - 0.25, hx1, hy1, hy1 + 0.25, 0.0, he)
    B.prism_yz(gris_h, [(hy0, he), (hy1 + 0.25, he), (ym, hr)], hx0 - 0.25, hx0)
    for yy in (hy0 + 2.2, hy0 + 5.2): fenetre_h(B, hx0 - 0.12, yy, yy + 2.0, 3.6, 5.0, 'y', vit, pv, 0.2)
    B.box(paint('#d9dde2', 0.5, bev=0.01), hx0 - 0.28, hx0 + 0.02, hy0 + 0.8, hy0 + 4.2, 0.0, 4.2)
    for z in (0.8, 1.6, 2.4, 3.2): B.box(paint('#b0b5ba', 0.4, bev=0), hx0 - 0.29, hx0 + 0.03, hy0 + 0.8, hy0 + 4.2, z, z + 0.03)
    for xx in (0.8, 5.8, 10.8, 15.8, 20.2):    # portiques : poteaux arrière ; à l'avant seulement aux deux pignons (le hull reste dégagé)
        B.box(pv, xx - 0.14, xx + 0.14, hy1 - 0.14, hy1 + 0.14, 0.0, he)
        if xx in (0.8, 20.2): B.box(pv, xx - 0.14, xx + 0.14, hy0 - 0.14, hy0 + 0.14, 0.0, he)
        B.tube(pv, [(xx, hy0, he), (xx, ym, hr)], 0.12, seg=4); B.tube(pv, [(xx, hy1, he), (xx, ym, hr)], 0.12, seg=4)
        if xx not in (0.8, 20.2): B.tube(pv, [(xx, hy0, he), (xx, hy0 + 1.4, he - 1.4)], 0.07, seg=4)
    for xx in (0.8, 20.2): B.tube(pv, [(xx, hy0, 3.2), (xx, hy0 + 1.4, he)], 0.06, seg=4)
    B.tube(pv, [(hx0, ym, hr), (hx1, ym, hr)], 0.1, seg=4)
    for yy in (hy0, hy1): B.tube(pv, [(hx0, yy, he), (hx1, yy, he)], 0.1, seg=4)
    B.quad(toit, (hx0 - 0.3, ym, hr + 0.06), (hx1 + 0.4, ym, hr + 0.06), (hx1 + 0.4, hy1 + 0.35, he + 0.06), (hx0 - 0.3, hy1 + 0.35, he + 0.06))
    # pont roulant : chemins de roulement sous la couverture, pont jaune, chariot, tôle suspendue
    zr = 5.5
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(paint('#6e7379', 0.5, metal=0.7, bev=0.01), hx0 + 0.3, hx1 - 0.3, yy - 0.12, yy + 0.12, zr - 0.25, zr)
    xb_ = 1.9
    B.box(jaune, xb_ - 0.25, xb_ + 0.25, hy0 + 0.1, hy1 - 0.3, zr, zr + 0.6)
    for yy in (hy0 + 0.35, hy1 - 0.55): B.box(jaune, xb_ - 0.5, xb_ + 0.5, yy - 0.3, yy + 0.3, zr - 0.2, zr + 0.7)
    B.box(paint('#3a3f48', 0.6, bev=0.01), xb_ - 0.45, xb_ + 0.45, 13.9, 14.8, zr - 0.5, zr)
    B.box(paint('#8c949c', 0.5, metal=0.9, bev=0.01), xb_ - 0.9, xb_ + 0.9, 13.6, 15.1, 3.5, 3.62)
    for (a, b) in ((xb_ - 0.8, 13.7), (xb_ + 0.8, 13.7), (xb_ - 0.8, 15.0), (xb_ + 0.8, 15.0)): B.tube(noir, [(xb_, 14.35, zr - 0.5), (a, b, 3.62)], 0.012, seg=3)
    # coque en construction (au milieu du hall) et échafaudage devant son flanc
    hx, hy = 3.2, 18.3
    with B.at(hx, hy, 0.14):
        coque_chantier(B, L=15.0, Bm=5.0, H=2.9, z0=0.6, plaque_u=0.55)
    echafaudage(B, 9.2, 13.4, 13.9, 2.4, (1.1,), 0.95, 2.1)
    # poste à souder identifiable : machine jaune sur roues, dévidoir de câble, deux bouteilles de gaz (bleue et rouge)
    B.box(paint('#f2b21a', 0.45, bev=0.02), 18.0, 19.2, 12.9, 13.7, 0.34, 1.15); B.box(paint('#2a2d31', 0.6, bev=0.01), 18.0, 19.2, 12.88, 12.9, 0.7, 1.0); B.box(glow('#7fe0a0', 1.4), 18.1, 18.3, 12.86, 12.88, 0.9, 1.0)
    for wx in (18.2, 19.0): B.cyl(paint('#25282d', 0.7, bev=0), (wx, 12.8, 0.3), (wx, 13.8, 0.3), 0.18, 0.18, 10)
    B.cyl(paint('#25282d', 0.7, bev=0), (19.2, 13.3, 1.15), (19.2, 13.3, 1.15), 0.0, 0.0, 3) if False else None
    for k_, cc in enumerate(('#2f78c4', '#c9262a')): B.cyl(paint(cc, 0.4, metal=0.5, bev=0), (17.5, 12.9 + k_ * 0.4, 0.14), (17.5, 12.9 + k_ * 0.4, 1.5), 0.11, 0.11, 10)
    tuyau(B, [(18.6, 13.7, 1.0), (18.9, 14.3, 0.2), (19.6, 14.6, 0.05), (20.2, 14.2, 0.05)], 0.03, '#d6452f')
    for z in range(4): B.box(paint('#8c949c', 0.5, metal=0.8, bev=0.01), 18.0, 20.4, 22.0, 23.4, 0.14 + z * 0.12, 0.26 + z * 0.12)      # une pile de tôles
    # --- cale de lancement ; voilier sur chariot ; portique A ---
    cy0, cy1 = 5.0, 11.6
    B.prism_xz(concrete('#a7aaac', joints=2.0, name='cale'), [(26.0, 0.012), (xq + 0.5, 0.012), (xq + 5.5, -2.3), (26.0, -0.3)], cy0, cy1)
    rail = paint('#6e7379', 0.4, metal=0.8, bev=0.01)
    for yy in (cy0 + 0.6, cy1 - 0.6): B.tube(rail, [(26.0, yy, 0.05), (xq - 0.4, yy, 0.05), (xq + 4.2, yy, -1.62)], 0.07, seg=4)
    for i in range(10):
        xx = 26.4 + i * 0.95; zz = 0.0 if xx < xq else -(xx - xq) * 0.45
        if xx < xq + 4.6: B.box(paint('#4a4f55', 0.7, bev=0), xx, xx + 0.22, cy0 + 0.35, cy1 - 0.35, zz - 0.01, zz + 0.06)
    L.voilier(B, 30.0, (cy0 + cy1) / 2, yaw=0.0, L=9.0, couleur='#e9ecef', filet='#8a2b2b', bache='#8a2b2b', cale=True, z0=0.12)
    for xx in (27.4, 32.0): B.box(jaune, xx - 0.3, xx + 0.3, cy0 + 0.1, cy1 - 0.1, 0.16, 0.5); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy0 + 0.25, cy0 + 0.75, 0.05, 0.2); B.box(paint('#3a3f48', 0.6, bev=0.01), xx - 0.7, xx + 0.7, cy1 - 0.75, cy1 - 0.25, 0.05, 0.2)
    for xx in (27.4, 29.7, 32.0):
        for sd in (cy0 + 0.35, cy1 - 0.35): B.tube(paint('#c88a1a', 0.5, bev=0), [(xx, sd, 0.14), (xx, sd + (0.5 if sd < 7 else -0.5), 1.7)], 0.045, seg=4)
    portique_A(B, 29.7, cy0 - 0.8, cy1 + 0.8, h=6.4)
    # --- bungalow, conteneurs, chariot élévateur avec cariste, bateaux à l'eau ---
    portacabin(B, 26.0, 16.0, 31.5, 18.8, 0.0)
    def tins(Bb):
        for k in (0, 1): Bb.box(decking('#8a6a45', 'X', 0.2), 1.35 + 0.0, 1.95, -0.5 + k * 0.0 - 0.0, 0.5, 0.2 + k * 0.38, 0.54 + k * 0.38) if False else None
    chariot_elevateur(B, 14.5, 9.4, yaw=90.0)
    for k in (0, 1): B.box(decking('#8a6a45', 'X', 0.2), 14.5 - 0.7, 14.5 + 0.7, 9.4 + 1.1, 9.4 + 1.7, 0.2 + k * 0.4, 0.55 + k * 0.4)
    inv.veh('chariot élévateur', 14.5, 9.4, 90, 'amène des tins vers le hall')
    inv.hum(B, 14.1, 8.4, 90, 'assis', 'cariste : conduit le chariot élévateur (tins)', z0=0.42, haut='#e0b84a', bas='#2a2f3a', casque='#f2f2ee', gilet='#e8641a')
    L.yacht(B, 37.2, 16.0, yaw=90.0, L=9.5, couleur='#f0f2f4', filet='#2b6cb0', z0=zq)
    inv.veh('yacht 9,5 m', 37.2, 16.0, 90, 'amarré au quai (carénage terminé)')
    # --- humains : 6 ---
    h1 = inv.hum(B, 11.4, 14.9, 90, 'soude', 'soudeur : soude une virure du bordé (échafaudage)', z0=1.14, haut='#c9c3b4', bas='#3a4256', casque='#2b6cb0', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h1['main_d'].x + 0.1, h1['main_d'].y + 0.2, h1['main_d'].z), 16, 1)
    h2 = inv.hum(B, 16.2, 13.9, 90, 'travail', 'meuleur : ponce un cordon de soudure', haut='#d65a2a', bas='#2a2f3a', casque='#f2f2ee', gants='#8a5a2a', manches='long', masque='#2a2d31')
    etincelles(B, (h2['main_d'].x + 0.1, h2['main_d'].y + 0.25, h2['main_d'].z), 12, 2, 0.35)
    inv.hum(B, 2.9, 13.2, 90, 'pointe', 'chef d\'équipe : guide le pont roulant (tôle suspendue)', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 5.4, 9.6, 0, 'marche_porte', 'manutentionnaire : porte une planche vers le hall', haut='#3b6f55', bas='#33384a', casque='#f2f2ee', gilet='#e8641a')
    inv.hum(B, 31.0, 13.2, -90, 'pointe', 'cale : manœuvre le treuil de lancement', haut='#e8641a', bas='#2a2f3a', gilet='#e8641a', casque='#f2f2ee')
    inv.hum(B, 11.0, 4.6, 90, 'tient', 'gardien : surveille l\'entrée (barrière)', haut='#2a2f3a', bas='#2a2f3a', casquette='#2a2f3a', gilet='#e8641a')
    inv.obj('hall en coupe, portiques acier, pont roulant jaune sur chemins de roulement', 1); inv.obj('coque acier en construction sur tins (virures, joints, membrures, cloisons)', 1, 'bordé du fond complet, hauts à l\'avant seulement'); inv.obj('cale + voilier sur chariot', 1); inv.obj('portique A jaune sur rails', 1)
    inv.obj('portacabin blanc/bleu', 1); inv.obj('quai + 1 bateau à l\'eau', 1); inv.obj('entrée : route, flèches, barrière levante', 1)
    return dict(LX=LX, LY=LY, haut_max=10.3, bas=-2.7)




# ================================================================================================================================================================
#  Registre des scènes, cadrage, rendu
# ================================================================================================================================================================
SCENES = {
    'station5': dict(fn='scene_station5', nom='station_service_int_v5', titre='Station-service'),
    'bornes5': dict(fn='scene_bornes5', nom='station_recharge_int_v5', titre='Bornes de recharge'),
    'marina5': dict(fn='scene_marina5', nom='port_plaisance_int_v5', titre='Port de plaisance'),
    'chantier5': dict(fn='scene_chantier5', nom='chantier_naval_int_v5', titre='Chantier naval'),
    'chantier4': dict(fn='scene_chantier4', nom='chantier_naval_int_v4', titre='Chantier naval'),
    'marina4': dict(fn='scene_marina4', nom='port_plaisance_int_v4', titre='Port de plaisance'),
    'station4': dict(fn='scene_station4', nom='station_service_int_v4', titre='Station-service'),
    'bornes4': dict(fn='scene_bornes4', nom='station_recharge_int_v4', titre='Bornes de recharge'),
    'station': dict(fn='scene_station', nom='station_service_int_v3', titre='Station-service'),
    'marina': dict(fn='scene_marina', nom='port_plaisance_int_v3', titre='Port de plaisance'),
    'chantier': dict(fn='scene_chantier', nom='chantier_naval_int_v3', titre='Chantier naval'),
    'bornes': dict(fn='scene_bornes', nom='station_recharge_int_v3', titre='Bornes de recharge'),
}


def construire(nom, graine=7):
    B = L.Builder(nom); inv = Inventaire(); info = globals()[SCENES[nom]['fn']](B, inv, graine); return B, inv, info


def rendre(nom, a):
    t0 = time.time(); res = (640, 400) if a.rapide else RES; ppc = PPC / 2 if a.rapide else PPC; samples = 12 if a.rapide else (a.echantillons or 40)
    V = L.Vue(res=res, ppc=ppc, cible=(0, 0, 0), samples=samples, threads=a.threads, graine=a.graine); V.lumiere()
    B, inv, info = construire(nom, a.graine); B.finish()
    LX, LY, HM = info['LX'], info['LY'], info['haut_max']
    A = V.pts_scene(); V.ppc = ppc; V.placer(V.cible); box = V.centrer_sur_sommets(A)
    for _ in range(2):      # cadrage le plus serré qui tient dans l'image (la taille des humains en pixels en découle : 1,75 m = 41 px x ppc/385)
        k = min(1.8, (res[0] - 40) / (box[2] - box[0]), (res[1] - 28) / (box[3] - box[1]))
        V.ppc = V.ppc * k; V.placer(V.cible); box = V.centrer_sur_sommets(A)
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
