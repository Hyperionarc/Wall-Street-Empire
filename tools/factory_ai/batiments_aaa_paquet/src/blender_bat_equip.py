"""Moteur 4 : ÉQUIPEMENTS et COMMERCES de la ville (police, pompiers, écoles, mairie, hôpital, supermarchés, banque, siège, R&D, entrepôt…), sur 1 à 5 cases.
Même langage que blender_bat_gen.py (matériaux, soleil, caméra, étalonnage) : un bâtiment = des MASSES (blocs avec fenêtres, toit) + des ACCESSOIRES (portique à colonnes, tour d'horloge, auvent,
croix d'hôpital, parking, mât, arbres). Repère : centré sur l'emprise (cx × cy cases de 10 m) ; façade gauche visible = −Y (longueur 10·cx), façade droite = +X (longueur 10·cy) ; le soleil vient de la
gauche : une annexe ou une tour posée à droite (+X) reste dans l'ombre du corps principal. Appelé depuis blender_bat_gen.py (moteur 'eq')."""
import os, math, random
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import face_moins_y, face_plus_x, mur, boite_f, appui, encadrement, fenetre, fenetre_moderne, garde_corps_fer, gouttiere, cheminee, clim, arbre, buisson, sol_plat, balcon_dalle
from blender_batiments_aaa import corniche, pans_rect, toit_croupe, B_BORD

EQ_ZK = 0.84


def parcelle_n(B, M, cx, cy, trottoir=0.95, haut_bord=0.11, mat_sol=None):
    """Dalle de cx × cy cases : sol plat plein losange + trottoir surélevé sur le pourtour (comme parcelle() pour une case)."""
    hx, hy = 5.0 * cx, 5.0 * cy; tx, ty = hx - trottoir, hy - trottoir
    sol_plat(B, mat_sol or M.sol_cour, -hx, hx, -hy, hy, 0.0)
    for (x0, x1, y0, y1) in ((-hx, hx, -hy, -ty), (-hx, hx, ty, hy), (-hx, -tx, -ty, ty), (tx, hx, -ty, ty)): B.cub(M.trottoir, x0, x1, y0, y1, 0.0, haut_bord, sans='z')
    e = 0.12
    for (x0, x1, y0, y1) in ((-tx, tx, -ty - e, -ty), (-tx, tx, ty, ty + e), (-tx - e, -tx, -ty - e, ty + e), (tx, tx + e, -ty - e, ty + e)): B.cub(M.bordure, x0, x1, y0, y1, 0.0, haut_bord + 0.02, sans='z')
    return tx, ty


def grille(W, pas, marge):
    n = max(1, int((W - 2 * marge) / pas) + 1); return [marge + i * (W - 2 * marge) / (n - 1) if n > 1 else W / 2 for i in range(n)]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------- éléments
def voiture(B, M, x, y, cap, coul, rng):
    """Voiture simple (caisse, habitacle vitré, roues) ; cap = 'x' ou 'y' ; coul = matériau de carrosserie.
    NON RENDUE par défaut (audit commerces 29/12 : FLUX transforme ces voitures low-poly en blocs de béton en escalier ; la ville vivante dessine ses propres voitures) : parking vide avec marquage.
    Pour les rendre : U2_VOITURES=1."""
    if os.environ.get('U2_VOITURES') != '1': return
    lx, ly = (4.2, 1.8) if cap == 'x' else (1.8, 4.2)
    B.cub(coul, x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, 0.22, 0.85)
    if cap == 'x': B.cub(coul, x - 1.1, x + 1.0, y - 0.82, y + 0.82, 0.85, 1.38); B.cub(M.v_sombre, x - 1.0, x + 0.9, y - 0.84, y + 0.84, 0.88, 1.32, sans='zZ')
    else: B.cub(coul, x - 0.82, x + 0.82, y - 1.1, y + 1.0, 0.85, 1.38); B.cub(M.v_sombre, x - 0.84, x + 0.84, y - 1.0, y + 0.9, 0.88, 1.32, sans='zZ')
    for sx in (-1, 1):
        for sy in (-1, 1):
            wx, wy = (x + sx * lx * 0.32, y + sy * ly * 0.5) if cap == 'x' else (x + sx * lx * 0.5, y + sy * ly * 0.32)
            B.cyl(M.ventil, wx, wy, 0.0, 0.5, 0.32, 10) if False else B.cub(M.ventil, wx - 0.32, wx + 0.32, wy - 0.1, wy + 0.1, 0.0, 0.5) if cap == 'x' else B.cub(M.ventil, wx - 0.1, wx + 0.1, wy - 0.32, wy + 0.32, 0.0, 0.5)


def mat_voitures(M):
    S = C.mat_simple
    M.car = [S('car_%d' % i, c, 0.28, 0.4, bevel=0.01) for i, c in enumerate([(0.62, 0.62, 0.64), (0.10, 0.12, 0.16), (0.55, 0.08, 0.06), (0.74, 0.74, 0.72), (0.08, 0.20, 0.34), (0.30, 0.34, 0.30)])]


def parking(B, M, rng, x0, x1, y0, y1, nrangs=1, pas=2.7, remplis=0.55):
    """Aire de stationnement : enrobé, marquage, voitures placées sur certaines places ; rangées le long de X."""
    B.cub(M.bitume, x0, x1, y0, y1, 0.0, 0.03, sans='z')
    n = int((x1 - x0) / pas)
    for r in range(nrangs):
        yy = y0 + 1.0 + r * 8.0
        for k in range(n + 1):
            xx = x0 + k * pas; B.cub(M.blanc, xx - 0.04, xx + 0.04, yy - 0.2, yy + 4.6, 0.03, 0.035, sans='z')
            if k < n and rng.random() < remplis: voiture(B, M, xx + pas / 2, yy + 2.3, 'y', M.car[rng.randrange(len(M.car))], rng)


def portique(B, M, F, u0, u1, z0, z1, n, prof=2.6, mat=None, fronton=True, marches=4, r=0.34):
    """Portique à colonnes (façade classique) : n colonnes cylindriques, entablement, fronton triangulaire, perron de marches."""
    mat = mat or M.pierre_l; step = (u1 - u0) / (n - 1)
    for k in range(marches): boite_f(B, M.pierre_l, F, u0 - 0.6, u1 + 0.6, 0.0, 0.17 * (k + 1), -0.35 * (marches - k) - prof, 0.0)
    zc = 0.17 * marches
    boite_f(B, mat, F, u0 - 0.4, u1 + 0.4, zc, zc + 0.2, -prof - 0.2, 0.0)
    for i in range(n):
        p = F.p(u0 + i * step, 0.0, -prof + 0.2); B.cyl(mat, p.x, p.y, zc + 0.2, z1 - 0.9, r, 14)
        B.cub(mat, p.x - r * 1.3, p.x + r * 1.3, p.y - r * 1.3, p.y + r * 1.3, zc + 0.2, zc + 0.45) if False else None
        boite_f(B, mat, F, u0 + i * step - r * 1.35, u0 + i * step + r * 1.35, z1 - 0.9, z1 - 0.7, -prof - 0.0, -prof + 0.4)
    boite_f(B, mat, F, u0 - 0.35, u1 + 0.35, z1 - 0.7, z1 - 0.1, -prof - 0.35, 0.0)    # architrave et frise
    boite_f(B, mat, F, u0 - 0.5, u1 + 0.5, z1 - 0.1, z1 + 0.22, -prof - 0.5, 0.0)
    if fronton:
        hf = (u1 - u0) * 0.13 + 0.4; um = (u0 + u1) / 2
        for (da, db, k) in ((-prof - 0.5, 0.0, 1),):
            B.qo(mat, [F.p(u0 - 0.5, z1 + 0.22, da), F.p(u1 + 0.5, z1 + 0.22, da), F.p(um, z1 + 0.22 + hf, da)], F.n)
            B.qo(mat, [F.p(u0 - 0.5, z1 + 0.22, db), F.p(u1 + 0.5, z1 + 0.22, db), F.p(um, z1 + 0.22 + hf, db)], -F.n)
            B.plaque_haut(mat, mat, [F.p(u0 - 0.5, z1 + 0.22, da), F.p(um, z1 + 0.22 + hf, da), F.p(um, z1 + 0.22 + hf, db), F.p(u0 - 0.5, z1 + 0.22, db)], 0.08)
            B.plaque_haut(mat, mat, [F.p(u1 + 0.5, z1 + 0.22, da), F.p(um, z1 + 0.22 + hf, da), F.p(um, z1 + 0.22 + hf, db), F.p(u1 + 0.5, z1 + 0.22, db)], 0.08)


def entree_sobre(B, M, Fy, u0, u1, h, mat):
    """Entrée sobre (France/Belgique/Allemagne) : encadrement de pierre (2 pilastres carrés + linteau), 2 marches ; AUCUNE colonne, AUCUN fronton."""
    boite_f(B, mat, Fy, u0 - 0.5, u0, 0.0, h + 0.4, -0.3, 0.0); boite_f(B, mat, Fy, u1, u1 + 0.5, 0.0, h + 0.4, -0.3, 0.0)
    boite_f(B, mat, Fy, u0 - 0.5, u1 + 0.5, h, h + 0.4, -0.4, 0.0)
    boite_f(B, mat, Fy, u0 - 0.3, u1 + 0.3, 0.0, 0.18, -0.9, -0.3)


def toit_plat(B, M, x0, x1, y0, y1, zt, rng, p=None):
    """Toit-terrasse : acrotère de pierre, membrane, édicule technique + climatisations posés SUR la membrane (contrôle automatique : L.controle_toit). Renvoie le sommet ; p['_R'] = L.Toit."""
    p = p or {}
    B.cub(M.pierre_l, x0 - 0.1, x1 + 0.1, y0 - 0.1, y0 + 0.3, zt, zt + 0.55); B.cub(M.pierre_l, x0 - 0.1, x1 + 0.1, y1 - 0.3, y1 + 0.1, zt, zt + 0.55)
    B.cub(M.pierre_l, x0 - 0.1, x0 + 0.3, y0 + 0.3, y1 - 0.3, zt, zt + 0.55); B.cub(M.pierre_l, x1 - 0.3, x1 + 0.1, y0 + 0.3, y1 - 0.3, zt, zt + 0.55)
    B.cub(M.membrane, x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, zt, zt + 0.06)
    R = L.toit_def(B, 'toit_plat', zt + 0.06, x0, x1, y0, y1); p['_R'] = R
    W, D = x1 - x0, y1 - y0; top = zt + 0.55
    if W > 4 and D > 4 and not p.get('nu'):
        # machinerie discrète : édicule d'ascenseur au fond du toit (côté +Y/-X, hors vue), béton nu, porte et grille ; groupes de climatisation sur plots, reliés à l'édicule par de courtes gaines
        ye = y1 - 1.5; top = L.edicule_toit(B, M, R, 'edicule', x0 + 0.85, x0 + 2.65, y1 - 2.4, y1 - 0.9, 1.6)
        if W > 5.5 and p.get('clim', True):
            for k in range(min(2, int(W / 3.5))):
                yc = ye - k * 1.3; L.clim_toit(B, M, R, 'clim%d' % k, x0 + 3.55, yc, 'X'); L.gaine_toit(B, M, R, 'gaine%d' % k, (x0 + 2.65, yc), (x0 + 3.2, yc))
    return top


def toit_ardoise(B, M, x0, x1, y0, y1, zt, rise, rng, chem=True, ins=1.5):
    """Toit en croupe d'ardoise sur corniche, souche de cheminée ; renvoie le sommet."""
    B.cub(M.pierre_l, x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, zt, zt + 0.22, sans='z')
    xe0, xe1, ye0, ye1 = x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25; ze = zt + 0.22; zr = ze + rise; ym = (ye0 + ye1) / 2
    ins = min(ins, (xe1 - xe0) / 2 - 0.3, (ye1 - ye0) / 2 - 0.2)
    pans_rect(B, M.ard_y, M.ard_x, (xe0, xe1, ye0, ye1), (xe0 + ins, xe1 - ins, ym - 0.15, ym + 0.15), ze, zr)
    B.cub(M.zinc_m, xe0 + ins, xe1 - ins, ym - 0.15, ym + 0.15, zr, zr + 0.06)
    if chem: cheminee(B, M, x0 + (x1 - x0) * 0.25, ym + 0.3, zr - 0.5, 2.0, 1.1, 0.6, 3)
    return zr + (2.0 if chem else 0.1)


def toit_pente(B, M, x0, x1, y0, y1, zt, rise, axe, rng, mat='ard'):
    """Toit à deux pans (faîtage selon `axe`) avec pignons pleins ; renvoie le sommet."""
    ze = zt + 0.2; B.cub(M.pierre_l, x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, zt, ze, sans='z')
    if axe == 'x':
        toit_croupe(B, M, M.ard_y, M.ard_x, x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, ze, ze + rise, x0 - 0.5, x1 + 0.5) if False else None
        ym = (y0 + y1) / 2; ye0, ye1 = y0 - 0.45, y1 + 0.45; xa, xb = x0 - 0.2, x1 + 0.2
        B.plaque_haut(M.ard_y, M.bord_toit, [(xa, ye0, ze), (xb, ye0, ze), (xb, ym, ze + rise), (xa, ym, ze + rise)], 0.13); B.plaque_haut(M.ard_y, M.bord_toit, [(xa, ye1, ze), (xb, ye1, ze), (xb, ym, ze + rise), (xa, ym, ze + rise)], 0.13)
        B.barre(M.faitage, (xa, ym, ze + rise + 0.06), (xb, ym, ze + rise + 0.06), 0.17)
        B.qo(M.mur, [(xb - 0.25, y0, ze), (xb - 0.25, y1, ze), (xb - 0.25, ym, ze + rise - 0.05)], (1, 0, 0)); B.qo(M.mur, [(xa + 0.25, y0, ze), (xa + 0.25, y1, ze), (xa + 0.25, ym, ze + rise - 0.05)], (-1, 0, 0))
    else:
        xm = (x0 + x1) / 2; xe0, xe1 = x0 - 0.45, x1 + 0.45; ya, yb = y0 - 0.2, y1 + 0.2
        B.plaque_haut(M.ard_x, M.bord_toit, [(xe0, ya, ze), (xe0, yb, ze), (xm, yb, ze + rise), (xm, ya, ze + rise)], 0.13); B.plaque_haut(M.ard_x, M.bord_toit, [(xe1, ya, ze), (xe1, yb, ze), (xm, yb, ze + rise), (xm, ya, ze + rise)], 0.13)
        B.barre(M.faitage, (xm, ya, ze + rise + 0.06), (xm, yb, ze + rise + 0.06), 0.17)
        B.qo(M.mur, [(x0, ya + 0.25, ze), (x1, ya + 0.25, ze), (xm, ya + 0.25, ze + rise - 0.05)], (0, -1, 0)); B.qo(M.mur, [(x0, yb - 0.25, ze), (x1, yb - 0.25, ze), (xm, yb - 0.25, ze + rise - 0.05)], (0, 1, 0))
    return ze + rise + 0.2


def tour_horloge(B, M, rng, cx, cy, z0, w=2.6, h=7.0, toit='pyramide'):
    """Tour carrée à cadran (deux faces visibles : −Y et +X), baies, toit pyramidal d'ardoise ou coupole."""
    B.cub(M.mur, cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2, z0, z0 + h)
    B.cub(M.pierre_l, cx - w / 2 - 0.12, cx + w / 2 + 0.12, cy - w / 2 - 0.12, cy + w / 2 + 0.12, z0 + h, z0 + h + 0.35, sans='z')
    for (ang, nx, ny) in ((0, 0, -1), (1, 1, 0)):   # cadrans : disque clair + aiguilles
        px, py = cx + nx * (w / 2 + 0.04), cy + ny * (w / 2 + 0.04); zc = z0 + h * 0.62
        B.cyl(M.cadre_b, px, py, zc - 0.7, zc + 0.7, 0.7, 20) if False else None
        pts = [(px + (-ny) * 0.7 * math.cos(t) + 0.0, py + nx * 0.7 * math.cos(t), zc + 0.7 * math.sin(t)) for t in [2 * math.pi * k / 20 for k in range(20)]]
        B.qo(M.cadre_b, pts, (nx, ny, 0)); B.qo(M.fer, [(px + (-ny) * 0.05 + nx * 0.02, py + nx * 0.05 + ny * 0.02, zc), (px + (-ny) * 0.05 + nx * 0.02, py + nx * 0.05 + ny * 0.02, zc + 0.55), (px + (-ny) * -0.05 + nx * 0.02, py + nx * -0.05 + ny * 0.02, zc + 0.55), (px - (-ny) * 0.05 + nx * 0.02, py - nx * 0.05 + ny * 0.02, zc)], (nx, ny, 0))
    for (ang, nx, ny) in ((0, 0, -1), (1, 1, 0)):
        px, py = cx + nx * w / 2, cy + ny * w / 2
        if nx == 0: B.cub(M.v_sombre, px - 0.4, px + 0.4, py - 0.05, py + 0.02, z0 + h - 1.4, z0 + h - 0.35, sans='yY' if False else '')
        else: B.cub(M.v_sombre, px - 0.02, px + 0.05, cy - 0.4, cy + 0.4, z0 + h - 1.4, z0 + h - 0.35)
    zt = z0 + h + 0.35
    if toit == 'pyramide':
        B.frustum(M.ard_y, cx, cy, zt, zt + w * 1.35, w * 0.78, 0.04, 4, 1.0, 1.0, False, True, rot=math.pi / 4); return zt + w * 1.35 + 0.3
    B.frustum(M.pierre_l, cx, cy, zt, zt + 0.35, w * 0.7, w * 0.55, 20, 1, 1, True, True); B.sphere(M.ard_y, cx, cy, zt + 0.3, w * 0.5, 14, 1, 1, 0.9)
    B.barre(M.dore, (cx, cy, zt + w * 0.9), (cx, cy, zt + w * 1.5), 0.05); return zt + w * 1.5


def mat_ep(M, p):
    """Matériaux propres aux équipements (en plus de base_materiaux) : enrobé, marquage, verre de façade, panneaux, couleurs d'identité."""
    S = C.mat_simple
    M.bitume = L.mat_enduit('bitume', (0.14, 0.14, 0.15), (0.12, 0.12, 0.13), rug=0.95, salete=0.5, grain=0.9); M.blanc = S('marquage', (0.85, 0.85, 0.82), 0.7, bevel=0)
    M.verre_f = L.mat_verre_facade('verre_f', p.get('verre', (0.05, 0.10, 0.12)), 0.02)
    M.panneau = L.mat_enduit('panneau', p.get('panneau', (0.86, 0.86, 0.84)), (0.80, 0.80, 0.78), rug=0.6, salete=0.25, grain=0.3)
    M.panneau2 = L.mat_enduit('panneau2', p.get('panneau2', (0.18, 0.30, 0.52)), (0.15, 0.26, 0.46), rug=0.6, salete=0.2, grain=0.3)
    M.dore = C.mat_metal('dore', (0.85, 0.62, 0.20), 0.3, bruit=0.1, bevel=0.004)
    M.rouge_p = S('rouge_p', (0.62, 0.08, 0.06), 0.5, bevel=0.005); M.bleu_p = S('bleu_p', (0.10, 0.22, 0.52), 0.5, bevel=0.005); M.vert_p = S('vert_p', (0.16, 0.36, 0.22), 0.6, bevel=0.005)
    M.v_porte = S('v_porte', (0.62, 0.50, 0.32), 0.4, emission=((1.0, 0.74, 0.40), 0.9), bevel=0.0)
    M.jaune_p = S('jaune_p', (0.92, 0.72, 0.12), 0.5, bevel=0.005); M.orange_p = S('orange_p', (0.88, 0.38, 0.10), 0.5, bevel=0.005); M.blanc_p = S('blanc_p', (0.90, 0.90, 0.88), 0.5, bevel=0.005)
    M.contact = S('contact', (0.015, 0.015, 0.02), 1.0, 0.0, bevel=0.0, alpha=0.30)
    M.mat_bois_p = L.mat_bois('bois_p', (0.50, 0.34, 0.20), (0.42, 0.28, 0.16), 0.55, 0.8, 0.008)
    M.acier = S('acier_bard', p.get('acier', (0.50, 0.53, 0.55)), 0.62, 0.15, bevel=0.004)
    M.acier2 = S('acier_bard2', p.get('acier2', (0.16, 0.26, 0.40)), 0.62, 0.15, bevel=0.004)
    mat_voitures(M)


def fenetres_face(B, M, rng, F, W, z0, nf, hf, hr, pas=3.0, lw=0.62, marge=1.2, type_='fen', porte=None, saute=(), mat_enc=True, sill=0.9, haut_f=None, volets=False):   # sill : allège du rez (au-dessus du soubassement si sock)
    """Ouvertures d'une façade : une colonne tous les `pas`, `nf` niveaux ; porte = (u, largeur, hauteur) pour la baie d'entrée au rez ; renvoie la liste des baies pour mur()."""
    cols = grille(W, pas, marge); ouv = []; fen = []
    for li in range(nf):
        z = z0 + (0 if li == 0 else hr + (li - 1) * hf); hl = hr if li == 0 else hf
        for ci, c in enumerate(cols):
            if (li, ci) in saute: continue
            if li == 0 and porte and abs(c - porte[0]) < porte[1] / 2 + lw + 0.4: continue
            top = z + (hl - 0.45 if haut_f is None else haut_f); b = (c - lw, c + lw, z + (sill if li == 0 else 0.85), top); ouv.append(b); fen.append(b + (li,))
    if porte: ouv.append((porte[0] - porte[1] / 2, porte[0] + porte[1] / 2, z0, z0 + porte[2]))
    return ouv, fen, cols


def ombre_contact(B, M, x0, x1, y0, y1, w=0.55):
    """Ombre de contact au pied d'un bloc (audit : « pas d'ombre de contact ») : liseré sombre translucide posé au sol sur le pourtour, plus large devant (−Y) et à droite (+X) ; en jeu il s'ajoute à terAO."""
    z = 0.125; a = 0.06
    for (xa, xb, ya, yb) in ((x0 - w * 0.4, x1 + w, y0 - w, y0 + a), (x1 - a, x1 + w, y0 - w, y1 + w * 0.4), (x0 - w * 0.4, x0 + a, y0 - w, y1 + w * 0.4), (x0 - w * 0.4, x1 + w, y1 - a, y1 + w * 0.4)):
        B.qo(M.contact, [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)], (0, 0, 1))


def masse(B, M, rng, m):
    """Un bloc : murs percés (façades −Y et +X) + fenêtres à encadrements, bandeaux, soubassement, toit. m : x0 x1 y0 y1 nf hf hr z0 style (fen / bande / rideau) mur (matériau) toit (plat / ardoise / pignon_x / pignon_y / aucun)
    pas lw porte (u, l, h) pr (retrait) sock (hauteur de soubassement de pierre) bandeaux corniche rise."""
    x0, x1, y0, y1 = m['x0'], m['x1'], m['y0'], m['y1']; nf = m.get('nf', 3); hf = m.get('hf', 3.3); hr = m.get('hr', hf + 0.4); z0 = m.get('z0', 0.0); mur_m = m.get('mur', M.mur)
    W, D = x1 - x0, y1 - y0; zt = z0 + hr + (nf - 1) * hf; pr = 0.4; st = m.get('style', 'fen'); sock = m.get('sock', 0.0); pas = m.get('pas', 3.0); lw = m.get('lw', 0.62)
    Fy = face_moins_y(y0, x0); Fx = face_plus_x(x1, y0)
    if st == 'rideau':
        B.cub(M.beton, x0, x1 - 0.2, y0 + 0.2, y1, z0, zt)
        for (F, Lg) in ((Fy, W), (Fx, D)):
            B.qo(M.verre_f, [F.p(0, z0 + 0.45, 0.12), F.p(Lg, z0 + 0.45, 0.12), F.p(Lg, zt - 0.5, 0.12), F.p(0, zt - 0.5, 0.12)], F.n)
            nu = max(2, int(Lg / 1.5))
            for k in range(nu + 1): u = Lg * k / nu; boite_f(B, M.alu, F, u - 0.04, u + 0.04, z0 + 0.4, zt - 0.45, -0.1, 0.12)
            for li in range(nf + 1):
                z = z0 + (0 if li == 0 else hr + (li - 1) * hf) if li < nf else zt
                boite_f(B, m.get('dalle', M.pierre_l if m.get('mur') is None else mur_m), F, -0.1 if F is Fy else 0.0, Lg + 0.1, z - 0.22 + (0.22 if li == nf else 0), z + 0.22 if li < nf else z + 0.05, -0.18, 0.12)
            if m.get('mullion_h', True):
                for li in range(nf): z = z0 + (hr if li == 0 else hr + li * hf) - hf * 0.5 if li < nf - 1 else None
    else:
        B.cub(mur_m, x0, x1 - pr, y0 + pr, y1, z0, zt)
        ouv, fen, cols = fenetres_face(B, M, rng, Fy, W, z0, nf, hf, hr, pas, lw, m.get('marge', 1.2), porte=m.get('porte'), saute=m.get('saute', ()), sill=(sock + 0.5 if sock else 0.9))
        if st == 'bande':
            ouv = []; fen = []
            for li in range(nf):
                z = z0 + (0 if li == 0 else hr + (li - 1) * hf); hl = hr if li == 0 else hf
                if li == 0 and m.get('rez_plein'): continue
                ouv.append((0.7, W - 0.7, z + 0.95, z + hl - 0.45))
        if m.get('porte') and st == 'bande': ouv.append((m['porte'][0] - m['porte'][1] / 2, m['porte'][0] + m['porte'][1] / 2, z0, z0 + m['porte'][2]))
        if sock > 0:
            mur(B, Fy, mur_m, mur_m, 0, W, sock, zt, [(o[0], o[1], max(o[2], sock), o[3]) for o in ouv if o[3] > sock], 0.34); mur(B, Fy, M.pierre, M.pierre, 0, W, z0, sock, [(o[0], o[1], o[2], min(o[3], sock)) for o in ouv if o[2] < sock], 0.3)
        else: mur(B, Fy, mur_m, mur_m, 0, W, z0, zt, ouv, 0.34)
        for k, (a, b, c, d) in enumerate([o for o in ouv if not (m.get('porte') and abs((o[0] + o[1]) / 2 - m['porte'][0]) < 0.01 and o[2] == z0)]):
            if st == 'bande':
                nm = max(1, int((b - a) / 1.6)); L.vitre(B, M, Fy, a, b, c, d, 0.25, 'sombre' if (k % 2) else 'allumee', rng)
                for q in range(nm + 1): u = a + (b - a) * q / nm; boite_f(B, M.alu, Fy, u - 0.04, u + 0.04, c, d, -0.04, 0.26)
                boite_f(B, M.alu, Fy, a, b, c - 0.05, c + 0.05, -0.04, 0.26); boite_f(B, M.alu, Fy, a, b, d - 0.05, d + 0.0, -0.04, 0.26)
            else:
                fenetre(B, M, Fy, a, b, c, d, 0.36, rng, traverse=0.70); appui(B, M, Fy, a, b, c, 0.12, 0.08, 0.14)
                if m.get('encadre', True): boite_f(B, M.pierre_l, Fy, a - 0.12, b + 0.12, d, d + 0.2, -0.07, 0.0)
        oux = []
        colsx = grille(D, m.get('pasx', pas), m.get('marge', 1.2))
        for li in range(nf):
            z = z0 + (0 if li == 0 else hr + (li - 1) * hf); hl = hr if li == 0 else hf
            for c in colsx:
                if st == 'bande': continue
                oux.append((c - lw, c + lw, z + (sock + 0.6 if li == 0 and sock else (0.9 if li == 0 else 0.85)), z + hl - 0.45))
        if st == 'bande':
            for li in range(nf):
                z = z0 + (0 if li == 0 else hr + (li - 1) * hf); hl = hr if li == 0 else hf
                if li == 0 and m.get('rez_plein'): continue
                oux.append((0.7, D - 0.7, z + 0.95, z + hl - 0.45))
        mur(B, Fx, mur_m, mur_m, 0, D, z0, zt, oux, 0.34)
        for (a, b, c, d) in oux:
            if st == 'bande':
                nm = max(1, int((b - a) / 1.6)); L.vitre(B, M, Fx, a, b, c, d, 0.25, 'sombre', rng)
                for q in range(nm + 1): u = a + (b - a) * q / nm; boite_f(B, M.alu, Fx, u - 0.04, u + 0.04, c, d, -0.04, 0.26)
            else:
                fenetre(B, M, Fx, a, b, c, d, 0.36, rng, traverse=0.70); appui(B, M, Fx, a, b, c, 0.12, 0.08, 0.14)
                if m.get('encadre', True): boite_f(B, M.pierre_l, Fx, a - 0.12, b + 0.12, d, d + 0.2, -0.07, 0.0)
        if m.get('bandeaux', st == 'fen'):
            for li in range(1, nf):
                z = z0 + hr + (li - 1) * hf; boite_f(B, M.pierre_l, Fy, 0, W + 0.06, z - 0.22, z - 0.1, -0.05, 0.0); boite_f(B, M.pierre_l, Fx, 0, D, z - 0.22, z - 0.1, -0.05, 0.0)
        if m.get('chainage', True) and st == 'fen':
            from blender_batiments_aaa import chainage
            chainage(B, M, Fy, W, z0 + sock, zt, M.pierre_l, 1); chainage(B, M, Fx, 0.0, z0 + sock, zt, M.pierre_l, -1)
        if m.get('corniche', st == 'fen'): corniche(B, M, Fy, -0.3, W + 0.1, zt, None); corniche(B, M, Fx, 0, D + 0.3, zt, None); zt_c = zt + 0.98
    toit = m.get('toit', 'plat'); top = zt
    zc = zt + (0.98 if (m.get('corniche', st == 'fen') and st != 'rideau') else 0.0)
    if toit == 'plat': top = toit_plat(B, M, x0, x1, y0, y1, zc, rng, m)
    elif toit == 'ardoise': top = toit_ardoise(B, M, x0, x1, y0, y1, zc, m.get('rise', 2.6), rng, m.get('chem', True), m.get('ins', 1.5))
    elif toit == 'pignon_x': top = toit_pente(B, M, x0, x1, y0, y1, zc, m.get('rise', 2.6), 'x', rng)
    elif toit == 'pignon_y': top = toit_pente(B, M, x0, x1, y0, y1, zc, m.get('rise', 2.6), 'y', rng)
    elif toit == 'shed':
        n = m.get('shed_n', 4); lw_ = (x1 - x0) / n
        for k in range(n):
            xa = x0 + k * lw_; B.plaque_haut(M.membrane, M.acier, [(xa, y0, zt), (xa + lw_, y0, zt + 1.4), (xa + lw_, y1, zt + 1.4), (xa, y1, zt)], 0.1); B.cub(M.v_sombre, xa + lw_ - 0.06, xa + lw_, y0 + 0.2, y1 - 0.2, zt + 0.1, zt + 1.4)
        top = zt + 1.6
    m['_top'] = top; m['_zt'] = zt; m['_zc'] = zc + 0.06
    if hasattr(M, 'contact') and m.get('contact', True) and not z0: ombre_contact(B, M, x0, x1, y0, y1)
    return Fy, Fx


def auvent(B, M, F, u0, u1, z, prof=2.0, ep=0.18, mat=None, poteaux=True):
    mat = mat or M.alu; boite_f(B, mat, F, u0, u1, z, z + ep, -prof, 0.0)
    if poteaux:
        for u in (u0 + 0.15, u1 - 0.15): B.barre(M.alu, F.p(u, 0.0, -prof + 0.15), F.p(u, z, -prof + 0.15), 0.12)


def enseigne(B, M, F, u0, u1, z0, z1, mat=None, relief=0.12):
    """Bandeau d'enseigne vierge (le jeu pose le texte) : plaque lisse avec liseré clair."""
    mat = mat or M.panneau2; boite_f(B, mat, F, u0, u1, z0, z1, -relief, 0.0); boite_f(B, M.blanc_p, F, u0 + 0.05, u1 - 0.05, z0 + 0.05, z0 + 0.09, -relief - 0.02, -relief); boite_f(B, M.blanc_p, F, u0 + 0.05, u1 - 0.05, z1 - 0.09, z1 - 0.05, -relief - 0.02, -relief)


def mat_flag(B, M, x, y, z0, h=7.0, mat=None):
    B.barre(M.alu_c, (x, y, z0), (x, y, z0 + h), 0.09); B.cub(mat or M.bleu_p, x, x + 1.4, y - 0.02, y + 0.02, z0 + h - 0.95, z0 + h - 0.1)


def aire_de_jeux(B, M, rng, x0, x1, y0, y1):
    """Aire de jeux d'école : sol souple coloré, toboggan, bac à sable, clôture basse."""
    B.cub(M.vert_p if rng.random() < 0.5 else M.orange_p, x0, x1, y0, y1, 0.0, 0.05, sans='z')
    B.cub(M.mat_bois_p, x0 + 0.8, x0 + 2.6, y0 + 0.8, y0 + 2.6, 0.05, 0.3); B.cub(M.jaune_p, x0 + 0.9, x0 + 2.5, y0 + 0.9, y0 + 2.5, 0.3, 0.32, sans='z')
    xs = x0 + 3.6
    for dx in (0.0, 1.6): B.barre(M.rouge_p, (xs + dx, y0 + 1.0, 0.0), (xs + dx, y0 + 1.0, 1.9), 0.1)
    B.barre(M.rouge_p, (xs, y0 + 1.0, 1.9), (xs + 1.6, y0 + 1.0, 1.9), 0.1); B.plaque_haut(M.bleu_p, M.bleu_p, [(xs + 1.6, y0 + 0.7, 1.7), (xs + 1.6, y0 + 1.3, 1.7), (xs + 3.4, y0 + 1.3, 0.1), (xs + 3.4, y0 + 0.7, 0.1)], 0.05)
    for (a, b, c, d) in ((x0, x1, y0, y0 + 0.06), (x0, x1, y1 - 0.06, y1), (x0, x0 + 0.06, y0, y1), (x1 - 0.06, x1, y0, y1)): B.cub(M.vert_p, a, b, c, d, 0.0, 0.9)


# ================================================================================================================================================================
# RECETTES : un équipement = un appel de fonction (p : palette et variantes passées par le catalogue)
# ================================================================================================================================================================
def porte_vitree(B, M, rng, F, a, b, c, d, marches=3, auvent_prof=0.0):
    """Double porte vitrée à cadre d'aluminium, imposte, marches ; (a, b, c, d) = baie."""
    B.qo(M.v_porte, [F.p(a, c, 0.20), F.p(b, c, 0.20), F.p(b, d, 0.20), F.p(a, d, 0.20)], F.n)
    boite_f(B, M.alu, F, a - 0.06, a + 0.06, c, d, -0.04, 0.22); boite_f(B, M.alu, F, b - 0.06, b + 0.06, c, d, -0.04, 0.22); boite_f(B, M.alu, F, (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, c, d - 0.5, -0.05, 0.22)
    boite_f(B, M.alu, F, a, b, d - 0.55, d - 0.5, -0.04, 0.22); boite_f(B, M.alu, F, a, b, d - 0.06, d, -0.04, 0.22)
    for k in range(marches): boite_f(B, M.pierre_l, F, a - 0.3 - 0.2 * k, b + 0.3 + 0.2 * k, 0.0, 0.14 * (marches - k), -0.32 * (k + 1), 0.0) if c < 0.3 else None
    if auvent_prof: auvent(B, M, F, a - 0.5, b + 0.5, d + 0.35, auvent_prof)


def pelouse(B, M, x0, x1, y0, y1, z=0.012): sol_plat(B, M.gazon, x0, x1, y0, y1, z)


def r_police(B, M, rng, p):
    parcelle_n(B, M, 1, 1); m = dict(x0=-3.8, x1=3.4, y0=-3.2, y1=3.3, nf=3, hf=3.2, hr=3.7, sock=0.9, porte=(3.5, 1.7, 2.7), pas=3.0, toit='ardoise' if p.get('forme') == 'croupe' else 'plat', rise=2.2, ins=1.6, chem=False, mur=M.mur); Fy, Fx = masse(B, M, rng, m)
    porte_vitree(B, M, rng, Fy, 2.65, 4.35, 0.0, 2.7, 3, 2.2); enseigne(B, M, Fy, 2.0, 5.0, 3.15, 3.65, M.bleu_p, 0.3)
    B.cub(M.bleu_p, -0.5, 0.1, -3.4, -3.2, 5.0, 6.2) if False else None
    zb_ = m['_zc']
    if m.get('_R') is not None: L.mat_toit(B, M, m['_R'], 'mat_drapeau', -2.8, -2.3, 5.5, M.bleu_p, 1.2)     # mât sur platine, à l'intérieur de l'acrotère
    else: B.barre(M.alu_c, (-3.0, -2.6, zb_), (-3.0, -2.6, zb_ + 5.5), 0.08); B.barre(M.alu_c, (-3.0, -2.6, zb_ + 4.2), (-1.9, -2.6, zb_ + 4.2), 0.05); B.cub(M.bleu_p, -3.0, -1.9, -2.64, -2.60, zb_ + 4.2, zb_ + 5.4)
    B.cub(M.bleu_p, -3.8, 3.4, -3.28, -3.2, 3.55, 3.8)
    haie(B, M, -3.9, 2.0, -4.0, -3.6, 0.7); buisson(B, M, 3.7, -3.7, 0.4, rng, [M.fleur_b]); arbre(B, M, 3.85, 2.0, 3.6, 0.7, rng, 'feuillu')
    voiture(B, M, 3.85, -0.5, 'y', M.blanc_p, rng) if False else None


def haie(B, M, x0, x1, y0, y1, h=0.9): B.cub(M.feuille, x0, x1, y0, y1, 0.0, h, sans='z')


def r_pompiers(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    tw = dict(x0=-3.9, x1=-2.0, y0=-1.6, y1=0.2, nf=1, hf=3.0, hr=12.5, toit='plat', style='fen', pas=9, lw=0.3, marge=0.9, bandeaux=False, corniche=False, chainage=False, nu=True, saute=((0, 0),), mur=M.mur); masse(B, M, rng, tw)
    for k in range(3): z = 3.6 + 3.0 * k; boite_f(B, M.v_sombre, face_moins_y(-1.6, -3.9), 0.55, 1.35, z, z + 1.0, 0.0, 0.0) if False else None
    m = dict(x0=-2.0, x1=3.5, y0=-3.3, y1=3.2, nf=2, hf=3.3, hr=4.6, sock=0.0, pas=2.8, toit='pignon_y' if p.get('forme') == 'pignon' else 'plat', rise=2.4, saute=((0, 0), (0, 1), (0, 2), (0, 3)), marge=1.0, mur=M.mur, bandeaux=True); Fy, Fx = masse(B, M, rng, m)
    for k in range(2):
        a = 0.35 + k * 2.6; b = a + 2.3; boite_f(B, M.alu_c, Fy, a, b, 0.0, 3.6, 0.10, 0.2)
        for q in range(8): boite_f(B, M.acier, Fy, a, b, 0.2 + q * 0.42, 0.2 + q * 0.42 + 0.03, 0.04, 0.12)
        boite_f(B, M.pierre_l, Fy, a - 0.2, b + 0.2, 3.6, 3.8, -0.1, 0.0); boite_f(B, M.pierre_l, Fy, a - 0.2, a, 0.0, 3.6, -0.1, 0.0); boite_f(B, M.pierre_l, Fy, b, b + 0.2, 0.0, 3.6, -0.1, 0.0)
    boite_f(B, M.rouge_p, Fy, 0.0, 5.5, 3.9, 4.15, -0.12, 0.0)
    # tour de séchage : cadran de fenêtres hautes + toit
    Ft = face_moins_y(-1.6, -3.9)
    for k in range(3): z = 3.4 + 3.0 * k; fenetre(B, M, Ft, 0.55, 1.15, z, z + 1.3, 0.3, rng, croisillons=0)
    B.cub(M.pierre_l, -4.0, -1.9, -1.7, 0.3, 12.5, 12.8, sans='z'); B.frustum(M.ard_y, -2.95, -0.7, 12.8, 15.3, 1.6, 0.05, 4, 1, 1, False, True, rot=math.pi / 4)
    arbre(B, M, 3.85, 2.8, 3.4, 0.7, rng, 'feuillu'); B.cub(M.rouge_p, -3.7, -2.1, -3.9, -3.5, 0.0, 0.9) if False else None


def r_maternelle(B, M, rng, p):
    parcelle_n(B, M, 1, 1); pelouse(B, M, -4.0, 4.0, -4.0, -1.5)
    m = dict(x0=-3.7, x1=3.4, y0=-1.0, y1=3.3, nf=1, hf=3.0, hr=3.3, pas=2.6, lw=0.8, marge=1.0, porte=(3.5, 1.6, 2.4), sock=0.0, toit='pignon_y', rise=1.8, mur=M.panneau, bandeaux=False, corniche=False, chainage=False, encadre=False); Fy, Fx = masse(B, M, rng, m)
    porte_vitree(B, M, rng, Fy, 2.7, 4.3, 0.0, 2.4, 2, 1.8); aire_de_jeux(B, M, rng, -3.4, 0.6, -3.7, -1.9)
    for k in range(3): B.cub((M.rouge_p, M.jaune_p, M.vert_p)[k], 0.9 + k * 1.0, 1.7 + k * 1.0, -3.0, -2.2, 0.0, 0.5)
    arbre(B, M, 3.5, -2.8, 3.2, 0.9, rng, 'feuillu'); buisson(B, M, -3.7, -1.2, 0.4, rng, [M.fleur_r, M.fleur_j])


def r_creche(B, M, rng, p):
    parcelle_n(B, M, 1, 1); pelouse(B, M, -4.0, 4.0, -4.0, -1.8)
    a = dict(x0=-3.7, x1=0.6, y0=-0.8, y1=3.3, nf=1, hf=3.0, hr=3.2, pas=2.2, lw=0.75, marge=0.9, toit='plat', mur=M.panneau, bandeaux=False, corniche=False, chainage=False, encadre=False, nu=True)
    b = dict(x0=0.6, x1=3.6, y0=-2.2, y1=3.3, nf=1, hf=3.0, hr=3.5, pas=2.2, lw=0.75, marge=0.9, porte=(1.5, 1.5, 2.4), toit='plat', mur=M.panneau2, bandeaux=False, corniche=False, chainage=False, encadre=False, nu=True)
    masse(B, M, rng, a); Fy, _ = masse(B, M, rng, b)
    B.cub(M.gazon, -3.6, 0.5, -0.7, 3.2, 3.2, 3.38, sans='z') if False else None
    porte_vitree(B, M, rng, Fy, 0.75, 2.25, 0.0, 2.4, 2, 1.6)
    for (x0, x1, y0, y1, h) in ((-3.7, 0.6, -0.8, 3.3, 3.2),): B.cub(M.feuille_h, x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, h + 0.55, h + 0.75, sans='z')
    aire_de_jeux(B, M, rng, -3.6, -0.4, -3.8, -1.8); arbre(B, M, 3.7, -3.2, 3.0, 0.8, rng, 'feuillu')


def r_college(B, M, rng, p):
    parcelle_n(B, M, 2, 2); pelouse(B, M, -8.8, -1.0, -8.5, -3.0)
    A = dict(x0=-8.4, x1=2.0, y0=0.5, y1=5.5, nf=3, hf=3.3, hr=3.7, pas=3.0, toit='ardoise', rise=2.4, chem=False, mur=M.mur, sock=0.0, porte=(5.2, 1.8, 2.7))
    Bm = dict(x0=-8.4, x1=-4.6, y0=-7.5, y1=0.5, nf=3, hf=3.3, hr=3.7, pas=3.0, toit='ardoise', rise=2.4, chem=False, mur=M.mur, pasx=3.0)
    Cm = dict(x0=2.0, x1=8.4, y0=0.5, y1=8.4, nf=1, hf=7.0, hr=7.0, style='bande', toit='pignon_x', rise=1.6, mur=M.panneau, bandeaux=False, corniche=False, chainage=False, pas=3.0)
    masse(B, M, rng, Bm); Fy, Fx = masse(B, M, rng, A); masse(B, M, rng, Cm)
    porte_vitree(B, M, rng, Fy, 5.2 - 0.9, 5.2 + 0.9, 0.0, 2.7, 3, 2.2)
    B.sphere(M.zinc_m, 0, 0, 0, 0.01, 4) if False else None
    tour_horloge(B, M, rng, -3.0, 2.5, 12.6, 2.4, 3.2, 'pyramide') if False else None
    # cour : traçage de terrain de sport
    B.cub(M.panneau2, -3.2, 7.5, -8.4, -1.4, 0.0, 0.03, sans='z'); B.cub(M.blanc, -3.0, 7.3, -8.2, -8.1, 0.03, 0.035, sans='z'); B.cub(M.blanc, -3.0, 7.3, -1.7, -1.6, 0.03, 0.035, sans='z')
    B.cub(M.blanc, -3.0, -2.9, -8.2, -1.6, 0.03, 0.035, sans='z'); B.cub(M.blanc, 7.2, 7.3, -8.2, -1.6, 0.03, 0.035, sans='z'); B.cub(M.blanc, 2.0, 2.1, -8.2, -1.6, 0.03, 0.035, sans='z')
    for (px, py) in ((-3.0, -5.0), (7.3, -5.0)): B.barre(M.alu_c, (px, py, 0), (px, py, 3.0), 0.08); B.cub(M.blanc_p, px - 0.02, px + 0.02, py - 0.45, py + 0.45, 3.0, 3.5)
    mat_flag(B, M, -6.8, -8.2, 0.0, 6.0); arbre(B, M, -7.6, -6.0, 4.0, 1.0, rng, 'feuillu'); arbre(B, M, -6.4, -3.5, 3.6, 0.9, rng, 'feuillu'); arbre(B, M, 9.0, -4.5, 4.0, 1.0, rng, 'feuillu') if False else None


def r_lycee(B, M, rng, p):
    parcelle_n(B, M, 3, 2); pelouse(B, M, -13.8, 13.8, -9.0, -3.0)
    A = dict(x0=-13.0, x1=13.0, y0=0.0, y1=5.5, nf=4, hf=3.4, hr=3.9, pas=3.0, toit='plat', mur=M.mur, sock=0.8, porte=(13.0, 2.6, 3.0), nu=True)
    Wl = dict(x0=-13.0, x1=-8.2, y0=-8.0, y1=0.0, nf=4, hf=3.4, hr=3.9, pas=3.0, toit='plat', mur=M.mur, sock=0.8, nu=True)
    Wr = dict(x0=8.2, x1=13.0, y0=-8.0, y1=0.0, nf=4, hf=3.4, hr=3.9, pas=3.0, toit='plat', mur=M.mur, sock=0.8, nu=True)
    masse(B, M, rng, Wl); masse(B, M, rng, Wr); Fy, Fx = masse(B, M, rng, A)
    porte_vitree(B, M, rng, Fy, 11.7, 14.3, 0.0, 3.0, 3, 2.6)
    tour_horloge(B, M, rng, 0.0, 2.6, A['_zc'], 3.6, 3.6, 'coupole'); A['_R'].reg('tour_horloge', A['_zc'], -1.8, 1.8, 0.8, 4.4); L.mat_toit(B, M, A['_R'], 'mat_g', -10.5, 4.0, 6.0); L.mat_toit(B, M, A['_R'], 'mat_d', 10.5, 4.0, 6.0)
    # terrain de sport dans la cour
    B.cub(M.vert_p, -7.4, 7.4, -7.8, -1.6, 0.0, 0.03, sans='z')
    for (a, b, c, d) in ((-7.0, 7.0, -7.5, -7.44), (-7.0, 7.0, -2.0, -1.94), (-7.0, -6.94, -7.5, -2.0), (6.94, 7.0, -7.5, -2.0), (-0.03, 0.03, -7.5, -2.0)): B.cub(M.blanc, a, b, c, d, 0.03, 0.035, sans='z')
    for k in range(4): arbre(B, M, -12.5 + k * 8.4, -9.3, 3.8, 1.0, rng, 'feuillu')
    boite = dict(x0=-3.0, x1=3.0, y0=-14.0, y1=-9.0) if False else None


def r_mairie(B, M, rng, p):
    parcelle_n(B, M, 2, 2); pelouse(B, M, -8.8, 8.8, -8.8, -5.2)
    C0 = dict(x0=-4.8, x1=4.8, y0=-3.5, y1=5.5, nf=4, hf=3.6, hr=4.4, pas=2.9, toit='plat', mur=M.mur, sock=1.0, porte=(4.8, 2.4, 3.4), corniche=True, nu=True)
    Wl = dict(x0=-9.0, x1=-4.8, y0=-2.5, y1=4.5, nf=3, hf=3.5, hr=4.2, pas=2.8, toit='ardoise', rise=2.8, mur=M.mur, sock=1.0, chem=True, ins=1.2)
    Wr = dict(x0=4.8, x1=9.0, y0=-2.5, y1=4.5, nf=3, hf=3.5, hr=4.2, pas=2.8, toit='ardoise', rise=2.8, mur=M.mur, sock=1.0, chem=True, ins=1.2)
    masse(B, M, rng, Wl); masse(B, M, rng, Wr); Fy, Fx = masse(B, M, rng, C0)
    zt = C0['_zt']; entree_sobre(B, M, Fy, 3.6, 6.0, 3.5, M.pierre_l)
    porte_vitree(B, M, rng, Fy, 3.6, 6.0, 0.0, 3.4, 0, 0)
    tour_horloge(B, M, rng, -1.5, 2.8, C0['_zc'], 3.4, 4.0, 'coupole'); C0['_R'].reg('tour_horloge', C0['_zc'], -3.2, 0.2, 1.1, 4.5); L.mat_toit(B, M, C0['_R'], 'mat_g', -3.9, 4.5, 5.5); L.mat_toit(B, M, C0['_R'], 'mat_d', 3.8, 4.5, 5.5)
    B.cyl(M.pierre_l, 0, -7.0, 0.0, 0.5, 1.8, 20); B.cyl(M.verre_garde if hasattr(M, 'verre_garde') else M.v_sombre, 0, -7.0, 0.5, 0.52, 1.6, 20); B.cyl(M.pierre_l, 0, -7.0, 0.5, 1.5, 0.28, 10); B.sphere(M.pierre_l, 0, -7.0, 1.6, 0.45, 8)
    for k in range(5): arbre(B, M, -8.4 + k * 4.2, -8.2, 3.6, 0.9, rng, 'feuillu') if k != 2 else None
    for k in range(4): buisson(B, M, -6.0 + k * 4.0, -4.6, 0.45, rng, [M.fleur_r, M.fleur_j, M.fleur_b])


def r_hopital(B, M, rng, p):
    parcelle_n(B, M, 3, 3); pelouse(B, M, -14.0, -2.0, -14.0, -9.0)
    S = dict(x0=-12.5, x1=12.0, y0=-1.0, y1=9.0, nf=6, hf=3.3, hr=3.9, style='bande', mur=M.panneau, toit='plat', rez_plein=False, bandeaux=False, corniche=False, chainage=False)
    Wl = dict(x0=-12.5, x1=-5.5, y0=-9.5, y1=-1.0, nf=4, hf=3.3, hr=3.9, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False)
    Lb = dict(x0=-5.5, x1=3.5, y0=-8.0, y1=-1.0, nf=2, hf=3.5, hr=4.4, style='rideau', mur=None, toit='plat', corniche=False)
    Fy0, Fx0 = masse(B, M, rng, S); masse(B, M, rng, Wl); Fl, _ = masse(B, M, rng, Lb)
    B.cub(M.panneau2, -12.55, 12.05, -1.05, -1.0, 0.0, 0.0) if False else None
    zt = S['_zt']; x_cross = 0.0
    # croix rouge sur le haut de la barre (façade -Y)
    Fs = face_moins_y(-1.0, -12.5)
    boite_f(B, M.blanc_p, Fs, 10.6, 14.4, zt - 4.4, zt - 0.6, -0.14, 0.0); boite_f(B, M.rouge_p, Fs, 11.9, 13.1, zt - 4.1, zt - 0.9, -0.17, -0.14); boite_f(B, M.rouge_p, Fs, 10.9, 14.1, zt - 3.1, zt - 1.9, -0.20, -0.14)
    # auvent d'accueil
    auvent(B, M, Fl, 2.0, 8.8, 3.6, 3.0, 0.2, M.blanc_p)
    # héliport sur le pavillon bas
    ztl = Wl['_zt'] + 0.6; hxp, hyp = -9.0, -5.2
    B.cyl(M.panneau2, hxp, hyp, ztl, ztl + 0.12, 2.6, 28); B.cyl(M.blanc_p, hxp, hyp, ztl + 0.12, ztl + 0.14, 2.2, 28); B.cyl(M.panneau2, hxp, hyp, ztl + 0.14, ztl + 0.15, 2.0, 28)
    for (a, b, c, d) in ((hxp - 0.9, hxp - 0.6, hyp - 1.0, hyp + 1.0), (hxp + 0.6, hxp + 0.9, hyp - 1.0, hyp + 1.0), (hxp - 0.9, hxp + 0.9, hyp - 0.15, hyp + 0.15)): B.cub(M.blanc_p, a, b, c, d, ztl + 0.15, ztl + 0.18, sans='z')
    # parking visiteurs et ambulance
    parking(B, M, rng, 4.6, 13.8, -13.5, -8.0, 1, 2.7, 0.6); parking(B, M, rng, 4.6, 13.8, -13.5 + 8.0 if False else -7.0, -2.5, 0, 2.7, 0.0) if False else None
    B.cub(M.blanc_p, 9.0, 12.4, -6.6, -4.4, 0.0, 2.2) if False else None
    for k in range(3): arbre(B, M, -11.5 + k * 3.8, -12.8, 3.8, 1.0, rng, 'feuillu')
    arbre(B, M, 13.4, 0.0, 4.2, 1.0, rng, 'feuillu')


def r_supermarche(B, M, rng, p, grand=False):
    cx = 3 if grand else 2; parcelle_n(B, M, cx, cx); h = 5.0 * cx - 1.3
    xa, xb, ya, yb = -h + 0.4, h - 0.4, -h * (0.15 if not grand else 0.05), h - 0.3
    hr = 6.2 if not grand else 7.4
    m = dict(x0=xa, x1=xb, y0=ya, y1=yb, nf=1, hf=hr, hr=hr, style='bande', mur=M.panneau, toit='plat', rez_plein=True, bandeaux=False, corniche=False, chainage=False, nu=False, clim=False)
    Fy, Fx = masse(B, M, rng, m); W = xb - xa
    # façade : bandeau coloré, vitrine, entrée sous auvent, enseigne vierge
    boite_f(B, M.panneau2, Fy, 0, W, hr - 1.6, hr, -0.2, 0.0)
    boite_f(B, M.v_sombre, Fy, 1.0, W * 0.55, 0.5, hr - 1.8, -0.10, 0.05)       # vitrine en verre sombre (voir r_agence)
    for k in range(int(W * 0.55 / 1.5) + 1): u = 1.0 + k * (W * 0.55 - 1.0) / max(1, int(W * 0.55 / 1.5)); boite_f(B, M.alu_c, Fy, u - 0.05, u + 0.05, 0.4, hr - 1.8, -0.14, 0.05)
    boite_f(B, M.alu, Fy, 1.0, W * 0.55, hr - 1.9, hr - 1.8, -0.1, 0.1)
    auvent(B, M, Fy, W * 0.58, W * 0.58 + 6.0 if not grand else W * 0.58 + 7.0, 3.9, 3.8, 0.25, M.panneau2); L.vitre(B, M, Fy, W * 0.6, W * 0.6 + 4.2, 0.2, 3.4, 0.2, 'allumee', rng)
    enseigne(B, M, Fy, 1.0, W * 0.5, hr - 1.45, hr - 0.4, M.blanc_p, 0.25)
    # parking devant (côté -Y) et chariots
    parking(B, M, rng, xa - 0.2, xb, -h + 0.6, ya - 3.2, 1 if not grand else 2, 2.8, 0.55)
    B.barre(M.alu_c, (xa + 1.0, ya - 2.2, 0), (xa + 1.0, ya - 2.2, 7.5 if not grand else 11.0), 0.2); B.cub(M.panneau2, xa + 0.4, xa + 1.6, ya - 2.4, ya - 2.0, 6.0 if not grand else 9.0, 7.6 if not grand else 11.0)
    for k in range(5): arbre(B, M, xa + 1.5 + k * (W - 3.0) / 4, h - 0.0 if False else -h + 0.3, 3.4, 0.8, rng, 'feuillu') if k in (1, 3) else None
    R = m['_R']; n_ = 3 if not grand else 5   # climatiseurs de toiture en rangée, sur plots, reliés par un collecteur posé sur la membrane
    for k in range(n_): L.clim_toit(B, M, R, 'clim%d' % k, xa + 3.4 + k * 3.2, yb - 3.7, 'X', 1.5, 0.9, 1.4, 0.2); L.gaine_toit(B, M, R, 'stub%d' % k, (xa + 3.4 + k * 3.2, yb - 3.0), (xa + 3.4 + k * 3.2, yb - 1.7))
    L.gaine_toit(B, M, R, 'collecteur', (xa + 2.65, yb - 1.7), (xa + 3.4 + (n_ - 1) * 3.2, yb - 1.7))


def r_hypermarche(B, M, rng, p): r_supermarche(B, M, rng, p, True)


def r_marche(B, M, rng, p):
    parcelle_n(B, M, 1, 1); M.toile_r = L.mat_toile('toile_r', (0.78, 0.12, 0.10), (0.93, 0.89, 0.80), 0.42); M.toile_v = L.mat_toile('toile_v', (0.12, 0.42, 0.22), (0.93, 0.89, 0.80), 0.42)
    m = dict(x0=-3.8, x1=3.4, y0=-1.8, y1=3.3, nf=1, hf=5.0, hr=5.0, style='fen', pas=2.6, lw=0.9, marge=1.1, sock=0.8, toit='pignon_x', rise=2.0, mur=M.mur, bandeaux=False, corniche=False, chainage=False, saute=((0, 0), (0, 1), (0, 2), (0, 3)), encadre=False); Fy, Fx = masse(B, M, rng, m)
    for k, (a, b) in enumerate(((0.3, 2.5), (2.8, 5.0), (5.3, 7.1))):
        B.plaque_haut((M.toile_r, M.toile_v)[k % 2], (M.toile_r, M.toile_v)[k % 2], [Fy.p(a, 3.3, -0.15), Fy.p(b, 3.3, -0.15), Fy.p(b, 2.4, -1.5), Fy.p(a, 2.4, -1.5)], 0.02)
        B.cub(M.caisse, m['x0'] + a + 0.1, m['x0'] + b - 0.1, -3.4, -2.2, 0.0, 0.85); 
        for q in range(4): B.sphere((M.pomme, M.orange, M.salade, M.citron)[(q + k) % 4], m['x0'] + a + 0.5 + q * 0.4, -2.8, 0.95, 0.15, 6)
    enseigne(B, M, Fy, 1.5, 5.8, 3.7, 4.6, M.vert_p, 0.2); arbre(B, M, 3.7, -3.2, 3.2, 0.8, rng, 'feuillu')


def r_banque(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.9, x1=3.5, y0=-3.0, y1=3.3, nf=3, hf=3.6, hr=4.6, sock=1.0, pas=2.5, toit='plat', mur=M.mur, porte=(3.65, 1.8, 3.2), corniche=True, nu=True); Fy, Fx = masse(B, M, rng, m)
    porte_vitree(B, M, rng, Fy, 2.75, 4.55, 0.0, 3.2, 0, 0)
    entree_sobre(B, M, Fy, 2.75, 4.55, 3.3, M.pierre_l)
    arbre(B, M, 3.9, 2.4, 3.4, 0.7, rng, 'feuillu'); B.cub(M.fer, -3.8, 3.4, -3.95, -3.9, 0.12, 0.9) if False else None


def r_siege(B, M, rng, p):
    parcelle_n(B, M, 2, 2); pelouse(B, M, -8.8, 8.8, -8.8, -6.2)
    P = dict(x0=-8.0, x1=8.0, y0=-5.5, y1=5.5, nf=2, hf=4.0, hr=4.6, style='bande', mur=M.mur, toit='plat', bandeaux=False, corniche=False, chainage=False, nu=True)
    Fy, Fx = masse(B, M, rng, P)
    T = dict(x0=-4.8, x1=3.5, y0=-2.5, y1=4.0, nf=9, hf=3.6, hr=3.6, z0=P['_zt'], style='rideau', mur=None, toit='plat', corniche=False); masse(B, M, rng, T)
    auvent(B, M, Fy, 5.5, 12.5, 4.8, 3.4, 0.3, M.alu_c); L.vitre(B, M, Fy, 6.5, 11.5, 0.2, 3.8, 0.2, 'allumee', rng)
    for k in range(4): arbre(B, M, -7.2 + k * 4.6, -7.9, 3.4, 0.8, rng, 'feuillu')


def r_agence(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.8, x1=3.4, y0=-3.0, y1=3.2, nf=3, hf=3.1, hr=4.0, pas=2.6, lw=0.65, marge=1.1, sock=0.0, toit='plat', mur=M.mur, saute=((0, 0), (0, 1), (0, 2)), corniche=True); Fy, Fx = masse(B, M, rng, m)
    boite_f(B, M.v_sombre, Fy, 0.3, 6.9, 0.35, 3.5, -0.10, 0.05)       # vitrine en verre sombre (l'ancien quad de verre était derrière le mur : le rez se lisait « panneaux aveugles » : audit 29/12)
    for k in range(7): u = 0.3 + k * 1.1; boite_f(B, M.alu_c, Fy, u - 0.05, u + 0.05, 0.3, 3.55, -0.14, 0.05)
    boite_f(B, M.v_porte, Fy, 2.9, 4.3, 0.0, 2.9, -0.12, 0.05); boite_f(B, M.alu_c, Fy, 2.9, 4.3, 2.9, 3.0, -0.15, 0.0)       # porte d'entrée vitrée
    enseigne(B, M, Fy, 0.3, 6.9, 3.6, 4.2, M.panneau2, 0.18); buisson(B, M, 3.7, -3.6, 0.38, rng, [M.fleur_j]); arbre(B, M, 3.85, 2.4, 3.2, 0.65, rng, 'feuillu')


def r_rd(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.9, x1=3.5, y0=-3.2, y1=3.3, nf=3, hf=3.4, hr=3.9, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False, porte=None, nu=True); Fy, Fx = masse(B, M, rng, m)
    boite_f(B, M.accent2, Fy, 0, 7.4, 6.9, 7.3, -0.14, 0.0) if False else None
    B.cub(M.panneau2, -3.95, 3.55, -3.25, -3.15, 6.0, 6.4); B.cub(M.v_sombre, 0.5, 3.3, -3.25, -3.1, 0.0, 3.2); B.cub(M.alu_c, 0.4, 3.4, -3.27, -3.2, 3.2, 3.35)
    L.vitre(B, M, Fy, 4.0, 6.5, 0.1, 3.2, 0.1, 'allumee', rng)
    # toit : champ régulier de panneaux photovoltaïques sur longrines (aucun objet isolé, aucun réservoir)
    L.pv_champ(B, M, m['_R'], 'pv', -3.1, -2.4, 4, 3, 1.4, 1.05, 0.06, 1.6)
    arbre(B, M, 3.9, 2.8, 3.4, 0.7, rng, 'feuillu')


def r_entrepot(B, M, rng, p):
    parcelle_n(B, M, 1, 1); B.cub(M.bitume, -4.0, 4.0, -4.0, -2.2, 0.0, 0.03, sans='z')
    m = dict(x0=-4.0, x1=3.6, y0=-2.2, y1=3.4, nf=1, hf=8.0, hr=8.0, style='fen', mur=M.acier, toit='shed', shed_n=3, pas=99, lw=0.0, marge=99, bandeaux=False, corniche=False, chainage=False, saute=((0, 0),)); Fy, Fx = masse(B, M, rng, m)
    for k in range(3): a = 0.8 + k * 2.2; boite_f(B, M.acier2, Fy, a, a + 1.8, 0.9, 4.6, 0.10, 0.2); boite_f(B, M.fer, Fy, a - 0.1, a + 1.9, 4.6, 4.75, -0.1, 0.0); B.cub(M.fer, -4.0 + a, -4.0 + a + 1.8, -2.5, -2.2, 0.9, 1.4)
    boite_f(B, M.acier2, Fy, 0, 7.6, 6.0, 6.5, -0.12, 0.0); boite_f(B, M.acier2, Fy, 0, 7.6, 0.0, 0.6, -0.1, 0.0)
    B.cub(M.blanc_p, -1.0, 1.8, -3.9, -2.4, 0.9, 3.4) if False else None
    B.cub(M.blanc_p, 0.3, 3.3, -3.9, -2.55, 0.55, 3.2); B.cub(M.rouge_p, -1.2, 0.2, -3.9, -2.55, 0.55, 2.2); B.cub(M.ventil, 0.3, 3.3, -3.9, -2.55, 0.3, 0.55)


def r_datacenter(B, M, rng, p):
    parcelle_n(B, M, 5, 4); B.cub(M.bitume, -23.5, 23.5, -18.5, -9.0, 0.0, 0.03, sans='z')
    m = dict(x0=-20.0, x1=20.0, y0=-8.0, y1=14.5, nf=2, hf=6.5, hr=7.0, style='fen', mur=M.acier, toit='plat', pas=99, lw=0.0, marge=99, bandeaux=False, corniche=False, chainage=False, saute=((0, 0), (1, 0)), nu=True); Fy, Fx = masse(B, M, rng, m)
    W = 40.0
    for k in range(int(W / 1.4)): u = 0.7 + k * 1.4; boite_f(B, M.acier2, Fy, u, u + 0.12, 0.0, m['_zt'], -0.12, 0.0)
    boite_f(B, M.acier2, Fy, 0, W, m['_zt'] - 1.0, m['_zt'], -0.2, 0.0)
    # bloc d'accueil vitré
    Ac = dict(x0=-6.0, x1=3.0, y0=-12.0, y1=-8.0, nf=2, hf=3.6, hr=4.0, style='rideau', mur=None, toit='plat', corniche=False); masse(B, M, rng, Ac)
    R = m['_R']
    for k in range(10):
        xx = -17.5 + k * 3.4
        for (ya_, yb_) in ((-3.0, 0.0), (5.0, 8.0)):
            zt_ = L.poser(B, R, 'groupe_froid', M.acier, xx, xx + 2.4, ya_, yb_, 2.4, 0.15, M.beton); B.cyl(M.ventil, xx + 1.2, (ya_ + yb_) / 2, zt_, zt_ + 0.1, 0.95, 14)
    for k in range(6): B.cub(M.blanc_p, -19.0 + k * 3.6, -16.6 + k * 3.6, -16.5, -13.5, 0.0, 2.6); B.cyl(M.ventil, -17.8 + k * 3.6, -15.0, 2.6, 2.7, 1.0, 12)
    B.cub(M.beton, 12.0, 20.0, -16.5, -11.5, 0.0, 3.4); B.cub(M.alu_c, 12.0, 20.0, -16.5, -11.5, 3.4, 3.55)
    for k in range(4): B.barre(M.alu_c, (8.0 + k * 0.0, -16.0 + k * 1.3, 0.0), (8.0, -16.0 + k * 1.3, 6.0), 0.09) if False else None
    for k in range(5): arbre(B, M, -22.5 + k * 11.0, -17.5, 3.6, 0.9, rng, 'conifere') if k % 2 == 0 else None


RECETTES = {'police': r_police, 'pompiers': r_pompiers, 'maternelle': r_maternelle, 'creche': r_creche, 'college': r_college, 'lycee': r_lycee, 'mairie': r_mairie, 'hopital': r_hopital, 'supermarche': r_supermarche,
            'hypermarche': r_hypermarche, 'marche': r_marche, 'banque': r_banque, 'siege': r_siege, 'agence': r_agence, 'rd': r_rd, 'entrepot': r_entrepot, 'datacenter': r_datacenter}
