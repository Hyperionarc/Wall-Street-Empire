#!/usr/bin/env python3
"""Équipements communs aux usines (palettes, chariots, camions à UNE cabine, convoyeurs, racks, silos, cheminée + panache, utilités, signalisation, mobilier d'atelier).
Chaque fonction lit sa position dans le dict `e` du PLAN (u, v, z, hd) et dessine à vraie taille (mètres) ; local +x = cap de l'objet, +y = à sa gauche, z vers le haut."""
import math, random, copy
import usine_commun as C
from usine_commun import FZ
import blender_guichets_lib as L
from mathutils import Vector

_rn = random.Random(11)


def M(S, nom, col, rough=0.5, metal=0.0, coat=0.0, bev=0.01, spec=0.5):
    k = nom + col
    if k not in S.mats: S.mats[k] = L.paint(col, rough, metal=metal, coat=coat, bev=bev, spec=spec, name=nom + '_' + col.lstrip('#'))
    return S.mats[k]


def cyl_x(B, mat, x0, x1, y, z, r, seg=14):
    B.cyl(mat, (x0, y, z), (x1, y, z), r, r, seg)


def cyl_y(B, mat, x, y0, y1, z, r, seg=14):
    B.cyl(mat, (x, y0, z), (x, y1, z), r, r, seg)


def roue(B, S, x, y, r=0.5, w=0.3, sens=1):
    """Pneu + jante + moyeu. L'axe de rotation est Y."""
    pn = S.mats['caoutchouc']; jante = S.mats['acier']; y0, y1 = y - w / 2, y + w / 2
    B.cyl(pn, (x, y0, r), (x, y1, r), r, r, 22); B.cyl(jante, (x, y0 - 0.005 * sens, r), (x, y1 + 0.005 * sens, r), r * 0.62, r * 0.62, 16)
    B.cyl(S.mats['acier_fonce'], (x, y0 - 0.03, r), (x, y1 + 0.03, r), r * 0.22, r * 0.22, 10)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Palettes et charges
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def palette_euro(S, B, z=0.0):
    bois = S.mats['bois']
    for i in range(3):
        for j in range(3): B.box(bois, -0.6 + i * 0.5, -0.6 + i * 0.5 + 0.1, -0.4 + j * 0.35, -0.4 + j * 0.35 + 0.1, z, z + 0.09)
    for j in range(3): B.box(bois, -0.6, 0.6, -0.4 + j * 0.35, -0.4 + j * 0.35 + 0.1, z + 0.09, z + 0.11)
    for k in range(5): B.box(bois, -0.6 + k * 0.2325 - 0.0, -0.6 + k * 0.2325 + 0.1, -0.4, 0.4, z + 0.11, z + 0.133)
    return z + 0.145


def _sac(S, B, cx, cy, z, sx, sy, sz, col, yaw=0.0, rayure=None):
    m = M(S, 'sac', col, 0.9, bev=0.03, spec=0.15)
    with B.at(cx, cy, z, yaw=yaw):
        B.box(m, -sx / 2, sx / 2, -sy / 2, sy / 2, 0.0, sz)
        if rayure: B.box(M(S, 'sac_r', rayure, 0.9, bev=0), -sx / 2 - 0.003, sx / 2 + 0.003, -sy * 0.18, sy * 0.18, sz * 0.25, sz * 0.62)


def charge(S, B, kind, z, niveau=1.0, col=None, seed=1):
    """Charge posée sur une palette (repère palette, z = dessus de palette). niveau 0..1 : remplissage."""
    rn = random.Random(seed); top = z
    if kind == 'sacs':          # sacs de farine / ingrédients : 8 couches de 4 sacs (0,6 x 0,4 x 0,13)
        n = max(1, int(8 * niveau)); c1 = col or '#efe9d8'
        for k in range(n):
            for i in range(2):
                for j in range(2):
                    yaw = 0 if k % 2 == 0 else 90
                    if yaw == 0: _sac(S, B, -0.3 + i * 0.6, -0.2 + j * 0.4, z + k * 0.13, 0.58, 0.38, 0.12, c1, 0, '#c4402a')
                    else: _sac(S, B, -0.2 + j * 0.4 + (0 if i == 0 else 0.0), -0.3 + i * 0.6 if False else (-0.2 + i * 0.4), z + k * 0.13, 0.38, 0.58, 0.12, c1, 0, '#c4402a') if False else _sac(S, B, -0.3 + i * 0.6, -0.2 + j * 0.4, z + k * 0.13, 0.58, 0.38, 0.12, c1, 0, '#c4402a')
        top = z + n * 0.13
    elif kind == 'cartons':     # cartons 0,40 x 0,30 x 0,28 : 3 x 2 par couche
        n = max(1, int(4 * niveau)); cm = S.mats['carton']
        for k in range(n):
            for i in range(3):
                for j in range(2):
                    B.box(cm, -0.6 + i * 0.4 + 0.005, -0.6 + (i + 1) * 0.4 - 0.005, -0.4 + j * 0.4 + 0.005 + (0.0 if k % 2 == 0 else 0.0), -0.4 + (j + 1) * 0.4 - 0.005, z + k * 0.28, z + (k + 1) * 0.28 - 0.005)
            B.box(M(S, 'ruban', '#d9cfa3', 0.5, bev=0), -0.6, 0.6, -0.021, 0.021, z + (k + 1) * 0.28 - 0.006, z + (k + 1) * 0.28 + 0.001)
        top = z + n * 0.28
    elif kind == 'caisses':     # caisses plastiques à pain 0,60 x 0,40 x 0,22, empilées
        n = max(1, int(7 * niveau)); cols = [col or '#c4402a', '#e0a21f', '#2f5f9e']; cm = M(S, 'caisse_pl', cols[seed % 3], 0.45, bev=0.012)
        inner = M(S, 'caisse_in', '#2a2a2c', 0.8, bev=0)
        for k in range(n):
            for (cx, cy, yaw) in ((-0.3, -0.2, 0), (0.3, -0.2, 0), (-0.3, 0.2, 0), (0.3, 0.2, 0)):
                with B.at(cx, cy, z + k * 0.23):
                    B.box(cm, -0.295, 0.295, -0.195, 0.195, 0.0, 0.22)
                    B.box(inner, -0.27, 0.27, -0.17, 0.17, 0.2, 0.222)
                    for s_ in (-1, 1): B.box(inner, s_ * 0.296 - 0.002, s_ * 0.296 + 0.002, -0.12, 0.12, 0.06, 0.16)
        top = z + n * 0.23
    elif kind == 'rouleaux':    # rouleaux de tissu couchés, 2 couches de 3 + 3 (r = 0,17, longueur 1,1)
        n = max(1, int(6 * niveau)); cc = [col or '#2f5f9e', '#c4402a', '#e6e0cf', '#3d7a4f', '#d9a21b', '#6a3f8a']
        idx = 0
        for k in range(2):
            for j in range(3):
                if idx >= n: break
                y = -0.28 + j * 0.28 + (0.14 if k else 0.0) - (0.14 if k else 0.0); zc = z + 0.17 + k * 0.30
                B.cyl(M(S, 'tissu_' + str(idx), cc[(idx + seed) % 6], 0.9, bev=0, spec=0.1), (-0.55, y, zc), (0.55, y, zc), 0.165, 0.165, 18)
                B.cyl(S.mats['carton'], (-0.56, y, zc), (0.56, y, zc), 0.06, 0.06, 10, caps=True)
                idx += 1
        top = z + 0.34 + 0.17 * (1 if n > 3 else 0)
    elif kind == 'barres':      # fagots de ronds / carrés d'acier de 1,2 m, sanglés
        n = max(1, int(3 * niveau)); m = M(S, 'acier_brut', '#6f747a', 0.45, metal=0.9, bev=0.004)
        for k in range(n):
            for i in range(6):
                for j in range(2):
                    B.cyl(m, (-0.6, -0.30 + i * 0.12, z + 0.03 + (k * 2 + j) * 0.055), (0.6, -0.30 + i * 0.12, z + 0.03 + (k * 2 + j) * 0.055), 0.028, 0.028, 8) if False else B.box(m, -0.6, 0.6, -0.34 + i * 0.12 + 0.005, -0.34 + i * 0.12 + 0.10, z + (k * 2 + j) * 0.055 + (0.0), z + (k * 2 + j) * 0.055 + 0.052)
        for xs in (-0.35, 0.35): B.box(M(S, 'sangle', '#2a2d31', 0.7, bev=0), xs - 0.015, xs + 0.015, -0.37, 0.37, z, z + n * 0.11 + 0.01)
        top = z + n * 0.11
    elif kind == 'tole':        # paquet de tôles 1,2 x 0,8 x 0,25
        n = max(1, int(3 * niveau)); m = M(S, 'tole_brute', '#7d848b', 0.35, metal=0.9, bev=0.004)
        B.box(m, -0.6, 0.6, -0.4, 0.4, z, z + n * 0.12)
        B.box(M(S, 'tole_bord', '#4a4f55', 0.5, metal=0.8, bev=0), -0.6, 0.6, 0.39, 0.401, z, z + n * 0.12)
        top = z + n * 0.12
    elif kind == 'cartons_outils':   # cartons de produits finis (gris-bleu) : sangle de couleur
        n = max(1, int(4 * niveau)); cm = M(S, 'carton_fini', col or '#9c8a6d', 0.85, bev=0.006)
        for k in range(n):
            for i in range(2):
                for j in range(2): B.box(cm, -0.6 + i * 0.6 + 0.005, -0.6 + (i + 1) * 0.6 - 0.005, -0.4 + j * 0.4 + 0.005, -0.4 + (j + 1) * 0.4 - 0.005, z + k * 0.3, z + (k + 1) * 0.3 - 0.006)
            B.box(S.mats['accent'], -0.6, 0.6, -0.018, 0.018, z + (k + 1) * 0.3 - 0.007, z + (k + 1) * 0.3 + 0.001)
        top = z + n * 0.3
    elif kind == 'tshirts':     # cartons de vêtements, plus clairs
        n = max(1, int(4 * niveau)); cm = M(S, 'carton_blanc', col or '#d8ccae', 0.85, bev=0.006)
        for k in range(n):
            for i in range(2):
                for j in range(2): B.box(cm, -0.6 + i * 0.6 + 0.005, -0.6 + (i + 1) * 0.6 - 0.005, -0.4 + j * 0.4 + 0.005, -0.4 + (j + 1) * 0.4 - 0.005, z + k * 0.32, z + (k + 1) * 0.32 - 0.006)
        top = z + n * 0.32
    if kind in ('sacs', 'cartons', 'caisses', 'tshirts', 'cartons_outils') and niveau > 0.55 and kind != 'caisses':   # film étirable (palette finie)
        B.box(S.mats['film'], -0.62, 0.62, -0.42, 0.42, z + 0.01, top + 0.004) if kind != 'sacs' else None
    return top


def palette(S, e):
    """Palette EUR chargée. e : u, v, z, hd, charge, niveau, col, seed."""
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        z = palette_euro(S, B)
        if e.get('charge') and e.get('charge') != 'vide': charge(S, B, e['charge'], z, e.get('niveau', 1.0), e.get('col'), e.get('seed', 1))
    S.reg(e['id'], 'palette', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'palette de ' + str(e.get('charge'))), charge=e.get('charge'), niveau=e.get('niveau', 1.0), taille_m=[1.2, 0.8])


def palette_inline(S, B, u_local, v_local, charge_kind, niveau=1.0, z=0.0, hd=0.0, col=None, seed=1):
    with B.at(u_local, v_local, z, yaw=hd):
        t = palette_euro(S, B)
        if charge_kind and charge_kind != 'vide': charge(S, B, charge_kind, t, niveau, col, seed)


def transpalette(S, e):
    """Transpalette manuel (fourches vers +x). e['charge'] : palette posée dessus."""
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        r = M(S, 'transp', '#c4402a', 0.4, bev=0.01); fer = S.mats['acier_fonce']
        for sd in (-1, 1):
            B.box(r, 0.0, 1.15, sd * 0.27 - 0.08, sd * 0.27 + 0.08, 0.05, 0.1); B.box(r, 1.1, 1.18, sd * 0.27 - 0.07, sd * 0.27 + 0.07, 0.05, 0.08)
            B.cyl(S.mats['caoutchouc'], (1.05, sd * 0.27, 0.04), (1.05, sd * 0.27, 0.04), 0.04, 0.04, 8) if False else None
        B.box(r, -0.12, 0.08, -0.3, 0.3, 0.04, 0.22); B.cyl(fer, (-0.05, 0.0, 0.2), (-0.35, 0.0, 1.05), 0.022, 0.022, 8); B.box(M(S, 'poignee', '#1c1d20', 0.6, bev=0.01), -0.42, -0.28, -0.12, 0.12, 1.0, 1.06)
        for sd in (-1, 1): B.cyl(S.mats['caoutchouc'], (1.12, sd * 0.27, 0.045), (1.12, sd * 0.27, 0.045), 0.045, 0.045, 8) if False else None
        if e.get('charge'):
            with B.at(0.62, 0.0, 0.10): t = palette_euro(S, B); charge(S, B, e['charge'], t, e.get('niveau', 1.0), e.get('col'), e.get('seed', 2))
    S.reg(e['id'], 'transpalette', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'déplace une palette de la réception à son poste'), taille_m=[1.6, 0.6])


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Chariot élévateur (1 conducteur assis ; fourches sous la charge)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def chariot(S, e):
    """Chariot à contrepoids électrique 2,5 t. Origine = milieu de l'essieu avant ; +x = fourches. Plancher de cabine à 0,42 m ; le conducteur (acteur 'assis', volant) est posé par `chariot_siege`."""
    col = e.get('col', '#e07d1a'); corps = M(S, 'chariot_c', col, 0.4, coat=0.5, bev=0.02); noir = S.mats['noir']; acier = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        B.box(corps, -1.25, -0.50, -0.56, 0.56, 0.22, 0.80)                                   # capot batterie sous le siège
        B.prism_xz(corps, [(-1.30, 0.18), (-1.30, 0.80), (-1.08, 1.0), (-0.62, 1.0), (-0.50, 0.80), (-0.50, 0.18)], -0.57, 0.57)   # contrepoids arrondi
        B.box(corps, -0.50, 0.14, -0.50, 0.50, 0.22, 0.40); B.box(acier, -0.50, 0.14, -0.40, 0.40, 0.40, 0.42)    # plancher + plaque de pieds
        B.box(noir, 0.14, 0.34, -0.50, 0.50, 0.22, 0.70); B.box(corps, 0.14, 0.30, -0.5, 0.5, 0.70, 0.74)         # tablier avant
        feu = M(S, 'feu_ar', '#b32a22', 0.4, bev=0.005)
        B.box(feu, -1.31, -1.28, -0.5, -0.38, 0.62, 0.74); B.box(feu, -1.31, -1.28, 0.38, 0.5, 0.62, 0.74)
        sg = M(S, 'siege', '#23252a', 0.8, bev=0.02)
        B.box(sg, -0.80, -0.36, -0.22, 0.22, 0.80, 0.88); B.box(sg, -0.84, -0.78, -0.22, 0.22, 0.88, 1.40)       # siège et dossier
        B.cyl(noir, (0.17, 0.0, 0.72), (0.09, 0.0, 1.38), 0.03, 0.03, 8)                                          # colonne de direction (le volant est tenu par le conducteur)
        for (px, py) in ((-0.82, -0.55), (-0.82, 0.55), (0.10, -0.50), (0.10, 0.50)):                                # arceau de protection
            B.box(noir, px - 0.03, px + 0.03, py - 0.03, py + 0.03, 0.74 if px < 0 else 0.74, 2.08)
        B.box(noir, -0.86, 0.14, -0.58, 0.58, 2.06, 2.1)
        for k in range(5): B.box(noir, -0.82 + k * 0.2, -0.80 + k * 0.2, -0.55, 0.55, 2.1, 2.12)
        B.box(S.mats['glow_ambre'], -0.95, -0.85, -0.08, 0.08, 2.12, 2.24)                                            # gyrophare
        for sd in (-1, 1): B.box(acier, 0.34, 0.46, sd * 0.4 - 0.06, sd * 0.4 + 0.06, 0.2, 2.05)                     # mât
        B.box(acier, 0.34, 0.46, -0.4, 0.4, 1.95, 2.05)
        lift = e.get('levee', 0.12)
        B.box(noir, 0.47, 0.54, -0.46, 0.46, 0.25 + lift, 1.05 + lift)
        for sd in (-1, 1):
            B.box(S.mats['acier'], 0.49, 1.59, sd * 0.28 - 0.06, sd * 0.28 + 0.06, 0.04 + lift, 0.09 + lift); B.box(S.mats['acier'], 0.49, 0.56, sd * 0.28 - 0.06, sd * 0.28 + 0.06, 0.04 + lift, 1.0 + lift)
            B.cyl(noir, (0.41, sd * 0.2, 0.3), (0.41, sd * 0.2, 1.95), 0.012, 0.012, 6)
        for sd in (-1, 1): roue(B, S, 0.0, sd * 0.5, 0.33, 0.24); roue(B, S, -1.0, sd * 0.5, 0.26, 0.2)
        if e.get('charge'):
            with B.at(1.04, 0.0, 0.09 + lift):
                t = palette_euro(S, B); charge(S, B, e['charge'], t, e.get('niveau', 1.0), e.get('col_charge'), e.get('seed', 3))
    S.reg(e['id'], 'chariot', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'déplace et charge les palettes'), conducteurs=1, taille_m=[2.9, 1.2])


def chariot_siege(e):
    """Position (u, v, z) des pieds du conducteur d'un chariot : sur la plaque de pieds (z + 0,42), 0,42 m derrière l'essieu avant."""
    hd = math.radians(e.get('hd', 0.0)); dx = -0.42
    return e['u'] + dx * math.cos(hd), e['v'] + dx * math.sin(hd), e.get('z', 0.0) + 0.42


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Camion porteur 9 m, UNE cabine. Origine = arrière du plateau au sol (x = 0), +x = vers la cabine (avant).
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def camion(S, e):
    """Camion porteur de 9 m, UNE cabine. Origine = arrière du plateau (x = 0, au contact des butoirs du quai) ; +x vers la cabine. Plancher de caisse à FZ - 3 cm (hauteur du quai).
    type 'caisse' = fourgon bâché à rideau latéral relevé (on voit les palettes) ; 'plateau' = plateau à ridelles basses (on voit les caisses chargées)."""
    typ = e.get('type', 'caisse'); cab_c = M(S, 'cabine', e.get('cab', '#2f5f9e'), 0.3, coat=0.8, bev=0.02, spec=0.6)
    body_c = M(S, 'caisse_c', e.get('body', '#e9e6dc'), 0.42, coat=0.4, bev=0.015); band = M(S, 'bande', e.get('bande', '#c4402a'), 0.4, bev=0.008)
    noir = S.mats['noir']; chassis = M(S, 'chassis', '#26292d', 0.6, metal=0.4, bev=0.01)
    verre = L.verre('#0c161e') if S.passe != 'emission' else C.glow('#111111', 0.0); chrome = S.mats['inox']
    zf = FZ - 0.03; w2 = 1.25; xc = 6.5
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        B.box(chassis, 0.0, 8.6, -0.55, 0.55, 0.55, 0.92); B.box(noir, 0.0, 0.25, -w2, w2, 0.6, 0.88)           # châssis, pare-chocs arrière
        B.box(M(S, 'plancher_c', '#4c4f54', 0.7, metal=0.3, bev=0.01), 0.0, 6.3, -w2, w2, 0.92, zf)             # plancher de chargement
        for sd in (-1, 1):
            B.box(chassis, 0.6, 2.4, sd * 0.98 - 0.12, sd * 0.98 + 0.12, 0.5, 0.80)                                # caissons (batteries, réservoir)
            B.cyl(S.mats['inox'], (3.0, sd * 0.9, 0.62), (4.9, sd * 0.9, 0.62), 0.26, 0.26, 14)
        # cabine
        B.prism_xz(cab_c, [(xc, 0.72), (xc, 2.95), (xc + 0.95, 3.12), (xc + 1.9, 2.98), (xc + 2.5, 2.1), (xc + 2.5, 0.78)], -w2 + 0.05, w2 - 0.05)
        B.prism_xz(cab_c, [(xc, 2.9), (xc, 3.15), (xc + 1.15, 3.3), (xc + 1.9, 3.1)], -w2 + 0.25, w2 - 0.25)    # déflecteur de toit
        nx, nz = 0.84, 0.6
        B.quad(verre, (xc + 1.92 + nx * 0.015, -w2 + 0.26, 2.95 + nz * 0.015), (xc + 1.92 + nx * 0.015, w2 - 0.26, 2.95 + nz * 0.015), (xc + 2.46 + nx * 0.015, w2 - 0.26, 2.16 + nz * 0.015), (xc + 2.46 + nx * 0.015, -w2 + 0.26, 2.16 + nz * 0.015))
        for sd in (-1, 1):
            ya, yb = ((sd * (w2 - 0.05) - 0.012, sd * (w2 - 0.05) + 0.018) if sd > 0 else (sd * (w2 - 0.05) - 0.018, sd * (w2 - 0.05) + 0.012))
            B.prism_xz(verre, [(xc + 0.25, 2.8), (xc + 0.25, 1.78), (xc + 1.9, 1.78), (xc + 2.28, 2.2), (xc + 1.75, 2.85)], ya, yb)
            yc = sd * (w2 - 0.04)
            B.box(noir, xc + 1.15, xc + 1.19, yc - 0.03, yc + 0.03, 0.9, 2.8)                                     # ligne de portière
            B.box(chrome, xc + 1.0, xc + 1.1, yc - 0.04, yc + 0.04, 1.45, 1.5)                                    # poignée
            B.cyl(noir, (xc + 2.05, sd * w2, 2.4), (xc + 2.05, sd * (w2 + 0.3), 2.5), 0.015, 0.015, 6)           # bras de rétroviseur
            B.box(noir, xc + 2.0, xc + 2.12, sd * (w2 + 0.3) - 0.04, sd * (w2 + 0.3) + 0.04, 2.25, 2.7)
            B.box(S.mats['acier_fonce'], xc + 0.7, xc + 1.6, sd * (w2 - 0.02) - 0.1, sd * (w2 + 0.2) + 0.1, 0.38, 0.44)   # marchepied
        B.box(noir, xc + 2.46, xc + 2.52, -w2 + 0.2, w2 - 0.2, 0.9, 1.9)                                          # calandre
        for k in range(6): B.box(chrome, xc + 2.5, xc + 2.53, -w2 + 0.28, w2 - 0.28, 1.0 + k * 0.14, 1.04 + k * 0.14)
        for sd in (-1, 1): B.box(M(S, 'phare', '#f6f1dc', 0.1, bev=0.01), xc + 2.46, xc + 2.52, sd * (w2 - 0.38) - 0.17, sd * (w2 - 0.38) + 0.17, 0.95, 1.18)
        B.box(noir, xc + 2.4, xc + 2.62, -w2 + 0.04, w2 - 0.04, 0.5, 0.82)
        B.cyl(chrome, (xc - 0.18, -1.0, 0.8), (xc - 0.18, -1.0, 3.55), 0.06, 0.06, 10)                           # échappement vertical derrière la cabine
        if typ == 'caisse':
            H_ = 3.25
            B.box(body_c, 0.0, 6.3, -w2, -w2 + 0.06, zf, H_)                                                       # flanc -v plein
            B.box(body_c, 6.24, 6.3, -w2, w2, zf, H_)                                                              # cloison de tête
            if S.mode != 'int': B.box(body_c, -0.0, 6.3, -w2, w2, H_ - 0.06, H_)                                   # toit (ôté en coupe pour voir le chargement)
            for k in range(8): B.box(S.mats['acier'], 0.2 + k * 0.78, 0.26 + k * 0.78, -w2 - 0.012, -w2, zf, H_)
            for sd in (-1, 1): B.box(band, 0.0, 6.3, sd * w2 + (0.0 if sd > 0 else -0.012), sd * w2 + (0.012 if sd > 0 else 0.0), 1.9, 2.3) if sd < 0 else None
            # flanc +v : rideau relevé (rouleau en haut) et montants tous les 1,5 m ; on voit le chargement
            B.cyl(M(S, 'rideau', e.get('body', '#e9e6dc'), 0.7, bev=0), (0.15, w2 - 0.04, H_ - 0.22), (6.15, w2 - 0.04, H_ - 0.22), 0.16, 0.16, 12)
            for k in range(5): B.box(S.mats['acier_fonce'], 0.05 + k * 1.5, 0.13 + k * 1.5, w2 - 0.08, w2, zf, H_ - 0.06)
            B.box(S.mats['acier_fonce'], 0.0, 6.3, w2 - 0.06, w2, zf, zf + 0.12)
            for k in range(4):
                with B.at(0.9 + k * 1.4, 0.0, zf, yaw=90 if False else 0.0):
                    pass
            for (cx, cy, kind, niv, hd_) in e.get('charges', []):
                with B.at(cx, cy, zf, yaw=hd_):
                    t = palette_euro(S, B); charge(S, B, kind, t, niv, e.get('col_charge'), int(cx * 7) % 5)
            for sd in (-1, 1):                                                                                      # portes arrière ouvertes, rabattues contre les flancs
                B.box(body_c, -0.02, 1.2, sd * (w2 + 0.03) + (0.0 if sd > 0 else -0.05), sd * (w2 + 0.03) + (0.05 if sd > 0 else 0.0), zf + 0.1, H_ - 0.05)
            B.box(S.mats['acier'], -0.14, 0.02, -w2 + 0.1, w2 - 0.1, zf - 0.2, zf - 0.1)                           # marchepied arrière
        else:
            plat = M(S, 'plateau', '#4c4f54', 0.7, metal=0.3, bev=0.01)
            for sd in (-1, 1):
                B.box(body_c, 0.0, 6.3, (w2 - 0.05) if sd > 0 else -w2, w2 if sd > 0 else -(w2 - 0.05), zf, zf + 0.42)     # ridelles basses
                for k in range(8): B.box(S.mats['acier_fonce'], 0.15 + k * 0.85, 0.21 + k * 0.85, (w2 - 0.03) if sd > 0 else -w2 - 0.0, (w2 + 0.03) if sd > 0 else -w2 + 0.06, zf, zf + 0.46)
                B.box(band, 0.0, 6.3, (w2 - 0.05) if sd > 0 else -w2 - 0.01, (w2 + 0.01) if sd > 0 else -w2 + 0.0, zf + 0.15, zf + 0.30)
            B.box(body_c, 0.0, 0.06, -w2, w2, zf, zf + 0.42); B.box(body_c, 6.24, 6.3, -w2, w2, zf, zf + 0.9)         # ridelle arrière basse, ganse de tête haute
            for (cx, cy, kind, niv, hd_) in e.get('charges', []):
                with B.at(cx, cy, zf, yaw=hd_):
                    t = palette_euro(S, B); charge(S, B, kind, t, niv, e.get('col_charge'), int(cx * 7) % 5)
        # roues : essieu avant simple, essieu arrière jumelé
        for sd in (-1, 1):
            roue(B, S, xc + 1.0, sd * (w2 - 0.15), 0.52, 0.32)
            roue(B, S, 1.5, sd * (w2 - 0.2), 0.52, 0.28); roue(B, S, 1.5, sd * (w2 - 0.58), 0.52, 0.28)
            B.box(noir, 1.0, 2.0, sd * (w2 - 0.03) - 0.2 * sd - 0.12, sd * (w2 - 0.03) - 0.2 * sd + 0.12, 1.07, 1.1) if False else None
            B.box(M(S, 'feu_ar', '#b32a22', 0.4, bev=0.005), -0.03, 0.0, sd * 1.05 - 0.1, sd * 1.05 + 0.1, 0.72, 0.9)
    S.reg(e['id'], 'camion', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'camion de livraison'), cabines=1, type=typ, longueur_m=9.0, largeur_m=2.5, point_chargement=e.get('quai'),
          distance_quai_m=round(e['u'] - S.plan['hall']['u1'] - 0.04, 2), fonction=e.get('fonction', ''))


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Convoyeur
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def convoyeur(S, e):
    """Convoyeur droit de longueur L (m) et de largeur w : cadre inox / acier, bande, rouleaux d'extrémité, pieds. e['bande'] : 'noir' | 'mailles' | 'blanc' | 'rouleaux'."""
    Lc, w, h = e['L'], e.get('w', 0.6), e.get('h', 0.85); typ = e.get('bande', 'noir')
    cadre = S.mats['inox'] if e.get('inox', True) else S.mats['acier_fonce']
    bande = {'noir': M(S, 'bande_n', '#26282c', 0.85, bev=0.004), 'blanc': M(S, 'bande_b', '#e6e6e0', 0.6, bev=0.004), 'mailles': M(S, 'bande_m', '#a7acb0', 0.4, metal=0.8, bev=0.002), 'bleu': M(S, 'bande_bl', '#3a6ea5', 0.6, bev=0.004), 'rouleaux': M(S, 'rouleau', '#b8bdc2', 0.3, metal=0.9, bev=0.002)}[typ]
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        for sd in (-1, 1): B.box(cadre, 0.0, Lc, sd * (w / 2 + 0.03) - 0.03, sd * (w / 2 + 0.03) + 0.03, h - 0.13, h + 0.03)        # longerons
        if typ == 'rouleaux':
            n = int(Lc / 0.11)
            for k in range(n): B.cyl(bande, (0.05 + k * Lc / n, -w / 2, h - 0.02), (0.05 + k * Lc / n, w / 2, h - 0.02), 0.025, 0.025, 8)
        else:
            B.box(bande, 0.04, Lc - 0.04, -w / 2, w / 2, h - 0.015, h + 0.0)
            for xe in (0.04, Lc - 0.04): B.cyl(S.mats['acier'], (xe, -w / 2, h - 0.06), (xe, w / 2, h - 0.06), 0.05, 0.05, 12)
            B.box(M(S, 'bande_j', '#2a2c30', 0.9, bev=0), 0.04, Lc - 0.04, -w / 2, w / 2, h - 0.17, h - 0.15)
        npieds = max(2, int(Lc / 1.1) + 1)
        for k in range(npieds):
            x = 0.1 + k * (Lc - 0.2) / (npieds - 1)
            for sd in (-1, 1): B.box(cadre, x - 0.025, x + 0.025, sd * (w / 2 + 0.03) - 0.025, sd * (w / 2 + 0.03) + 0.025, 0.04, h - 0.12); B.box(S.mats['acier_fonce'], x - 0.06, x + 0.06, sd * (w / 2 + 0.03) - 0.06, sd * (w / 2 + 0.03) + 0.06, 0.0, 0.04)
            B.box(cadre, x - 0.015, x + 0.015, -w / 2 - 0.03, w / 2 + 0.03, 0.3, 0.33)
        # petit coffret moteur + capot de tambour
        B.box(S.mats['acier'], Lc - 0.35, Lc + 0.0, -w / 2 - 0.1, -w / 2 - 0.0, h - 0.3, h - 0.05)
        B.box(S.mats['bleu_secu'], Lc - 0.3, Lc - 0.05, -w / 2 - 0.25, -w / 2 - 0.1, h - 0.28, h - 0.1)
    S.reg(e['id'], 'convoyeur', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'porte le produit d\'une machine à la suivante'), longueur_m=Lc, largeur_m=w, amont=e.get('entree'), aval=e.get('sortie'), moyen='convoyeur')


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Racks, bacs, utilités
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def rack(S, e):
    """Rack à palettes : travées de 2,7 m, 3 niveaux (0,15 / 1,65 / 3,15), lisses orange, échelles bleues. e['palettes'] : liste (travée, niveau, charge, niveau_remplissage)."""
    nt = e.get('travees', 2); prof = 1.0; nv = e.get('niveaux', 3); haut = 1.5 * nv + 0.2; Lt = 2.7
    bleu = M(S, 'rack_b', '#2a5f9c', 0.4, bev=0.008); ora = M(S, 'rack_o', '#e07d1a', 0.4, bev=0.008)
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        for k in range(nt + 1):
            for sd in (-1, 1): B.box(bleu, k * Lt - 0.04, k * Lt + 0.04, sd * (prof / 2) - 0.04, sd * (prof / 2) + 0.04, 0.0, haut)
            B.box(bleu, k * Lt - 0.015, k * Lt + 0.015, -prof / 2, prof / 2, 0.3, 0.33)
            for j in range(3): B.box(bleu, k * Lt - 0.012, k * Lt + 0.012, -prof / 2, prof / 2, 0.5 + j * 0.55, 0.52 + j * 0.55) if False else None
        for n in range(nv):
            z0 = 0.15 + n * 1.5
            for k in range(nt):
                for sd in (-1, 1): B.box(ora, k * Lt, (k + 1) * Lt, sd * (prof / 2) - 0.03, sd * (prof / 2) + 0.03, z0, z0 + 0.12)
        for (k, n, kind, niv) in e.get('palettes', []):
            z0 = 0.15 + n * 1.5 + 0.12
            for q in range(2):
                with B.at(k * Lt + 0.65 + q * 1.4, 0.0, z0, yaw=0):
                    t = palette_euro(S, B); charge(S, B, kind, t, niv, e.get('col'), (k * 3 + n * 5 + q) % 5) if kind and kind != 'vide' else None
    S.reg(e['id'], 'rack', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'stocke les palettes de matière ou de produit fini'), travees=nt, niveaux=nv)


def silo(S, e):
    """Silo cylindrique sur pieds : virole, cône, échelle à crinoline, filtre de dépoussiérage en toit, tuyau de remplissage (prise de raccord à 1,3 m), indicateur de niveau."""
    r = e.get('r', 0.9); h = e.get('h', 8.0); col = e.get('col', '#c9ced2'); mat = M(S, 'silo', col, 0.3, metal=0.75, bev=0.008)
    acier = S.mats['acier']; fonce = S.mats['acier_fonce']
    u, v = e['u'], e['v']; z0 = 2.2                                                # le cône est à 2,2 m du sol (passage d'un camion benne / vis)
    S.cyl_v(mat, u, v, z0 + 0.8, z0 + h - 1.6, r, seg=28)
    S.cyl_v(mat, u, v, z0 + h - 1.6, z0 + h - 1.0, r, r * 0.35, seg=28)                    # toit conique
    S.cyl_v(mat, u, v, z0 + 0.0, z0 + 0.8, r * 0.14, r, seg=28)                             # cône inférieur (trémie)
    for k in range(5): S.cyl_v(M(S, 'silo_joint', '#aab0b5', 0.4, metal=0.8, bev=0), u, v, z0 + 0.9 + k * 1.1, z0 + 0.95 + k * 1.1, r + 0.012, seg=28)
    for k in range(4):                                                                       # pieds en poutrelles
        a = math.pi / 4 + k * math.pi / 2; px = u + (r - 0.08) * math.cos(a); pv = v + (r - 0.08) * math.sin(a)
        S.B.box(fonce, px - CX_ - 0.07, px - CX_ + 0.07, CY_ - pv - 0.07, CY_ - pv + 0.07, 0.0, z0 + 0.9)
    S.cyl_v(M(S, 'socle_s', '#8f8c83', 0.9, bev=0.01), u, v, 0.0, 0.12, r + 0.5, seg=28)
    # échelle à crinoline côté +u/+v visible
    a = math.radians(0 + 45); lx = u + (r + 0.07) * math.cos(a); lv = v + (r + 0.07) * math.sin(a)
    for dz in (0.0, 0.0): pass
    S.B.box(fonce, lx - CX_ - 0.03, lx - CX_ + 0.03, CY_ - lv - 0.2, CY_ - lv - 0.14, 0.2, z0 + h - 1.0); S.B.box(fonce, lx - CX_ - 0.03, lx - CX_ + 0.03, CY_ - lv + 0.14, CY_ - lv + 0.2, 0.2, z0 + h - 1.0)
    for k in range(int((z0 + h - 1.2) / 0.3)): S.B.box(fonce, lx - CX_ - 0.02, lx - CX_ + 0.02, CY_ - lv - 0.17, CY_ - lv + 0.17, 0.3 + k * 0.3, 0.32 + k * 0.3)
    for k in range(int((z0 + h - 2.8) / 0.9)): S.cyl_v(fonce, lx + 0.02, lv, 2.6 + k * 0.9, 2.64 + k * 0.9, 0.38, seg=14) if False else None
    # filtre de dépoussiérage (boîtier) et garde-corps en haut
    S.B.box(S.mats['blanc'], u - CX_ - 0.28, u - CX_ + 0.28, CY_ - v - 0.2, CY_ - v + 0.2, z0 + h - 1.0, z0 + h - 0.4); S.cyl_v(acier, u, v, z0 + h - 0.4, z0 + h - 0.15, 0.12, seg=12)
    # tuyau de remplissage : raccord pompier à 1,3 m, descente verticale, coude vers l'extérieur
    S.cyl_v(M(S, 'tuyau', '#b9bdc0', 0.3, metal=0.9, bev=0.004), u + r + 0.16, v, 1.3, z0 + h - 1.5, 0.055, seg=10)
    S.B.box(S.mats['rouge'], u + r + 0.1 - CX_, u + r + 0.22 - CX_, CY_ - v - 0.06, CY_ - v + 0.06, 1.25, 1.4) if False else None
    S.cyl_v(S.mats['rouge'], u + r + 0.16, v, 1.2, 1.42, 0.085, seg=10)
    S.reg(e['id'], 'silo', u, v, 0.0, 0, raison=e.get('raison', 'stocke la matière en vrac'), diametre_m=2 * r, hauteur_m=z0 + h, **e.get('meta', {}))


CX_, CY_ = C.CX, C.CY


def cheminee(S, e):
    """Cheminée en tôle inox avec haubans et panache de fumée discret (ellipsoïdes translucides) ; sort du conduit d'un four ou d'une chaudière."""
    u, v, z0, h, r = e['u'], e['v'], e.get('z', 0.0), e['h'], e.get('r', 0.28)
    m = M(S, 'cheminee', e.get('col', '#7e868c'), 0.35, metal=0.8, bev=0.006)
    S.cyl_v(m, u, v, z0, z0 + h, r, r * 0.9, seg=20)
    for k in range(int(h / 1.4)): S.cyl_v(M(S, 'chem_b', '#4a4f55', 0.5, metal=0.7, bev=0), u, v, z0 + 0.5 + k * 1.4, z0 + 0.58 + k * 1.4, r * 1.04, seg=20)
    S.cyl_v(S.mats['acier_fonce'], u, v, z0 + h, z0 + h + 0.1, r * 0.95, r * 1.05, seg=20)
    if e.get('hauban', True):
        for a in (math.radians(20), math.radians(110), math.radians(200)):
            S.tube_uv(S.mats['acier'], [(u, v, z0 + h * 0.72), (u + math.cos(a) * 1.6, v + math.sin(a) * 1.6, z0 + 0.0)], 0.012, seg=4) if False else None
    if e.get('fumee', True):          # panache discret : 6 bouffées translucides qui grossissent et dérivent vers -v / +u (vent faible)
        fum = L.paint('#f2f0ea', 0.95, alpha=0.42, bev=0, spec=0.0, name='fumee')
        rn = random.Random(int(u * 13 + v * 7))
        for k in range(6):
            cx = u + 0.28 * k + 0.08 * math.sin(k * 1.9); cv = v - 0.14 * k + rn.uniform(-0.04, 0.04); cz = z0 + h + 0.35 + k * 0.62; rr = 0.16 + 0.11 * k
            S.B.sph(fum, S.w(cx, cv, cz), rr, rr * 0.92, rr * 0.85, seg=12, rings=6)
    S.reg(e['id'], 'cheminee', u, v, z0, 0, raison=e.get('raison', 'évacue les fumées du four / de la chaudière'), hauteur_m=h, source=e.get('source'))


def transfo(S, e):
    """Poste de transformation HTA/BT : caisson béton, grille de ventilation, isolateurs, clôture, panneau pictogramme danger électrique."""
    with S.at(e['u'], e['v'], 0.0, e.get('hd', 0.0)) as B:
        B.box(S.mats['socle'], -1.0, 1.0, -0.75, 0.75, 0.0, 0.12)
        B.box(M(S, 'poste', '#aeb4a6', 0.8, bev=0.01), -0.8, 0.8, -0.55, 0.55, 0.12, 2.3); B.box(S.mats['acier_fonce'], -0.85, 0.85, -0.6, 0.6, 2.3, 2.38)
        for k in range(6): B.box(S.mats['acier_fonce'], 0.801, 0.82, -0.42 + k * 0.14, -0.35 + k * 0.14, 0.5, 1.9)
        for k in range(3): B.cyl(M(S, 'isolant', '#8a5a3c', 0.3, bev=0), (-0.4 + k * 0.4, 0.0, 2.38), (-0.4 + k * 0.4, 0.0, 2.8), 0.07, 0.04, 10)
        B.box(S.mats['jaune'], 0.801, 0.815, -0.2, 0.2, 1.95, 2.15); B.box(S.mats['noir'], 0.815, 0.82, -0.04, 0.04, 2.0, 2.1)
        for sd in (-1, 1):
            B.cyl(S.mats['acier'], (1.1, sd * 0.85, 0.0), (1.1, sd * 0.85, 1.4), 0.025, 0.025, 6); B.cyl(S.mats['acier'], (-1.1, sd * 0.85, 0.0), (-1.1, sd * 0.85, 1.4), 0.025, 0.025, 6)
        for sx in (-1.1, 1.1): B.box(S.mats['acier'], sx - 0.01, sx + 0.01, -0.85, 0.85, 0.5, 0.52); B.box(S.mats['acier'], sx - 0.01, sx + 0.01, -0.85, 0.85, 1.2, 1.22)
        B.box(S.mats['acier'], -1.1, 1.1, 0.84, 0.86, 0.5, 0.52); B.box(S.mats['acier'], -1.1, 1.1, 0.84, 0.86, 1.2, 1.22); B.box(S.mats['acier'], -1.1, 1.1, -0.86, -0.84, 0.5, 0.52); B.box(S.mats['acier'], -1.1, 1.1, -0.86, -0.84, 1.2, 1.22)
    S.reg(e['id'], 'transformateur', e['u'], e['v'], 0.0, e.get('hd', 0), raison=e.get('raison', 'alimente les machines de l\'usine en basse tension'), alimente='armoire_elec')


def compresseur(S, e):
    """Compresseur d'air en abri grillagé : réservoir horizontal, moteur, tuyau vers le hall."""
    with S.at(e['u'], e['v'], 0.0, e.get('hd', 0.0)) as B:
        B.box(S.mats['socle'], -0.9, 0.9, -0.6, 0.6, 0.0, 0.1)
        B.cyl(M(S, 'reservoir', '#2f6f4f', 0.4, coat=0.4, bev=0), (-0.7, 0.2, 0.55), (0.7, 0.2, 0.55), 0.3, 0.3, 18)
        B.box(M(S, 'moteur', '#3c5a8a', 0.4, bev=0.01), -0.7, 0.0, -0.45, 0.0, 0.15, 0.75); B.cyl(S.mats['acier_fonce'], (-0.35, -0.2, 0.75), (-0.35, -0.2, 0.95), 0.2, 0.2, 14)
        B.box(S.mats['jaune'], 0.4, 0.7, -0.5, -0.3, 0.2, 0.7)
        B.tube(M(S, 'tuyau_air', '#3a6ea5', 0.4, bev=0), [(0.7, 0.2, 0.7), (0.9, 0.3, 1.0), (0.9, 0.3, 1.6)], 0.035, seg=8)
        for z in (0.0, 1.4):
            B.box(S.mats['acier'], -1.0, 1.0, -0.7, -0.68, z, z + 0.02); B.box(S.mats['acier'], -1.0, 1.0, 0.68, 0.7, z, z + 0.02)
        for sx in (-1.0, 1.0):
            for sy in (-0.69, 0.69): B.box(S.mats['acier'], sx - 0.02, sx + 0.02, sy - 0.02, sy + 0.02, 0.0, 1.4)
        for k in range(12): B.box(S.mats['acier'], -1.0 + k * 0.18, -0.99 + k * 0.18, 0.69 - 0.005, 0.69 + 0.005, 0.0, 1.4)
    S.reg(e['id'], 'compresseur', e['u'], e['v'], 0.0, e.get('hd', 0), raison=e.get('raison', 'fournit l\'air comprimé aux machines (tuyau vers le hall)'))


def cuve_gaz(S, e):
    """Cuve de gaz aérienne (propane) sur berceaux, jaune de sécurité, bac de rétention."""
    with S.at(e['u'], e['v'], 0.0, e.get('hd', 0.0)) as B:
        B.box(S.mats['socle'], -1.5, 1.5, -0.8, 0.8, 0.0, 0.1)
        B.cyl(M(S, 'cuve_g', '#e8e6dc', 0.3, coat=0.4, bev=0), (-1.1, 0, 0.7), (1.1, 0, 0.7), 0.5, 0.5, 20)
        for sx in (-0.7, 0.7): B.box(S.mats['acier_fonce'], sx - 0.08, sx + 0.08, -0.4, 0.4, 0.1, 0.3)
        B.cyl(S.mats['acier'], (0.0, 0.0, 1.15), (0.0, 0.0, 1.3), 0.12, 0.1, 10)
        B.box(S.mats['rouge'], -1.5, 1.5, 0.78, 0.82, 0.0, 0.5) if False else None
    S.reg(e['id'], 'cuve', e['u'], e['v'], 0.0, e.get('hd', 0), raison=e.get('raison', 'alimente en gaz le four / la chaudière (conduite vers le hall)'))


def extincteur(S, u, v, z, face, ident, axe='u'):
    """Extincteur 6 kg sur patère au mur, signal rouge au-dessus (pictogramme). face : direction de la normale du mur (+1 / -1) selon l'axe `axe` du mur."""
    m = S.mats
    if axe == 'u':   # mur qui court selon u ; l'objet est devant (côté `face` en v)
        S.cyl_v(m['rouge'], u, v + 0.08 * face, z, z + 0.45, 0.07, seg=10); S.B.box(m['blanc'], u - CX_ - 0.12, u - CX_ + 0.12, CY_ - v - 0.12 * face - 0.01, CY_ - v - 0.12 * face + 0.01, z + 1.2 - 0.1 - z, z + 1.2 - 0.1 - z + 0.0) if False else None
        S.bx(m['rouge'], u - 0.13, u + 0.13, v + 0.01 * face - 0.015 + (0 if face > 0 else 0), v + 0.01 * face + 0.015, z + 1.15, z + 1.4)
    else:
        S.cyl_v(m['rouge'], u + 0.08 * face, v, z, z + 0.45, 0.07, seg=10)
        S.bx(m['rouge'], u + 0.01 * face - 0.015, u + 0.01 * face + 0.015, v - 0.13, v + 0.13, z + 1.15, z + 1.4)
    S.reg(ident, 'extincteur', u, v, z, 0, raison='extincteur 6 kg à poste fixe (sécurité incendie)')


def signal(S, u, v, z, axe, face, kind, ident):
    """Panneau pictogramme (sans texte) fixé au mur : 'epi_casque' (bleu rond), 'danger' (triangle jaune), 'issue' (vert), 'interdit' (rond rouge), 'chariot' (jaune carré). axe : 'u' = mur qui court selon u."""
    m = S.mats; col = {'epi_casque': m['bleu_secu'], 'danger': m['jaune'], 'issue': m['vert_secu'], 'interdit': m['rouge'], 'chariot': m['jaune']}[kind]
    def box(mat, a0, a1, b0, b1, z0_, z1_):
        if axe == 'u': S.bx(mat, a0, a1, b0, b1, z0_, z1_)
        else: S.bx(mat, b0, b1, a0, a1, z0_, z1_)
    c = v if axe == 'u' else u; a = u if axe == 'u' else v; t = 0.015
    p0, p1 = (c + 0.0, c + t) if face > 0 else (c - t, c - 0.0)
    box(col, a - 0.2, a + 0.2, p0, p1, z, z + 0.4)
    t2 = t * 0.5; q0, q1 = (p1, p1 + t2) if face > 0 else (p0 - t2, p0)
    if kind == 'epi_casque': box(m['blanc'], a - 0.09, a + 0.09, q0, q1, z + 0.12, z + 0.24); box(m['blanc'], a - 0.12, a + 0.12, q0, q1, z + 0.09, z + 0.12)
    elif kind == 'danger': box(m['noir'], a - 0.02, a + 0.02, q0, q1, z + 0.1, z + 0.28); box(m['noir'], a - 0.025, a + 0.025, q0, q1, z + 0.05, z + 0.08)
    elif kind == 'issue': box(m['blanc'], a - 0.08, a + 0.08, q0, q1, z + 0.18, z + 0.3); box(m['blanc'], a - 0.03, a + 0.12, q0, q1, z + 0.06, z + 0.18)
    elif kind == 'interdit': box(m['blanc'], a - 0.14, a + 0.14, q0, q1, z + 0.17, z + 0.23)
    elif kind == 'chariot': box(m['noir'], a - 0.12, a + 0.12, q0, q1, z + 0.12, z + 0.2); box(m['noir'], a - 0.05, a + 0.1, q0, q1, z + 0.2, z + 0.3)
    S.reg(ident, 'panneau', u, v, z, 0, raison='pictogramme de sécurité (%s), sans texte' % kind, pictogramme=kind)


def armoire_elec(S, e):
    """Armoire électrique de ligne (gris RAL 7035), porte à poignée, voyants, chemin de câbles vers le plafond."""
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        B.box(M(S, 'armoire', '#c9ccce', 0.5, bev=0.01), -0.4, 0.4, -0.25, 0.25, 0.0, 2.0); B.box(S.mats['acier_fonce'], -0.41, 0.41, -0.255, 0.255, 0.0, 0.08)
        B.box(S.mats['noir'], 0.06, 0.1, -0.0, 0.2, 0.9, 1.0); B.box(S.mats['inox'], 0.0, 0.06, 0.34, 0.37, 0.9, 1.1) if False else None
        B.box(S.mats['inox'], 0.25, 0.28, 0.22, 0.26, 0.95, 1.1) if False else None
        B.box(S.mats['inox'], -0.01, 0.02, 0.22, 0.34, 0.95, 1.1) if False else None
        B.box(S.mats['inox'], 0.25 - 0.25 + 0.0, 0.0 + 0.4 + 0.0, 0.0, 0.0, 0, 0) if False else None
        B.box(S.mats['glow_vert'], 0.4, 0.412, -0.2, -0.16, 1.55, 1.59); B.box(S.mats['glow_ambre'], 0.4, 0.412, -0.12, -0.08, 1.55, 1.59); B.box(S.mats['glow_rouge'], 0.4, 0.412, -0.04, 0.0, 1.55, 1.59)
        B.box(S.mats['jaune'], 0.4, 0.405, -0.15, 0.15, 1.75, 1.85); B.box(S.mats['inox'], 0.4, 0.415, 0.15, 0.2, 0.95, 1.2)
        B.box(S.mats['acier'], -0.2, 0.2, -0.2, 0.2, 2.0, 2.45) if False else None
        B.tube(S.mats['acier_fonce'], [(0.0, 0.0, 2.0), (0.0, 0.0, 2.6)], 0.05, seg=6)
    S.reg(e['id'], 'armoire_elec', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'distribue le courant aux machines de la ligne (câbles vers les machines)'))


def benne(S, e):
    """Benne à déchets 6 m3 / conteneur à rebuts : caisse métal, couvercle ouvert, cannelures, couleur de tri."""
    col = e.get('col', '#2f6f4f'); mt = M(S, 'benne', col, 0.5, metal=0.4, bev=0.012)
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        B.prism_xz(mt, [(-0.9, 0.0), (-0.9, 1.1), (0.9, 1.1), (0.9, 0.0)], -0.6, 0.6)
        for k in range(6): B.box(S.mats['acier_fonce'], -0.9 + k * 0.36, -0.86 + k * 0.36, -0.62, 0.62, 0.05, 1.1)
        B.box(S.mats['noir'], -0.85, 0.85, -0.55, 0.55, 1.08, 1.11)
        for sd in (-1, 1): B.cyl(S.mats['acier'], (-0.9, sd * 0.4, 0.0), (-0.9, sd * 0.4, 0.0), 0.05, 0.05, 6) if False else None
        B.box(S.mats['acier_fonce'], 0.88, 0.95, -0.5, 0.5, 0.0, 0.1)
        if e.get('contenu') == 'rebuts':
            for k in range(7): B.sph(M(S, 'rebut', e.get('col_rebut', '#a08f6e'), 0.9, bev=0), (_rn.uniform(-0.6, 0.6), _rn.uniform(-0.35, 0.35), 1.08), _rn.uniform(0.12, 0.25), _rn.uniform(0.1, 0.2), _rn.uniform(0.08, 0.16), seg=7, rings=4)
        if e.get('contenu') == 'ferraille':
                for k in range(9): B.box(M(S, 'chute', ['#7d848b', '#9aa0a6', '#6a5244'][k % 3], 0.4, metal=0.8, bev=0.004), *(lambda cx, cy, a, b: (cx - a, cx + a, cy - b, cy + b))(_rn.uniform(-0.6, 0.6), _rn.uniform(-0.35, 0.35), _rn.uniform(0.08, 0.25), _rn.uniform(0.05, 0.18)), 1.04, 1.04 + _rn.uniform(0.04, 0.2))
    S.reg(e['id'], 'benne', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'reçoit les rebuts et déchets de production'), contenu=e.get('contenu'))


def borne_jaune(S, u, v, ident=None):
    S.cyl_v(S.mats['jaune'], u, v, 0.0, 0.9, 0.08, seg=12); S.cyl_v(S.mats['marq_blanc'], u, v, 0.5, 0.58, 0.082, seg=12)


def garde_corps(S, pts, h=1.0, z=0.0, col='jaune', ident='gc'):
    """Barrière piétons / machine (tubes jaunes) le long de la polyligne pts [(u, v), ...] ; poteaux tous les 1,2 m, 2 lisses."""
    m = S.mats[col]
    for (a, b) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.2))
        for k in range(n + 1):
            f = k / n; uu = a[0] + (b[0] - a[0]) * f; vv = a[1] + (b[1] - a[1]) * f
            S.cyl_v(m, uu, vv, z, z + h, 0.025, seg=8)
        for hh in (h, h * 0.55): S.tube_uv(m, [(a[0], a[1], z + hh), (b[0], b[1], z + hh)], 0.022, seg=6)
    S.reg(ident, 'barriere', pts[0][0], pts[0][1], z, 0, raison='sépare les piétons de la machine / du cheminement des chariots')


def marquage_sol(S, poly, col='marq_jaune', z=FZ, h=0.006):
    S.poly(S.mats[col], poly, z + 0.0, z + h)


def bande_marquage(S, u0, v0, u1, v1, w=0.1, col='marq_jaune', z=FZ):
    """Bande de marquage au sol entre deux points du plan."""
    dx, dy = u1 - u0, v1 - v0; n = math.hypot(dx, dy)
    if n < 1e-6: return
    nx, ny = -dy / n * w / 2, dx / n * w / 2
    marquage_sol(S, [(u0 + nx, v0 + ny), (u1 + nx, v1 + ny), (u1 - nx, v1 - ny), (u0 - nx, v0 - ny)], col, z)


def passage_pieton(S, u, v, hd, L=1.6, W=1.2, z=FZ, n=5):
    """Passage piéton (bandes blanches) de longueur L et de largeur W, centré en (u, v), orienté selon hd."""
    with S.at(u, v, z, hd) as B:
        for k in range(n):
            y = -W / 2 + (k + 0.5) * W / n
            B.box(S.mats['marq_blanc'], -L / 2, L / 2, y - W / n * 0.28, y + W / n * 0.28, 0.0, 0.007)


def table_atelier(S, e):
    """Table / établi : plateau, 4 pieds, tablette basse. e : L, w, h, col, dessus."""
    Lc, w, h = e['L'], e.get('w', 0.8), e.get('h', 0.9); top = M(S, 'plateau_t', e.get('dessus', '#b8bdc2'), 0.4, metal=0.5, bev=0.008); fr = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0.0)) as B:
        B.box(top, -Lc / 2, Lc / 2, -w / 2, w / 2, h - 0.05, h)
        for sx in (-1, 1):
            for sy in (-1, 1): B.box(fr, sx * (Lc / 2 - 0.06) - 0.03, sx * (Lc / 2 - 0.06) + 0.03, sy * (w / 2 - 0.06) - 0.03, sy * (w / 2 - 0.06) + 0.03, 0.0, h - 0.05)
        B.box(fr, -Lc / 2 + 0.06, Lc / 2 - 0.06, -w / 2 + 0.06, w / 2 - 0.06, 0.25, 0.28)
    S.reg(e['id'], 'table', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'plan de travail'), longueur_m=Lc)


def lampe_quai(S, u, v, z=0.0):
    pass


def voiture(S, e):
    L.voiture(S.B_world(), 0, 0) if False else None
    X, Y, _ = S.w(e['u'], e['v'], e.get('z', 0.0))
    L.voiture(S.B, X, Y, yaw=-e.get('hd', 0.0), couleur=e.get('col', '#2f5f9e'), kind=e.get('kind', 'citadine'), z0=e.get('z', 0.0))
    S.reg(e['id'], 'voiture', e['u'], e['v'], e.get('z', 0.0), e.get('hd', 0), raison=e.get('raison', 'voiture du chef d\'atelier, garée sur sa place'), longueur_m=3.95)


def arbre(S, e):
    X, Y, _ = S.w(e['u'], e['v']); rn = random.Random(int(e['u'] * 10))
    S.B.cyl(S.mats['tronc'], (X, Y, 0.0), (X, Y, e['h'] * 0.55), 0.12, 0.08, 7)
    for i in range(7):
        a = rn.random() * 6.28; d = rn.random() * e['r'] * 0.45
        S.B.sph(S.mats['feuille'] if i % 2 else S.mats['feuille2'], (X + math.cos(a) * d, Y + math.sin(a) * d, e['h'] * (0.62 + 0.25 * rn.random())), e['r'] * (0.55 + 0.25 * rn.random()), seg=9, rings=5)
    S.reg(e['id'], 'arbre', e['u'], e['v'], 0.0, 0, raison='arbre d\'alignement (décor, 1 sur 10 éléments)', decor=True)


def guerite(S, e):
    """Guérite de portail avec barrière levante relevée (accès des camions) : cabine vitrée, toit débordant, bras rouge et blanc."""
    with S.at(e['u'], e['v'], 0.0, e.get('hd', 0.0)) as B:
        B.box(S.mats['blanc'], -0.7, 0.7, -0.6, 0.6, 0.0, 2.4); B.box(S.mats['accent'], -0.8, 0.8, -0.7, 0.7, 2.4, 2.55)
        B.box(S.mats['verre'], -0.71, 0.71, -0.58, 0.58, 1.0, 2.2) if False else None
        B.box(S.mats['verre'], 0.7, 0.72, -0.45, 0.45, 1.0, 2.15); B.box(S.mats['verre'], -0.45, 0.45, 0.6, 0.62, 1.0, 2.15)
        B.box(S.mats['bois'], -0.55, -0.1, 0.62, 0.9, 1.0, 1.04) if False else None
        # mât de barrière, bras relevé à 75°
        B.box(S.mats['rouge'], 1.4, 1.65, -0.15, 0.15, 0.0, 1.05)
        B.box(S.mats['jaune'], 1.4, 1.65, -0.152, 0.152, 0.7, 0.9) if False else None
        zA = (1.5, 0.0, 1.0); B.cyl(S.mats['marq_blanc'], (1.52, 0.0, 1.0), (1.52, -3.1, 1.9), 0.05, 0.05, 8)
        for k in range(6): B.cyl(S.mats['marq_rouge'], (1.52, -0.25 - k * 0.5, 1.0 + (0.25 + k * 0.5) * 0.29), (1.52, -0.5 - k * 0.5, 1.0 + (0.5 + k * 0.5) * 0.29), 0.052, 0.052, 8)
    S.reg(e['id'], 'guerite', e['u'], e['v'], 0.0, e.get('hd', 0), raison='contrôle l\'entrée des camions (portail de l\'usine)', visible_ext=True)


def acteur_spec(base, **over):
    sp = copy.deepcopy(__import__('blender_humains').PERSOS[base])
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(sp.get(k), dict): sp[k].update(v)
        else: sp[k] = v
    sp['id'] = over.get('id', base)
    return sp
